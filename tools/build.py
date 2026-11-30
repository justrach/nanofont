"""Build Nanosans from Geist.

Nanosans is Geist with softened corners: every sharp corner and stroke end is
replaced by a continuous curve (the kind macOS uses for window and icon
corners) whose size follows the stroke weight. Spacing, metrics, kerning and
OpenType features are Geist's.

    python3 tools/build.py sources/geist fonts

Needs fonttools and brotli.
"""
import sys, os, glob, math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.qu2cuPen import Qu2CuPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

FAMILY = "Nanosans"
VERSION = "0.0.2"
ROUND = 0.09      # convex corner size as a share of the stem width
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
def soften(ops, R):
    """round the corners of one closed contour given as pen ops (cubic)"""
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
        if d < 3: continue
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
TRACK = int(os.environ.get("TRACK","6"))          # units added to each side bearing
GEIST = bool(os.environ.get("GEIST"))
ASC, DESC = 1000, -300   # Geist's 1.3 em line box, cap height centred in it


def contours(ops):
    out, cur = [], []
    for op in ops:
        cur.append(op)
        if op[0] in ("closePath", "endPath"): out.append(cur); cur = []
    return out

def make(src, outdir):
    f = TTFont(src); gs = f.getGlyphSet(); glyf = f["glyf"]; hmtx = f["hmtx"]
    nm = f["name"]; style = nm.getDebugName(17) or nm.getDebugName(2)
    stem = glyf["l"].xMax - glyf["l"].xMin
    for g in f.getGlyphOrder():
        old = glyf[g]
        if old.numberOfContours <= 0:
            if old.isComposite(): old.removeHinting()
            continue
        rec = RecordingPen(); gs[g].draw(Qu2CuPen(rec, 0.6, all_cubic=True))
        tp = TTGlyphPen(None); cq = Cu2QuPen(tp, 0.6, all_quadratic=True)
        for c in contours(rec.value):
            for op, a in soften(c, stem * ROUND): getattr(cq, op)(*a)
        glyf[g] = tp.glyph()
    for g in f.getGlyphOrder():
        gl = glyf[g]; gl.recalcBounds(glyf)
        hmtx[g] = (hmtx[g][0], gl.xMin if gl.numberOfContours else 0)
    for t in ("fpgm", "prep", "cvt ", "DSIG", "hdmx", "VDMX", "LTSH"):   # Geist's hinting no longer fits the outlines
        if t in f: del f[t]
    if "gasp" in f: f["gasp"].gaspRange = {0xFFFF: 0x000A}
    f["head"].flags &= ~0x18
    ps = FAMILY + "-" + style.replace(" ", "")
    ribbi = style in ("Regular", "Italic", "Bold", "Bold Italic")
    geist_copyright = nm.getDebugName(0)
    keep = (7, 8, 9, 11, 12, 13, 14)
    nm.names = [n for n in nm.names if n.platformID == 3 and n.nameID in keep]
    def S(i, s): nm.setName(s, i, 3, 1, 0x409)
    S(0, geist_copyright + ". Nanosans modifications Copyright 2026 The Nanosans Project Authors (https://github.com/justrach/nanofont)")
    if ribbi: S(1, FAMILY); S(2, style)
    else:
        w, it = style.replace(" Italic", ""), "Italic" in style
        S(1, FAMILY + " " + w); S(2, "Italic" if it else "Regular"); S(16, FAMILY); S(17, style)
    S(3, VERSION + ";" + ps); S(4, FAMILY + " " + style); S(5, "Version " + VERSION); S(6, ps)
    S(10, "Geist with softened, continuous corners. The interface face of NanoHarness.")
    major, minor, patch = (int(x) for x in VERSION.split("."))
    f["head"].fontRevision = major + minor / 10 + patch / 1000   # 0.0.2 -> 0.002
    os.makedirs(os.path.join(outdir, "ttf"), exist_ok=True); os.makedirs(os.path.join(outdir, "webfonts"), exist_ok=True)
    f.flavor = None; f.save(os.path.join(outdir, "ttf", ps + ".ttf"))
    f.flavor = "woff2"; f.save(os.path.join(outdir, "webfonts", ps + ".woff2"))
    print(ps)

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    for p in sorted(glob.glob(os.path.join(src, "Geist*.ttf"))): make(p, out)
