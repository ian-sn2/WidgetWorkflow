"""Shared pieces for the Spring '27 (271) primer animations: APK2100A/N, APK2105, PSY2012, STA2023 (2026-12-10).

Three things live here, used by apk2100.py, apk2105.py, psy2012.py and sta2023.py:

* film(): a self-contained stepped animation block in the house look, modelled on the BSC2010 films
  (scripts/bsc2010/endosymbiosis.py): a canvas (or plain HTML stage), the caption of each part stacked in one grid
  cell so nothing jumps, and a bar with play/pause, previous, next, a seek bar marked with the parts and a part
  counter. It autoplays once when 35% of it is on screen, pauses off screen, and under prefers-reduced-motion opens
  on the finished drawing and steps without tweening. On a narrow screen the canvas switches to a second, taller
  logical size so its lettering stays readable at 320px; each figure's draw() lays itself out for both.
  Every block carries its own <style> and <script> under a class prefix unique to it.
* DRAW: canvas helpers every figure uses (text with a halo, arrows, braces, easing).
* apply(): puts the blocks into a page and proves the page is otherwise untouched: each block is wrapped in
  <!--p271:ID--> ... <!--/p271:ID-->, and removing the blocks and putting the replaced source text back must give
  the source byte for byte. Each replaced <img> must also appear verbatim inside its block (in a <noscript>, or as
  the live picture of an overlay).
"""
import json, re, html as HT

BANNED = ("the slides", "the transcript", "the lecture", "the recording", "on the board", "his slide")


def check_caption(s):
    assert len(s) <= 200, (len(s), s)
    low = s.lower()
    for b in BANNED:
        assert b not in low, (b, s)
    return s


ICON = {
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    "prev": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h2.2v14H6zM9.6 12 19 5v14z"/></svg>',
    "next": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.8 5H18v14h-2.2zM14.4 12 5 19V5z"/></svg>',
}

CSS = r"""<style>
.@P { --navy:#003366; --sky:#e6f2ff; --ink:#1c2a44; --muted:#5b6474; --rule:#d7e0ec; --red:#c62828;
  width:78%; max-width:780px; margin:22px auto 24px; padding:12px 14px 8px; background:#fff; border:1px solid var(--rule);
  border-radius:12px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink);
  clear:both; box-shadow:0 4px 18px rgba(0,51,102,.08); }
.@P * { box-sizing:border-box; }
.@P .@P-title { font-weight:800; font-size:1.05rem; margin:0 0 8px; color:var(--navy); letter-spacing:.01em; line-height:1.3; }
.@P .@P-stage { position:relative; border-radius:8px; background:#fbfdff; border:1px solid #e3eaf3; overflow:hidden; }
.@P canvas { display:block; width:100%; height:auto; cursor:pointer; }
.@P .@P-caps { display:grid; margin:0; padding:10px 4px 8px; }
.@P .@P-cap { grid-area:1 / 1; visibility:hidden; opacity:0; font-size:.98rem; line-height:1.45; color:var(--ink); text-align:left;
  transition:opacity .35s ease, visibility 0s linear .35s; }
.@P .@P-cap.on { visibility:visible; opacity:1; transition:opacity .35s ease, visibility 0s; }
.@P button { transition:background-color .25s, color .25s, opacity .25s; }
.@P .@P-cap b { color:var(--navy); font-weight:800; margin-right:.35em; }
.@P .@P-bar { display:flex; align-items:center; gap:4px; padding:4px 0 0; border-top:1px solid #e3eaf3; }
.@P button { font:inherit; width:44px; height:44px; min-width:44px; padding:0; border:0; border-radius:50%; cursor:pointer;
  background:transparent; color:var(--navy); display:inline-flex; align-items:center; justify-content:center;
  -webkit-tap-highlight-color:transparent; margin:0; }
.@P button svg { width:22px; height:22px; fill:currentColor; }
.@P button.@P-play { background:var(--navy); color:#fff; }
.@P button.@P-play svg { width:24px; height:24px; }
.@P button:hover { background:var(--sky); }
.@P button.@P-play:hover { background:#0b4a85; }
.@P button:focus { outline:none; }
.@P button:focus-visible, .@P input:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.@P button:disabled { opacity:.3; cursor:default; background:transparent; }
.@P .@P-seek { position:relative; flex:1; height:44px; min-width:60px; margin:0 6px; }
.@P .@P-seek input { position:absolute; inset:0; width:100%; height:44px; margin:0; background:transparent; -webkit-appearance:none; appearance:none; cursor:pointer; }
.@P .@P-seek input::-webkit-slider-runnable-track { height:5px; border-radius:3px; background:linear-gradient(to right, var(--navy) var(--p,0%), #c9d6e6 var(--p,0%)); }
.@P .@P-seek input::-moz-range-track { height:5px; border-radius:3px; background:linear-gradient(to right, var(--navy) var(--p,0%), #c9d6e6 var(--p,0%)); }
.@P .@P-seek input::-webkit-slider-thumb { -webkit-appearance:none; width:16px; height:16px; margin-top:-5.5px; border-radius:50%; background:#fff; border:2px solid var(--navy); }
.@P .@P-seek input::-moz-range-thumb { width:14px; height:14px; border-radius:50%; background:#fff; border:2px solid var(--navy); }
.@P .@P-seek i { position:absolute; top:50%; width:2px; height:11px; margin:-5.5px 0 0 -1px; background:#fff; pointer-events:none; }
.@P .@P-n { font-size:.85rem; font-weight:700; color:var(--muted); font-variant-numeric:tabular-nums; min-width:3em; text-align:right; padding-right:4px; white-space:nowrap; }
@media (max-width:600px) {
  .@P { width:100%; padding:10px 8px 6px; }
  .@P .@P-cap { font-size:.93rem; }
  .@P .@P-seek { min-width:40px; margin:0 4px; }
}
@media (max-width:380px) { .@P .@P-n { display:none; } }
@media (prefers-reduced-motion: reduce) { .@P .@P-cap, .@P .@P-cap.on, .@P button { transition:none; } }
</style>"""

