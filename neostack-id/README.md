# NeoStack ID logo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="svg/logo-on-dark.svg">
  <img src="svg/logo-on-light.svg" alt="NeoStack ID" height="64">
</picture>

An open padlock in the colours of NeoDesk's square and circle: a blue body with a keyhole, a lime
shackle lifted out of it, and teal where the shackle's leg sits in the body. Next to it the words
neostack id. NeoStack ID is the one sign-in for the Neo products.

## The mark

On the 64 unit grid, cropped to `viewBox="10 10 44 44"`:

```
body      x=13 y=31 w=38 h=23 rx=7.1875     square colour, with the keyhole cut out
shackle   a bar 7 wide, 25 wide in all      circle colour
overlap   body and shackle                  overlap colour
```

- The body is as high as NeoPBX's square and starts at the same height, y = 31, so the two marks
  line up next to each other.
- The shackle touches the box's top. Its left leg ends 6 units inside the body, its right leg ends
  5 units above the body. Both ends are round.
- The keyhole is a hole: the background shows through it. It is a round head of radius 3.5 on a
  slot that widens downwards, 11 units high, on the body's middle.
- The mark is 38 units wide, so 3 units of the box stay free on each side.
- The paths are lines and circular arcs. `make_logo.py` works them out; don't redraw them by hand.
- Smallest size: 16 px. Below 24 px the keyhole is only a dot.

The colours, the wordmark's font, the lockup and the rules for using the logo are in the
[README at the top](../README.md).

## The wordmark

Lowercase "neostack id" in Funnel Display 700, two words with the font's word space.

## One colour

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="svg/logo-mono-on-dark.svg">
  <img src="svg/logo-mono-on-light.svg" alt="NeoStack ID in one colour" height="48">
</picture>

Body and shackle as one shape in the ink colour. The keyhole stays a hole.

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
python -I neostack-id/make_logo.py
node tools/make_png.mjs neostack-id
python -I tools/make_icons.py neostack-id
```
