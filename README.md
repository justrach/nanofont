# Nanosans

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/outline-dark.svg">
  <img src="docs/outline-light.svg" alt="The word Nanosans drawn as outlines, with every point and handle, its ascender, cap height, x-height, baseline and descender lines, and the advance width of each letter">
</picture>

**A text face for reading long responses in [NanoHarness](https://github.com/justrach/nanoharness).** Nanosans starts with [Geist](https://github.com/vercel/geist-font), softens the corners and adjusts the spacing so words stay together and the spaces between them are easy to see.

![Nanosans specimen: Geist Bold and Nanosans Bold side by side, the four weights with italics, the character set, and two lines of code in Nanosans Mono](docs/specimen.png)

- **Close to Geist.** Letter widths, vertical metrics and OpenType features are unchanged, so line heights stay put. Kerning is looser and the word space wider, so lines can wrap earlier.
- **Eight styles.** Regular, Medium, SemiBold and Bold, each with an italic.
- **A mono to match.** Nanosans Mono is [Google Sans Code](https://github.com/googlefonts/googlesans-code) with the same softened corners, in the same eight styles, for code and terminal text.
- **Small.** About 40 KB per Nanosans style as WOFF2, and about 28 KB per Nanosans Mono style.
- **Free.** SIL Open Font License 1.1, the same licence as Geist.

## Design priorities

**Reading comfort first, character legibility second, personality third.** Start by reading a full response in NanoHarness. The spacing should make it easy to follow each line and pick up the next one. Keep the rounding subtle.

For a starting point, try Regular at 13 px with a 20 px line height and a column about 60 characters wide. Let the app set the line height so labels and tabs can stay compact.

Compare changes side by side at 11, 12 and 13 px in light and dark themes. Start with paragraphs, then check sidebar labels and tabs in NanoHarness or the [interface mockup](docs/interface.html). Check that `I`, `l` and `1` stay distinct, that `rn` doesn’t read as `m`, and that small openings like the one in `e` stay clear in heavier weights. Watch for clipped labels and unexpected line breaks.

## Install

This tree builds 0.0.4. To try it, install the files in `fonts/ttf`: eight for Nanosans and eight for Nanosans Mono. For the [latest published release](https://github.com/justrach/nanofont/releases/latest), download the ZIP and install the files in its `fonts/ttf` folder.

| System | How |
| --- | --- |
| macOS | Double-click the files and choose Install in Font Book, or copy them to `~/Library/Fonts`. |
| Windows | Select the files, right-click, and choose Install. |
| Linux | Copy them to `~/.local/share/fonts`, then run `fc-cache -f`. |

From a terminal on macOS:

```bash
git clone https://github.com/justrach/nanofont.git && cp nanofont/fonts/ttf/*.ttf ~/Library/Fonts/
```

The families appear as **Nanosans** and **Nanosans Mono** in font menus.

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

## What is in the family

| Style | Weight | Files |
| --- | --- | --- |
| Regular, Italic | 400 | `Nanosans-Regular`, `Nanosans-Italic` |
| Medium, Medium Italic | 500 | `Nanosans-Medium`, `Nanosans-MediumItalic` |
| SemiBold, SemiBold Italic | 600 | `Nanosans-SemiBold`, `Nanosans-SemiBoldItalic` |
| Bold, Bold Italic | 700 | `Nanosans-Bold`, `Nanosans-BoldItalic` |

Each style comes as TrueType in `fonts/ttf` and as WOFF2 in `fonts/webfonts`. Nanosans Mono has the same eight styles, in files named `NanosansMono-Regular`, `NanosansMono-Italic` and so on.

Every Nanosans style has the same 975 glyphs as Geist, covering Latin and Cyrillic. The OpenType features are Geist's too:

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

Nanosans Mono is Google Sans Code with its corners softened the same way as Nanosans, so code and terminal text match the interface text beside them. The corner size is matched to Nanosans at each weight.

Nothing else changes from Google Sans Code. Every character is the same width, 0.6 of the font size, and the 687 glyphs, the accents and the `ss01` stylistic set are the originals. Each style is about 28 KB as WOFF2.

## How it differs from Geist

Every sharp corner and stroke end is replaced by a continuous curve, the kind macOS uses for window and icon corners. The curve leaves the edge early and turns gradually instead of following a circular arc.

The corner size follows the stroke weight, so Bold corners are rounder than Regular ones. Inner corners get a smaller curve than outer ones.

At 11–13 px, the opening under the crossbar of `e` and the gaps above the stems of `i` and `j` can shrink below a pixel, especially in bold text. Nanosans shortens the lower tip of `e` and raises the two dots to leave 0.095 em of clearance before rounding. The shoulder of `r` stops 0.01 em earlier so `rn` stays distinct from `m` in words like “terminal”. These changes keep the original letter widths and leave punctuation and combining accents alone.

The spacing is looser than Geist's in two ways:

- **Kerning.** Nanosans halves Geist's tightening, then gives back up to four more units, never more than half the remaining adjustment. This leaves a little more room in common pairs like `ee` without pulling pairs like `To` too far apart. Pairs that Geist pushes apart are left alone.
- **Word space.** The space and no-break space are 290 units per 1000. At 13 px that adds about a quarter pixel per word compared with 0.0.3. There is no extra tracking across the line.

The original spacing reference was [Katagami Round](https://github.com/Kevin-Liu-01/Katagami). No Katagami outlines are used.

The capital I has serifs by default, so it cannot be mistaken for a lowercase l. This is Geist's own alternate from `ss05`. Turning `ss05` on brings the plain I back:

```css
.plain-i {
  font-feature-settings: "ss05";
}
```

Letter shapes, letter widths and line heights are otherwise Geist's. Check labels that sit in fixed-width rows when updating from 0.0.3.

![Nanosans and Nanosans Mono in a NanoHarness-style interface, in light and dark themes](docs/interface.png)

The interface image is a mock drawn from NanoHarness's design document, not a screenshot of the app. The interface text is Nanosans and the code is Nanosans Mono.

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
| `ROUND` | `0.09` | Size of an outer corner, as a share of the stem width plus a 0.079 em foot allowance. |
| `INNER` | `0.3` | Size of an inner corner, as a share of `ROUND`. |
| `REACH` | `1.3` | How far the curve runs along each edge, relative to a circular arc. |
| `HANDLE` | `0.72` | How tightly the curve hugs the corner. `0.56` would give a circular arc. |
| `KERN` | `0.5` | Share of Geist's tightening kept before `EASE`. Setting `KERN` explicitly defaults `EASE` to zero. |
| `EASE` | `4` | Maximum units to give back on a tightened pair after scaling. |
| `WORDSPACE` | `0.29` | Width of the word space, as a share of the font size. `0` keeps Geist's. |
| `PROMOTE` | `ss05` | Stylistic sets whose alternates become the default. `ss05` is the capital I with serifs. |
| `TRACK` | `0` | Units of space added to each side of every glyph. |

Both families measure the stem across the middle of the lowercase `l` and add the same allowance for the foot of Geist’s upright `l`. This keeps the italic slant and Mono’s top serif from inflating the corner size.

`ROUND`, `KERN`, `EASE`, `WORDSPACE`, `PROMOTE` and `TRACK` can also be set from the environment for one build. Use `EASE=0 WORDSPACE=0.27` for the previous spacing. `MIX=0` turns the spacing changes and the serifed I off together, which gives Geist's spacing with softened corners:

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