# canvas helpers, inlined into each canvas figure's script
DRAW = r"""
  var FONT = '"Red Hat Display", system-ui, sans-serif';
  function cl(v, a, b) { return v < a ? a : v > b ? b : v; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function ease(t) { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }
  function seg(f, a, b) { return ease((f - a) / (b - a)); }
  function text(ctx, s, x, y, o) {
    o = o || {}; var sz = o.size || 14, lines = String(s).split('\n'), lh = sz * 1.18;
    ctx.save(); ctx.globalAlpha *= (o.a == null ? 1 : o.a);
    ctx.font = (o.italic ? 'italic ' : '') + (o.weight || 700) + ' ' + sz + 'px ' + FONT;
    ctx.textAlign = o.align || 'left'; ctx.textBaseline = o.base || 'middle';
    var y0 = o.base === 'top' ? y : o.base === 'bottom' ? y - (lines.length - 1) * lh : y - (lines.length - 1) * lh / 2;
    lines.forEach(function (l, i) {
      if (o.halo !== false) { ctx.lineWidth = o.haloW || 4; ctx.strokeStyle = o.halo || 'rgba(255,255,255,.92)'; ctx.lineJoin = 'round'; ctx.strokeText(l, x, y0 + i * lh); }
      ctx.fillStyle = o.color || '#1c2a44'; ctx.fillText(l, x, y0 + i * lh);
    });
    ctx.restore();
  }
  function arrow(ctx, x0, y0, x1, y1, o) {
    o = o || {}; var c = o.color || '#c62828', w = o.w || 2.6, hl = o.head || 10, a = Math.atan2(y1 - y0, x1 - x0), len = Math.hypot(x1 - x0, y1 - y0);
    if (len < 1) return; hl = Math.min(hl, len * .6);
    ctx.save(); ctx.globalAlpha *= (o.a == null ? 1 : o.a); ctx.strokeStyle = c; ctx.fillStyle = c; ctx.lineWidth = w; ctx.lineCap = 'round';
    if (o.dash) ctx.setLineDash(o.dash);
    var ex = x1 - Math.cos(a) * hl * .8, ey = y1 - Math.sin(a) * hl * .8;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(ex, ey); ctx.stroke(); ctx.setLineDash([]);
    function head(x, y, ang) { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - Math.cos(ang - .42) * hl, y - Math.sin(ang - .42) * hl);
      ctx.lineTo(x - Math.cos(ang + .42) * hl, y - Math.sin(ang + .42) * hl); ctx.closePath(); ctx.fill(); }
    head(x1, y1, a);
    if (o.both) { ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0 + Math.cos(a) * hl * .8, y0 + Math.sin(a) * hl * .8); ctx.stroke(); head(x0, y0, a + Math.PI); }
    ctx.restore();
  }
  function brace(ctx, x, y0, y1, dir, o) {   // a vertical curly brace at x from y0 to y1, its point toward dir (+1 right, -1 left)
    o = o || {}; var d = (o.depth || 9) * dir, m = (y0 + y1) / 2;
    ctx.save(); ctx.globalAlpha *= (o.a == null ? 1 : o.a); ctx.strokeStyle = o.color || '#003366'; ctx.lineWidth = o.w || 2; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x, y0); ctx.quadraticCurveTo(x + d * .5, y0, x + d * .5, y0 + Math.min(10, (m - y0) * .4));
    ctx.lineTo(x + d * .5, m - Math.min(8, (m - y0) * .3)); ctx.quadraticCurveTo(x + d * .5, m, x + d, m);
    ctx.quadraticCurveTo(x + d * .5, m, x + d * .5, m + Math.min(8, (m - y0) * .3)); ctx.lineTo(x + d * .5, y1 - Math.min(10, (m - y0) * .4));
    ctx.quadraticCurveTo(x + d * .5, y1, x, y1); ctx.stroke(); ctx.restore();
  }
  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
"""

