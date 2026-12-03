"""Draw the README's outline images, in the Codegraff light and dark palettes.

    python3 tools/drawing.py

Writes docs/outline-{light,dark}.svg (the word Nanosans as outlines, with every
point, handle, metric line and advance width) and docs/mono-{light,dark}.svg
(the same for Nanosans Mono, above a code sample). All text is drawn as paths,
so the files need no fonts to display. Uses hb-shape for kerning when it is
installed, and plain advance widths otherwise. Needs fonttools.
"""
import json, os, shutil, subprocess
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTF = os.path.join(ROOT, "fonts", "ttf")
# Codegraff Light and Dark, as in Harness and nanoterm (warm neutrals, an amber accent)
THEMES = {
    "light": dict(bg="#faf8f3", shell="#f0ece3", raised="#e7e1d5", text="#1a1813", muted="#6b6557", faint="#a8a090",
                  accent="#c77d20", blue="#3b6fb0", green="#5c7e47", number="#9a6e1b", grid="#efebe2"),
    "dark": dict(bg="#16140f", shell="#1f1c16", raised="#2a261e", text="#edeae2", muted="#9a9384", faint="#5c564b",
                 accent="#e8a33d", blue="#8a9bb0", green="#7fa86b", number="#d9a441", grid="#1e1b15"),
}
W = 1600
_fonts = {}
def font(name):
    if name not in _fonts: _fonts[name] = TTFont(os.path.join(TTF, name + ".ttf"))
    return _fonts[name]
def n(v): return ("%.1f" % v).rstrip("0").rstrip(".")

def shape(name, text):
    """[(glyph name, advance)] with kerning"""
    f = font(name)
    if shutil.which("hb-shape"):
        out = subprocess.run(["hb-shape", "--output-format=json", "--font-file=" + os.path.join(TTF, name + ".ttf"), "--text=" + text],
                             capture_output=True, text=True).stdout
        return [(g["g"], g["ax"]) for g in json.loads(out)]
    cmap = f.getBestCmap()
    return [(cmap[ord(c)], f["hmtx"][cmap[ord(c)]][0]) for c in text]

def outline(f, glyph, x, y, s):
    gs = f.getGlyphSet(); pen = SVGPathPen(gs, ntos=n)
    gs[glyph].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
    return pen.getCommands()

def label(name, text, x, y, size, anchor="start"):
    """text as one path, so the SVG needs no font"""
    f = font(name); s = size / f["head"].unitsPerEm
    run = shape(name, text); width = sum(a for _, a in run) * s
    x -= width if anchor == "end" else width / 2 if anchor == "middle" else 0
    d = []
    for g, a in run:
        d.append(outline(f, g, x, y, s)); x += a * s
    return "".join(d), width

def word(c, name, text, size, top):
    """the outline drawing: returns (svg, height)"""
    f = font(name); upm = f["head"].unitsPerEm; s = size / upm; glyf = f["glyf"]
    run = shape(name, text); total = sum(a for _, a in run) * s
    lines = [(f["hhea"].ascent, "Ascender"), (f["OS/2"].sCapHeight, "Cap height"), (f["OS/2"].sxHeight, "x-height"),
             (0, "Baseline"), (f["hhea"].descent, "Descender")]
    pad = 78; height = (lines[0][0] - lines[-1][0]) * s + 2 * pad
    x0 = 190 + (W - 190 - 60 - total) / 2; base = top + pad + lines[0][0] * s
    o = []
    step = upm / 10 * s                                   # grid every tenth of an em, through the origin
    gx = x0 % step; gy = base % step
    grid = "".join("M%s %sV%s" % (n(gx + i * step), n(top), n(top + height)) for i in range(int(W / step) + 1))
    grid += "".join("M0 %sH%s" % (n(gy + i * step), W) for i in range(int((top + height) / step) + 1) if gy + i * step >= top)
    o.append('<path d="%s" stroke="%s" stroke-width="1" fill="none"/>' % (grid, c["grid"]))
    for v, what in lines:                                  # metric lines and their names
        y = base - v * s
        o.append('<path d="M0 %sH%s" stroke="%s" stroke-width="1" opacity=".55"/>' % (n(y), W, c["blue"]))
        d1, _ = label("NanosansMono-Regular", str(v), 62, y - 7, 12, "end"); d2, _ = label("NanosansMono-Regular", what, 76, y - 7, 12)
        o.append('<path d="%s" fill="%s"/>' % (d1 + d2, c["blue"]))
    x = x0; edges = []; fills = []; lines_ = []; ons = []; offs = []; widths = []
    for g, adv in run:
        edges.append("M%s %sV%s" % (n(x), n(top + 34), n(top + height - 24)))
        dw, _ = label("NanosansMono-Regular", str(adv), x + 7, top + 30, 12); widths.append(dw)
        gl = glyf[g]
        if gl.numberOfContours:
            fills.append(outline(f, g, x, base, s))
            pts, ends, flags = gl.getCoordinates(glyf); start = 0
            for e in ends:
                ring = [(x + px * s, base - py * s, fl & 1) for (px, py), fl in zip(pts[start:e + 1], flags[start:e + 1])]
                for i, (ax, ay, aon) in enumerate(ring):
                    bx, by, bon = ring[(i + 1) % len(ring)]
                    if not (aon and bon): lines_.append("M%s %sL%s %s" % (n(ax), n(ay), n(bx), n(by)))
                    if aon: ons.append("M%s %sh6v6h-6z" % (n(ax - 3), n(ay - 3)))
                    else: offs.append("M%s %sa2.6 2.6 0 1 0 5.2 0a2.6 2.6 0 1 0 -5.2 0z" % (n(ax - 2.6), n(ay)))
                start = e + 1
        x += adv * s
    edges.append("M%s %sV%s" % (n(x), n(top + 34), n(top + height - 24)))
    o.append('<path d="%s" stroke="%s" stroke-width="1" stroke-dasharray="3 4" opacity=".6" fill="none"/>' % ("".join(edges), c["blue"]))
    o.append('<path d="%s" fill="%s"/>' % ("".join(widths), c["blue"]))
    o.append('<path d="%s" fill="%s" fill-opacity=".7" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>' % ("".join(fills), c["raised"], c["accent"]))
    o.append('<path d="%s" stroke="%s" stroke-width="1" opacity=".55" fill="none"/>' % ("".join(lines_), c["blue"]))
    o.append('<path d="%s" fill="%s" stroke="%s" stroke-width="1"/>' % ("".join(offs), c["bg"], c["blue"]))
    o.append('<path d="%s" fill="%s"/>' % ("".join(ons), c["blue"]))
    return "\n".join(o), height

