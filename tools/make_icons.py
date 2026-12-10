"""Packs a product's app icon PNGs into favicon.ico, app-icon.ico and app-icon.icns in its png/ folder,
and a desktop app's icon into desktop-icon.ico and desktop-icon.icns where the product has one.

    python -I tools/make_icons.py <neodesk|neopbx|neostack|neostack-id> [png dir]

Run tools/make_png.mjs first. Each size comes from its own rendering, not from scaling the largest
one down. Needs Pillow.
"""
import os
import sys

from PIL import Image

if len(sys.argv) < 2:
    raise SystemExit("usage: python -I tools/make_icons.py <neodesk|neopbx|neostack|neostack-id> [png dir]")
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
here = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, sys.argv[1], "png")


def icon(n, base="app-icon"):
    return Image.open(os.path.join(here, f"{base}-{n}.png")).convert("RGBA")


def ico(name, sizes, base="app-icon"):
    images = [icon(n, base) for n in sizes]
    # The largest image is the base; Pillow takes the others from append_images
    images[-1].save(os.path.join(here, name), format="ICO", sizes=[(n, n) for n in sizes], append_images=images[:-1])
    print(name, sizes)


ico("favicon.ico", [16, 32, 48])
ico("app-icon.ico", [16, 24, 32, 48, 64, 128, 256])



def icns(name, base="app-icon"):
    sizes = [16, 32, 64, 128, 256, 512, 1024]
    icon(1024, base).save(os.path.join(here, name), format="ICNS", append_images=[icon(n, base) for n in sizes[:-1]])
    print(name, Image.open(os.path.join(here, name)).info["sizes"])


icns("app-icon.icns")

# The desktop app's icon: the mark alone, without the tile
if os.path.exists(os.path.join(here, "desktop-icon-16.png")):
    ico("desktop-icon.ico", [16, 24, 32, 48, 64, 128, 256], base="desktop-icon")
    icns("desktop-icon.icns", base="desktop-icon")

# iOS takes an app icon only without an alpha channel
square = os.path.join(here, "app-icon-square-1024.png")
if os.path.exists(square):
    Image.open(square).convert("RGB").save(square, format="PNG", optimize=True)
    print("app-icon-square-1024.png", Image.open(square).mode)