PLAYER = r"""
  var root = document.getElementById('@ID'); if (!root) return;
  var ST = JSON.parse(root.querySelector('.@P-data').textContent);
  var cv = root.querySelector('canvas'), ctx = cv ? cv.getContext('2d') : null;
  var caps = root.querySelectorAll('.@P-cap'), nEl = root.querySelector('.@P-n');
  var playB = root.querySelector('.@P-play'), prevB = root.querySelector('.@P-prev'), nextB = root.querySelector('.@P-next');
  var seek = root.querySelector('.@P-seek input');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var START = [], TOT = 0; ST.forEach(function (s) { START.push(TOT); TOT += s[1] + s[2]; });
  var tt = 0, k = 0, playing = false, started = false, seen = false, last = 0, raf = 0, LW = GEO.W, LH = GEO.H, nar = false;
  function locate() { k = 0; for (var j = 0; j < ST.length; j++) if (tt >= START[j] - 1e-6) k = j; }
  function fk() { return reduce ? 1 : cl((tt - START[k]) / ST[k][1], 0, 1); }
  function S(j) { return j < k ? 1 : j > k ? 0 : ease(fk()); }
  function size() {
    if (!cv) return;
    var w = cv.clientWidth || root.clientWidth || 600; nar = w < (GEO.bp || 540);
    LW = nar ? GEO.nW : GEO.W; LH = nar ? GEO.nH : GEO.H; cv.style.aspectRatio = LW + ' / ' + LH;
    var dpr = Math.min(window.devicePixelRatio || 1, 2.5), pw = Math.round(w * dpr), ph = Math.round(w * LH / LW * dpr);
    if (cv.width !== pw || cv.height !== ph) { cv.width = pw; cv.height = ph; }
    ctx.setTransform(pw / LW, 0, 0, pw / LW, 0, 0);
  }
  function draw() {
    if (ctx) { size(); ctx.clearRect(0, 0, LW, LH); }
    FIG.draw(ctx, S, k, reduce ? 1 : fk(), { W: LW, H: LH, nar: nar, root: root });
  }
  var marks = root.querySelector('.@P-seek'); START.forEach(function (s, j) { if (!j) return; var m = document.createElement('i'); m.style.left = 'calc(8px + (100% - 16px) * ' + (s / TOT).toFixed(4) + ')'; marks.appendChild(m); });
  var SVG = { play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    pause: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 5h4v14h-4zM13.5 5h4v14h-4z"/></svg>',
    replay: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5V1.5L7 6l5 4.5V7a5.5 5.5 0 1 1-5.5 5.5h-2A7.5 7.5 0 1 0 12 5z"/></svg>' };
  var shown = -1, icon = '';
  function ui() {
    var p = tt / TOT; seek.value = Math.round(p * 1000); seek.style.setProperty('--p', (p * 100).toFixed(2) + '%');
    seek.setAttribute('aria-valuetext', ST[k][0] + ', part ' + (k + 1) + ' of ' + ST.length);
    if (shown !== k) { shown = k; for (var j = 0; j < caps.length; j++) caps[j].classList.toggle('on', j === k); nEl.textContent = (k + 1) + ' / ' + ST.length; }
    var ic = playing ? 'pause' : tt >= TOT - 1e-6 ? 'replay' : 'play';
    if (ic !== icon) { icon = ic; playB.innerHTML = SVG[ic]; playB.setAttribute('aria-label', ic === 'pause' ? 'Pause' : ic === 'replay' ? 'Play again' : 'Play'); }
    prevB.disabled = tt <= 0 && k === 0; nextB.disabled = k >= ST.length - 1;
  }
  function jump(t) { gl = 0; tt = cl(t, 0, TOT); locate(); ui(); draw(); }
  function endOf(j) { return START[j] + ST[j][1]; }
  // a glide moves the timeline to a target smoothly, forward or in reverse, skipping the holds (they change nothing)
  var ACUM = [], AT = 0, gl = 0; ST.forEach(function (s) { ACUM.push(AT); AT += s[1]; });
  function A(t) { var a = 0; for (var j = 0; j < ST.length; j++) if (t >= START[j]) a = ACUM[j] + Math.min(t - START[j], ST[j][1]); return a; }
  function Ainv(a) { for (var j = ST.length - 1; j >= 0; j--) if (a >= ACUM[j] - 1e-9) return START[j] + Math.min(a - ACUM[j], ST[j][1]); return 0; }
  function glide(target, after) {
    target = cl(target, 0, TOT); playing = false; if (raf) { cancelAnimationFrame(raf); raf = 0; }
    var a0 = A(tt), a1 = A(target), d = Math.abs(a1 - a0);
    if (reduce || d < 1e-3) { jump(target); if (after) after(); return; }
    var dur = cl(d * 450, 280, 800), g0 = performance.now(), id = ++gl; started = true;
    (function step(now) {
      if (id !== gl) return; var u = cl((now - g0) / dur, 0, 1), e = u * u * (3 - 2 * u);
      tt = u >= 1 ? target : Ainv(lerp(a0, a1, e)); locate(); ui(); draw();
      if (u < 1) requestAnimationFrame(step); else { gl = 0; if (after) after(); }
    })(g0);
  }
  function frame(now) {
    raf = 0; var dt = Math.min(.05, (now - last) / 1000); last = now;
    if (playing && seen) { tt += dt; if (tt >= TOT) { tt = TOT; playing = false; } locate(); ui(); draw(); }
    if (playing && seen) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setPlay(v) { playing = v; started = true; ui(); if (v) kick(); }
  function toggle() { if (gl) return; if (playing) { setPlay(false); return; } if (tt >= TOT - 1e-6) { glide(0, function () { setPlay(true); }); return; } setPlay(true); }
  playB.addEventListener('click', toggle);
  if (cv) cv.addEventListener('click', toggle);
  prevB.addEventListener('click', function () {   // back to the previous rest state, playing the current part in reverse
    var was = playing, into = A(tt) - ACUM[k], kk = k;
    if (into < .15 && kk > 0) kk--;
    var target = kk > 0 ? endOf(kk - 1) : 0;
    if (reduce) { setPlay(false); jump(kk > 0 ? endOf(kk - 1) : endOf(0)); return; }
    glide(target, function () { if (was) setPlay(true); });
  });
  nextB.addEventListener('click', function () { if (k >= ST.length - 1) return; if (reduce) { setPlay(false); jump(endOf(k + 1)); return; }
    glide(START[k + 1], function () { setPlay(true); }); });
  seek.addEventListener('input', function () { gl = 0; playing = false; started = true; jump(seek.value / 1000 * TOT); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    seen = es[0].isIntersecting; if (seen && !started && !reduce) setPlay(true); if (seen && playing) kick();
  }, { threshold: .35 }).observe(root);
  else { seen = true; if (!reduce) setPlay(true); }
  window.addEventListener('resize', draw);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  root.p271 = { jump: jump, draw: draw, setPlay: setPlay, parts: ST.length, endOf: endOf, start: function (j) { return START[j]; }, tot: TOT };
  if (reduce) { started = true; jump(endOf(ST.length - 1)); } else jump(0);
"""


