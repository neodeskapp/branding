"""Builds the NeoStack logo files in svg/: the mark "Layers" and the wordmark as outlines.

    python -I neostack/make_logo.py [FunnelDisplay.ttf] [out dir]

Writes logo-on-*.svg, mark-on-*.svg, logo-mono-on-*.svg, mark-mono-on-*.svg, app-icon.svg and
favicon.svg. Needs fontTools. Run tools/make_png.mjs and tools/make_icons.py afterwards for the
PNG, ICO and ICNS files.

The mark, on NeoDesk's 64 grid inside x, y 10..54: two slabs lying on each other, seen from above.
- a slab is NeoDesk's rounded square (corner radius 31.25 % of the side) turned by 45 degrees,
  flattened to 0.66 of its height and scaled to the box's width of 44;
- the blue slab touches the box's lower side, the lime slab its upper side;
- where the two overlap, the colour is teal.
The outlines are straight lines and arcs of ellipses, worked out here and written as they are.
"""
import math
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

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
TEXT = "neostack"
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

WIDTH = 44.0                 # a slab is as wide as the box
FLAT = 0.66                  # its height as a share of the turned square's
CORNER = 0.3125              # NeoDesk's corner radius, as a share of the square's side
MONO_GAP = 2.0               # one colour: the gap between the slabs, measured across an edge

# The turned square, before it is flattened: its corners are circles of radius RX whose centres lie
# C from the middle, on the axes. Flattening turns them into ellipses RX wide and RY high.
_side = 1.0
_c = (_side / 2 - CORNER * _side) * math.sqrt(2)
_scale = (WIDTH / 2) / (_c + CORNER * _side)
C = _c * _scale
RX = CORNER * _side * _scale
RY = RX * FLAT
P = RX / math.sqrt(2)                    # where a corner ends, across
Q_TIP = C * FLAT + RY / math.sqrt(2)     # ... of the upper and lower corner, from the middle line
Q_SIDE = RY / math.sqrt(2)               # ... of the left and right corner
HALF = WIDTH * FLAT / 2                  # half a slab's height

LIME_Y = 10 + HALF                       # the slabs' middle lines
BLUE_Y = 54 - HALF


def _n(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def _pt(x, y):
    return f"{_n(32 + x)} {_n(y)}"


def _arc(x, y, sweep=1):
    return f"A{_n(RX)} {_n(RY)} 0 0 {sweep} {_pt(x, y)}"


def slab(cy):
    """A whole slab around the middle line cy, clockwise from the left end of its upper corner."""
    return (f"M{_pt(-P, cy - Q_TIP)}{_arc(P, cy - Q_TIP)}L{_pt(C + P, cy - Q_SIDE)}{_arc(C + P, cy + Q_SIDE)}"
            f"L{_pt(P, cy + Q_TIP)}{_arc(-P, cy + Q_TIP)}L{_pt(-C - P, cy + Q_SIDE)}{_arc(-C - P, cy - Q_SIDE)}Z")


def crossing(upper_y, lower_y):
    """Where the lower edge of a slab at upper_y meets the upper edge of a slab at lower_y: (x, y)."""
    half = (lower_y - upper_y) / 2
    assert Q_SIDE < half < Q_TIP, "the slabs have to cross on their straight edges"
    return P + (Q_TIP - half) / FLAT, (upper_y + lower_y) / 2


def lens(upper_y, lower_y):
    """What two slabs share: under the lower slab's upper edge and over the upper slab's lower edge."""
    x, y = crossing(upper_y, lower_y)
    return (f"M{_pt(-x, y)}L{_pt(-P, lower_y - Q_TIP)}{_arc(P, lower_y - Q_TIP)}L{_pt(x, y)}"
            f"L{_pt(P, upper_y + Q_TIP)}{_arc(-P, upper_y + Q_TIP)}Z")


def under(upper_y, lower_y):
    """The lower slab without what a slab at upper_y covers."""
    x, y = crossing(upper_y, lower_y)
    return (f"M{_pt(-x, y)}L{_pt(-C - P, lower_y - Q_SIDE)}{_arc(-C - P, lower_y + Q_SIDE, 0)}"
            f"L{_pt(-P, lower_y + Q_TIP)}{_arc(P, lower_y + Q_TIP, 0)}L{_pt(C + P, lower_y + Q_SIDE)}"
            f"{_arc(C + P, lower_y - Q_SIDE, 0)}L{_pt(x, y)}L{_pt(P, upper_y + Q_TIP)}{_arc(-P, upper_y + Q_TIP)}Z")


# ---------------------------------------------------------------- the files

COLORS = {
    "dark": {"a": "#58a6ff", "m": "#3fd0c4", "b": "#a3e635", "text": "#e4e7e7"},
    "light": {"a": "#1f6feb", "m": "#0f9e96", "b": "#4d8f06", "text": "#1b1e1f"},
}
TILE = "#141616"

# Stacked like NeoDesk's mark: the blue slab, the lime slab, then the overlap on top.
D_BLUE = slab(BLUE_Y)
D_LIME = slab(LIME_Y)
D_BOTH = lens(LIME_Y, BLUE_Y)
# One colour: the upper slab whole, and what shows of the lower one, with a gap between them. The
# gap is the upper slab moved down, so every outline stays a line or an arc of the same ellipse.
D_MONO = D_LIME + under(LIME_Y + MONO_GAP * math.hypot(1, FLAT), BLUE_Y)


def mark(p):
    return f'<path fill="{p["a"]}" d="{D_BLUE}"/><path fill="{p["b"]}" d="{D_LIME}"/><path fill="{p["m"]}" d="{D_BOTH}"/>'


def mono(p):
    return f'<path fill="{p["text"]}" d="{D_MONO}"/>'


def write(name, svg):
    with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg + "\n")


if __name__ == "__main__":
    os.makedirs(out_dir, exist_ok=True)
    head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{}" role="img" aria-label="NeoStack"><title>NeoStack</title>'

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

    x, y = crossing(LIME_Y, BLUE_Y)
    print(f"slab {WIDTH:g} x {2 * HALF:g}, corners {RX:.4f} x {RY:.4f} around {C:.4f} and {C * FLAT:.4f} from the middle")
    print(f"lime slab around y {LIME_Y:g}, blue slab around y {BLUE_Y:g}, they cross at x 32 +- {x:.4f}, y {y:g}")
    print("logo viewBox", vb)
