# Nanosans and Nanosans Mono

Two typefaces made for [NanoHarness](https://github.com/justrach/nanoharness): **Nanosans** for interface text and **Nanosans Mono** for code. Both have the same softened corners, so they sit together on one screen.

| | Nanosans | Nanosans Mono |
| --- | --- | --- |
| For | Interface text | Code and terminal text |
| Built from | [Geist](https://github.com/vercel/geist-font) | [Google Sans Code](https://github.com/googlefonts/googlesans-code) |
| Widths | Proportional | Every character 0.6 of the font size |
| Styles | Regular, Medium, SemiBold, Bold, each with an italic | The same eight |
| Glyphs | 975 | 687 |
| WOFF2 size | About 40 KB per style | About 28 KB per style |
| Files | `Nanosans-*.ttf`, `Nanosans-*.woff2` | `NanosansMono-*.ttf`, `NanosansMono-*.woff2` |
| Details | [Nanosans](#nanosans) | [Nanosans Mono](#nanosans-mono) |

Both are free under the SIL Open Font License 1.1. [Install](#install) · [Use on the web](#use-on-the-web) · [Build](#build)

## Nanosans

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/outline-dark.svg">
  <img src="docs/outline-light.svg" alt="The word Nanosans drawn as outlines, with every point and handle, its ascender, cap height, x-height, baseline and descender lines, and the advance width of each letter">
</picture>

**Geist with softened corners and a looser rhythm.** Nanosans has the letter shapes and vertical metrics of Geist, with every sharp corner replaced by a small continuous curve so the text sits with rounded bubbles, cards and controls, and with more room between letters so small interface text is easier to read.

Letter widths, vertical metrics and OpenType features are unchanged from Geist, so line heights stay put. Kerning is looser and the word space wider, which makes typical interface text about 2% wider than Geist. [How Nanosans differs from Geist](#how-nanosans-differs-from-geist) has the details.

| Style | Weight | Files |
| --- | --- | --- |
| Regular, Italic | 400 | `Nanosans-Regular`, `Nanosans-Italic` |
| Medium, Medium Italic | 500 | `Nanosans-Medium`, `Nanosans-MediumItalic` |
| SemiBold, SemiBold Italic | 600 | `Nanosans-SemiBold`, `Nanosans-SemiBoldItalic` |
| Bold, Bold Italic | 700 | `Nanosans-Bold`, `Nanosans-BoldItalic` |

Every style has the same 975 glyphs as Geist, covering Latin and Cyrillic. The OpenType features are Geist's too:

| Feature | Tags |
| --- | --- |
| Tabular and proportional figures | `tnum`, `pnum` |
| Fractions, numerators, denominators | `frac`, `numr`, `dnom` |
| Superscripts, subscripts, ordinals | `sups`, `subs`, `sinf`, `ordn` |
| Case-sensitive punctuation | `case` |
| Ligatures | `liga`, `dlig` |
| Stylistic sets | `ss01` to `ss11` (`ss05` gives Geist's plain capital I) |

## Nanosans Mono

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/mono-dark.svg">
  <img src="docs/mono-light.svg" alt="Nanosans Mono drawn as outlines with each letter in a cell 1200 units wide, above a block of Zig code, the eight styles and the characters that are easy to confuse">
</picture>

**Google Sans Code with the same softened corners.** Its corners are softened the same way as Nanosans, so code and terminal text match the interface text beside them. The corner size is matched to Nanosans at each weight.

Nothing else changes from Google Sans Code. Every character is the same width, 0.6 of the font size, and the 687 glyphs, the accents and the `ss01` stylistic set are the originals.

| Style | Weight | Files |
| --- | --- | --- |
| Regular, Italic | 400 | `NanosansMono-Regular`, `NanosansMono-Italic` |
| Medium, Medium Italic | 500 | `NanosansMono-Medium`, `NanosansMono-MediumItalic` |
| SemiBold, SemiBold Italic | 600 | `NanosansMono-SemiBold`, `NanosansMono-SemiBoldItalic` |
| Bold, Bold Italic | 700 | `NanosansMono-Bold`, `NanosansMono-BoldItalic` |

## Together

![Nanosans specimen: Geist Bold and Nanosans Bold side by side, the four weights with italics, the character set, and two lines of code in Nanosans Mono](docs/specimen.png)

![Nanosans and Nanosans Mono in a NanoHarness-style interface, in light and dark themes](docs/interface.png)

The interface image is a mock drawn from NanoHarness's design document, not a screenshot of the app. The interface text is Nanosans and the code is Nanosans Mono.

## Install

The current version is 0.0.3. Download `Nanosans-0.0.3.zip` from the [latest release](https://github.com/justrach/nanofont/releases/latest), unzip it, then install the files in `fonts/ttf`: eight for Nanosans and eight for Nanosans Mono.

| System | How |
| --- | --- |
| macOS | Double-click the files and choose Install in Font Book, or copy them to `~/Library/Fonts`. |
| Windows | Select the files, right-click, and choose Install. |
| Linux | Copy them to `~/.local/share/fonts`, then run `fc-cache -f`. |

From a terminal on macOS:

```bash
git clone https://github.com/justrach/nanofont.git && cp nanofont/fonts/ttf/*.ttf ~/Library/Fonts/
```

The families appear as **Nanosans** and **Nanosans Mono** in font menus. To use the mono in a terminal or an editor, choose Nanosans Mono in its font setting.

## Use on the web

Copy `nanosans.css` and the `fonts/webfonts` folder into your site, keeping them in the same relative positions, then link the stylesheet:

```html
<link rel="stylesheet" href="/nanosans.css">
```

```css
body {
  font-family: "Nanosans", system-ui, sans-serif;
}

code, pre {
  font-family: "Nanosans Mono", ui-monospace, monospace;
}
```

`nanosans.css` declares all sixteen styles, eight per family, with `font-display: swap`. A browser only downloads the styles a page uses.

For columns of numbers, turn on tabular figures:

```css
.numeric {
  font-variant-numeric: tabular-nums;
}
```

## Where the files are

| Path | What it holds |
| --- | --- |
| `fonts/ttf` | TrueType files to install: eight `Nanosans-*` and eight `NanosansMono-*`. |
| `fonts/webfonts` | The same sixteen styles as WOFF2, for the web. |
| `nanosans.css` | `@font-face` rules for both families. |
| `sources/geist` | The Geist fonts Nanosans is built from. |
| `sources/googlesanscode` | The Google Sans Code fonts Nanosans Mono is built from. |
| `tools` | The build script and the script that draws the outline images. |
| `docs` | The images in this README and the pages that draw them. |

## How Nanosans differs from Geist

Every sharp corner and stroke end is replaced by a continuous curve, the kind macOS uses for window and icon corners. The curve leaves the edge early and turns gradually instead of following a circular arc.

The corner size follows the stroke weight, so Bold corners are rounder than Regular ones. Inner corners get a smaller curve than outer ones.

The spacing is looser than Geist's in two ways:

- **Kerning.** Geist kerns almost every pair of letters closer together, which reads as cramped at 11 to 13 px. Nanosans keeps half of that tightening. Pairs that Geist pushes apart are left alone.
- **Word space.** 270 units, where 1000 units is the font size. Geist's is 250 in Regular and narrower in the heavier weights.

Together these bring the gaps between letters close to those of [Katagami Round](https://github.com/Kevin-Liu-01/Katagami), which the spacing was measured against. No Katagami outlines are used.

The capital I has serifs by default, so it cannot be mistaken for a lowercase l. This is Geist's own alternate from `ss05`. Turning `ss05` on brings the plain I back:

```css
.plain-i {
  font-feature-settings: "ss05";
}
```

Letter shapes, letter widths and line heights are otherwise Geist's. Lines run about 2% wider in Regular and about 3% wider in Bold, so check labels that sit in fixed-width rows.

## Build

One script generates the font files from the sources in `sources/`. It needs Python 3 with `fonttools` and `brotli`:

```bash
pip install fonttools brotli
```

```bash
python3 tools/build.py sources/geist fonts
```

```bash
python3 tools/build.py sources/googlesanscode fonts
```

The first command builds Nanosans from Geist. The second builds Nanosans Mono from Google Sans Code's two variable fonts, at weights 400, 500, 600 and 700.

The corner shape and the spacing are set by constants at the top of `tools/build.py`:

| Constant | Value | What it controls |
| --- | --- | --- |
| `ROUND` | `0.09` | Size of an outer corner, as a share of the stem width. |
| `INNER` | `0.3` | Size of an inner corner, as a share of `ROUND`. |
| `REACH` | `1.3` | How far the curve runs along each edge, relative to a circular arc. |
| `HANDLE` | `0.72` | How tightly the curve hugs the corner. `0.56` would give a circular arc. |
| `KERN` | `0.5` | Share of Geist's tightening kerning that is kept. `1` is Geist's kerning. |
| `WORDSPACE` | `0.27` | Width of the word space, as a share of the font size. `0` keeps Geist's. |
| `PROMOTE` | `ss05` | Stylistic sets whose alternates become the default. `ss05` is the capital I with serifs. |
| `TRACK` | `0` | Units of space added to each side of every glyph. |

The stem width is measured from the lowercase `l` of each source font, which is how the corner size tracks the weight.

`ROUND`, `KERN`, `WORDSPACE`, `PROMOTE` and `TRACK` can also be set from the environment for one build. `MIX=0` turns the spacing changes and the serifed I off together, which gives Geist's spacing with softened corners:

```bash
MIX=0 python3 tools/build.py sources/geist fonts
```

To build other Geist weights, add their TrueType files to `sources/geist`, run the script again, and add matching `@font-face` rules to `nanosans.css`.

The outline drawings in this README are SVG files written by a second script, in the Codegraff light and dark colours. It reads the fonts in `fonts/ttf` and uses `hb-shape` for kerning when HarfBuzz is installed:

```bash
python3 tools/drawing.py
```

The specimen and interface images are drawn by `docs/specimen.html` and `docs/interface.html`, which load the fonts from `fonts/webfonts`. After a rebuild, render them again with Chrome from the repository root:

```bash
chrome --headless --hide-scrollbars --force-device-scale-factor=2 --window-size=1400,1030 --screenshot=docs/specimen.png "file://$PWD/docs/specimen.html"
```

```bash
chrome --headless --hide-scrollbars --force-device-scale-factor=2 --window-size=1480,1674 --screenshot=docs/interface.png "file://$PWD/docs/interface.html"
```

Here `chrome` stands for the Chrome binary, which on macOS is `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`.

## Limits

- **Unhinted.** The original hinting does not fit the changed outlines, so it is removed from both families. This makes no difference on macOS. Small text on Windows may look softer than Geist or Google Sans Code.
- **Four weights.** Only the weights NanoHarness bundles are built. Geist's Thin, ExtraLight, Light, ExtraBold and Black are not included, and neither are Google Sans Code's Light and ExtraBold.
- **Static fonts only.** There is no variable font.

## Licence

Nanosans and Nanosans Mono are licensed under the [SIL Open Font License 1.1](OFL.txt), the same licence as Geist and Google Sans Code. You can use them in personal and commercial work, bundle them with software, and modify them. You cannot sell the font files on their own.

Geist is Copyright 2024 The Geist Project Authors and was designed by Basement.studio and Vercel. The original fonts and their licence are in `sources/geist`.

Google Sans Code is Copyright 2025 The Google Sans Code Project Authors and is also licensed under the SIL Open Font License 1.1. The original fonts and their licence are in `sources/googlesanscode`. "Google Sans Code" is a trademark of Google LLC. Nanosans Mono is a modified version and is not affiliated with or endorsed by Google.
