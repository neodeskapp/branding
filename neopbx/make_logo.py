"""Builds the NeoPBX logo files in svg/: the mark "Call button" and the wordmark as outlines.

    python -I neopbx/make_logo.py [FunnelDisplay.ttf] [out dir]

Writes logo-on-*.svg, mark-on-*.svg, logo-mono-on-*.svg, mark-mono-on-*.svg, app-icon.svg,
app-icon-round.svg, app-icon-square.svg and favicon.svg, and next to svg/ the folder android/ with
the layers of the phone app's adaptive icon and the small icon of its notifications. Needs fontTools and shapely. Run tools/make_png.mjs
and tools/make_icons.py afterwards for the PNG, ICO and ICNS files.

The mark, on NeoDesk's 64 grid inside x, y 10..54:
- the lime circle (radius 19) touches the box's top and right sides;
- a phone receiver on the rising diagonal is cut out of it, 2.75 units clear of the circle's edge;
- the blue square sits in the lower left corner, with NeoDesk's corner radius (31.25 % of its side).
  Its side is chosen so that its upper right corner ends inside the receiver's handle;
- where square and circle overlap, the colour is teal.
The shapes are worked out with shapely and written as lines and circular arcs.
"""
import math
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
import shapely
from shapely.affinity import rotate, scale, translate
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
font_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "fonts", "FunnelDisplay.ttf")
out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "svg")

# ---------------------------------------------------------------- wordmark

font = instantiateVariableFont(TTFont(font_path), {"wght": 700})
upem = font["head"].unitsPerEm
cmap = font.getBestCmap()
gs = font.getGlyphSet()
hmtx = font["hmtx"]
cap = font["OS/2"].sCapHeight


def kern_table():
    pairs = {}
    gpos = font["GPOS"].table
    lookups = set()
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            lookups.update(fr.Feature.LookupListIndex)
    for li in sorted(lookups):
        lookup = gpos.LookupList.Lookup[li]
        for st in lookup.SubTable:
            if lookup.LookupType == 9:
                st = st.ExtSubTable
            if getattr(st, "LookupType", 2) != 2 and lookup.LookupType not in (2, 9):
                continue
            cov = st.Coverage.glyphs
            if st.Format == 1:
                for i, first in enumerate(cov):
                    for pvr in st.PairSet[i].PairValueRecord:
                        v = pvr.Value1
                        pairs.setdefault((first, pvr.SecondGlyph), getattr(v, "XAdvance", 0) if v else 0)
            elif st.Format == 2:
                c1, c2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
                for first in cov:
                    rec = st.Class1Record[c1.get(first, 0)]
                    for second, k2 in c2.items():
                        v = rec.Class2Record[k2].Value1
                        adv = getattr(v, "XAdvance", 0) if v else 0
                        if adv:
                            pairs.setdefault((first, second), adv)
    return pairs


KERN = kern_table()
TEXT = "neopbx"
TRACK = -0.03 * upem
# Funnel Display's b has a foot at the lower left. After a p it sits alone in the gap and reads as a
# full stop ("neop.bx"), so the wordmark draws the b with a plain stem like the font's h and k, and
# sets it a little closer to the p.
PAIR = {("p", "b"): -0.02 * upem}


def plain_b():
    """The font's b without the foot: the three points that step out to the left become one at the stem."""
    rec = RecordingPen()
    gs["b"].draw(rec)
    v = rec.value
    for i in range(len(v) - 3):
        if all(op == "lineTo" for op, _ in v[i:i + 4]):
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = (a[0] for _, a in v[i:i + 4])
            if y0 == 0 and x1 == x0 and y2 == y1 and x3 == x2 and x2 > x0 and y3 > y2:
                v[i:i + 3] = [("lineTo", ((x2, 0),))]
                return rec
    raise SystemExit("the b's foot was not found; the font changed")


B = plain_b()


