"""Build Nanosans from Geist.

Nanosans is Geist with softened corners and a looser rhythm. Every sharp corner
and stroke end is replaced by a continuous curve (the kind macOS uses for window
and icon corners) whose size follows the stroke weight. A small allowance
on tightening pairs and a wider word space separate words in running text.
The capital I has serifs by default.
Vertical metrics and OpenType features are Geist's.

    python3 tools/build.py sources/geist fonts

The same corners on Google Sans Code make Nanosans Mono: eight static styles (400-700, upright and
italic) instantiated from its variable fonts, every advance kept at 1200, no spacing changes:

    python3 tools/build.py sources/googlesanscode fonts

Settings (environment variables override the defaults):
    MIX=1           the reading rhythm: KERN=0.5 EASE=4 WORDSPACE=0.29 PROMOTE=ss05.
                    MIX=0 gives Geist's own spacing and plain I.
    KERN=0.5        share of Geist's tightening kept; an explicit KERN defaults EASE to 0
    EASE=4          give back up to this many units, at most half the scaled tightening
    WORDSPACE=0.29  word space and no-break space, in em; 0 keeps Geist's
    PROMOTE=ss05    make these stylistic sets' alternates the default (ss05: I with serifs);
                    the set's feature then brings back the original
    ROUND=0.09      corner size, as a share of the stem width plus 0.079 em
    TRACK=0         units added to each side bearing of every glyph

Needs fonttools and brotli.
"""
import sys, os, glob, math, copy
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.pointInsidePen import PointInsidePen
from fontTools.pens.qu2cuPen import Qu2CuPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.basePen import BasePen

FAMILY = "Nanosans"
VERSION = "0.0.4"
ROUND = float(os.environ.get("ROUND", "0.09"))
INNER = 0.3       # inner (concave) corners get this share of ROUND
REACH = 1.3       # how far the curve reaches along each edge, relative to a circular arc
HANDLE = 0.72     # handle length toward the corner; 0.56 would be a circular arc

