# NeoPBX logo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="svg/logo-on-dark.svg">
  <img src="svg/logo-on-light.svg" alt="NeoPBX" height="64">
</picture>

NeoDesk's square and circle with the circle as a call button: a phone receiver is cut out of it.
Next to it the word neopbx.

## The mark

On the 64 unit grid, cropped to `viewBox="10 10 44 44"`:

```
circle    cx=35 cy=29 r=19                  circle colour, with the receiver cut out
square    x=10 y=31 w=23 h=23 rx=7.1875     square colour
overlap   square and circle                 overlap colour
```

- The receiver lies on the rising diagonal, 2.75 units clear of the circle's edge. It is a hole:
  the background shows through it.
- The square's upper right corner ends inside the receiver's handle, so the overlap is one piece
  between the circle's edge and the receiver's back.
- The paths are lines and circular arcs. `make_logo.py` works them out; don't redraw them by hand.
- Smallest size: 16 px. Below 24 px the receiver is only a few pixels wide.

The colours, the wordmark's font, the lockup and the rules for using the logo are in the
[README at the top](../README.md).

## The wordmark

Lowercase "neopbx" in Funnel Display 700. The font's b has a foot at the lower left that reads as
a full stop after the p, so the b is drawn with a plain stem and set 0.02 em closer to the p.

## One colour

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="svg/logo-mono-on-dark.svg">
  <img src="svg/logo-mono-on-light.svg" alt="NeoPBX in one colour" height="48">
</picture>

The circle with the receiver in the ink colour, and behind it the part of the square outside the
circle, with a gap of 2 units between them.

## Files

In `svg/`, with PNG versions in `png/`:

- `logo-on-dark.svg`, `logo-on-light.svg`: the full logo. PNGs 64, 128 and 256 px high.
- `mark-on-dark.svg`, `mark-on-light.svg`: the mark alone. PNGs at 64, 128, 256 and 512 px.
- `logo-mono-on-dark.svg`, `logo-mono-on-light.svg`, `mark-mono-on-dark.svg`,
  `mark-mono-on-light.svg`: the one-colour versions, in the same sizes.
- `app-icon.svg`, `favicon.svg`: the mark on the dark tile. PNGs from 16 to 1024 px, and
  `favicon.ico`, `app-icon.ico` and `app-icon.icns`.
- `desktop-icon-*.png`, `desktop-icon.ico`, `desktop-icon.icns`: the desktop app's icon, the mark
  alone from `mark-on-dark.svg` on a transparent ground. The receiver is cut out, so it takes the
  colour of the taskbar or Dock behind it. PNGs from 16 to 1024 px; the .ico holds 16 to 256 px.
- `app-icon-round.svg`: the mark at 0.86 on a dark disc, the phone app's icon on Android. PNGs at
  48, 72, 96, 144, 192 and 512 px.
- `app-icon-square.svg`: the same on a dark tile without rounded corners, for iOS, which rounds
  the corners itself. One PNG, 1024 px, without an alpha channel.
- `android/`: the layers of Android's adaptive icon as vector drawables (`ic_launcher_foreground.xml`,
  `ic_launcher_monochrome.xml` for themed icons, `ic_launcher_background.xml` with the tile's
  colour, and `ic_launcher.xml` that puts them together). The launcher cuts the icon to its own
  shape, a circle on most phones. `ic_stat_neopbx.xml` is the small icon of the app's
  notifications: the one-colour mark filling 24 dp inside a 1 dp margin, which Android draws in
  one colour from its alpha.

## Building

```sh
python -I neopbx/make_logo.py
node tools/make_png.mjs neopbx
python -I tools/make_icons.py neopbx
```
