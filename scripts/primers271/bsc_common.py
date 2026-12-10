"""Shared helpers for the Spring '27 (271) primer figures of BSC2010, BSC2011, BUL4310 and GEB3373 (2026-12-10).

Three things live here:

* `Page`: the edit log for one primer. Every change is either an `<img>` swapped for a figure block (the `<img>` kept,
  untouched, inside the block's `<noscript>`), a block inserted after an anchor that occurs once, or the one head
  addition the sd-graph engine needs. `verify()` undoes them in reverse and asserts the source comes back byte for byte.
* `film()`: the canvas player the BSC2010 films use (play/pause, previous and next part, a seek bar marked with the
  parts, autoplay when 35% of it is on screen, the end state under prefers-reduced-motion), in the house's light look.
  Each figure supplies only its steps and a `scene(g)` drawing function; the player draws a wide layout on a desktop
  and a portrait one under 560px, so labels stay readable on a phone.
* `check_caption()`: the 200-character cap and the no-source-mention rule, asserted rather than printed.
"""
import html as H
import json
import re

BANNED = ["the slides", "the transcript", "the lecture", "the recording", "on the board", "his slide", "the file"]


def check_caption(s):
    assert len(s) <= 200, (len(s), s)
    low = s.lower()
    for b in BANNED:
        assert b not in low, (b, s)
    return s


class Page:
    def __init__(self, src):
        self.src = src
        self.t = src
        self.ops = []          # (text now in the page, text it replaced)

    def replace_img(self, needle, make):
        t = self.t
        assert t.count(needle) == 1, ("image not found once", needle)
        i = t.index(needle)
        s = t.rindex("<img", 0, i)
        e = t.index(">", i) + 1
        img = t[s:e]
        block = make(img)
        assert block.count(img) == 1, "the original <img> must sit, unchanged, inside the block"
        self.t = t[:s] + block + t[e:]
        self.ops.append((block, img))

    def insert_after(self, anchor, block):
        t = self.t
        assert t.count(anchor) == 1, ("anchor not found once", anchor[:80])
        i = t.index(anchor) + len(anchor)
        ins = "\n" + block
        self.t = t[:i] + ins + t[i:]
        self.ops.append((ins, ""))

    def add_head(self, text):
        t = self.t
        assert t.count("</head>") == 1
        i = t.index("</head>")
        self.t = t[:i] + text + t[i:]
        self.ops.append((text, ""))

    def fix(self, fixes):
        """Prose fixes [(old, new, count)], applied after the figures go in. Each must match exactly `count`
        times, in the source as in the page, and never inside a figure block."""
        self.fixed = getattr(self, "fixed", self.src)
        self.fixes = getattr(self, "fixes", []) + list(fixes)
        for old, new, n in fixes:
            assert self.t.count(old) == n and self.fixed.count(old) == n, ("prose fix does not match %d time(s)" % n, old)
            assert not any(old in now for now, was in self.ops), ("prose fix would touch a figure", old)
            self.t = self.t.replace(old, new)
            self.fixed = self.fixed.replace(old, new)

    def verify(self):
        r = self.t
        for now, was in reversed(self.ops):
            assert r.count(now) == 1, "an inserted block is not unique in the page"
            r = r.replace(now, was)
        assert r == getattr(self, "fixed", self.src), "removing the figures does not give back the (fixed) source"
        return True


# ----------------------------------------------------------------------------------------------------------------
# The film player
# ----------------------------------------------------------------------------------------------------------------