def _lerp(a,b,t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
def _sub(seg, t0, t1):
    """part of a segment between parameters t0..t1"""
    if len(seg) == 2: return (_lerp(seg[0],seg[1],t0), _lerp(seg[0],seg[1],t1))
    def split(c, t):
        p0,p1,p2,p3 = c; a=_lerp(p0,p1,t); b=_lerp(p1,p2,t); d=_lerp(p2,p3,t)
        e=_lerp(a,b,t); g=_lerp(b,d,t); h=_lerp(e,g,t)
        return (p0,a,e,h), (h,g,d,p3)
    c = seg
    if t1 < 1: c = split(c, t1)[0]
    if t0 > 0: c = split(c, t0/t1 if t1 else 0)[1]
    return c
def _len(seg):
    return sum(math.dist(seg[i], seg[i+1]) for i in range(len(seg)-1)) if len(seg)==2 else \
        (math.dist(seg[0],seg[3]) + sum(math.dist(seg[i], seg[i+1]) for i in range(3)))/2
def _dir(a, b):
    d = math.dist(a,b); return ((b[0]-a[0])/d, (b[1]-a[1])/d) if d > 1e-6 else None
def _tan(seg, end):
    pts = seg if not end else seg[::-1]
    for q in pts[1:]:
        d = _dir(pts[0], q)
        if d: return d if not end else (-d[0], -d[1])
    return None
def soften(ops, R, mincut=3, hidden=None):
    """round the corners of one closed contour given as pen ops (cubic). Corners cut by less than
    mincut units stay sharp, and so do corners hidden(P, a, b, d) says are not corners of the filled shape."""
    if ops[-1][0] != "closePath": return ops
    segs = []; pt = start = ops[0][1][0]
    for op, a in ops[1:-1]:
        if op == "lineTo":
            if math.dist(pt, a[0]) > 1e-6: segs.append((pt, a[0]))
        elif op == "curveTo": segs.append((pt,) + tuple(a))
        else: return ops
        pt = a[-1]
    if math.dist(pt, start) > 1e-6: segs.append((pt, start))
    n = len(segs)
    if n < 2: return ops
    L = [_len(s) for s in segs]; cut = [[0.0, 0.0] for _ in segs]; corner = [None]*n
    for i in range(n):          # vertex between segs[i-1] and segs[i]
        a = _tan(segs[i-1], True); b = _tan(segs[i], False)
        if not a or not b: continue
        cr = a[0]*b[1]-a[1]*b[0]; dt = a[0]*b[0]+a[1]*b[1]
        ang = abs(math.atan2(cr, dt))
        if ang < math.radians(28): continue
        r = R if cr < 0 else R*INNER
        d = min(REACH*r*min(math.tan(ang/2), 1.3), 0.46*L[i-1], 0.46*L[i])
        if d < mincut: continue
        if hidden and hidden(segs[i][0], a, b, d): continue
        cut[i-1][1] = d; cut[i][0] = d; corner[i] = segs[i][0]
    out = []
    for i in range(n):
        s = _sub(segs[i], cut[i][0]/L[i], 1 - cut[i][1]/L[i])
        if corner[i] is not None:
            P = corner[i]; A = out[-1][-1] if out else None
            out.append(("corner", P, s[0]))
        out.append(s)
    first = out[0]
    res = []
    if first[0] == "corner":
        begin = _sub(segs[-1], cut[-1][0]/L[-1], 1 - cut[-1][1]/L[-1])[-1]
    else: begin = first[0]
    rp = lambda p: (round(p[0]), round(p[1]))
    res.append(("moveTo", (rp(begin),))); cur = begin
    for s in out:
        if s[0] == "corner":
            P, Bp = s[1], s[2]
            res.append(("curveTo", (rp(_lerp(cur,P,HANDLE)), rp(_lerp(Bp,P,HANDLE)), rp(Bp)))); cur = Bp
        elif len(s) == 2: res.append(("lineTo", (rp(s[1]),))); cur = s[1]
        else: res.append(("curveTo", (rp(s[1]), rp(s[2]), rp(s[3])))); cur = s[3]
    res.append(("closePath", ()))
    return res
FAMILY = "Nanosans"
XH_RAISE = int(os.environ.get("XH","36"))      # x-height 0.49 -> ~0.515 em, toward Geist's 0.53, for 11-13 px text
TRACK = int(os.environ.get("TRACK","0"))          # units added to each side bearing; 0 is Geist's spacing
GEIST = bool(os.environ.get("GEIST"))
MIX = os.environ.get("MIX", "1") not in ("", "0")        # reading settings below
KERN = float(os.environ.get("KERN", "0.5" if MIX else "1"))         # share of Geist's negative pair kerning kept
EASE = int(os.environ.get("EASE", "4" if MIX and "KERN" not in os.environ else "0"))
WORDSPACE = float(os.environ.get("WORDSPACE", "0.29" if MIX else "0"))   # word space in em; 0 keeps Geist's
PROMOTE = [t for t in os.environ.get("PROMOTE", "ss05" if MIX else "").split(",") if t]   # sets made default
ASC, DESC = 1000, -300   # Geist's 1.3 em line box, cap height centred in it


def contours(ops):
    out, cur = [], []
    for op in ops:
        cur.append(op)
        if op[0] in ("closePath", "endPath"): out.append(cur); cur = []
    return out

# --- filled-area queries on a glyph's outline (nonzero winding, curves flattened) ---
class _FlatPen(BasePen):
    def __init__(self, gs): super().__init__(gs); self.polys = []
    def _moveTo(self, p): self.polys.append([p])
    def _lineTo(self, p): self.polys[-1].append(p)
    def _curveToOne(self, p1, p2, p3):
        p0 = self.polys[-1][-1]
        for k in range(1, 17):
            t = k / 16; u = 1 - t
            self.polys[-1].append((u*u*u*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t*t*t*p3[0],
                                   u*u*u*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t*t*t*p3[1]))
    def _qCurveToOne(self, p1, p2):
        p0 = self.polys[-1][-1]
        for k in range(1, 17):
            t = k / 16; u = 1 - t
            self.polys[-1].append((u*u*p0[0] + 2*u*t*p1[0] + t*t*p2[0], u*u*p0[1] + 2*u*t*p1[1] + t*t*p2[1]))
def _edges(gs, g):
    pen = _FlatPen(gs); gs[g].draw(pen)
    return [(a, b) for poly in pen.polys for a, b in zip(poly, poly[1:] + poly[:1]) if a != b]
def _crossings(edges, y):
    """(x, direction) where the horizontal line at y crosses the outline, left to right"""
    return sorted((a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]), 1 if b[1] > a[1] else -1)
                  for a, b in edges if (a[1] <= y) != (b[1] <= y))