def outline(text, s, x0, y0=0.0):
    pen, bpen = SVGPathPen(gs), BoundsPen(gs)
    x = 0.0
    names = [cmap[ord(ch)] for ch in text]
    for i, g in enumerate(names):
        t = (s, 0, 0, -s, x0 + x * s, y0)
        for target in (pen, bpen):
            if g == "b":
                B.replay(TransformPen(target, t))
            else:
                gs[g].draw(TransformPen(target, t))
        x += hmtx[g][0]
        if i + 1 < len(names):
            x += KERN.get((g, names[i + 1]), 0) + TRACK + PAIR.get((text[i], text[i + 1]), 0)
    return pen.getCommands(), bpen.bounds


# ---------------------------------------------------------------- the mark's shapes

Q = 128           # segments per quarter circle while working; the files get true arcs


def sector(r0, r1, a0, a1, step=0.25):
    """Ring segment between radii r0 < r1 and angles a0..a1 in degrees (0 = right, -90 = up)."""
    n = max(2, int(abs(a1 - a0) / step))
    angs = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    return Polygon([(r1 * math.cos(a), r1 * math.sin(a)) for a in angs]
                   + [(r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(angs)])


def receiver(Ro=46, t=19, tp=33, A=64, ap=24, inner=7, outer=6):
    """A phone receiver lying flat with its cups down, centred on (0, 0) of its own arc: outer radius Ro,
    handle thickness t, cup depth tp, half the spanned angle A, angle per cup ap. The inside joins are
    filleted with radius `inner`, then every corner is rounded with radius `outer`."""
    g = sector(Ro - t, Ro, -90 - A, -90 + A)
    for s in (-1, 1):
        a, b = sorted((-90 + s * A, -90 + s * (A - ap)))
        g = g.union(sector(Ro - tp, Ro, a, b))
    return g.buffer(inner, Q).buffer(-inner, Q).buffer(-outer, Q).buffer(outer, Q)


def rsquare(side):
    r = side * 0.3125
    return box(10 + r, 54 - side + r, 10 + side - r, 54 - r).buffer(r, Q)


R_CIRCLE = 19.0
CX, CY = 54 - R_CIRCLE, 10 + R_CIRCLE
CLEAR = 2.75
DIAG = (math.sqrt(.5), -math.sqrt(.5))        # towards the upper right


def place(g0, disc):
    """Scale the receiver and slide it along the diagonal until it is CLEAR away from the circle's edge
    at its closest points."""
    def best(k):
        g = scale(g0, k, k, origin=(0, 0))
        x0, y0, x1, y1 = g.bounds
        g = translate(g, CX - (x0 + x1) / 2, CY - (y0 + y1) / 2)
        top = (-1.0, g)
        for i in range(-40, 41):
            h = translate(g, DIAG[0] * i * .1, DIAG[1] * i * .1)
            dd = h.distance(disc.exterior) if disc.contains(h) else -1.0
            if dd > top[0]:
                top = (dd, h)
        return top

    lo, hi = .05, 1.0
    for _ in range(25):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if best(mid)[0] > CLEAR else (lo, mid)
    return best(lo)[1]


def parts(g):
    return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for q in g.geoms if q.area > .01]


def bisect(ok, lo=8.0, hi=44.0):
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


CIRCLE = Point(CX, CY).buffer(R_CIRCLE, Q)
RECV = place(rotate(receiver(), -135, origin=(0, 0)), CIRCLE)
# The square grows from where its corner reaches the receiver's handle (s0) to where it leaves it
# again (s1); it is drawn halfway between.
s0 = bisect(lambda s: rsquare(s).distance(RECV) > 0)
s1 = bisect(lambda s: len(parts(rsquare(s).intersection(CIRCLE).difference(RECV))) < 2)
SIDE = round((s0 + s1) / 2, 1)
SQUARE = rsquare(SIDE)

# ---------------------------------------------------------------- lines and arcs

TOL = 0.0015