FILM_CSS = r"""
.@P { --ink:#1c2a44; --muted:#5b6474; --rule:#d6e2f0; --navy:#003366; --sky:#e6f2ff; --red:#c62828;
  max-width:860px; margin:20px auto; padding:14px 14px 10px; background:#fff; border:1px solid var(--rule); border-radius:12px;
  box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both;
  box-shadow:0 4px 18px rgba(0,51,102,.08); }
.@P * { box-sizing:border-box; }
.@P .@P-title { font-weight:800; font-size:1.04rem; margin:0 0 9px; color:var(--navy); letter-spacing:.005em; line-height:1.25; }
.@P .@P-stage { position:relative; border-radius:9px; overflow:hidden; border:1px solid var(--rule);
  background:linear-gradient(180deg, #f8fbff 0%, #eef5fd 100%); }
.@P canvas { display:block; width:100%; height:auto; cursor:pointer; }
.@P .@P-say { display:grid; margin:0; padding:10px 4px 8px; }
.@P .@P-say p { grid-area:1 / 1; margin:0; font-size:.96rem; line-height:1.45; visibility:hidden; opacity:0;
  transition:opacity .35s ease, visibility 0s linear .35s; }
.@P .@P-say p.on { visibility:visible; opacity:1; transition:opacity .35s ease .1s, visibility 0s; }
.@P .@P-say b { color:var(--navy); font-weight:800; margin-right:.35em; }
.@P .@P-bar { display:flex; align-items:center; gap:4px; padding:4px 0 0; border-top:1px solid var(--rule); }
.@P button { transition:background .2s, opacity .2s; font:inherit; width:44px; height:44px; min-width:44px; padding:0; border:0; border-radius:50%; cursor:pointer;
  background:transparent; color:var(--navy); display:inline-flex; align-items:center; justify-content:center; -webkit-tap-highlight-color:transparent; }
.@P button svg { width:22px; height:22px; fill:currentColor; }
.@P button.@P-play { background:var(--navy); color:#fff; }
.@P button.@P-play svg { width:24px; height:24px; }
.@P button:hover { background:var(--sky); }
.@P button.@P-play:hover { background:#0b4a86; }
.@P button:focus { outline:none; }
.@P button:focus-visible, .@P input:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.@P button:disabled { opacity:.32; cursor:default; background:transparent; }
.@P .@P-seek { position:relative; flex:1; height:44px; min-width:70px; margin:0 6px; }
.@P .@P-seek input { position:absolute; inset:0; width:100%; height:44px; margin:0; background:transparent; -webkit-appearance:none; appearance:none; cursor:pointer; }
.@P .@P-seek input::-webkit-slider-runnable-track { height:5px; border-radius:3px; background:linear-gradient(to right, var(--navy) var(--p,0%), #cfdcea var(--p,0%)); }
.@P .@P-seek input::-moz-range-track { height:5px; border-radius:3px; background:linear-gradient(to right, var(--navy) var(--p,0%), #cfdcea var(--p,0%)); }
.@P .@P-seek input::-webkit-slider-thumb { -webkit-appearance:none; width:16px; height:16px; margin-top:-5.5px; border-radius:50%; background:#fff; border:3px solid var(--navy); }
.@P .@P-seek input::-moz-range-thumb { width:12px; height:12px; border-radius:50%; background:#fff; border:3px solid var(--navy); }
.@P .@P-seek i { position:absolute; top:50%; width:2px; height:11px; margin:-5.5px 0 0 -1px; background:#fff; pointer-events:none; }
.@P .@P-n { font-size:.82rem; font-weight:800; color:var(--muted); font-variant-numeric:tabular-nums; min-width:3em; text-align:right; padding-right:4px; }
.@P .@P-sr { position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; }
@media (prefers-reduced-motion: reduce) { .@P .@P-say p, .@P button { transition:none; } }
@media (max-width:600px) {
  .@P { padding:10px 8px 6px; margin:16px 0; }
  .@P .@P-say p { font-size:.92rem; }
  .@P .@P-n { min-width:2.6em; }
}
"""

ICON = {
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    "prev": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h2.2v14H6zM9.6 12 19 5v14z"/></svg>',
    "next": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.8 5H18v14h-2.2zM14.4 12 5 19V5z"/></svg>',
}

