"""Shared pieces for the MCB primers (Spring '27, 271): MCB4503, MCB2000-A, MCB3020-A and MCB3020B.

One stepper serves every figure. A figure is one or more *scenes* (a scene is a case with its own button, such as
one-step against multi-step growth), and each scene is drawn twice in SVG: a wide layout for desktop and a tall one
for phones, so the labels stay readable at 320px instead of shrinking with a wide drawing. Every drawn element carries
`data-s` (the step it arrives on) and optionally `data-u` (the step it leaves on); the script lights them as the reader
presses through. Arrows draw themselves, new nodes pop in, and the arrows of the current step carry a moving flow.

Each block carries its own <style> and <script> under a class prefix unique to it, as the brief asks. Without
JavaScript the original picture shows (it sits in a <noscript>); a figure added from the prose shows its last step.

Builders call `apply(src, edits)`, which inserts the blocks and asserts that taking them out again gives the source
back byte for byte.
"""
import html as H
import json
import math
import re

NAVY = "#003366"
INK = "#0d2a5c"          # label navy, as the course figures letter them
LAV = "#c99af2"          # the course figures' lavender process arrows
LAV_D = "#a46fdc"

# ----------------------------------------------------------------------------------------------------- svg helpers
def esc(s):
    return H.escape(s, quote=True)


def attrs(s=None, u=None, cls="", extra=""):
    a = ""
    if s is not None:
        a += f' data-s="{s}"'
    if u is not None:
        a += f' data-u="{u}"'
    if cls:
        a += f' class="{cls}"'
    return a + (" " + extra if extra else "")


def text(x, y, lines, size=13, weight=800, fill=INK, anchor="middle", s=None, u=None, cls="", italic=False, lh=None):
    """Multi-line text; (x, y) is the baseline of the first line."""
    if isinstance(lines, str):
        lines = [lines]
    lh = lh or size * 1.18
    st = ' font-style="italic"' if italic else ""
    tsp = "".join(f'<tspan x="{x:.1f}" dy="{0 if i == 0 else lh:.1f}">{esc(l)}</tspan>' for i, l in enumerate(lines))
    return (f'<text{attrs(s, u, ("tx " + cls).strip())} x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{st}>{tsp}</text>')


def wave_pts(x0, y0, w, amp, periods, n=48, phase=0.0):
    return [(x0 + w * i / n, y0 + amp * math.sin(phase + 2 * math.pi * periods * i / n)) for i in range(n + 1)]