def film(pfx, title, parts, aria, fallback, fig_js, W=720, H=400, nW=420, nH=440, canvas=True, stage_html="", bp=540,
         extra_css="", wrap_class=""):
    """parts: [(name, seconds to animate, seconds to hold, caption)]. fig_js defines `var FIG = {draw: function (ctx, S, k, f, L) {...}}`."""
    for p in parts:
        check_caption(p[3])
    css = CSS.replace("@P", pfx) + ("\n<style>" + extra_css.replace("@P", pfx) + "</style>" if extra_css else "")
    data = json.dumps([[p[0], p[1], p[2]] for p in parts])
    caps = "".join('<div class="%s-cap%s"><b>%s</b>%s</div>' % (pfx, " on" if i == 0 else "", HT.escape(p[0]), HT.escape(p[3]))
                   for i, p in enumerate(parts))
    stage = ('<canvas width="%d" height="%d" role="img" aria-label="%s" style="aspect-ratio:%d / %d"></canvas>' % (W, H, HT.escape(aria), W, H)
             if canvas else stage_html)
    geo = json.dumps({"W": W, "H": H, "nW": nW, "nH": nH, "bp": bp})
    js = ("<script>\n(function () {\n" + DRAW + "\n  var GEO = " + geo + ";\n" + fig_js.replace("@P", pfx) + "\n" +
          PLAYER.replace("@ID", pfx).replace("@P", pfx) + "\n})();\n</script>")
    return ('<div class="%s%s" id="%s">\n<div class="%s-title">%s</div>\n<div class="%s-stage">%s<noscript>%s</noscript></div>\n'
            '<div class="%s-caps" aria-live="polite">%s</div>\n<div class="%s-bar">'
            '<button type="button" class="%s-play" aria-label="Play">%s</button>'
            '<button type="button" class="%s-prev" aria-label="Previous part">%s</button>'
            '<button type="button" class="%s-next" aria-label="Next part">%s</button>'
            '<div class="%s-seek"><input type="range" min="0" max="1000" step="1" value="0" aria-label="Position in the animation"></div>'
            '<span class="%s-n" aria-hidden="true"></span></div>\n'
            '<script type="application/json" class="%s-data">%s</script>\n%s\n%s\n</div>'
            % (pfx, (" " + wrap_class) if wrap_class else "", pfx, pfx, HT.escape(title), pfx, stage, fallback.strip(),
               pfx, caps, pfx, pfx, ICON["play"], pfx, ICON["prev"], pfx, ICON["next"], pfx, pfx, pfx, data, css, js))


