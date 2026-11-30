# Nanosans

**Geist with softened corners.** Nanosans is the interface typeface of [NanoHarness](https://github.com/justrach/nanoharness): the letter shapes, spacing and metrics of [Geist](https://github.com/vercel/geist-font), with every sharp corner replaced by a small continuous curve so the text sits with rounded bubbles, cards and controls.

![Nanosans specimen: Geist Bold and Nanosans Bold side by side, the four weights with italics, and the character set](docs/specimen.png)

- **Drop-in for Geist.** Advance widths, kerning, vertical metrics and OpenType features are unchanged, so swapping the family does not move a layout.
- **Eight styles.** Regular, Medium, SemiBold and Bold, each with an italic.
- **Small.** About 40 KB per style as WOFF2.
- **Free.** SIL Open Font License 1.1, the same licence as Geist.

## Install

The current version is 0.0.2. Download `Nanosans-0.0.2.zip` from the [latest release](https://github.com/justrach/nanofont/releases/latest), unzip it, then install the eight files in `fonts/ttf`.

| System | How |
| --- | --- |
| macOS | Double-click the files and choose Install in Font Book, or copy them to `~/Library/Fonts`. |
| Windows | Select the files, right-click, and choose Install. |
| Linux | Copy them to `~/.local/share/fonts`, then run `fc-cache -f`. |

From a terminal on macOS:

```bash
git clone https://github.com/justrach/nanofont.git && cp nanofont/fonts/ttf/*.ttf ~/Library/Fonts/
```

The family appears as **Nanosans** in font menus.

## Use on the web

Copy `nanosans.css` and the `fonts/webfonts` folder into your site, keeping them in the same relative positions, then link the stylesheet:

```html
<link rel="stylesheet" href="/nanosans.css">
```

```css
body {
  font-family: "Nanosans", system-ui, sans-serif;
}
```

`nanosans.css` declares all eight styles with `font-display: swap`. A browser only downloads the styles a page uses.

For columns of numbers, turn on tabular figures:

```css
.numeric {
  font-variant-numeric: tabular-nums;
}
```

## What is in the family

| Style | Weight | Files |
| --- | --- | --- |
| Regular, Italic | 400 | `Nanosans-Regular`, `Nanosans-Italic` |
| Medium, Medium Italic | 500 | `Nanosans-Medium`, `Nanosans-MediumItalic` |
| SemiBold, SemiBold Italic | 600 | `Nanosans-SemiBold`, `Nanosans-SemiBoldItalic` |
| Bold, Bold Italic | 700 | `Nanosans-Bold`, `Nanosans-BoldItalic` |

Each style comes as TrueType in `fonts/ttf` and as WOFF2 in `fonts/webfonts`.

Every style has the same 975 glyphs as Geist, covering Latin and Cyrillic. The OpenType features are Geist's too:

| Feature | Tags |
| --- | --- |
| Tabular and proportional figures | `tnum`, `pnum` |
| Fractions, numerators, denominators | `frac`, `numr`, `dnom` |
| Superscripts, subscripts, ordinals | `sups`, `subs`, `sinf`, `ordn` |
| Case-sensitive punctuation | `case` |
| Ligatures | `liga`, `dlig` |
| Stylistic sets | `ss01` to `ss11` |

## How it differs from Geist

Every sharp corner and stroke end is replaced by a continuous curve, the kind macOS uses for window and icon corners. The curve leaves the edge early and turns gradually instead of following a circular arc.

The corner size follows the stroke weight, so Bold corners are rounder than Regular ones. Inner corners get a smaller curve than outer ones.

Nothing else changes. Nanosans can replace Geist in an existing design without reflowing text.

![Nanosans in a NanoHarness-style interface, in light and dark themes](docs/interface.png)

The interface image is a mock drawn from NanoHarness's design document, not a screenshot of the app.

## Build

One script generates all sixteen font files from the Geist files in `sources/geist`. It needs Python 3 with `fonttools` and `brotli`:

```bash
pip install fonttools brotli
```

```bash
python3 tools/build.py sources/geist fonts
```

The corner shape is set by four constants at the top of `tools/build.py`:

| Constant | Value | What it controls |
| --- | --- | --- |
| `ROUND` | `0.09` | Size of an outer corner, as a share of the stem width. |
| `INNER` | `0.3` | Size of an inner corner, as a share of `ROUND`. |
| `REACH` | `1.3` | How far the curve runs along each edge, relative to a circular arc. |
| `HANDLE` | `0.72` | How tightly the curve hugs the corner. `0.56` would give a circular arc. |

The stem width is measured from the lowercase `l` of each source font, which is how the corner size tracks the weight.

To build other Geist weights, add their TrueType files to `sources/geist`, run the script again, and add matching `@font-face` rules to `nanosans.css`.

## Limits

- **Unhinted.** Geist's hinting does not fit the changed outlines, so it is removed. This makes no difference on macOS. Small text on Windows may look softer than Geist.
- **Four weights.** Only the weights NanoHarness bundles are built. Geist's Thin, ExtraLight, Light, ExtraBold and Black are not included.
- **Static fonts only.** There is no variable font.

## Licence

Nanosans is licensed under the [SIL Open Font License 1.1](OFL.txt), the same licence as Geist. You can use it in personal and commercial work, bundle it with software, and modify it. You cannot sell the font files on their own.

Geist is Copyright 2024 The Geist Project Authors and was designed by Basement.studio and Vercel. The original fonts and their licence are in `sources/geist`.