def poly(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def head(tip, frm, size, color, width=2.6):
    """A filled arrowhead at `tip`, pointing away from `frm`."""
    dx, dy = tip[0] - frm[0], tip[1] - frm[1]
    d = math.hypot(dx, dy) or 1
    ux, uy = dx / d, dy / d
    b = (tip[0] - ux * size, tip[1] - uy * size)
    p1 = (b[0] - uy * size * .55, b[1] + ux * size * .55)
    p2 = (b[0] + uy * size * .55, b[1] - ux * size * .55)
    return f'<path d="M{tip[0]:.1f} {tip[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z" fill="{color}"/>'


def strand(x, y, w, color, direction=1, amp=7, periods=2.0, width=4.2, phase=0.0):
    """One nucleic-acid strand as a wave with an arrowhead showing its direction (1 = right, -1 = left)."""
    pts = wave_pts(x - w / 2, y, w, amp, periods, phase=phase)
    if direction < 0:
        pts = pts[::-1]
    tip, frm = pts[-1], pts[-4]
    body = pts[:-2]
    return (f'<path d="{poly(body)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
            + head(tip, frm, width * 2.6, color))


# colours: DNA blues and RNA greens as in the course figures; positive sense the darker strand, pointing right
DNA_D, DNA_L, RNA_D, RNA_L = "#1414d8", "#8fc4f5", "#118011", "#9ccc12"


def glyph(kind, x, y, sc=1.0):
    """The molecules of the replication figures, centred on (x, y)."""
    w = 64 * sc
    if kind == "dsDNA":
        return strand(x, y, w, DNA_L, -1, 9 * sc, 2.5, 3.6 * sc, math.pi) + strand(x, y, w, DNA_D, 1, 9 * sc, 2.5, 4.2 * sc)
    if kind == "gapDNA":    # a double helix with a stretch of one strand missing
        a = strand(x, y, w, DNA_L, -1, 9 * sc, 2.5, 3.6 * sc, math.pi)
        pts = wave_pts(x - w / 2 + w * .32, y, w * .68, 9 * sc, 2.5 * .68, phase=2 * math.pi * 2.5 * .32)
        b = (f'<path d="{poly(pts[:-2])}" fill="none" stroke="{DNA_D}" stroke-width="{4.2*sc}" stroke-linecap="round"/>'
             + head(pts[-1], pts[-4], 4.2 * sc * 2.6, DNA_D))
        stub = wave_pts(x - w / 2, y, w * .12, 9 * sc, 2.5 * .12)
        c = f'<path d="{poly(stub)}" fill="none" stroke="{DNA_D}" stroke-width="{4.2*sc}" stroke-linecap="round"/>'
        return a + b + c
    if kind == "dsRNA":
        return strand(x, y, w, RNA_L, -1, 9 * sc, 2.5, 3.6 * sc, math.pi) + strand(x, y, w, RNA_D, 1, 9 * sc, 2.5, 4.2 * sc)
    if kind == "ssDNA+":
        return strand(x, y, w * .9, DNA_D, 1, 9 * sc, 1.5, 4.2 * sc)
    if kind == "ssDNA-":
        return strand(x, y, w * .9, DNA_L, -1, 9 * sc, 1.5, 4.2 * sc)
    if kind == "ssRNA+":
        return strand(x, y, w * .9, RNA_D, 1, 9 * sc, 1.5, 4.2 * sc)
    if kind == "ssRNA-":
        return strand(x, y, w * .9, RNA_L, -1, 9 * sc, 1.5, 4.2 * sc)
    if kind == "mRNA":      # the dotted yellow box the figures put round every mRNA
        bw, bh = 92 * sc, 56 * sc
        return (f'<rect x="{x-bw/2:.1f}" y="{y-bh/2:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="#fdfccc" stroke="#222" '
                f'stroke-width="1.4" stroke-dasharray="2 2.4"/>' + strand(x, y - 8 * sc, w * .9, RNA_D, 1, 8 * sc, 1.5, 4 * sc)
                + text(x, y + 20 * sc, "mRNA", 13 * sc))
    if kind == "proteins":  # a folded chain, light blue with a darker edge
        d = ("M-14 16 C-22 4 -20 -14 -10 -18 C-2 -21 0 -8 -6 0 C-12 8 -2 20 8 14 C18 8 20 -6 12 -14 "
             "C4 -22 -8 -16 -2 -6 C4 4 18 4 20 12 C22 20 10 24 2 20")
        t = f'transform="translate({x:.1f} {y:.1f}) scale({sc*1.15:.3f})"'
        return (f'<g {t}><path d="{d}" fill="none" stroke="#5f8fb4" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="#c4e0f0" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.4" stroke-linecap="round" transform="translate(-1 -1)"/></g>')
    raise ValueError(kind)


def virion(kind, x, y, r=34):
    """A stylised virus particle for each group's example, after the pictures in the course figures."""
    o = []
    def spikes(n, r0, r1, col, knob, kr, w=2.2, rot=0):
        for i in range(n):
            a = rot + 2 * math.pi * i / n
            x0, y0, x1, y1 = x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a)
            o.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
            if knob:
                o.append(f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{kr}" fill="{knob}"/>')
    def hexagon(rr, fill, stroke, sw=1.6, rot=0):
        pts = [(x + rr * math.cos(rot + math.pi / 3 * i), y + rr * math.sin(rot + math.pi / 3 * i)) for i in range(6)]
        o.append(f'<path d="{poly(pts)} Z" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
        return pts
    if kind == "herpes":
        spikes(18, r * .78, r * 1.08, "#6f8f84", "#8fb5a6", 2.6)
        o.append(f'<circle cx="{x}" cy="{y}" r="{r*.8:.1f}" fill="#f2cdb8" stroke="#a7745d" stroke-width="2"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="{r*.68:.1f}" fill="none" stroke="#8a5aa0" stroke-width="2.4" stroke-dasharray="1.5 3"/>')
        hexagon(r * .52, "#f6d3d6", "#222", 2)
        pts = wave_pts(x - r * .34, y - 5, r * .68, 3, 3)
        o.append(f'<path d="{poly(pts)}" fill="none" stroke="#2aa4d8" stroke-width="2"/>')
        pts = wave_pts(x - r * .34, y + 5, r * .68, 3, 3)
        o.append(f'<path d="{poly(pts)}" fill="none" stroke="#2aa4d8" stroke-width="2"/>')
    elif kind == "parvo":
        pts = hexagon(r * .95, "#8cc63f", "#2d5a10", 2, math.pi / 6)
        inner = [(x + r * .48 * math.cos(math.pi / 6 + math.pi / 3 * i + math.pi / 6), y + r * .48 * math.sin(math.pi / 6 + math.pi / 3 * i + math.pi / 6)) for i in range(6)]
        o.append(f'<path d="{poly(inner)} Z" fill="#a6d955" stroke="#2d5a10" stroke-width="1.2"/>')
        for i in range(6):
            o.append(f'<line x1="{inner[i][0]:.1f}" y1="{inner[i][1]:.1f}" x2="{pts[i][0]:.1f}" y2="{pts[i][1]:.1f}" stroke="#2d5a10" stroke-width="1.1"/>')
            o.append(f'<line x1="{inner[i][0]:.1f}" y1="{inner[i][1]:.1f}" x2="{pts[(i+1)%6][0]:.1f}" y2="{pts[(i+1)%6][1]:.1f}" stroke="#2d5a10" stroke-width="1.1"/>')
            o.append(f'<line x1="{inner[i][0]:.1f}" y1="{inner[i][1]:.1f}" x2="{x}" y2="{y}" stroke="#2d5a10" stroke-width=".9" stroke-opacity=".6"/>')
    elif kind == "hbv":
        spikes(22, r * .82, r * 1.02, "#c9842c", "#d9532b", 2.4)
        o.append(f'<circle cx="{x}" cy="{y}" r="{r*.84:.1f}" fill="#f0c35a" stroke="#b07c22" stroke-width="1.6"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="{r*.64:.1f}" fill="#9ed6cf"/>')
        for i in range(16):
            a = 2 * math.pi * i / 16
            o.append(f'<circle cx="{x + r*.5*math.cos(a):.1f}" cy="{y + r*.5*math.sin(a):.1f}" r="{r*.085:.1f}" fill="#c2305f"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="{r*.36:.1f}" fill="#fbe7c4"/>')
        o.append(f'<path d="M{x-r*.2:.1f} {y:.1f} q{r*.1:.1f} {-r*.25:.1f} {r*.22:.1f} 0 t{r*.2:.1f} 0" fill="none" stroke="#7a5a2a" stroke-width="1.2"/>')
    elif kind == "rota":
        spikes(16, r * .78, r * 1.06, "#c4301c", "#e04a2c", 3.2, 3.4)
        o.append(f'<circle cx="{x}" cy="{y}" r="{r*.82:.1f}" fill="#f0a72a" stroke="#b46d10" stroke-width="1.6"/>')
        for i in range(14):
            a, rr = 2.4 * i, r * .62 * math.sqrt((i + .5) / 14)
            o.append(f'<circle cx="{x + rr*math.cos(a):.1f}" cy="{y + rr*math.sin(a):.1f}" r="2.2" fill="#2aa84a"/>')
        o.append(f'<circle cx="{x - r*.25:.1f}" cy="{y - r*.28:.1f}" r="{r*.22:.1f}" fill="#fff" fill-opacity=".25"/>')
    elif kind == "noro":
        for i in range(12):
            a = 2 * math.pi * i / 12
            cx, cy = x + r * .86 * math.cos(a), y + r * .86 * math.sin(a)
            o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*.2:.1f}" fill="#8cc63f" stroke="#3f7a16" stroke-width="1.2"/>')
        hexagon(r * .78, "#c79560", "#7a5230", 1.6)
        pts = wave_pts(x - r * .38, y, r * .76, r * .3, 3.5)
        o.append(f'<path d="{poly(pts)}" fill="none" stroke="#5c7a2a" stroke-width="1.4"/>')
    elif kind == "rabies":
        w, h = r * 1.05, r * 1.9
        d = (f"M{x-w/2:.1f} {y+h/2:.1f} L{x-w/2:.1f} {y-h/6:.1f} Q{x-w/2:.1f} {y-h/2:.1f} {x:.1f} {y-h/2:.1f} "
             f"Q{x+w/2:.1f} {y-h/2:.1f} {x+w/2:.1f} {y-h/6:.1f} L{x+w/2:.1f} {y+h/2:.1f} Z")
        for i in range(22):
            t = i / 21
            if t < .5:
                px, py, nx = x - w / 2, y + h / 2 - t * 2 * (h * .66), -1
            else:
                px, py, nx = x + w / 2, y + h / 2 - (t - .5) * 2 * (h * .66), 1
            o.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + nx*5:.1f}" y2="{py - 1:.1f}" stroke="#2f7a60" stroke-width="1.6"/>')
        for i in range(7):
            a = math.pi + math.pi * i / 6
            o.append(f'<line x1="{x + w/2*.9*math.cos(a):.1f}" y1="{y - h/6 + h/3*.95*math.sin(a):.1f}" x2="{x + (w/2+5)*math.cos(a):.1f}" '
                     f'y2="{y - h/6 + (h/3+5)*math.sin(a):.1f}" stroke="#2f7a60" stroke-width="1.6"/>')
        o.append(f'<path d="{d}" fill="#6dbb9a" stroke="#2f7a60" stroke-width="1.8"/>')
        for i in range(5):
            yy = y - h * .25 + i * h * .15
            o.append(f'<path d="M{x-w*.3:.1f} {yy:.1f} q{w*.15:.1f} -4 {w*.3:.1f} 0 t{w*.3:.1f} 0" fill="none" stroke="#2f7a60" stroke-width="1.3" stroke-opacity=".7"/>')
    elif kind == "hiv":
        spikes(14, r * .8, r * .98, "#1f7a99", "#3a9cc0", 3.4)
        o.append(f'<circle cx="{x}" cy="{y}" r="{r*.84:.1f}" fill="#d6418a" stroke="#8e1f56" stroke-width="1.6"/>')
        for i in range(9):
            a, rr = 2.4 * i + .5, r * .55 * math.sqrt((i + .5) / 9)
            o.append(f'<circle cx="{x + rr*math.cos(a):.1f}" cy="{y + rr*math.sin(a):.1f}" r="3" fill="#2f8fb0" stroke="#1d5f78" stroke-width=".8"/>')
        o.append(f'<circle cx="{x - r*.25:.1f}" cy="{y - r*.28:.1f}" r="{r*.2:.1f}" fill="#fff" fill-opacity=".22"/>')
    else:
        raise ValueError(kind)
    return "".join(o)


