# NeoStack logo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="svg/logo-on-dark.svg">
  <img src="svg/logo-on-light.svg" alt="NeoStack" height="64">
</picture>

Two slabs lying on each other, seen from above, in the colours of NeoDesk's square and circle: a
blue one below, a lime one on top, and teal where they overlap. Next to it the word neostack.
NeoStack is the name the Neo products share, and the company behind them.

## The mark

On the 64 unit grid, cropped to `viewBox="10 10 44 44"`:

```
slab      NeoDesk's rounded square, turned by 45 degrees, 0.66 times as high, 44 wide
blue      the slab around y = 39.48, touching the box's lower side     square colour
lime      the slab around y = 24.52, touching the box's upper side     circle colour
overlap   the two slabs                                                overlap colour
```

- A slab is 44 wide and 29.04 high. Its four corners are arcs of one ellipse, 11.901 wide and
  7.855 high, joined by straight edges.
- The slabs cross on their straight edges, at the height of the box's middle (y = 32). The overlap
  is the lens between the blue slab's upper edge and the lime slab's lower edge.
- The mark fills the box on all four sides.
- The paths are lines and arcs of ellipses. `make_logo.py` works them out; don't redraw them by
  hand.
- Smallest size: 16 px.

The colours, the wordmark's font, the lockup and the rules for using the logo are in the
[README at the top](../README.md).

## The wordmark

Lowercase "neostack" in Funnel Display 700. It is the first word of NeoStack ID's wordmark, set
the same way.

## One colour

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="svg/logo-mono-on-dark.svg">
  <img src="svg/logo-mono-on-light.svg" alt="NeoStack in one colour" height="48">
</picture>

The upper slab whole in the ink colour, and under it the part of the lower slab that the upper one
doesn't cover, with a gap of 2 units between them.

## Files

In `svg/`, with PNG versions in `png/`:

- `logo-on-dark.svg`, `logo-on-light.svg`: the full logo. PNGs 64, 128 and 256 px high.
- `mark-on-dark.svg`, `mark-on-light.svg`: the mark alone. PNGs at 64, 128, 256 and 512 px.
- `logo-mono-on-dark.svg`, `logo-mono-on-light.svg`, `mark-mono-on-dark.svg`,
  `mark-mono-on-light.svg`: the one-colour versions, in the same sizes.
- `app-icon.svg`, `favicon.svg`: the mark on the dark tile. PNGs from 16 to 1024 px, and
  `favicon.ico`, `app-icon.ico` and `app-icon.icns`.

## Building

```sh
python -I neostack/make_logo.py
node tools/make_png.mjs neostack
python -I tools/make_icons.py neostack
```
