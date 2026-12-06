"""Builds the NeoStack ID logo files in svg/: the mark "Open padlock" and the wordmark as outlines.

    python -I neostack-id/make_logo.py [FunnelDisplay.ttf] [out dir]

Writes logo-on-*.svg, mark-on-*.svg, logo-mono-on-*.svg, mark-mono-on-*.svg, app-icon.svg and
favicon.svg. Needs fontTools and shapely. Run tools/make_png.mjs and tools/make_icons.py afterwards
for the PNG, ICO and ICNS files.

The mark, on NeoDesk's 64 grid inside x, y 10..54:
- the blue body is 38 wide and 23 high and stands on the box's lower side. Its top is where NeoPBX's
  square starts, and it has that square's corner radius (31.25 % of its height);
- the lime shackle is a bar 7 wide, bent over a half circle, 25 wide in all. It touches the box's top
  side. It is lifted: its left leg ends 6 units inside the body, its right leg ends 5 units above it;
- where the left leg lies in the body, the colour is teal;
- a keyhole is cut out of the body, on the body's middle.
The shapes are worked out with shapely and written as lines and circular arcs.
"""
import math
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from shapely.geometry import LineString, Point, Polygon, box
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
TEXT = "neostack id"
TRACK = -0.03 * upem


def outline(text, s, x0, y0=0.0):
    pen, bpen = SVGPathPen(gs), BoundsPen(gs)
    x = 0.0
    names = [cmap[ord(ch)] for ch in text]
    for i, g in enumerate(names):
        t = (s, 0, 0, -s, x0 + x * s, y0)
        for target in (pen, bpen):
            gs[g].draw(TransformPen(target, t))
        x += hmtx[g][0]
        if i + 1 < len(names):
            x += KERN.get((g, names[i + 1]), 0) + TRACK
    return pen.getCommands(), bpen.bounds


# ---------------------------------------------------------------- the mark's shapes

Q = 128           # segments per quarter circle while working; the files get true arcs

BODY_W, BODY_H = 38.0, 23.0      # 23 is the side of NeoPBX's square, so both start at y = 31
BODY_TOP = 54 - BODY_H
SHACKLE_W, BAR = 25.0, 7.0
LEG_IN = 6.0                     # how far the left leg reaches into the body
LEG_UP = 5.0                     # how far the right leg ends above the body


def rrect(x, y, w, h, r):
    return box(x + r, y + r, x + w - r, y + h - r).buffer(r, Q)


def shackle():
    """A round-ended bar along the left leg, over the half circle and down the right leg."""
    r = (SHACKLE_W - BAR) / 2
    cy = 10 + BAR / 2 + r
    arc = [(32 + r * math.cos(math.radians(a / 4)), cy + r * math.sin(math.radians(a / 4))) for a in range(720, 1441)]
    left = BODY_TOP + LEG_IN - BAR / 2
    right = BODY_TOP - LEG_UP - BAR / 2
    assert right >= cy - 1e-9, "the right leg would end above the bend"
    return LineString([(32 - r, left)] + arc + [(32 + r, right)]).buffer(BAR / 2, Q)


def keyhole(cx=32.0, top=BODY_TOP + 6.2, r=3.5, w0=3.4, w1=5.8, h=11.0):
    """A round head (radius r, its top at `top`) on a slot that widens from w0 to w1; h is the full height."""
    cy = top + r
    slot = Polygon([(cx - w0 / 2, cy), (cx + w0 / 2, cy), (cx + w1 / 2, top + h), (cx - w1 / 2, top + h)])
    g = Point(cx, cy).buffer(r, Q).union(slot)
    return g.buffer(1.2, Q).buffer(-1.2, Q).buffer(-1.0, Q).buffer(1.0, Q)


KEYHOLE = keyhole()
BODY = rrect(32 - BODY_W / 2, BODY_TOP, BODY_W, BODY_H, BODY_H * 0.3125).difference(KEYHOLE)
SHACKLE = shackle()


def parts(g):
    return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for q in g.geoms if q.area > .01]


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


# ---------------------------------------------------------------- the files

COLORS = {
    "dark": {"a": "#58a6ff", "m": "#3fd0c4", "b": "#a3e635", "text": "#e4e7e7"},
    "light": {"a": "#1f6feb", "m": "#0f9e96", "b": "#4d8f06", "text": "#1b1e1f"},
}
TILE = "#141616"

# Stacked like NeoDesk's mark: body, shackle, then the overlap on top.
D_BODY = path_d(BODY)
D_SHACKLE = path_d(SHACKLE)
D_BOTH = path_d(BODY.intersection(SHACKLE))
# One colour: body and shackle as one shape, the keyhole stays a hole.
D_MONO = path_d(BODY.union(SHACKLE))


def mark(p):
    return (f'<path fill="{p["a"]}" fill-rule="evenodd" d="{D_BODY}"/><path fill="{p["b"]}" d="{D_SHACKLE}"/>'
            f'<path fill="{p["m"]}" d="{D_BOTH}"/>')


def mono(p):
    return f'<path fill="{p["text"]}" fill-rule="evenodd" d="{D_MONO}"/>'


def write(name, svg):
    with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg + "\n")


if __name__ == "__main__":
    os.makedirs(out_dir, exist_ok=True)
    head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{}" role="img" aria-label="NeoStack ID"><title>NeoStack ID</title>'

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

    x0, y0, x1, y1 = BODY.union(SHACKLE).bounds
    print(f"mark x {x0:g}..{x1:g}, y {y0:g}..{y1:g}, body top {BODY_TOP:g}")
    print("logo viewBox", vb)
