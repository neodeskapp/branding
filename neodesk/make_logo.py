"""Builds the NeoDesk logo files in svg/: the mark and the Funnel Display 700 wordmark as outlines.

    python -I neodesk/make_logo.py [FunnelDisplay.ttf] [out dir]

Writes logo-on-*.svg, mark-on-*.svg, app-icon.svg, favicon.svg and powered-by-on-*.svg. Needs
fontTools; it reads the font's own kerning. Run tools/make_png.mjs and tools/make_icons.py afterwards
for the PNG, ICO and ICNS files.
"""
import sys, os, re
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
font_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "fonts", "FunnelDisplay.ttf")
out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "svg")
os.makedirs(out_dir, exist_ok=True)

font = instantiateVariableFont(TTFont(font_path), {"wght": 700})
upem = font["head"].unitsPerEm
cmap = font.getBestCmap()
gs = font.getGlyphSet()
hmtx = font["hmtx"]
cap = font["OS/2"].sCapHeight

# Pair kerning from GPOS (PairPos formats 1 and 2, through Extension lookups).
def kern_table():
    pairs = {}
    if "GPOS" not in font:
        return pairs
    gpos = font["GPOS"].table
    kern_lookups = set()
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            kern_lookups.update(fr.Feature.LookupListIndex)
    for li in sorted(kern_lookups):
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
                        adv = getattr(v, "XAdvance", 0) if v else 0
                        pairs.setdefault((first, pvr.SecondGlyph), adv)
            elif st.Format == 2:
                c1 = st.ClassDef1.classDefs
                c2 = st.ClassDef2.classDefs
                for first in cov:
                    k1 = c1.get(first, 0)
                    rec = st.Class1Record[k1]
                    for second, k2 in list(c2.items()) + []:
                        v = rec.Class2Record[k2].Value1
                        adv = getattr(v, "XAdvance", 0) if v else 0
                        if adv:
                            pairs.setdefault((first, second), adv)
    return pairs

KERN = kern_table()
TEXT = "neodesk"
TRACK = -0.03 * upem

def outline(text, scale, x0, y0=0.0, track=TRACK, glyphs=None, advances=None):
    """Return (path d, bounds) for text set at `scale` px per unit, baseline y0, starting at x0."""
    glyphs = glyphs or gs
    advances = advances or hmtx
    pen = SVGPathPen(glyphs)
    bpen = BoundsPen(glyphs)
    x = 0.0
    names = [cmap[ord(ch)] for ch in text]
    for i, g in enumerate(names):
        t = (scale, 0, 0, -scale, x0 + x * scale, y0)
        glyphs[g].draw(TransformPen(pen, t))
        glyphs[g].draw(TransformPen(bpen, t))
        x += advances[g][0]
        if i + 1 < len(names):
            x += KERN.get((g, names[i + 1]), 0) + track
    return pen.getCommands(), bpen.bounds

def wordmark(scale, x0):
    return outline(TEXT, scale, x0)

COLORS = {
    "dark":  {"a": "#58a6ff", "m": "#3fd0c4", "b": "#a3e635", "text": "#e4e7e7"},
    "light": {"a": "#1f6feb", "m": "#0f9e96", "b": "#4d8f06", "text": "#1b1e1f"},
}

def mark_shapes(p, cid, transform=""):
    g = f'<g transform="{transform}">' if transform else "<g>"
    return (f'<defs><clipPath id="{cid}"><circle cx="38" cy="26" r="16"/></clipPath></defs>{g}'
            f'<rect x="10" y="22" width="32" height="32" rx="10" fill="{p["a"]}"/>'
            f'<circle cx="38" cy="26" r="16" fill="{p["b"]}"/>'
            f'<rect x="10" y="22" width="32" height="32" rx="10" fill="{p["m"]}" clip-path="url(#{cid})"/></g>')

def write(name, svg):
    with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg + "\n")

# Mark only, cropped to the shapes (x 10..54, y 10..54).
for mode, p in COLORS.items():
    write(f"mark-on-{mode}.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 10 44 44" role="img" aria-label="NeoDesk">'
          f'<title>NeoDesk</title>{mark_shapes(p, "ndk")}</svg>')