class _Fill:
    """is a point inside the filled shape? edges bucketed by height, so each query reads a few"""
    def __init__(self, edges, band=16):
        self.band, self.rows = band, {}
        for a, b in edges:
            for k in range(math.floor(min(a[1], b[1]) / band), math.floor(max(a[1], b[1]) / band) + 1):
                self.rows.setdefault(k, []).append((a, b))
    def __call__(self, p):
        x, y = p; w = 0
        for a, b in self.rows.get(math.floor(y / self.band), ()):
            if (a[1] <= y) != (b[1] <= y) and a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) < x:
                w += 1 if b[1] > a[1] else -1
        return w != 0
def _runs(edges, y):
    """widths of the filled runs along the horizontal line at y"""
    out, w, x0 = [], 0, 0
    for x, d in _crossings(edges, y):
        if w == 0: x0 = x
        w += d
        if w == 0: out.append(x - x0)
    return out

def scan_stem(f, g="l"):
    """Vertical stem of glyph g: the median width of its filled runs on five horizontal lines across
    the middle half of the x-height, where l is a bare stem whatever its serifs, foot or tail do.
    Overlapping contours count once; an italic stem is measured across, as it shows on screen."""
    e, xh = _edges(f.getGlyphSet(), g), f["OS/2"].sxHeight
    ws = sorted(w for k in range(2, 7) for w in _runs(e, xh * k / 8))
    return ws[len(ws) // 2]

def hidden_corners(edges, eps):
    """For outlines with overlapping contours: a corner is a corner of the filled shape only if,
    out to the length d it would be cut, the shape is filled on one side of its two edges and empty
    on the other. Otherwise another contour covers it or butts against it (a crossbar on a stem, an
    ogonek under a stem), and rounding it would bite a notch out of the joint, so it stays sharp."""
    filled = _Fill(edges)
    def hidden(P, a, b, d):
        u = _dir((0, 0), (b[0] - a[0], b[1] - a[1]))
        if not u: return False
        at = lambda r, v: filled((P[0] + r*v[0], P[1] + r*v[1]))
        fin, fout = at(eps, u), at(-eps, u)
        if fin == fout: return True
        cosang = lambda v, w: v[0]*w[0] + v[1]*w[1]
        half = cosang(u, b)                     # cos of the angle from the bisector to either edge
        for k in range(24):
            t = 2 * math.pi * (k + 0.5) / 24; v = (math.cos(t), math.sin(t))
            if max(cosang(v, b), cosang(v, (-a[0], -a[1]))) > math.cos(math.radians(15)): continue   # along an edge
            want = fin if cosang(v, u) > half else fout
            if at(0.5 * d, v) != want or at(0.9 * d, v) != want: return True
        return False
    return hidden

# --- tracking: TRACK units on each side bearing of every glyph that has an advance ---
def _points(gs, parts):
    """on-curve points (and line midpoints) of parts [(glyph, dx, dy)]"""
    out = []
    for name, dx, dy in parts:
        rec = RecordingPen(); gs[name].draw(rec); prev = None
        for op, a in rec.value:
            if not a: continue
            p = (a[-1][0] + dx, a[-1][1] + dy)
            if op == "lineTo" and prev: out.append(((p[0] + prev[0]) / 2, (p[1] + prev[1]) / 2))
            out.append(p); prev = p
    return out
def _inside(gs, parts, p):
    for name, dx, dy in parts:
        pen = PointInsidePen(gs, (p[0] - dx, p[1] - dy)); gs[name].draw(pen)
        if pen.getResult(): return True
    return False
def _touch(gs, a, b):
    return any(_inside(gs, a, (x - 1, y)) for x, y in _points(gs, b)) or \
           any(_inside(gs, b, (x + 1, y)) for x, y in _points(gs, a))

def spread_plan(f):
    """Ligatures to spread like the letters they replace: {glyph: letter index of each component}.
    Only GSUB ligatures that always stand for the same 2+ letters, are composites of exactly those
    spacing letters (marks ride with the letter before them), are not used inside other composites,
    and whose letters do not touch (fi, fl, A_I.dlig). Joined ones (f_f, t_t: shared crossbar) and
    single characters (IJ, oe, fractions, ellipsis, guillemets) move as one piece."""
    glyf, hmtx, gs = f["glyf"], f["hmtx"], f.getGlyphSet()
    used = {c.glyphName for g in glyf.keys() if glyf[g].isComposite() for c in glyf[g].components}
    n = {}
    for L in (f["GSUB"].table.LookupList.Lookup if "GSUB" in f else []):
        for st in L.SubTable:
            st = getattr(st, "ExtSubTable", st); kind = type(st).__name__
            if kind == "LigatureSubst":
                for ligs in st.ligatures.values():
                    for l in ligs: n.setdefault(l.LigGlyph, set()).add(1 + len(l.Component))
            elif kind == "SingleSubst":
                for v in st.mapping.values(): n.setdefault(v, set()).add(1)
            elif kind in ("MultipleSubst", "AlternateSubst"):
                for vs in (st.mapping if kind == "MultipleSubst" else st.alternates).values():
                    for v in vs: n.setdefault(v, set()).add(1)
    plan = {}
    for g, lens in n.items():
        gl = glyf[g]
        if len(lens) != 1 or min(lens) < 2 or not gl.isComposite() or g in used: continue
        if any(not hasattr(c, "x") or hasattr(c, "transform") for c in gl.components): continue
        idx, k = [], -1
        for c in gl.components:
            k += hmtx[c.glyphName][0] != 0; idx.append(max(k, 0))
        if k + 1 != min(lens): continue
        parts = [[(c.glyphName, c.x, c.y) for c, i in zip(gl.components, idx) if i == j] for j in range(k + 1)]
        if not any(_touch(gs, parts[j], parts[j + 1]) for j in range(k)): plan[g] = idx
    return plan

def track(f, T, plan):
    """Widen every glyph with an advance by 2T and move its drawing T to the right. Marks (advance 0)
    stay where they are. Letter k of a spread ligature moves T + 2Tk, as it would standing alone.
    Composites, mark anchors and ligature carets follow the drawings; kerning is left alone."""
    glyf, hmtx = f["glyf"], f["hmtx"]
    adv = {g: hmtx[g][0] for g in f.getGlyphOrder()}
    sh = {g: T if a else 0 for g, a in adv.items()}             # how far each glyph's drawing moves
    part = lambda g, k: T + 2 * T * k if g in plan else sh[g]    # ... and letter k of it
    def letter(g, x):                                            # letter of a spread ligature under x
        xs = [c.x for c in glyf[g].components if adv[c.glyphName]]
        return max([k for k, o in enumerate(xs) if o <= x] or [0])
    new = {g: a + 2 * T * (plan[g][-1] + 1 if g in plan else 1) if a else 0 for g, a in adv.items()}
    for g in adv:
        gl = glyf[g]
        if gl.isComposite():
            for c, k in zip(gl.components, plan.get(g, [0] * len(gl.components))):
                if not hasattr(c, "x"): raise ValueError(g + ": point-matched component, cannot track")
                (a, b), (cc, d) = getattr(c, "transform", ((1, 0), (0, 1)))
                s = sh[c.glyphName]                              # the component's drawing already moved by M.(s, 0)
                dx, dy = part(g, k) - s * a, -s * b
                if hasattr(c, "transform") and c.flags & 0x800:  # SCALED_COMPONENT_OFFSET: offset is in component space
                    det = a * d - b * cc; dx, dy = (dx * d - dy * cc) / det, (dy * a - dx * b) / det
                c.x += round(dx); c.y += round(dy)
                if c.flags & 0x200 and new[g] != new[c.glyphName]: c.flags &= ~0x200   # USE_MY_METRICS no longer true
        elif gl.numberOfContours > 0 and sh[g]:
            gl.coordinates.translate((sh[g], 0))
        hmtx[g] = (new[g], hmtx[g][1])
    def mv(an, dx):
        if an is None or not dx: return an
        an = copy.copy(an); an.XCoordinate += dx; return an
    at = lambda g, an: an and (part(g, letter(g, an.XCoordinate)) if g in plan else sh[g])
    for L in (f["GPOS"].table.LookupList.Lookup if "GPOS" in f else []):
        for st in L.SubTable:
            st = getattr(st, "ExtSubTable", st); kind = type(st).__name__
            if kind in ("MarkBasePos", "MarkLigPos"):
                for g, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord): r.MarkAnchor = mv(r.MarkAnchor, sh[g])
            if kind == "MarkBasePos":
                for g, r in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                    r.BaseAnchor = [mv(an, at(g, an)) for an in r.BaseAnchor]
            elif kind == "MarkLigPos":
                for g, la in zip(st.LigatureCoverage.glyphs, st.LigatureArray.LigatureAttach):
                    for k, cr in enumerate(la.ComponentRecord):
                        cr.LigatureAnchor = [mv(an, part(g, k)) for an in cr.LigatureAnchor]
            elif kind == "MarkMarkPos":
                for g, r in zip(st.Mark1Coverage.glyphs, st.Mark1Array.MarkRecord): r.MarkAnchor = mv(r.MarkAnchor, sh[g])
                for g, r in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
                    r.Mark2Anchor = [mv(an, at(g, an)) for an in r.Mark2Anchor]
            elif kind == "CursivePos":
                for g, r in zip(st.Coverage.glyphs, st.EntryExitRecord):
                    r.EntryAnchor = mv(r.EntryAnchor, at(g, r.EntryAnchor)); r.ExitAnchor = mv(r.ExitAnchor, at(g, r.ExitAnchor))
    carets = f["GDEF"].table.LigCaretList if "GDEF" in f else None
    for g, lg in zip(carets.Coverage.glyphs, carets.LigGlyph) if carets else ():
        for k, cv in enumerate(lg.CaretValue):
            if cv.Format in (1, 3):                              # format 2 follows a contour point by itself
                cv = lg.CaretValue[k] = copy.copy(cv); cv.Coordinate += 2 * T * (k + 1) if g in plan else sh[g]
    f["OS/2"].recalcAvgCharWidth(f)