FILM_JS = r"""
(function () {
  var root = document.getElementById('@P'); if (!root) return;
  var ST = JSON.parse(root.querySelector('.@P-data').textContent);
  var LAY = ST.layouts; ST = ST.steps;
  var cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
  var paras = root.querySelectorAll('.@P-say p'), sr = root.querySelector('.@P-sr');
  var playB = root.querySelector('.@P-play'), prevB = root.querySelector('.@P-prev'), nextB = root.querySelector('.@P-next');
  var seek = root.querySelector('.@P-seek input'), nEl = root.querySelector('.@P-n');
  var k = 0, f = 0, tt = 0, playing = false, last = 0, raf = 0, seen = false, started = false, clock = 0;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var W = 720, H = 400, nar = false, FONT = '"Red Hat Display", system-ui, sans-serif';
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ss(a, b, x) { var t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function rnd(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function rr(x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function font(size, weight) { return (weight || 800) + ' ' + size + 'px ' + FONT; }
  // a name on a halo, one or more lines; o.tx/o.ty draws a leader to the thing named
  function lab(text, x, y, o) {
    o = o || {}; var size = o.size || 14, lines = String(text).split('\n'), lh = size * 1.18;
    ctx.save(); ctx.globalAlpha *= o.alpha == null ? 1 : o.alpha; ctx.font = font(size, o.weight);
    ctx.textAlign = o.align || 'center'; ctx.textBaseline = 'middle';
    var w = 0; lines.forEach(function (l) { w = Math.max(w, ctx.measureText(l).width); });
    var x0 = o.align === 'left' ? x : o.align === 'right' ? x - w : x - w / 2, y0 = y - lh * (lines.length - 1) / 2 - size * .6, y1 = y + lh * (lines.length - 1) / 2 + size * .6;
    if (o.tx != null) {
      var sx = cl(o.tx, x0 - 3, x0 + w + 3), sy = cl(o.ty, y0, y1);
      if (sx > x0 - 3 && sx < x0 + w + 3 && sy > y0 && sy < y1) sy = o.ty < y ? y0 : y1;
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(o.tx, o.ty); ctx.lineWidth = 1.1; ctx.strokeStyle = o.lc || '#1c2a44'; ctx.stroke();
      ctx.beginPath(); ctx.arc(o.tx, o.ty, 2.3, 0, 6.2832); ctx.fillStyle = o.lc || '#1c2a44'; ctx.fill();
    }
    if (o.box) { rr(x0 - 7, y0 - 3, w + 14, y1 - y0 + 6, 7); ctx.fillStyle = o.box; ctx.fill(); if (o.boxLine) { ctx.lineWidth = 1.2; ctx.strokeStyle = o.boxLine; ctx.stroke(); } }
    lines.forEach(function (l, i) { var yy = y + (i - (lines.length - 1) / 2) * lh;
      if (o.halo !== false && !o.box) { ctx.lineWidth = 4; ctx.lineJoin = 'round'; ctx.strokeStyle = o.halo || 'rgba(248,251,255,.95)'; ctx.strokeText(l, x, yy); }
      ctx.fillStyle = o.color || '#1c2a44'; ctx.fillText(l, x, yy); });
    ctx.restore(); return { x0: x0, x1: x0 + w, y0: y0, y1: y1 };
  }
  // an arrow from (x0,y0) to (x1,y1), drawn to fraction t; o.bend bows it sideways
  function arrow(x0, y0, x1, y1, o) {
    o = o || {}; var t = o.t == null ? 1 : o.t; if (t <= 0) return;
    var bend = o.bend || 0, mx = (x0 + x1) / 2, my = (y0 + y1) / 2, dx = x1 - x0, dy = y1 - y0, d = Math.hypot(dx, dy) || 1;
    var cx = mx - dy / d * bend, cy = my + dx / d * bend, n = 30, pts = [], i;
    for (i = 0; i <= n * t; i++) { var u = i / n; pts.push([(1 - u) * (1 - u) * x0 + 2 * (1 - u) * u * cx + u * u * x1, (1 - u) * (1 - u) * y0 + 2 * (1 - u) * u * cy + u * u * y1]); }
    if (pts.length < 2) return;
    ctx.save(); ctx.globalAlpha *= o.alpha == null ? 1 : o.alpha; ctx.strokeStyle = ctx.fillStyle = o.color || '#c62828'; ctx.lineWidth = o.w || 2.4; ctx.lineCap = 'round';
    if (o.dash) ctx.setLineDash(o.dash);
    var hl = o.head || 10, a = pts[pts.length - 1], b = pts[Math.max(0, pts.length - 3)], an = Math.atan2(a[1] - b[1], a[0] - b[0]);
    ctx.beginPath(); pts.forEach(function (p, j) { var q = p; if (j === pts.length - 1) q = [p[0] - Math.cos(an) * hl * .6, p[1] - Math.sin(an) * hl * .6]; if (j) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }); ctx.stroke();
    ctx.setLineDash([]); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(a[0] - Math.cos(an - .42) * hl, a[1] - Math.sin(an - .42) * hl);
    ctx.lineTo(a[0] - Math.cos(an + .42) * hl, a[1] - Math.sin(an + .42) * hl); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  function pill(text, x, y, o) {
    o = o || {}; var size = o.size || 13; ctx.save(); ctx.globalAlpha *= o.alpha == null ? 1 : o.alpha; ctx.font = font(size, o.weight || 800);
    var w = ctx.measureText(text).width + (o.pad || 16), h = size + 11; if (o.scale) { ctx.translate(x, y); ctx.scale(o.scale, o.scale); ctx.translate(-x, -y); }
    rr(x - w / 2, y - h / 2, w, h, h / 2); ctx.fillStyle = o.fill || '#003366'; ctx.fill(); if (o.line) { ctx.lineWidth = 1.4; ctx.strokeStyle = o.line; ctx.stroke(); }
    ctx.fillStyle = o.color || '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, x, y + .5); ctx.restore(); return w;
  }
  function dot(x, y, r, fill, line, lw) { ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (line) { ctx.lineWidth = lw || 1.5; ctx.strokeStyle = line; ctx.stroke(); } }
  function glow(x, y, r, col, a) { if (a <= 0) return; var g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col); g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill(); ctx.restore(); }

@SCENE

  var START = [], TOT = 0;
  ST.forEach(function (s) { s[4] = Math.max(1.8, s[3].length / 16 - s[2]); START.push(TOT); TOT += s[2] + s[4]; });
  function locate() { k = ST.length - 1; for (var j = 1; j < ST.length; j++) if (tt < START[j]) { k = j - 1; break; } f = ST[k][2] ? cl((tt - START[k]) / ST[k][2], 0, 1) : 1; }
  function F(n) { return k > n ? 1 : k === n ? f : 0; }
  root._snf = { jump: function (t) { playing = false; started = true; jump(t); }, end: function (j) { return START[j] + ST[j][2]; }, n: ST.length, total: function () { return TOT; } };
  function draw() {
    var cw = cv.clientWidth || 720, nn = cw < 560, L = nn ? LAY.narrow : LAY.wide;
    if (nn !== nar || W !== L[0]) { nar = nn; W = L[0]; H = L[1]; cv.style.aspectRatio = W + ' / ' + H; cw = cv.clientWidth || W; }
    var r = Math.max(1, window.devicePixelRatio || 1);
    if (cv.width !== Math.round(cw * r) || cv.height !== Math.round(cw * r * H / W)) { cv.width = Math.round(cw * r); cv.height = Math.round(cw * r * H / W); }
    ctx.setTransform(cv.width / W, 0, 0, cv.width / W, 0, 0); ctx.clearRect(0, 0, W, H);
    scene({ W: W, H: H, nar: nar, k: k, f: f, F: F, clock: clock, id: ST[k][0] });
  }
  var SVG = { play: '@PLAY', pause: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 5h4v14h-4zM13.5 5h4v14h-4z"/></svg>',
    replay: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5V1.5L7 6l5 4.5V7a5.5 5.5 0 1 1-5.5 5.5h-2A7.5 7.5 0 1 0 12 5z"/></svg>' };
  var marks = root.querySelector('.@P-seek'); START.forEach(function (s, j) { if (!j) return; var m = document.createElement('i'); m.style.left = 'calc(8px + (100% - 16px) * ' + (s / TOT).toFixed(4) + ')'; marks.appendChild(m); });
  var shown = -1, icon = '';
  function ui() {
    var p = tt / TOT; seek.value = Math.round(p * 1000); seek.style.setProperty('--p', (p * 100).toFixed(2) + '%');
    seek.setAttribute('aria-valuetext', ST[k][1] + ', part ' + (k + 1) + ' of ' + ST.length);
    if (shown !== k) { shown = k; paras.forEach(function (el, j) { el.classList.toggle('on', j === k); el.setAttribute('aria-hidden', j === k ? 'false' : 'true'); });
      sr.textContent = ST[k][1] + '. ' + ST[k][3]; nEl.textContent = (k + 1) + ' / ' + ST.length; root.setAttribute('data-k', k); }
    var ic = playing || (gl && gl.then) ? 'pause' : tt >= TOT - 1e-6 ? 'replay' : 'play';
    if (ic !== icon) { icon = ic; playB.innerHTML = SVG[ic]; playB.setAttribute('aria-label', ic === 'pause' ? 'Pause' : ic === 'replay' ? 'Play again' : 'Play'); }
    prevB.disabled = tt <= 0 || (reduce && k === 0); nextB.disabled = k >= ST.length - 1;
  }
  function jump(t) { gl = null; tt = cl(t, 0, TOT); locate(); ui(); draw(); }
  // Next, Back and a tap on the seek bar glide the timeline to where they point (eased, on requestAnimationFrame),
  // forwards or in reverse, so nothing jumps; reduced motion jumps
  var gl = null;
  function glide(to, then) {
    to = cl(to, 0, TOT); if (reduce) { jump(to); return; }
    gl = { a: tt, b: to, u: 0, d: cl(.32 + Math.abs(to - tt) * .04, .32, .75), then: then }; playing = false; started = true; ui(); kick();
  }
  function endOf(j) { return START[j] + ST[j][2]; }
  function frame(now) {
    raf = 0; var dt = Math.min(.05, (now - last) / 1000); last = now;
    if (seen && !reduce) clock += dt;
    // the glide advances by at most a 30th of a second a frame, so a stalled frame delays it rather than jumping it
    if (gl) { gl.u = cl(gl.u + Math.min(dt, 1 / 30) / gl.d, 0, 1); var u = gl.u, e = u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
      tt = lerp(gl.a, gl.b, e); if (u >= 1) { tt = gl.b; playing = !!gl.then; gl = null; } locate(); ui(); }
    else if (playing && seen) { tt += dt; if (tt >= TOT) { tt = TOT; playing = false; } locate(); ui(); }
    draw();
    if ((seen || gl) && (playing || gl || !reduce)) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setPlay(v) { playing = v; started = true; ui(); kick(); }
  function toggle() {
    if (reduce) { if (k < ST.length - 1) jump(endOf(k + 1)); else jump(endOf(0)); started = true; return; }
    if (gl) { gl = null; setPlay(false); return; }
    if (playing) { setPlay(false); return; } if (tt >= TOT - 1e-6) { glide(0, true); return; } setPlay(true);
  }
  playB.addEventListener('click', toggle);
  cv.addEventListener('click', toggle);
  prevB.addEventListener('click', function () {
    if (reduce) { jump(endOf(Math.max(0, k - 1))); return; }
    glide(tt - START[k] > 1.2 || k === 0 ? START[k] : START[k - 1], true); });
  nextB.addEventListener('click', function () { if (k >= ST.length - 1) return; if (reduce) { jump(endOf(k + 1)); return; } glide(START[k + 1], true); });
  seek.addEventListener('input', function () { var to = seek.value / 1000 * TOT; if (Math.abs(to - tt) > .5 && !reduce) glide(to, false); else { playing = false; started = true; jump(to); } });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    seen = es[0].isIntersecting; if (seen && !started && !reduce) setPlay(true); if (seen) kick();
  }, { threshold: .35 }).observe(root);
  else { seen = true; if (!reduce) setPlay(true); }
  window.addEventListener('resize', function () { draw(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  if (reduce) { started = true; jump(endOf(0)); } else jump(0);
  kick();
})();
"""


