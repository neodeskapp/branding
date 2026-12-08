"""Packs a product's app icon PNGs into favicon.ico, app-icon.ico and app-icon.icns in its png/ folder.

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


def icon(n):
    return Image.open(os.path.join(here, f"app-icon-{n}.png")).convert("RGBA")


def ico(name, sizes):
    images = [icon(n) for n in sizes]
    # The largest image is the base; Pillow takes the others from append_images
    images[-1].save(os.path.join(here, name), format="ICO", sizes=[(n, n) for n in sizes], append_images=images[:-1])
    print(name, sizes)


ico("favicon.ico", [16, 32, 48])
ico("app-icon.ico", [16, 24, 32, 48, 64, 128, 256])

icns_sizes = [16, 32, 64, 128, 256, 512, 1024]
icon(1024).save(os.path.join(here, "app-icon.icns"), format="ICNS", append_images=[icon(n) for n in icns_sizes[:-1]])
print("app-icon.icns", Image.open(os.path.join(here, "app-icon.icns")).info["sizes"])

# iOS takes an app icon only without an alpha channel
square = os.path.join(here, "app-icon-square-1024.png")
if os.path.exists(square):
    Image.open(square).convert("RGB").save(square, format="PNG", optimize=True)
    print("app-icon-square-1024.png", Image.open(square).mode)