def _circle3(p, q, r):
    (ax, ay), (bx, by), (cx, cy) = p, q, r
    dd = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(dd) < 1e-9:
        return None
    a2, b2, c2 = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
    ux = (a2 * (by - cy) + b2 * (cy - ay) + c2 * (ay - by)) / dd
    uy = (a2 * (cx - bx) + b2 * (ax - cx) + c2 * (bx - ax)) / dd
    return ux, uy, math.hypot(ax - ux, ay - uy)


def _fit(pts):
    """One line or arc through all of pts (and the middle of every edge), or None."""
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    probes = pts[1:-1] + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(pts, pts[1:])]
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 1e-9:
        return None
    if all(abs((x1 - x0) * (y0 - py) - (x0 - px) * (y1 - y0)) / ln < TOL for px, py in probes):
        return ("L", x1, y1)
    if len(pts) < 4:
        return None
    c = _circle3(pts[0], pts[len(pts) // 2], pts[-1])
    if not c or c[2] > 400:
        return None
    ux, uy, r = c
    if any(abs(math.hypot(px - ux, py - uy) - r) > TOL for px, py in probes):
        return None
    turn = 0.0
    for a, b in zip(pts, pts[1:]):
        t = math.atan2(b[1] - uy, b[0] - ux) - math.atan2(a[1] - uy, a[0] - ux)
        turn += (t + math.pi) % (2 * math.pi) - math.pi
    if abs(turn) > math.radians(170):
        return None
    return ("A", r, 1 if turn > 0 else 0, x1, y1)


def _pieces(pts, start, stop):
    """Greedy: the longest line or arc from each point on, over pts[start..stop]."""
    out, i = [], start
    while i < stop:
        good, j = None, i + 1
        while j <= stop:
            f = _fit(pts[i:j + 1])
            if f is None and j > i + 3:
                break
            if f is not None:
                good = (j, f)
            j += 1
        out.append(good)
        i = good[0]
    return out


def _ring(coords):
    pts = [coords[0]]
    for p in coords[1:]:
        if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1e-7:
            pts.append(p)
    if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1e-7:
        pts.pop()
    n = len(pts)

    def turning(k):
        a, b, c = pts[k - 1], pts[k], pts[(k + 1) % n]
        t = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        return abs((t + math.pi) % (2 * math.pi) - math.pi)

    corners = [k for k in range(n) if turning(k) > math.radians(12)]
    if not corners:
        # A smooth outline: fit once to find a real joint, then start there.
        first = _pieces(pts + pts[:1], 0, n)[0][0] % n
        corners = [first]
    pts = pts[corners[0]:] + pts[:corners[0]]
    stops = sorted((k - corners[0]) % n for k in corners)[1:] + [n]
    pts.append(pts[0])
    cmds, at = [], 0
    for stop in stops:
        cmds += [f for _, f in _pieces(pts, at, stop)]
        at = stop
    return pts[0], cmds


def _n(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def path_d(g):
    out = []
    for poly in parts(g):
        poly = orient(poly)
        for ring in [poly.exterior] + list(poly.interiors):
            (mx, my), cmds = _ring(list(ring.coords))
            seg = [f"M{_n(mx)} {_n(my)}"]
            for c in cmds:
                if c[0] == "L":
                    seg.append(f"L{_n(c[1])} {_n(c[2])}")
                else:
                    seg.append(f"A{_n(c[1])} {_n(c[1])} 0 0 {c[2]} {_n(c[3])} {_n(c[4])}")
            out.append("".join(seg) + "Z")
    return "".join(out)


def path(g, fill):
    rule = ' fill-rule="evenodd"' if any(p.interiors for p in parts(g)) else ""
    return f'<path fill="{fill}"{rule} d="{path_d(g)}"/>'


# ---------------------------------------------------------------- the files

COLORS = {
    "dark": {"a": "#58a6ff", "m": "#3fd0c4", "b": "#a3e635", "text": "#e4e7e7"},
    "light": {"a": "#1f6feb", "m": "#0f9e96", "b": "#4d8f06", "text": "#1b1e1f"},
}
TILE = "#141616"

# Stacked like NeoDesk's mark: square, circle, then the overlap on top, each without the receiver.
D_SQUARE = path_d(SQUARE.difference(RECV))
D_CIRCLE = path_d(CIRCLE.difference(RECV))
D_BOTH = path_d(SQUARE.intersection(CIRCLE).difference(RECV))
# One colour: the call button whole, the square behind it with a gap along the circle's edge.
# (NeoDesk's rule, the overlap in the background colour, would open the receiver into that hole.)
GAP = 2.0
D_MONO = path_d(SQUARE.difference(CIRCLE.buffer(GAP, Q)).union(CIRCLE.difference(RECV)))


def mark(p):
    return (f'<path fill="{p["a"]}" d="{D_SQUARE}"/><path fill="{p["b"]}" fill-rule="evenodd" d="{D_CIRCLE}"/>'
            f'<path fill="{p["m"]}" d="{D_BOTH}"/>')


def mono(p):
    return f'<path fill="{p["text"]}" fill-rule="evenodd" d="{D_MONO}"/>'


def write(name, svg):
    with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg + "\n")


if __name__ == "__main__":
    os.makedirs(out_dir, exist_ok=True)
    head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{}" role="img" aria-label="NeoPBX"><title>NeoPBX</title>'

    # Full logo: font size F, mark box 1.45 F centred on half the cap height, gap 0.3 F (NeoDesk's lockup).
    F = 100.0
    s = F / upem
    M = 1.45 * F
    unit = M / 48.0                  # the mark box is the 8..56 window of the 64 grid
    mark_y = -(cap * s) / 2 - M / 2
    d, (bx0, by0, bx1, by1) = outline(TEXT, s, M + 0.3 * F)
    minx = 2 * unit
    miny, maxy = min(mark_y + 2 * unit, by0), max(mark_y + 46 * unit, by1)
    vb = f"{minx:.2f} {miny:.2f} {bx1 - minx:.2f} {maxy - miny:.2f}"
    mt = f"translate({-8 * unit:.3f} {mark_y - 8 * unit:.3f}) scale({unit:.5f})"

    for mode, p in COLORS.items():
        for kind, draw in (("", mark), ("-mono", mono)):
            write(f"mark{kind}-on-{mode}.svg", head.format("10 10 44 44") + draw(p) + "</svg>")
            write(f"logo{kind}-on-{mode}.svg", head.format(vb) + f'<g transform="{mt}">{draw(p)}</g>'
                  f'<path fill="{p["text"]}" d="{d}"/></svg>')

    # App icon and favicon: the mark at 0.66 on the console's dark tile.
    tile = (f'<rect width="64" height="64" rx="14" fill="{TILE}"/>'
            f'<g transform="translate(32 32) scale(.66) translate(-32 -32)">{mark(COLORS["dark"])}</g></svg>')
    write("app-icon.svg", head.format("0 0 64 64") + tile)
    write("favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' + tile)

    # The phone app's icon: the mark on a disc (Android) and on a tile without rounded corners
    # (iOS, which rounds them itself). A launcher shows it small, so the mark is larger than on
    # the tile: 0.86, and the middle of the smallest circle around the mark sits in the middle
    # of the disc, which leaves the same room on every side.
    PHONE = 0.86
    around = shapely.minimum_bounding_circle(SQUARE.union(CIRCLE))
    ax, ay = round(around.centroid.x, 2), round(around.centroid.y, 2)
    inner = f'<g transform="translate(32 32) scale({PHONE:g}) translate({-ax:g} {-ay:g})">{mark(COLORS["dark"])}</g></svg>'
    write("app-icon-round.svg", head.format("0 0 64 64") + f'<circle cx="32" cy="32" r="32" fill="{TILE}"/>' + inner)
    write("app-icon-square.svg", head.format("0 0 64 64") + f'<rect width="64" height="64" fill="{TILE}"/>' + inner)

    # Android's adaptive icon: a 108 dp canvas of which the launcher shows the middle 72 dp
    # under its own mask, a circle on most phones. The 64 grid fills those 72 dp, so the mark
    # sits where it sits on the disc: scale 72 / 64 * 0.86, its middle on 54. The mark stays
    # inside the 66 dp circle that every launcher shows.
    k = round(72 / 64 * PHONE, 4)
    tx, ty = round(54 - k * ax, 3), round(54 - k * ay, 3)
    assert shapely.minimum_bounding_radius(SQUARE.union(CIRCLE)) * k < 33

    def vector(paths):
        rows = "".join(f'\n        <path android:fillColor="{fill}"{even} android:pathData="{d}" />'
                       for fill, even, d in paths)
        return ('<?xml version="1.0" encoding="utf-8"?>\n'
                '<!-- From neodeskapp/branding, neopbx/make_logo.py. Do not edit by hand. -->\n'
                '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
                '    android:width="108dp" android:height="108dp"\n'
                '    android:viewportWidth="108" android:viewportHeight="108">\n'
                f'    <group android:scaleX="{k:g}" android:scaleY="{k:g}" android:translateX="{tx:g}" android:translateY="{ty:g}">'
                f'{rows}\n    </group>\n</vector>')

    android_dir = os.path.join(out_dir, "..", "android")
    os.makedirs(android_dir, exist_ok=True)
    c = COLORS["dark"]
    even = ' android:fillType="evenOdd"'
    android = {
        "ic_launcher_foreground.xml": vector([(c["a"], "", D_SQUARE), (c["b"], even, D_CIRCLE), (c["m"], "", D_BOTH)]),
        # The launcher colours this layer itself (themed icons); only its shape counts.
        "ic_launcher_monochrome.xml": vector([("#ffffff", even, D_MONO)]),
        "ic_launcher_background.xml": ('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
                                       f'    <color name="ic_launcher_background">{TILE}</color>\n</resources>'),
        "ic_launcher.xml": ('<?xml version="1.0" encoding="utf-8"?>\n'
                            '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                            '    <background android:drawable="@color/ic_launcher_background" />\n'
                            '    <foreground android:drawable="@drawable/ic_launcher_foreground" />\n'
                            '    <monochrome android:drawable="@drawable/ic_launcher_monochrome" />\n'
                            '</adaptive-icon>'),
    }

    # The small icon of the app's notifications: Android draws it from its alpha only, in one
    # colour. The one-colour mark fills the 24 dp canvas inside a 1 dp margin, its middle on 12.
    mono_shape = SQUARE.difference(CIRCLE.buffer(GAP, Q)).union(CIRCLE.difference(RECV))
    mx0, my0, mx1, my1 = mono_shape.bounds
    ks = round(22 / max(mx1 - mx0, my1 - my0), 4)
    sx, sy = round(12 - ks * (mx0 + mx1) / 2, 3), round(12 - ks * (my0 + my1) / 2, 3)
    android["ic_stat_neopbx.xml"] = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!-- From neodeskapp/branding, neopbx/make_logo.py. Do not edit by hand. -->\n'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:width="24dp" android:height="24dp"\n'
        '    android:viewportWidth="24" android:viewportHeight="24">\n'
        f'    <group android:scaleX="{ks:g}" android:scaleY="{ks:g}" android:translateX="{sx:g}" android:translateY="{sy:g}">\n'
        f'        <path android:fillColor="#ffffff"{even} android:pathData="{D_MONO}" />\n'
        '    </group>\n</vector>')

    for name, text in android.items():
        with open(os.path.join(android_dir, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")

    print(f"square side {SIDE} (corner inside the handle from {s0:.2f} to {s1:.2f}), circle {CX:g} {CY:g} r {R_CIRCLE:g}")
    print("logo viewBox", vb)
