# NeoDesk logo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="svg/logo-on-dark.svg">
  <img src="svg/logo-on-light.svg" alt="NeoDesk" height="64">
</picture>

A rounded square and a circle that overlap along the rising diagonal, and the word neodesk. The
square is your desktop, the circle is the person on the other end, the overlap is what you share.

## The mark

On the 64 unit grid, cropped to `viewBox="10 10 44 44"`:

```
rect    x=10 y=22 w=32 h=32 rx=10                  square colour
circle  cx=38 cy=26 r=16                           circle colour
rect    same as above, clipped to the circle       overlap colour
```

In one colour, draw square and circle in the ink colour and the overlap in the background colour.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="svg/logo-mono-on-dark.svg">
  <img src="svg/logo-mono-on-light.svg" alt="NeoDesk in one colour" height="48">
</picture>

In the one-colour files the overlap is a hole, so the logo also sits on a coloured ground.

The colours, the wordmark's font, the lockup and the rules for using the logo are in the
[README at the top](../README.md).

## Files

In `svg/`, with PNG versions in `png/`:

- `logo-on-dark.svg`, `logo-on-light.svg`: the full logo. PNGs 64, 128 and 256 px high, and on a
  914 by 542 canvas with room around it.
- `mark-on-dark.svg`, `mark-on-light.svg`: the mark alone. PNGs at 64, 128, 256 and 512 px.
- `logo-mono-on-dark.svg`, `logo-mono-on-light.svg`, `mark-mono-on-dark.svg`,
  `mark-mono-on-light.svg`: the one-colour versions, in the same sizes as the logo and the mark.
- `app-icon.svg`, `favicon.svg`: the mark on the dark tile. PNGs from 16 to 1024 px, and
  `favicon.ico`, `app-icon.ico` and `app-icon.icns`.
- `powered-by-on-dark.svg`, `powered-by-on-light.svg`: the "Powered by NeoDesk" badge. PNGs 48,
  96 and 144 px high.
- `bimi.svg`: the mark in the SVG Tiny PS profile that BIMI asks for, for mail.

## The "Powered by NeoDesk" badge

The logo with "Powered by" in Funnel Display 600 set into the corner above "neo". A server in
custom branding mode shows it under every mail and on every page a customer sees, and NeoDesk
Desktop and NeoDesk Companion show it next to a hoster's branding.

- Smallest size: 48 px high.
- It keeps the logo's clear space and its own colours. The label is #a3abad on dark and #566064
  on light.
- Nothing is drawn around it.

## Building

```sh
python -I neodesk/make_logo.py
node tools/make_png.mjs neodesk
python -I tools/make_icons.py neodesk
```

`make_logo.py` writes every SVG here except `bimi.svg`.
