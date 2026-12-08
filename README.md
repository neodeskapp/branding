# Neo branding

The logos of NeoStack and its products NeoDesk, NeoPBX and NeoStack ID, the scripts that build
them, and the rules for using them.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="neostack/svg/logo-on-dark.svg">
  <img src="neostack/svg/logo-on-light.svg" alt="NeoStack" height="56">
</picture>
&nbsp;&nbsp;&nbsp;&nbsp;
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="neodesk/svg/logo-on-dark.svg">
  <img src="neodesk/svg/logo-on-light.svg" alt="NeoDesk" height="56">
</picture>
&nbsp;&nbsp;&nbsp;&nbsp;
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="neopbx/svg/logo-on-dark.svg">
  <img src="neopbx/svg/logo-on-light.svg" alt="NeoPBX" height="56">
</picture>
&nbsp;&nbsp;&nbsp;&nbsp;
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="neostack-id/svg/logo-on-dark.svg">
  <img src="neostack-id/svg/logo-on-light.svg" alt="NeoStack ID" height="56">
</picture>

- [neostack/](neostack/): the NeoStack logo and app icon, for the company and the family as a whole.
- [neodesk/](neodesk/): the NeoDesk logo, app icon and "Powered by NeoDesk" badge.
- [neopbx/](neopbx/): the NeoPBX logo and app icon.
- [neostack-id/](neostack-id/): the NeoStack ID logo and app icon.
- [fonts/](fonts/): Funnel Display, the wordmarks' font.
- [tools/](tools/): the scripts that turn the SVGs into PNG, ICO and ICNS files.

Each product folder has the finished files in `svg/` and `png/`, a `make_logo.py` that draws them,
and a README with the logo's geometry.

## What the logos share

A blue shape and a lime shape that overlap, with the overlap in teal, next to the product's name
in lowercase. For NeoDesk and NeoPBX the shapes are a rounded square and a circle, for NeoStack ID
a padlock's body and its shackle, for NeoStack two slabs lying on each other.

```
            square    circle    overlap   wordmark   background
on dark     #58a6ff   #a3e635   #3fd0c4   #e4e7e7    #141616
on light    #1f6feb   #4d8f06   #0f9e96   #1b1e1f    #ffffff
```

- The marks are drawn on a 64 unit grid and cropped to `viewBox="10 10 44 44"`.
- A rounded square's corner radius is 31.25 % of its side.
- Wordmark: Funnel Display, weight 700, letter-spacing -0.03 em, converted to outlines.
- Lockup: the mark's box is 1.45 times the font size, the gap to the wordmark is 0.3 em, and the
  mark is centred on half the cap height.
- App icon and favicon: the mark on dark, scaled to 0.66 and centred on a 64 by 64 tile with
  corner radius 14 and fill #141616.
- A phone app's icon: the mark on a disc (Android) or on a tile without rounded corners (iOS).
  A launcher shows it small, so the mark is larger than on the tile: scaled to 0.86, with the
  middle of the smallest circle around the mark in the middle of the disc. On Android it is an
  adaptive icon, so the launcher gives it its shape.

## Using the logos

- Use the files as they are. Don't redraw, recolour, stretch or rotate a logo.
- No gradient, glow, shadow, outline or animation on it, and no pill or card behind it.
- Take the version for the background it sits on: `on-dark` or `on-light`.
- Keep clear space of at least the circle's radius around the full logo (for NeoStack ID, half the
  shackle's width; for NeoStack, a quarter of the mark's width).
- Below 24 px use the mark or the favicon, not the full logo.

The full NeoDesk brand guide, with colours, fonts, interface elements, graphics and voice, is at
[neode.sk/brand](https://neode.sk/brand/).

## Building the files

The SVGs come from `make_logo.py` in each product folder. The PNG, ICO and ICNS files are
rendered from the SVGs.

```sh
python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
(cd tools && npm install && npx playwright install chromium)

.venv/bin/python -I neopbx/make_logo.py
node tools/make_png.mjs neopbx
.venv/bin/python -I tools/make_icons.py neopbx
```

Use `neodesk`, `neostack` or `neostack-id` in place of `neopbx` for the others.

## Font

Funnel Display is by the Funnel Project Authors and comes under the SIL Open Font License, see
[fonts/OFL.txt](fonts/OFL.txt).