def _wrap(i, block):
    return "<!--p271:%s-->\n%s\n<!--/p271:%s-->" % (i, block, i)


def _fix(t, fixes, where):
    for old, new, n in fixes:
        assert t.count(old) == n, ("FIX matched %d times, expected %d (%s)" % (t.count(old), n, where), old)
        t = t.replace(old, new)
    return t


def apply(src_path, out_path, items, fixes=()):
    """items: [(id, original source text it replaces or None, block, anchor)].
    With an original: that text (an <img>, or a run of them) is replaced by the block, and must reappear inside it.
    Without one: the block is inserted right after `anchor` (a paragraph or list end that occurs once).
    fixes: [(old, new, count)] mechanical prose fixes (Ian, 2026-12-10), applied after the figures go in; each must match
    exactly `count` times. The proof then reads: removing the figures gives back the source with the fixes applied."""
    src = open(src_path, encoding="utf-8").read()
    fixed_src = _fix(src, fixes, "source")
    t = src
    for i, orig, block, anchor in items:
        if orig is not None:
            assert t.count(orig) == 1, (i, t.count(orig))
            for img in re.findall(r"<img\b[^>]*>", orig, re.S):
                assert img in block, ("img not kept verbatim in block", i)
            t = t.replace(orig, _wrap(i, block))
        else:
            assert t.count(anchor) == 1, (i, "anchor", t.count(anchor))
            t = t.replace(anchor, anchor + "\n\n" + _wrap(i, block))
    t = _fix(t, fixes, "page")
    # proof: take every block back out and the source (with the fixes) returns byte for byte
    back = t
    for i, orig, block, anchor in items:
        w = _wrap(i, block)
        assert back.count(w) == 1, i
        back = back.replace(w, orig) if orig is not None else back.replace("\n\n" + w, "")
    assert back == fixed_src, "page changed outside the inserted figures and the listed fixes"
    open(out_path, "w", encoding="utf-8").write(t)
    print("wrote", out_path, "-", len(items), "figures,", len(fixes), "prose fixes; source (with the fixes) restored byte for byte with the figures removed")
