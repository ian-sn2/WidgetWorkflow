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
        pts = wave_pts(x - w / 2 + w * .42, y, w * .58, 9 * sc, 2.5 * .58, phase=2 * math.pi * 2.5 * .42)
        b = (f'<path d="{poly(pts[:-2])}" fill="none" stroke="{DNA_D}" stroke-width="{4.2*sc}" stroke-linecap="round"/>'
             + head(pts[-1], pts[-4], 4.2 * sc * 2.6, DNA_D))
        stub = wave_pts(x - w / 2, y, w * .1, 9 * sc, 2.5 * .1)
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
.P .P-chips button, .P .P-bar i, .P .P-scen button { transition:background-color .35s ease, color .35s ease, border-color .35s ease, opacity .3s ease; }
.P button:disabled { transition:opacity .3s ease; }
.P.js .P-sc:not([hidden]) { animation:P-in .45s ease; }
@keyframes P-in { from { opacity:0; } }
.P .P-chips button.done { color:var(--ink); background:#eef4fb; border-color:#cfdcee; }
.P .P-chips button.cur { color:#fff; background:var(--navy); border-color:var(--navy); }
.P .P-ctl { display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin:10px 0 0; }
.P .P-ctl .pri { background:var(--navy); border-color:var(--navy); color:#fff; min-width:6.4em; }
.P .P-n { margin-left:auto; font-size:.82rem; font-weight:700; color:var(--muted); font-variant-numeric:tabular-nums; }
.P .P-bar { display:none; gap:4px; margin:8px 0 0; }
.P .P-bar i { flex:1; height:5px; border-radius:3px; background:#dde4ee; }
.P .P-bar i.done { background:#9db6d6; } .P .P-bar i.cur { background:var(--navy); }
.P .P-say { display:grid; margin:10px 0 0; padding:9px 13px; border-left:4px solid var(--navy); background:var(--sky); border-radius:0 9px 9px 0; }
.P .P-say p { grid-area:1 / 1; margin:0; font-size:.97rem; line-height:1.45; color:var(--ink); visibility:hidden; opacity:0;
  transition:opacity .3s ease, visibility 0s linear .3s; }
.P .P-say p.cur { visibility:visible; opacity:1; transition:opacity .35s ease .12s, visibility 0s; }
.P .P-say b { font-weight:800; color:var(--navy); }
.P:not(.js) .P-ctl, .P:not(.js) .P-chips, .P:not(.js) .P-say, .P:not(.js) .P-scen, .P:not(.js) .P-bar { display:none; }
.P.noimg:not(.js) .P-sc:not(:first-child) { display:none; }
.P.hasimg:not(.js) .P-stage svg { display:none; }
/* drawing: things arrive on their step */
.P.js [data-s] { opacity:0; transition:opacity .45s ease; }
.P.js [data-s].on { opacity:1; }
.P.js .pop { transform:scale(.8); transform-box:fill-box; transform-origin:center; transition:opacity .35s ease, transform 0s linear .35s; }
.P.js .pop.on { transform:scale(1); transition:opacity .4s ease, transform .55s cubic-bezier(.3,1.25,.5,1); }
.P.js .ar { opacity:1; }
.P.js .ar .dr { stroke-dasharray:1 1; stroke-dashoffset:1; transition:stroke-dashoffset .8s ease; }
.P.js .ar.on .dr { stroke-dashoffset:0; }
.P.js .ar .dr.dot { stroke-dasharray:.012 .02; stroke-dashoffset:0; opacity:0; transition:opacity .6s ease; }
.P.js .ar.on .dr.dot { opacity:1; }
.P.js .ar .hd { opacity:0; transition:opacity .25s ease; }
.P.js .ar.on .hd { opacity:1; transition-delay:.62s; }
.P .ar .fl { stroke-dasharray:0 .07; opacity:0; transition:opacity .35s ease; }
.P.js .ar.now .fl { opacity:.9; animation:P-flow 1.1s linear infinite; }
@keyframes P-flow { to { stroke-dashoffset:-.07; } }
.P.js .halo { opacity:0; transition:opacity .4s ease; }
.P.js .now .halo { opacity:1; animation:P-pulse 1.6s ease-in-out infinite; transform-box:fill-box; transform-origin:center; }
@keyframes P-pulse { 50% { transform:scale(1.12); opacity:.45; } }
.P.js .dim, .P.js [data-hi] { transition:opacity .45s ease; }
.P.js .dim.faded, .P.js [data-hi].faded { opacity:.28; }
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
  var sc = 0, k = 0, playing = false, timer = 0, seen = false, started = false, built = -1;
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
    if (built !== sc) {   // chips are built once per scene, then only their classes change, so they can fade
      built = sc; chipsEl.innerHTML = ''; barEl.innerHTML = '';
      names.forEach(function (st, i) {
        var li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.textContent = st[0];
        b.addEventListener('click', function () { stop(); started = true; k = i; render(); });
        li.appendChild(b); chipsEl.appendChild(li); barEl.appendChild(document.createElement('i'));
      });
    }
    chipsEl.querySelectorAll('button').forEach(function (b, i) {
      b.className = i === k ? 'cur' : i < k ? 'done' : '';
      if (i === k) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
    });
    barEl.querySelectorAll('i').forEach(function (d, i) { d.className = i === k ? 'cur' : i < k ? 'done' : ''; });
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
def fix(text, fixes):
    """Round 2 prose fixes: [(old, new, count)], each old string asserted to occur exactly `count` times."""
    for old, new, n in fixes:
        assert text.count(old) == n, f"prose fix matched {text.count(old)} times, not {n}: {old!r}"
        text = text.replace(old, new)
    return text


def apply(src, edits, fixes=()):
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
    out = fix(out, fixes)
    back = out
    for b, orig in undo:
        assert back.count(b) == 1
        back = back.replace(b, orig)
    assert back == fix(src, fixes), "removing the figures does not give the source (with FIXES) back"
    return out


# ===================================================================================================== bacterial figures
# Shared by MCB2000-A, MCB3020-A and MCB3020B. Every label is a term the pages use; no figure carries a number the
# page does not state.
import random as _random


def _rod(x, y, ang, fill, L=13, Wd=6.5):
    return (f'<rect x="{x - L/2:.1f}" y="{y - Wd/2:.1f}" width="{L}" height="{Wd}" rx="{Wd/2}" fill="{fill}" '
            f'transform="rotate({ang:.0f} {x:.1f} {y:.1f})"/>')


def _flask(L):
    """An Erlenmeyer flask of medium; returns (svg, sampler) where sampler(n, seed) gives points in the liquid."""
    if L == "w":
        cx, top, neck, bot, half = 636, 52, 16, 262, 92
        liq = 150
    else:
        cx, top, neck, bot, half = 150, 282, 12, 398, 70
        liq = 330
    nb = top + (bot - top) * .3
    d = (f"M{cx-neck} {top} L{cx-neck} {nb:.0f} L{cx-half} {bot-10} Q{cx-half} {bot} {cx-half+12} {bot} L{cx+half-12} {bot} "
         f"Q{cx+half} {bot} {cx+half} {bot-10} L{cx+neck} {nb:.0f} L{cx+neck} {top} Z")
    # liquid: the flask's shape below the liquid line
    def wx(y):
        if y <= nb:
            return neck
        return neck + (half - neck) * (y - nb) / (bot - 10 - nb)
    lw = wx(liq)
    liquid = (f'<path d="M{cx-lw:.1f} {liq} L{cx-half} {bot-10} Q{cx-half} {bot} {cx-half+12} {bot} L{cx+half-12} {bot} '
              f'Q{cx+half} {bot} {cx+half} {bot-10} L{cx+lw:.1f} {liq} Z" fill="#fbf0c9"/>'
              f'<path d="M{cx-lw:.1f} {liq} L{cx+lw:.1f} {liq}" stroke="#e8cf86" stroke-width="2"/>')
    glass = (f'<path d="{d}" fill="#f4f9fd" stroke="#8aa3bd" stroke-width="2.4" stroke-linejoin="round"/>'
             f'<rect x="{cx-neck-4}" y="{top-6}" width="{2*neck+8}" height="8" rx="2" fill="#d8e3ee" stroke="#8aa3bd" stroke-width="1.6"/>')
    def sample(n, seed):
        r = _random.Random(seed)
        pts, gap, tries = [], 120.0, 0
        while len(pts) < n:
            y = r.uniform(liq + 8, bot - 8)
            x = r.uniform(cx - wx(y) + 8, cx + wx(y) - 8)
            tries += 1
            if tries > 400:              # crowded: let the cells sit a little closer
                gap, tries = gap * .8, 0
            if all((x - a) ** 2 + (y - b) ** 2 > gap for a, b in pts):
                pts.append((x, y))
        return pts
    return glass + liquid, sample


GPLOT = {"w": (70, 470, 50, 250), "t": (46, 286, 40, 226)}


def _gp(L, u, v):
    x0, x1, yt, yb = GPLOT[L]
    return (x0 + (x1 - x0) * u, yb - (yb - yt) * v)


def _gseg(L, pts, s, width=5, color="#111", dash=None):
    d = "M" + " L".join("%.1f %.1f" % _gp(L, u, v) for u, v in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<g data-s="{s}" class="ar"><path class="dr" pathLength="1" d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{da}/></g>')


def _smooth(pts, n=10):
    out = [pts[0]]
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(len(pts) - 1, i + 2)]
        for j in range(1, n + 1):
            t = j / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                  + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in range(2)))
    return out


# phase: (name, u0, u1, band colour, label colour)
PHASES = [("Lag", .0, .2, "#eef2f8", "#3d5a80"), ("Log (exponential)", .2, .53, "#e3f4e6", "#2f7a3c"),
          ("Stationary", .53, .78, "#fcf3dc", "#9a6a00"), ("Death", .78, 1.0, "#fbe6e6", "#b0302a")]
CURVE = [(.02, .16), (.12, .165), (.2, .19), (.24, .25), (.5, .76), (.54, .8), (.6, .815), (.72, .815), (.78, .79),
         (.82, .74), (.98, .5)]


def growth_svg(L, ylab):
    o = []
    x0, x1, yt, yb = GPLOT[L]
    small = L == "t"
    fs = 11.5 if small else 12.5
    for i, (name, u0, u1, band, col) in enumerate(PHASES):
        s = [0, 1, 3, 4][i]          # the generation-time step (2) adds no new phase
        bx0, _ = _gp(L, u0, 0); bx1, _ = _gp(L, u1, 0)
        o.append(f'<g data-s="{s}"><rect x="{bx0:.1f}" y="{yt}" width="{bx1-bx0:.1f}" height="{yb-yt}" fill="{band}"/>'
                 + (text((bx0 + bx1) / 2, yt + 16, name if not (small and i == 1) else ["Log", "(exponential)"], fs, 900, col)
                    if True else "") + "</g>")
    o.append(f'<path d="M{x0} {yt-6} L{x0} {yb} L{x1+6} {yb}" fill="none" stroke="#111" stroke-width="2"/>')
    ylx = x0 - 14
    o.append(text(ylx, (yt + yb) / 2, ylab, fs, 800, INK).replace("<text ", f'<text transform="rotate(-90 {ylx} {(yt+yb)/2})" '))
    o.append(text(x1 + 4, yb + 20, "Time", 13, 800, INK, "end"))
    pts = _smooth(CURVE, 8)
    cuts = [0, .2, .53, .78, 1.01]
    for i in range(4):
        seg = [p for p in pts if cuts[i] - .001 <= p[0] <= cuts[i + 1] + .02]
        if i:
            prev = [p for p in pts if p[0] <= cuts[i]][-1]
            seg = [prev] + seg
        o.append(_gseg(L, seg, [0, 1, 3, 4][i], 4.6))
    # generation time: equal steps in time, each one a doubling
    stair = []
    u = .27
    for j in range(3):
        a = _gp(L, u, .25 + (u - .24) / (.5 - .24) * .51)
        u2 = u + .065
        b = _gp(L, u2, .25 + (u2 - .24) / (.5 - .24) * .51)
        stair.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="#c0262d" '
                     f'stroke-width="2" stroke-dasharray="4 3"/>')
        if j == 0:
            stair.append(text((a[0] + b[0]) / 2, a[1] + 15, "GT", fs, 900, "#c0262d"))
            stair.append(text(b[0] + 5, (a[1] + b[1]) / 2 + 4, "doubles", fs - 1, 800, "#c0262d", "start"))
        u = u2
    o.append(f'<g data-s="2" class="pop">{"".join(stair)}</g>')
    # the culture itself
    fl, sample = _flask(L)
    if L == "w":
        o.append(text(636, 34, "In the culture", 12.5, 800, INK))
    else:
        o.append(text(150, 266, "In the culture", 12, 800, INK))
    o.append(fl)
    sets = [(0, 1, 6, 0, 0), (1, 3, 18, 0, 0), (3, 4, 34, 9, 8), (4, 9, 34, 26, 8)]
    for k, (s, u_, n, dead, waste) in enumerate(sets):
        pts_ = sample(n + waste, 11 + k)
        r = _random.Random(5 + k)
        g = ""
        for j, (x, y) in enumerate(pts_[:n]):
            g += _rod(x, y, r.uniform(0, 180), "#b6bcc6" if j < dead else "#3f86c9", 14 if k else 11, 6.5 if k else 6)
        for x, y in pts_[n:]:
            g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#a0742c" fill-opacity=".75"/>'
        uu = f' data-u="{u_}"' if u_ < 9 else ""
        o.append(f'<g data-s="{s}"{uu}>{g}</g>')
    # key
    if L == "w":
        ky = 286
        o.append(f'<g data-s="3">{_rod(560, ky-4, 0, "#3f86c9")}{text(572, ky, "living", 11, 700, INK, "start")}'
                 f'{_rod(624, ky-4, 0, "#b6bcc6")}{text(636, ky, "dead", 11, 700, INK, "start")}'
                 f'<circle cx="684" cy="{ky-4}" r="3" fill="#a0742c"/>{text(692, ky, "waste", 11, 700, INK, "start")}</g>')
        W, Hh = 760, 296
    else:
        ky = 414
        o.append(f'<g data-s="3">{_rod(78, ky-4, 0, "#3f86c9")}{text(90, ky, "living", 11, 700, INK, "start")}'
                 f'{_rod(140, ky-4, 0, "#b6bcc6")}{text(152, ky, "dead", 11, 700, INK, "start")}'
                 f'<circle cx="198" cy="{ky-4}" r="3" fill="#a0742c"/>{text(206, ky, "waste", 11, 700, INK, "start")}</g>')
        W, Hh = 300, 422
    return svg(W, Hh, "".join(o), "P-" + L, "Bacterial growth curve in a batch culture: lag, log (exponential), stationary and death phases")


GROWTH_STEPS = [
    ("Lag", "The cells are adjusting to the fresh medium and building the enzymes they need, so their number barely changes yet."),
    ("Log", "Now every cell divides at the top speed it can manage. Steady doubling at a fixed pace plots as a straight line on a log scale."),
    ("Generation time", "Along that line, every equal step in time is one generation (GT) and one doubling. That steady pace is why GT is measured here."),
    ("Stationary", "Nutrients run short and waste builds up. Cells still divide, but as many die, so the count holds level."),
    ("Death", "Deaths now outpace divisions, and the number of living cells falls."),
]


def growth_block(prefix, img=None, ylab="Log of number of cells"):
    return block(prefix, "The Bacterial Growth Curve",
                 [{"name": "", "wide": growth_svg("w", ylab), "tall": growth_svg("t", ylab), "steps": GROWTH_STEPS}],
                 img=img, maxw=920)


# ----------------------------------------------------------------------------------------------------- Gram stain
CV, CVI, CLEAR, PINK = "#8a4fc0", "#5b2386", "#f3efe6", "#e36d9b"
REAGENT = [None, ("Crystal violet", CV), ("Iodine", "#9a6b1f"), ("Alcohol", "#cfe7f5"), ("Safranin", "#d9446f")]


def _cellrod(cx, cy, Lr, h, fill):
    r = h / 2
    return f'<rect x="{cx-Lr/2:.1f}" y="{cy-r:.1f}" width="{Lr}" height="{h}" rx="{r}" fill="{fill}"/>'


def gram_svg(L, decol):
    o = []
    if L == "w":
        W, Hh = 760, 300
        cells = [(220, 200, 280, 116, True), (540, 200, 280, 116, False)]
        dx, dy = 380, 22
        fsz, lab_y = 14, 112
    else:
        W, Hh = 300, 330
        cells = [(150, 140, 230, 74, True), (150, 262, 230, 74, False)]
        dx, dy = 272, 18
        fsz, lab_y = 12.5, None
    # slide
    if L == "w":
        o.append('<rect x="40" y="128" width="680" height="148" rx="6" fill="#eef5fb" stroke="#c6d6e6" stroke-width="1.5"/>')
    else:
        o.append('<rect x="14" y="68" width="272" height="250" rx="6" fill="#eef5fb" stroke="#c6d6e6" stroke-width="1.5"/>')
    states = {True: [CLEAR, CV, CVI, CVI, CVI], False: [CLEAR, CV, CVI, CLEAR, PINK]}
    for (cx, cy, Lr, h, pos) in cells:
        wall = 12 if pos else 3.5
        if L == "t":
            wall = 9 if pos else 3
        # stained cytoplasm and wall colour, one layer per state
        for k, col in enumerate(states[pos]):
            last = k + 1 < 5 and states[pos][k + 1] == col
            # draw a state layer that lasts while the colour is unchanged
            if k and states[pos][k - 1] == col:
                continue
            u = next((j for j in range(k + 1, 5) if states[pos][j] != col), None)
            uu = f' data-u="{u}"' if u is not None else ""
            body = (_cellrod(cx, cy, Lr, h, "#fff") + _cellrod(cx, cy, Lr, h, col if col != CLEAR else "#faf7f0")
                    + (f'<rect x="{cx-Lr/2:.1f}" y="{cy-h/2:.1f}" width="{Lr}" height="{h}" rx="{h/2}" fill="none" '
                       f'stroke="{col if col != CLEAR else "#c9c2b4"}" stroke-opacity="{.85 if col != CLEAR else 1}" stroke-width="{wall}"/>'))
            if col != CLEAR:
                rr = _random.Random(int(cx + cy))
                for j in range(26 if L == "w" else 16):
                    px = rr.uniform(cx - Lr / 2 + h * .45, cx + Lr / 2 - h * .45); py = rr.uniform(cy - h * .3, cy + h * .3)
                    if k == 2 or (k >= 2 and col == CVI):
                        body += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.3" fill="#3b0f5c" fill-opacity=".55"/>'
            o.append(f'<g data-s="{k}"{uu}>{body}</g>')
        # membrane just inside the wall (both), outer membrane outside a thin wall (gram-negative)
        ins = wall / 2 + 3
        o.append(f'<rect x="{cx-Lr/2+ins:.1f}" y="{cy-h/2+ins:.1f}" width="{Lr-2*ins:.1f}" height="{h-2*ins:.1f}" rx="{h/2-ins:.1f}" '
                 f'fill="none" stroke="#6b5a45" stroke-width="1.4" stroke-opacity=".7"/>')
        if not pos:
            om = 5
            outer = (f'x="{cx-Lr/2-om:.1f}" y="{cy-h/2-om:.1f}" width="{Lr+2*om:.1f}" height="{h+2*om:.1f}" rx="{h/2+om:.1f}" fill="none" '
                     f'stroke="#6b5a45" stroke-width="2"')
            o.append(f'<g data-s="0" data-u="3"><rect {outer}/></g>')
            o.append(f'<g data-s="3"><rect {outer} stroke-dasharray="3 7" stroke-opacity=".55"/></g>')
        name = "Gram-positive" if pos else "Gram-negative"
        if L == "w":
            o.append(text(cx, cy - h / 2 - 22, name, 15, 900, INK))
            o.append(f'<g data-s="0" data-u="1">' + text(cx, cy + h / 2 + 26 if False else cy + 4,
                     "thick peptidoglycan wall" if pos else "thin wall + outer membrane", 12.5, 800, "#6b5a45") + "</g>")
        else:
            o.append(text(cx, cy - h / 2 - 14, name, 13.5, 900, INK))
            o.append(f'<g data-s="0" data-u="1">' + text(cx, cy + 4, "thick wall" if pos else "thin wall + outer membrane",
                     11.5, 800, "#6b5a45") + "</g>")
        # the colour each ends up, on the last step
        o.append(f'<g data-s="4" class="pop">' + text(cx, cy + 5, "purple" if pos else "pink / red", fsz, 900, "#fff") + "</g>")
    # dropper and the reagent of the step
    for k in range(1, 5):
        nm, col = REAGENT[k]
        if k == 3:
            nm = decol
        dr = (f'<path d="M{dx-9} {dy} L{dx+9} {dy} L{dx+9} {dy+26} L{dx+4} {dy+40} L{dx-4} {dy+40} L{dx-9} {dy+26} Z" fill="#e9eef4" stroke="#6b7383" stroke-width="1.6"/>'
              f'<rect x="{dx-11}" y="{dy-14}" width="22" height="16" rx="6" fill="#2f3b4c"/>'
              f'<path d="M{dx-8} {dy+12} L{dx+8} {dy+12} L{dx+8} {dy+26} L{dx+4} {dy+38} L{dx-4} {dy+38} L{dx-8} {dy+26} Z" fill="{col}"/>')
        drops = "".join(f'<circle class="drop" style="animation-delay:{j*.45:.2f}s" cx="{dx}" cy="{dy+48}" r="4" fill="{col}" stroke="#555" stroke-opacity=".3"/>'
                        for j in range(3))
        if L == "w":
            lab = text(dx + 22, dy + 24, nm, 15, 900, INK, "start")
        else:
            lab = text(dx - 18, dy + 22, nm, 13, 900, INK, "end")
        o.append(f'<g data-s="{k}" data-u="{k+1}">{dr}{drops}{lab}</g>')
    return svg(W, Hh, "".join(o), "P-" + L, "Gram stain: a Gram-positive and a Gram-negative cell through crystal violet, iodine, decolorizer and safranin")


GRAM_CSS = """
.P .drop { opacity:0; }
.P.js .now .drop { animation:P-drip 1.35s ease-in infinite; }
@keyframes P-drip { 0% { opacity:0; transform:translateY(0); } 15% { opacity:1; } 80% { opacity:1; } 100% { opacity:0; transform:translateY(46px); } }
@media (max-width:640px) { @keyframes P-drip { 0% { opacity:0; transform:translateY(0); } 15% { opacity:1; } 100% { opacity:0; transform:translateY(30px); } } }
"""


def gram_steps(decol):
    return [
        ("Smear", "Two kinds of cell on one heat-fixed smear. Unstained they look alike, but a Gram-positive wall is thick peptidoglycan, and a Gram-negative wall is thin, inside an outer membrane."),
        ("Crystal violet", "The primary stain floods the slide, and both kinds of cell turn purple."),
        ("Iodine", "Iodine locks crystal violet into large dye-iodine complexes inside the cells. Both are still purple."),
        (decol, "The decolorizer dissolves the outer membrane, and the thin wall cannot hold the complexes, so Gram-negative cells lose their color. The thick wall holds it in Gram-positive cells."),
        ("Safranin", "The red counterstain colors the now-clear Gram-negative cells pink to red. Gram-positive cells stay purple."),
    ]


def gram_block(prefix, decol="Alcohol"):
    b = block(prefix, "The Gram Stain, Step by Step",
              [{"name": "", "wide": gram_svg("w", decol), "tall": gram_svg("t", decol), "steps": gram_steps(decol)}],
              maxw=880)
    css = GRAM_CSS.replace(".P", "." + prefix).replace("P-drip", prefix + "-drip")
    return b.replace("</style>", css + "</style>", 1)