CODE = [
    [("// Clamp before rounding, so a one-unit cell never drops to zero.", "faint")],
    [("pub fn ", "accent"), ("fill", "text"), ("(value: ", "text"), ("f32", "muted"), (", scale: ", "text"), ("f32", "muted"), (") ", "text"), ("u32", "muted"), (" {", "text")],
    [("    const ", "accent"), ("cells = ", "text"), ("@max", "accent"), ("(", "text"), ("1", "number"), (", ", "text"), ("@round", "accent"), ("(value * scale));", "text")],
    [("    return ", "accent"), ("@intFromFloat", "accent"), ("(cells);", "text")],
    [("}", "text")],
    [],
    [("test ", "accent"), ('"minimum one unit"', "green"), (" { ", "text"), ("try ", "accent"), ("expect(fill(", "text"), ("0.2", "number"), (", ", "text"), ("1.0", "number"), (") == ", "text"), ("1", "number"), ("); }", "text")],
]
STYLES = [("Regular", "NanosansMono-Regular"), ("Medium", "NanosansMono-Medium"), ("SemiBold", "NanosansMono-SemiBold"), ("Bold", "NanosansMono-Bold"),
          ("Italic", "NanosansMono-Italic"), ("Medium Italic", "NanosansMono-MediumItalic"), ("SemiBold Italic", "NanosansMono-SemiBoldItalic"), ("Bold Italic", "NanosansMono-BoldItalic")]

def sample(c, top):
    """a code block, the eight styles and the characters that are easy to confuse"""
    o = []; x = 60; pad = 30; size = 19; lead = 31
    h = pad * 2 + lead * len(CODE) - 8
    o.append('<rect x="%s" y="%s" width="%s" height="%s" rx="12" fill="%s"/>' % (x, top, W - 2 * x, h, c["shell"]))
    y = top + pad + 16
    for line in CODE:
        cx = x + pad
        for text, role in line:
            d, w = label("NanosansMono-Regular", text, cx, y, size); cx += w
            o.append('<path d="%s" fill="%s"/>' % (d, c[role]))
        y += lead
    y = top + h + 52; cx = x
    for i, (text, name) in enumerate(STYLES):
        if i == 4: y += 40; cx = x
        d, w = label(name, text, cx, y, 24); cx += w + 34
        o.append('<path d="%s" fill="%s"/>' % (d, c["text"]))
    d, _ = label("NanosansMono-Regular", "0O 1lI {} [] () <> => != <= :: -> @ & # $ % ~", W - x, y - 40, 24, "end")
    o.append('<path d="%s" fill="%s"/>' % (d, c["text"]))
    d, _ = label("NanosansMono-Regular", "every character is 0.6 em wide", W - x, y, 15, "end")
    o.append('<path d="%s" fill="%s"/>' % (d, c["muted"]))
    return "\n".join(o), y + 44 - top

def write(path, c, parts, height, title):
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" role="img"><title>%s</title>\n<rect width="%s" height="%s" fill="%s"/>\n%s\n</svg>\n' % (
        W, n(height), title, W, n(height), c["bg"], "\n".join(parts))
    open(os.path.join(ROOT, "docs", path), "w").write(svg); print(path, len(svg) // 1024, "KB")

if __name__ == "__main__":
    for theme, c in THEMES.items():
        body, h = word(c, "Nanosans-Regular", "Nanosans", 250, 0)
        write("outline-%s.svg" % theme, c, [body], h, "The word Nanosans drawn as outlines with its points, handles, metric lines and advance widths")
        body, h = word(c, "NanosansMono-Regular", "Nanosans Mono", 168, 0)
        code, h2 = sample(c, h + 36)
        write("mono-%s.svg" % theme, c, [body, code], h + 36 + h2, "Nanosans Mono drawn as outlines, above a code sample, its eight styles and its look-alike characters")