def arrow(p0, p1, s, color=LAV, width=6.5, trim0=0, trim1=0, dotted=False, u=None, flow=True, hs=None):
    """A process arrow that draws itself on step `s`. Thick lavender with a solid head, or thin and dotted."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    a = (p0[0] + ux * trim0, p0[1] + uy * trim0)
    b = (p1[0] - ux * trim1, p1[1] - uy * trim1)
    hs = hs or (width * 2.3 if not dotted else 9)
    shaft_end = (b[0] - ux * hs * .7, b[1] - uy * hs * .7)
    dpath = f"M{a[0]:.1f} {a[1]:.1f} L{shaft_end[0]:.1f} {shaft_end[1]:.1f}"
    if dotted:
        sh = (f'<path d="{dpath}" pathLength="1" class="dr dot" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>')
        hd = head(b, a, hs, color)
        return f'<g{attrs(s, u, "ar")}>{sh}<g class="hd">{hd}</g></g>'
    sh = f'<path d="{dpath}" pathLength="1" class="dr" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="butt"/>'
    fl = (f'<path d="{dpath}" pathLength="1" class="fl" fill="none" stroke="#fff" stroke-width="{width*.42:.1f}" stroke-linecap="round"/>'
          if flow else "")
    hd = head(b, a, hs, color)
    return f'<g{attrs(s, u, "ar")}>{sh}{fl}<g class="hd">{hd}</g></g>'


def node(s, inner, u=None, cls="pop", go=None):
    g = f' data-go="{go}"' if go is not None else ""
    return f'<g{attrs(s, u, cls)}{g}>{inner}</g>'


def svg(vb_w, vb_h, body, cls, label):
    return (f'<svg class="{cls}" viewBox="0 0 {vb_w} {vb_h}" role="img" aria-label="{esc(label)}" '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')


# ----------------------------------------------------------------------------------------------------- the stepper
CSS = r"""
.P { --ink:#13243f; --muted:#5b6474; --rule:#dfe3ea; --navy:#003366; --sky:#e6f2ff; max-width:MAXWpx; margin:22px auto; padding:12px 14px 14px;
  background:#fff; border:1px solid var(--rule); border-radius:12px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif;
  color:var(--ink); clear:both; box-shadow:0 1px 3px rgba(16,36,70,.06); }