def film(prefix, title, aria, steps, scene_js, img=None, wide=(720, 400), narrow=(360, 400)):
    """One canvas film. steps: [(id, part name, seconds of motion, caption)]; scene_js defines function scene(g)."""
    for s in steps:
        check_caption(s[3])
    assert re.fullmatch(r"[a-z][a-z0-9-]+", prefix)
    css = FILM_CSS.replace("@P", prefix)
    js = FILM_JS.replace("@SCENE", scene_js).replace("@PLAY", ICON["play"]).replace("@P", prefix)
    data = {"steps": [list(s) for s in steps], "layouts": {"wide": list(wide), "narrow": list(narrow)}}
    paras = "".join(f'<p aria-hidden="true"><b>{H.escape(s[1])}</b>{H.escape(s[3])}</p>' for s in steps)
    nos = f"<noscript>{img}</noscript>" if img else ""
    return (f'<div class="{prefix}" id="{prefix}">\n<style>{css}</style>\n'
            f'<p class="{prefix}-title">{H.escape(title)}</p>\n'
            f'<div class="{prefix}-stage"><canvas width="{wide[0]}" height="{wide[1]}" style="aspect-ratio:{wide[0]} / {wide[1]}" '
            f'role="img" aria-label="{H.escape(aria)}"></canvas>{nos}</div>\n'
            f'<div class="{prefix}-say">{paras}</div><span class="{prefix}-sr" aria-live="polite"></span>\n'
            f'<div class="{prefix}-bar"><button type="button" class="{prefix}-play" aria-label="Play">{ICON["play"]}</button>'
            f'<button type="button" class="{prefix}-prev" aria-label="Previous part">{ICON["prev"]}</button>'
            f'<button type="button" class="{prefix}-next" aria-label="Next part">{ICON["next"]}</button>'
            f'<div class="{prefix}-seek"><input type="range" min="0" max="1000" step="1" value="0" aria-label="Position in the animation"></div>'
            f'<span class="{prefix}-n" aria-hidden="true"></span></div>\n'
            f'<script type="application/json" class="{prefix}-data">{json.dumps(data)}</script>\n'
            f'<script>{js}</script>\n</div>')


def build_main(build):
    import sys
    if len(sys.argv) != 3:
        sys.exit("usage: python %s SRC_FULL.html OUT_FULL.html" % sys.argv[0])
    src = open(sys.argv[1], encoding="utf-8").read()
    page = build(src)
    page.verify()
    open(sys.argv[2], "w", encoding="utf-8").write(page.t)
    nf = len(getattr(page, "fixes", []))
    print("wrote", sys.argv[2], "(%d figure blocks; removing them gives back the source%s byte for byte)" %
          (sum(1 for now, was in page.ops if "<div" in now), " with its %d prose fix(es)" % nf if nf else ""))
    for old, new, n in getattr(page, "fixes", []):
        print("   fix x%d: %r -> %r" % (n, old, new))