# --- Reading rhythm (MIX): looser kerning, wider word space, disambiguating defaults ---
def scale_kerning(f, k, ease=0):
    """Ease small adjustments proportionally more than large ones: a modest gap
    helps dense lowercase pairs, but large corrections still need to tuck
    diagonals and punctuation together. Never turn tightening into expansion.
    Mark positioning is not pair positioning and is left alone."""
    seen = set()
    def sc(v):
        if v is None or id(v) in seen: return
        seen.add(id(v))
        for a in ("XAdvance", "XPlacement"):
            x = getattr(v, a, None)
            if x and x < 0:
                scaled = round(x * k)
                setattr(v, a, scaled + min(ease, -scaled // 2))
    for L in (f["GPOS"].table.LookupList.Lookup if "GPOS" in f else []):
        for st in L.SubTable:
            st = getattr(st, "ExtSubTable", st)
            if type(st).__name__ != "PairPos": continue
            recs = [r for ps in st.PairSet for r in ps.PairValueRecord] if st.Format == 1 else \
                   [r for c1 in st.Class1Record for r in c1.Class2Record]
            for r in recs: sc(getattr(r, "Value1", None)); sc(getattr(r, "Value2", None))

def word_space(f, em):
    """Word space and no-break space get an advance of em (they have no outline)."""
    hmtx, cmap, w = f["hmtx"], f.getBestCmap(), round(em * f["head"].unitsPerEm)
    for u in (0x20, 0xA0):
        if u in cmap: hmtx[cmap[u]] = (w, hmtx[cmap[u]][1])
    f["OS/2"].recalcAvgCharWidth(f)

def promote(f, tags):
    """Make the alternates of stylistic sets `tags` the default. The cmap points at them; every GSUB
    rule that reads an original also reads its alternate (ligatures, contexts, classes, other sets);
    the set itself now swaps the alternate back to the original. Geist already kerns, anchors and
    classes the alternates, and they are composites of the same parts, so softening and TRACK treat
    them like any other glyph. Returns {original: alternate}."""
    gsub, have, gid = f["GSUB"].table, set(f.getGlyphOrder()), f.getGlyphID
    own = {i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag in tags for i in fr.Feature.LookupListIndex}
    alt = {}
    for i in sorted(own):
        for st in gsub.LookupList.Lookup[i].SubTable:
            st = getattr(st, "ExtSubTable", st)
            if type(st).__name__ == "SingleSubst": alt.update(st.mapping)
    mapped = set(f.getBestCmap().values())
    for t in tags:                               # the set's lookup can miss one (Geist's ss05 lacks uni1ECA)
        for g in mapped:
            if g + "." + t in have: alt.setdefault(g, g + "." + t)
    alt = {a: b for a, b in alt.items() if a in mapped}
    for t in f["cmap"].tables:
        if t.format != 14: t.cmap = {u: alt.get(g, g) for u, g in t.cmap.items()}
    def cov_add(c):
        new = [alt[g] for g in c.glyphs if g in alt and alt[g] not in c.glyphs]
        if new: c.glyphs = sorted(c.glyphs + new, key=gid)
    swap = lambda seq: [alt.get(g, g) for g in seq]
    back = set()                                 # alternates the set already swaps back
    for i, L in enumerate(gsub.LookupList.Lookup):
        for st in L.SubTable:
            st = getattr(st, "ExtSubTable", st); kind = type(st).__name__
            if kind == "SingleSubst":
                m = st.mapping
                for a, b in alt.items():
                    if a not in m: continue
                    if m[a] == b:
                        if i in own: m[b] = a; back.add(b)    # the set now brings the original back
                    elif b not in m: m[b] = m[a]
            elif kind == "MultipleSubst":
                for a, b in alt.items():
                    if a in st.mapping and b not in st.mapping: st.mapping[b] = list(st.mapping[a])
            elif kind == "AlternateSubst":
                for a, b in alt.items():
                    if a in st.alternates and b not in st.alternates:
                        st.alternates[b] = [a if x == b else x for x in st.alternates[a]]
            elif kind == "LigatureSubst":
                seqs = {(k,) + tuple(l.Component) for k, ls in st.ligatures.items() for l in ls}
                for k, ls in list(st.ligatures.items()):
                    for l in list(ls):
                        s = tuple(swap([k] + list(l.Component)))
                        if s in seqs: continue
                        n = otTables.Ligature(); n.LigGlyph = l.LigGlyph; n.Component = list(s[1:]); n.CompCount = len(s)
                        st.ligatures.setdefault(s[0], []).append(n); seqs.add(s)
                for ls in st.ligatures.values(): ls.sort(key=lambda l: -len(l.Component))
            elif kind in ("ContextSubst", "ChainContextSubst"):
                chain = kind.startswith("Chain")
                if st.Format == 1:                       # rule sets run parallel to the coverage
                    sets, rules = ("ChainSubRuleSet", "ChainSubRule") if chain else ("SubRuleSet", "SubRule")
                    fields = ("Backtrack", "Input", "LookAhead") if chain else ("Input",)
                    pairs = list(zip(st.Coverage.glyphs, getattr(st, sets)))
                    for first, rs in list(pairs):
                        for r in (list(getattr(rs, rules)) if rs else []):
                            if any(g in alt for fl in fields for g in getattr(r, fl)):
                                n = copy.deepcopy(r)
                                for fl in fields: setattr(n, fl, swap(getattr(n, fl)))
                                getattr(rs, rules).append(n)
                        if first in alt and alt[first] not in st.Coverage.glyphs:
                            pairs.append((alt[first], copy.deepcopy(rs)))
                    pairs.sort(key=lambda p: gid(p[0]))
                    st.Coverage.glyphs = [p[0] for p in pairs]; setattr(st, sets, [p[1] for p in pairs])
                elif st.Format == 2:
                    for name in ("ClassDef", "BacktrackClassDef", "InputClassDef", "LookAheadClassDef"):
                        cd = getattr(st, name, None)
                        if cd is None: continue
                        for a, b in alt.items():
                            if a in cd.classDefs and b not in cd.classDefs: cd.classDefs[b] = cd.classDefs[a]
                    cov_add(st.Coverage)
                else:
                    for name in ("Coverage", "InputCoverage", "BacktrackCoverage", "LookAheadCoverage"):
                        for c in getattr(st, name, None) or []: cov_add(c)
            elif kind == "ReverseChainSingleSubst":
                for c in st.BacktrackCoverage + st.LookAheadCoverage: cov_add(c)
                if any(g in alt for g in st.Coverage.glyphs): raise ValueError("promote: reverse-chain input")
    first = next((st for i in sorted(own) for st in gsub.LookupList.Lookup[i].SubTable
                  if type(getattr(st, "ExtSubTable", st)).__name__ == "SingleSubst"), None)
    for a, b in alt.items():
        if b not in back and first is not None: getattr(first, "ExtSubTable", first).mapping[b] = a
    return alt

def _oncurve(ops):
    """start each contour made only of off-curve points (round dots) at an implied on-curve point"""
    out = []
    for op, a in ops:
        if op == "qCurveTo" and a[-1] is None:
            m = _lerp(a[-2], a[0], 0.5); out += [("moveTo", (m,)), ("qCurveTo", a[:-1] + (m,))]
        else: out.append((op, a))
    return out

def soften_all(f, R, overlaps=False):
    """Soften every simple glyph with corner size R. The absolute tolerances (curve conversion 0.6,
    smallest cut 3) were set for a 1000-unit em and scale with the font's em. With overlaps, the
    contours of a glyph may overlap (as in a variable font's instance): corners inside the filled
    shape stay sharp, and the glyph keeps its overlap flag."""
    gs, glyf = f.getGlyphSet(), f["glyf"]
    em = f["head"].unitsPerEm / 1000; tol, mincut = 0.6 * em, 3 * em
    for g in f.getGlyphOrder():
        old = glyf[g]
        if old.numberOfContours <= 0:
            if old.isComposite(): old.removeHinting()
            continue
        hidden = hidden_corners(_edges(gs, g), 2 * em) if overlaps and old.numberOfContours > 1 else None
        src = RecordingPen(); gs[g].draw(src); src.value = _oncurve(src.value)
        rec = RecordingPen(); src.replay(Qu2CuPen(rec, tol, all_cubic=True))
        tp = TTGlyphPen(None); cq = Cu2QuPen(tp, tol, all_quadratic=True)
        for c in contours(rec.value):
            for op, a in soften(c, R, mincut, hidden): getattr(cq, op)(*a)
        glyf[g] = tp.glyph()
        if overlaps and old.flags[0] & 0x40: glyf[g].flags[0] |= 0x40   # OVERLAP_SIMPLE, for Apple's rasteriser

def corner_size(f):
    # Keep the foot allowance of Geist's upright l, but exclude the extra
    # width from italic slant and Mono's top serif in both families.
    return ROUND * (scan_stem(f) + 0.079 * f["head"].unitsPerEm)

def open_ui_gaps(f):
    """Keep a pixel of white at 11–13 px without widening labels."""
    glyf = f["glyf"]
    em = f["head"].unitsPerEm
    slant = math.tan(math.radians(-f["post"].italicAngle))
    # Move the dots along the slant, not the shared combining accent.
    for name in ("i", "j"):
        stem, dot = glyf[name].components
        gap = dot.y + glyf[dot.glyphName].yMin - stem.y - glyf[stem.glyphName].yMax
        lift = max(0, round(0.095 * em) - gap)
        dot.y += lift
        dot.x += round(lift * slant)

    # Leave a little more daylight in rn without adding tracking. Geist's
    # r ends in a short flat shoulder: retract only its two end points.
    r = glyf["r"].coordinates
    end = max(range(len(r)), key=lambda i: r[i][0])
    for i in (end, end + 1):
        x, y = r[i]
        r[i] = x - round(0.010 * em), y

    # On Geist's e the crossbar is the longest leftward line. The next
    # rightward line is the cut across the lower tip. Shorten that tip
    # along the bowl, leaving the crossbar and closed counter untouched.
    e = glyf["e"]
    xy = e.coordinates
    lines = [i for i in range(1, e.endPtsOfContours[0] + 1) if e.flags[i-1] & e.flags[i] & 1]
    bar = max(lines, key=lambda i: xy[i-1][0] - xy[i][0])
    tip = next(i for i in lines if i > bar and xy[i][0] > xy[i-1][0])
    gap = xy[bar][1] - xy[tip-1][1]
    cut = max(0, round(0.095 * em) - gap)
    for i in (tip-1, tip):
        x, y = xy[i]
        xy[i] = x - round(cut * (0.4 + slant)), y - cut

def make(src, outdir):
    f = TTFont(src)
    nm = f["name"]; style = nm.getDebugName(17) or nm.getDebugName(2)
    if PROMOTE: promote(f, PROMOTE)
    if KERN != 1 or EASE: scale_kerning(f, KERN, EASE)
    plan = spread_plan(f) if TRACK else {}     # judged on Geist's own outlines, before softening
    open_ui_gaps(f)
    soften_all(f, corner_size(f))
    if TRACK: track(f, TRACK, plan)
    if WORDSPACE: word_space(f, WORDSPACE)
    finish(f, style, outdir, FAMILY, "Geist with softened, continuous corners. The interface face of NanoHarness.",
           (7, 8, 9, 11, 12, 13, 14))

# --- Nanosans Mono: Google Sans Code's variable fonts, softened the same way ---
MONO = "Nanosans Mono"
MONO_WEIGHTS = ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold"))
PANOSE_WEIGHT = {400: 5, 500: 6, 600: 7, 700: 8}

def make_mono(src, outdir):
    """Eight static styles from Google Sans Code's two variable fonts (upright and italic). Advances
    stay 1200 or 0: none of the sans spacing settings (MIX, KERN, WORDSPACE, PROMOTE, TRACK) apply.
    Overlapping contours are kept, as no overlap remover is assumed (skia-pathops)."""
    from fontTools.varLib import instancer
    for w, name in MONO_WEIGHTS:
        f = instancer.instantiateVariableFont(TTFont(src), {"wght": w})
        italic = f["post"].italicAngle != 0
        style = ("Italic" if name == "Regular" else name + " Italic") if italic else name
        if "STAT" in f: del f["STAT"]
        soften_all(f, corner_size(f), overlaps=True)
        os2 = f["OS/2"]; bold = name == "Bold"
        os2.fsSelection = (os2.fsSelection & ~0x61) | (0x01 if italic else 0) | (0x20 if bold else 0) | \
                          (0x40 if not italic and not bold else 0)
        f["head"].macStyle = (1 if bold else 0) | (2 if italic else 0)
        os2.usWeightClass = w; os2.panose.bWeight = PANOSE_WEIGHT[w]
        os2.achVendID = "NONE"                      # not Google's vendor ID on a modified font
        finish(f, style, outdir, MONO, "Google Sans Code with softened, continuous corners. The code face of NanoHarness.",
               (7, 9, 12, 13, 14))                  # Google's trademark notice and designers, the licence

def finish(f, style, outdir, family, description, keep):
    """Metrics, hinting and names, then save the TTF and WOFF2."""
    glyf = f["glyf"]; hmtx = f["hmtx"]; nm = f["name"]
    for g in f.getGlyphOrder():
        gl = glyf[g]; gl.recalcBounds(glyf)
        hmtx[g] = (hmtx[g][0], gl.xMin if gl.numberOfContours else 0)
    for t in ("fpgm", "prep", "cvt ", "DSIG", "hdmx", "VDMX", "LTSH"):   # the source's hinting no longer fits the outlines
        if t in f: del f[t]
    if "gasp" in f: f["gasp"].gaspRange = {0xFFFF: 0x000A}
    f["head"].flags &= ~0x18
    ps = family.replace(" ", "") + "-" + style.replace(" ", "")
    ribbi = style in ("Regular", "Italic", "Bold", "Bold Italic")
    source_copyright = nm.getDebugName(0)
    nm.names = [n for n in nm.names if n.platformID == 3 and n.nameID in keep]
    def S(i, s): nm.setName(s, i, 3, 1, 0x409)
    S(0, source_copyright + ". Nanosans modifications Copyright 2026 The Nanosans Project Authors (https://github.com/justrach/nanofont)")
    if ribbi: S(1, family); S(2, style)
    else:
        w, it = style.replace(" Italic", ""), "Italic" in style
        S(1, family + " " + w); S(2, "Italic" if it else "Regular"); S(16, family); S(17, style)
    S(3, VERSION + ";" + ps); S(4, family + " " + style); S(5, "Version " + VERSION); S(6, ps)
    S(10, description)
    major, minor, patch = (int(x) for x in VERSION.split("."))
    f["head"].fontRevision = major + minor / 10 + patch / 1000   # 0.0.3 -> 0.003
    os.makedirs(os.path.join(outdir, "ttf"), exist_ok=True); os.makedirs(os.path.join(outdir, "webfonts"), exist_ok=True)
    f.flavor = None; f.save(os.path.join(outdir, "ttf", ps + ".ttf"))
    f.flavor = "woff2"; f.save(os.path.join(outdir, "webfonts", ps + ".woff2"))
    print(ps)

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    for p in sorted(glob.glob(os.path.join(src, "Geist*.ttf"))): make(p, out)
    for p in sorted(glob.glob(os.path.join(src, "GoogleSansCode*.ttf"))): make_mono(p, out)