# Full logo: font size F=100, mark box 1.45F centred on half the cap height, gap 0.3F.
F = 100.0
s = F / upem
M = 1.45 * F
gap = 0.3 * F
unit = M / 48.0                  # mark box is the 8..56 window of the 64 grid
cy = -(cap * s) / 2              # vertical centre of the mark
mark_x = 0.0
mark_y = cy - M / 2
text_x = M + gap
d, (bx0, by0, bx1, by1) = wordmark(s, text_x)
shape_l = mark_x + (10 - 8) * unit
shape_t = mark_y + (10 - 8) * unit
shape_b = mark_y + (54 - 8) * unit
minx, maxx = shape_l, bx1
miny, maxy = min(shape_t, by0), max(shape_b, by1)
vb = f"{minx:.2f} {miny:.2f} {maxx - minx:.2f} {maxy - miny:.2f}"
mt = f"translate({mark_x - 8 * unit:.3f} {mark_y - 8 * unit:.3f}) scale({unit:.5f})"
for mode, p in COLORS.items():
    write(f"logo-on-{mode}.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="NeoDesk">'
          f'<title>NeoDesk</title>{mark_shapes(p, "ndl", mt)}<path fill="{p["text"]}" d="{d}"/></svg>')

# One colour: square and circle in the ink colour, their overlap left open so that the
# background shows through it. One path, filled by the even-odd rule.
MONO = ("M20 22H32A10 10 0 0 1 42 32V44A10 10 0 0 1 32 54H20A10 10 0 0 1 10 44V32A10 10 0 0 1 20 22Z"
        "M54 26A16 16 0 0 1 22 26A16 16 0 0 1 54 26Z")
for mode, p in COLORS.items():
    shape = f'<path fill="{p["text"]}" fill-rule="evenodd" d="{MONO}"/>'
    write(f"mark-mono-on-{mode}.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 10 44 44" role="img" aria-label="NeoDesk">'
          f'<title>NeoDesk</title>{shape}</svg>')
    write(f"logo-mono-on-{mode}.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="NeoDesk">'
          f'<title>NeoDesk</title><g transform="{mt}">{shape}</g><path fill="{p["text"]}" d="{d}"/></svg>')

# App icon (tile in the console's dark background) and favicon (same drawing, 32 px viewBox).
TILE = "#141616"
inner = mark_shapes(COLORS["dark"], "ndi", "translate(32 32) scale(.66) translate(-32 -32)")
write("app-icon.svg",
      f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="NeoDesk">'
      f'<title>NeoDesk</title><rect width="64" height="64" rx="14" fill="{TILE}"/>{inner}</svg>')
write("favicon.svg",
      f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
      f'<rect width="64" height="64" rx="14" fill="{TILE}"/>{inner.replace("ndi", "ndf")}</svg>')

# "Powered by NeoDesk" badge: the logo with "Powered by" (weight 600) in the
# corner above "neo". Units are those of a wordmark at font size 24.
label_font = instantiateVariableFont(TTFont(font_path), {"wght": 600})
label_gs, label_hmtx = label_font.getGlyphSet(), label_font["hmtx"]
# The box ends where the k ends, at 136.32.
BADGE_BOX = "0 4.2 136.4 34.8"
BADGE_LABEL = {"dark": "#a3abad", "light": "#566064"}
def short(d):
    """Path data with every number cut to three decimals; at 48 px high a unit is 1.4 px."""
    return re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):.3f}".rstrip("0").rstrip("."), d)
bw = short(outline(TEXT, 24 / upem, 42, 30)[0])
bl = short(outline("Powered by", 8.46 / upem, 42.6, 12.3, track=0, glyphs=label_gs, advances=label_hmtx)[0])
badge_mark = f"translate({-10 * 34.8 / 44:.4f} {4.2 - 10 * 34.8 / 44:.4f}) scale({34.8 / 44:.5f})"
for mode, p in COLORS.items():
    write(f"powered-by-on-{mode}.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BADGE_BOX}" role="img" aria-label="Powered by NeoDesk">'
          f'<title>Powered by NeoDesk</title>{mark_shapes(p, "ndp", badge_mark)}'
          f'<path fill="{BADGE_LABEL[mode]}" d="{bl}"/><path fill="{p["text"]}" d="{bw}"/></svg>')

print("upem", upem, "cap", cap, "kern pairs", len(KERN), "viewBox", vb)
