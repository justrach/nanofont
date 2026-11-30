# Nanosans

The interface typeface of [NanoHarness](https://github.com/justrach/nanoharness). Nanosans is [Geist](https://github.com/vercel/geist-font) with softened corners, so the letters sit with the rounded bubbles, cards and controls of the app.

![Nanosans specimen](docs/specimen.png)

![Nanosans in a NanoHarness-style interface](docs/interface.png)

The interface image is a mock drawn from NanoHarness's design document, not a screenshot of the app.

## What it is

Every sharp corner and stroke end in Geist is replaced by a continuous curve, the kind macOS uses for window and icon corners. The curve leaves the edge early and turns gradually instead of following a circular arc. Its size follows the stroke weight, so bold corners are rounder than regular ones.

Everything else is Geist's: letter shapes, spacing, kerning, vertical metrics and OpenType features, including tabular figures (`tnum`). Nanosans can replace Geist without moving a layout.

## Styles

Regular, Medium, SemiBold and Bold, each with an italic.

| Format | Folder |
| --- | --- |
| TrueType | `fonts/ttf` |
| WOFF2 | `fonts/webfonts` |

## Use

On the web, link `nanosans.css` and set the family:

```css
body { font-family: "Nanosans", system-ui, sans-serif; }
```

On a desktop, install the files in `fonts/ttf`.

## Build

The fonts are generated from the Geist files in `sources/geist` by one script.

```bash
pip install fonttools brotli
```

```bash
python3 tools/build.py sources/geist fonts
```

The corner size and shape are the four constants at the top of `tools/build.py`.

## Limits

- The fonts are unhinted. Geist's hinting does not fit the changed outlines and was removed. This makes no difference on macOS; small text on Windows may look softer than Geist.
- Only the four weights NanoHarness bundles are built.

## Licence

Nanosans is licensed under the [SIL Open Font License 1.1](OFL.txt), the same licence as Geist. Geist is Copyright 2024 The Geist Project Authors and was designed by Basement.studio and Vercel.