.P * { box-sizing:border-box; }
.P .P-head { display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px; margin:0 0 8px; }
.P .P-title { font-weight:800; font-size:1.02rem; line-height:1.3; margin:0; flex:1 1 14em; color:var(--navy); }
.P button { font:inherit; font-size:.9rem; font-weight:700; min-height:40px; padding:6px 14px; border-radius:8px; cursor:pointer;
  border:1px solid #c5d2e4; background:#fff; color:var(--navy); -webkit-tap-highlight-color:transparent; line-height:1.15; }
.P button:focus { outline:none; }
.P button:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.P button:disabled { opacity:.42; cursor:default; }
.P .P-scen { display:flex; gap:6px; }
.P .P-scen button.on { background:var(--navy); border-color:var(--navy); color:#fff; }
.P .P-stage { position:relative; border:1px solid var(--rule); border-radius:9px; background:#fbfcfe; overflow:hidden; }
.P svg { display:block; width:100%; height:auto; font-family:"Red Hat Display", system-ui, sans-serif; }
.P .P-t { display:none; }
.P .P-sc[hidden] { display:none; }
.P .P-chips { display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 0; padding:0; list-style:none; }
.P .P-chips li { margin:0; padding:0; font-size:inherit; line-height:inherit; }
.P .P-chips button { font-size:.8rem; min-height:32px; padding:3px 11px; border-radius:999px; color:var(--muted); border-color:var(--rule); background:#f6f8fb; }
.P .P-chips button.done { color:var(--ink); background:#eef4fb; border-color:#cfdcee; }
.P .P-chips button.cur { color:#fff; background:var(--navy); border-color:var(--navy); }
.P .P-ctl { display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin:10px 0 0; }
.P .P-ctl .pri { background:var(--navy); border-color:var(--navy); color:#fff; min-width:6.4em; }
.P .P-n { margin-left:auto; font-size:.82rem; font-weight:700; color:var(--muted); font-variant-numeric:tabular-nums; }
.P .P-bar { display:none; gap:4px; margin:8px 0 0; }
.P .P-bar i { flex:1; height:5px; border-radius:3px; background:#dde4ee; }
.P .P-bar i.done { background:#9db6d6; } .P .P-bar i.cur { background:var(--navy); }
.P .P-say { display:grid; margin:10px 0 0; padding:9px 13px; border-left:4px solid var(--navy); background:var(--sky); border-radius:0 9px 9px 0; }
.P .P-say p { grid-area:1 / 1; margin:0; font-size:.97rem; line-height:1.45; color:var(--ink); visibility:hidden; }
.P .P-say p.cur { visibility:visible; }
.P .P-say b { font-weight:800; color:var(--navy); }
.P:not(.js) .P-ctl, .P:not(.js) .P-chips, .P:not(.js) .P-say, .P:not(.js) .P-scen, .P:not(.js) .P-bar { display:none; }
.P.noimg:not(.js) .P-sc:not(:first-child) { display:none; }
.P.hasimg:not(.js) .P-stage svg { display:none; }
/* drawing: things arrive on their step */
.P.js [data-s] { opacity:0; transition:opacity .45s ease; }
.P.js [data-s].on { opacity:1; }
.P.js .pop { transform:scale(.55); transform-box:fill-box; transform-origin:center; transition:opacity .4s ease, transform .6s cubic-bezier(.3,1.45,.5,1); }
.P.js .pop.on { transform:scale(1); }
.P.js .ar { opacity:1; }
.P.js .ar .dr { stroke-dasharray:1 1; stroke-dashoffset:1; transition:stroke-dashoffset .8s ease; }
.P.js .ar.on .dr { stroke-dashoffset:0; }
.P.js .ar .dr.dot { stroke-dasharray:.012 .02; stroke-dashoffset:0; opacity:0; transition:opacity .6s ease; }
.P.js .ar.on .dr.dot { opacity:1; }
.P.js .ar .hd { opacity:0; transition:opacity .25s ease; }
.P.js .ar.on .hd { opacity:1; transition-delay:.62s; }
.P .ar .fl { stroke-dasharray:0 .07; opacity:0; }
.P.js .ar.now .fl { opacity:.9; animation:P-flow 1.1s linear infinite; }
@keyframes P-flow { to { stroke-dashoffset:-.07; } }
.P.js .halo { opacity:0; }
.P.js .now .halo { opacity:1; animation:P-pulse 1.6s ease-in-out infinite; transform-box:fill-box; transform-origin:center; }
@keyframes P-pulse { 50% { transform:scale(1.12); opacity:.45; } }
.P.js .dim { transition:opacity .45s ease; }
.P.js .dim.faded { opacity:.28; }
.P [data-go] { cursor:pointer; }
@media (max-width:640px) {
  .P { padding:10px 10px 12px; }
  .P .P-w { display:none; } .P .P-t { display:block; }
  .P button { min-height:44px; }
  .P .P-scen { width:100%; } .P .P-scen button { flex:1; }
  .P .P-ctl > button { flex:1; }
  .P .P-n { flex-basis:100%; order:-1; margin:0; }
  .P.chipsm .P-chips button { min-height:44px; min-width:44px; }
  .P:not(.chipsm) .P-chips { display:none; }
  .P:not(.chipsm) .P-bar { display:flex; }
  .P .P-say p { font-size:.93rem; }
}
@media (prefers-reduced-motion: reduce) {
  .P.js .ar.now .fl, .P.js .now .halo { opacity:0; }
  .P *, .P.js .pop, .P.js .ar .dr, .P.js [data-s] { transition:none !important; animation:none !important; }
}
"""

JS = r"""
(function () {
  var root = document.getElementById('P'); if (!root) return;
  root.classList.add('js');
  var D = JSON.parse(root.querySelector('.P-data').textContent);
  var scenes = root.querySelectorAll('.P-sc'), says = root.querySelectorAll('.P-say p');
  var chipsEl = root.querySelector('.P-chips'), barEl = root.querySelector('.P-bar'), nEl = root.querySelector('.P-n');
  var playB = root.querySelector('.P-play'), backB = root.querySelector('.P-back'), nextB = root.querySelector('.P-next');
  var scenBtns = root.querySelectorAll('.P-scen button');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var sc = 0, k = 0, playing = false, timer = 0, seen = false, started = false;
  function n() { return D.steps[sc].length; }
  function hold() { var t = D.steps[sc][k][1].replace(/<[^>]*>/g, ''); return (D.hold || 2600) + 34 * t.length; }
  function render() {
    scenes.forEach(function (el, i) { el.hidden = i !== sc; });
    scenBtns.forEach(function (b, i) { b.classList.toggle('on', i === sc); b.setAttribute('aria-pressed', i === sc ? 'true' : 'false'); });
    scenes[sc].querySelectorAll('[data-s]').forEach(function (el) {
      var s = +el.getAttribute('data-s'), u = el.hasAttribute('data-u') ? +el.getAttribute('data-u') : 1e9;
      var on = s <= k && k < u; el.classList.toggle('on', on); el.classList.toggle('now', on && s === k);
    });
    scenes[sc].querySelectorAll('[data-cur]').forEach(function (el) { el.classList.toggle('now', +el.getAttribute('data-cur') === k); });
    scenes[sc].querySelectorAll('[data-hi]').forEach(function (el) {
      var l = el.getAttribute('data-hi').split(' ').map(Number); el.classList.toggle('faded', l.indexOf(k) < 0);
    });
    says.forEach(function (p) { p.classList.toggle('cur', +p.getAttribute('data-sc') === sc && +p.getAttribute('data-k') === k); });
    var names = D.steps[sc];
    chipsEl.innerHTML = ''; barEl.innerHTML = '';
    names.forEach(function (st, i) {
      var li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.textContent = st[0];
      b.className = i === k ? 'cur' : i < k ? 'done' : ''; if (i === k) b.setAttribute('aria-current', 'step');
      b.addEventListener('click', function () { stop(); k = i; render(); });
      li.appendChild(b); chipsEl.appendChild(li);
      var dot = document.createElement('i'); dot.className = i === k ? 'cur' : i < k ? 'done' : ''; barEl.appendChild(dot);
    });
    nEl.textContent = 'Step ' + (k + 1) + ' of ' + n();
    backB.disabled = k === 0; nextB.disabled = k >= n() - 1;
    playB.textContent = playing ? 'Pause' : k >= n() - 1 ? 'Replay' : 'Play';
  }
  function tick() { timer = 0; if (!playing) return; if (!seen) { timer = setTimeout(tick, 400); return; }
    if (k < n() - 1) { k++; render(); if (k < n() - 1) timer = setTimeout(tick, hold()); else { playing = false; render(); } } else { playing = false; render(); } }
  function stop() { playing = false; if (timer) clearTimeout(timer); timer = 0; }
  function play() { stop(); started = true; if (k >= n() - 1) k = 0; playing = true; render(); timer = setTimeout(tick, hold()); }
  playB.addEventListener('click', function () { if (playing) { stop(); render(); } else play(); });
  backB.addEventListener('click', function () { stop(); if (k > 0) k--; started = true; render(); });
  nextB.addEventListener('click', function () { stop(); if (k < n() - 1) k++; started = true; render(); });
  scenBtns.forEach(function (b, i) { b.addEventListener('click', function () { var was = playing; stop(); sc = i; k = 0; render(); if (was && !reduce) play(); }); });
  root.querySelectorAll('[data-go]').forEach(function (el) {
    el.addEventListener('click', function () { stop(); started = true; k = +el.getAttribute('data-go'); render(); });
  });
  if (reduce) { k = n() - 1; started = true; }
  render();
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    seen = es[0].isIntersecting; if (seen && !started && !reduce) play();
  }, { threshold: .35 }).observe(root);
  else seen = true;
})();
"""


def check_caption(s):
    plain = re.sub(r"<[^>]+>", "", s)
    assert len(plain) <= 200, (len(plain), plain)
    low = plain.lower()
    for bad in ("the slides", "the transcript", "the lecture", "the recording", "on the board", "his slide"):
        assert bad not in low, (bad, plain)
    return s


def block(prefix, title, scenes, img=None, maxw=900, chips_on_phone=False, hold=2600, aria=""):
    """scenes: list of dicts {name, wide, tall, steps: [(chip, caption), ...]}; wide/tall are SVG bodies already
    wrapped by svg()."""
    P = prefix
    data = {"steps": [[[c, t] for c, t in s["steps"]] for s in scenes], "hold": hold}
    for s in scenes:
        for c, t in s["steps"]:
            check_caption(t)
    css = CSS.replace("MAXW", str(maxw)).replace(".P", "." + P).replace("P-", P + "-")
    js = JS.replace("'P'", "'" + P + "'").replace(".P-", "." + P + "-")
    scen = ""
    if len(scenes) > 1:
        scen = (f'<div class="{P}-scen" role="group" aria-label="Choose a case">'
                + "".join(f'<button type="button">{esc(s["name"])}</button>' for s in scenes) + "</div>")
    fix = lambda v: v.replace('class="P-w"', f'class="{P}-w"').replace('class="P-t"', f'class="{P}-t"')
    stage = "".join(f'<div class="{P}-sc">{fix(s["wide"])}{fix(s["tall"])}</div>' for s in scenes)
    says = "".join(f'<p data-sc="{i}" data-k="{j}"><b>{esc(c)}.</b> {t}</p>'
                   for i, s in enumerate(scenes) for j, (c, t) in enumerate(s["steps"]))
    cls = f'{P} {"hasimg" if img else "noimg"}{" chipsm" if chips_on_phone else ""}'
    nos = f"<noscript>{img}</noscript>" if img else ""
    return (f'<div class="{cls}" id="{P}">\n<style>{css}</style>\n'
            f'<div class="{P}-head"><p class="{P}-title">{esc(title)}</p>{scen}</div>\n'
            f'<div class="{P}-stage">{stage}{nos}</div>\n'
            f'<ul class="{P}-chips" aria-label="Steps"></ul><div class="{P}-bar" aria-hidden="true"></div>\n'
            f'<div class="{P}-ctl"><button type="button" class="{P}-play pri">Play</button>'
            f'<button type="button" class="{P}-back">&#9664; Back</button><button type="button" class="{P}-next">Next &#9654;</button>'
            f'<span class="{P}-n" aria-live="polite"></span></div>\n'
            f'<div class="{P}-say" aria-live="polite">{says}</div>\n'
            f'<script type="application/json" class="{P}-data">{json.dumps(data)}</script>\n'
            f'<script>{js}</script>\n</div>')


# ----------------------------------------------------------------------------------------------------- page edits
def apply(src, edits):
    """edits: ("img", key, block) replaces the one <img> whose tag contains `key`, keeping it inside the block's
    <noscript>; ("after", anchor, block) inserts the block after the first occurrence of `anchor`. Asserts the
    reverse operation gives `src` back byte for byte."""
    out = src
    undo = []
    for kind, key, blk in edits:
        if kind == "img":
            assert out.count(key) == 1, key
            i = out.index(key)
            s = out.rindex("<img", 0, i)
            e = out.index(">", i) + 1
            tag = out[s:e]
            b = blk(tag)
            assert f"<noscript>{tag}</noscript>" in b
            out = out[:s] + b + out[e:]
            undo.append((b, tag))
        else:
            assert out.count(key) == 1, key
            i = out.index(key) + len(key)
            b = "\n\n" + blk
            out = out[:i] + b + out[i:]
            undo.append((b, ""))
    back = out
    for b, orig in undo:
        assert back.count(b) == 1
        back = back.replace(b, orig)
    assert back == src, "removing the figures does not give the source back"
    return out
