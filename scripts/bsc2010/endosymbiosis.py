"""BSC2010 Module 6: the origin of eukaryotes as a short animated film (2026-12-03).

Replaces the chapter's endosymbiosis figure (image 04, four cut-away cells in a row). Here it is one cell that changes
in front of the reader, in the figure's own order and colours, played like a video rather than clicked through:
  1. an ancestral prokaryote, its DNA loose in the cytoplasm (the camera pulls back from the DNA);
  2. the plasma membrane folds inward toward the DNA;
  3. the folds pinch off and become the nuclear envelope (with pores) and the endoplasmic reticulum;
  4. an aerobic bacterium swims up and is engulfed and, instead of being digested, kept inside a membrane;
  5. both partners benefit and the bacterium keeps dividing on its own: it has become a mitochondrion;
  6. later a cyanobacterium is taken in the same way and becomes a chloroplast (mitochondria first: serial
     endosymbiosis); sunlight reaches the cell from here on;
  7. the ancestral eukaryote, labelled, with the age of the first eukaryotes from the notes (about 2.1 billion years);
  8. a zoom into one mitochondrion for the evidence the chapter lists: its own DNA, prokaryote-like ribosomes and a
     prokaryote-like inner membrane.
The stage is a dark field under a microscope: drifting plankton, distant bacteria swimming past, cytoplasm streaming
inside the cell, a membrane drawn with its lipid heads. It plays continuously on one timeline, with each part's
caption as a subtitle and a hold after each part long enough to read it; a video bar (play/pause, previous and next
part, a seek bar marked with the parts) replaces the step chips. Everything is drawn on a canvas each frame from the
time on that timeline, so seeking is exact.
All step text is original wording written from the chapter's own section on the emergence of eukaryotes.
"""
import json

STEPS = [
    ("pro", "Ancestral prokaryote", 3.4,
     "Start with an ancestral prokaryote: one plasma membrane, no nucleus, and its DNA lying loose in the cytoplasm."),
    ("fold", "Infolding", 4.6,
     "The plasma membrane folds inward in several places, and the folds reach deep into the cell toward the DNA."),
    ("nuc", "Nucleus and ER", 4.6,
     "The folds pinch off from the surface. Some close around the DNA as the nuclear envelope; the rest become the "
     "endoplasmic reticulum."),
    ("eng", "Engulfing", 5.4,
     "The cell engulfs a smaller aerobic bacterium. Instead of digesting it, the host keeps it alive inside a "
     "membrane."),
    ("mito", "Mitochondrion", 5.4,
     "Both partners benefit, and the guest keeps dividing on its own. In time each depends on the other, and the "
     "bacterium has become a mitochondrion."),
    ("chl", "Chloroplast", 5.4,
     "Later the cell takes in a photosynthetic cyanobacterium the same way, and it becomes a chloroplast. Mitochondria "
     "came first: serial endosymbiosis."),
    ("euk", "Ancestral eukaryote", 4.4,
     "The result is an early eukaryote: a nucleus, an endomembrane system, mitochondria and chloroplasts, now working "
     "as a single organism."),
    ("ev", "The evidence", 5.0,
     "Up close, a mitochondrion still looks like a prokaryote: its own DNA, ribosomes and inner membrane like a "
     "bacterium's, and it divides by itself."),
]
for _, _, _, s in STEPS:
    assert len(s) <= 200, (len(s), s)

CSS = r"""<style id="eds-css">
.eds { --ink:#eef3f9; --muted:#9fb0c4; --amber:#f4b860; max-width:900px; margin:18px auto; padding:12px 12px 10px;
  background:#0e1a28; border:1px solid #1f3247; border-radius:12px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif;
  color:var(--ink); clear:both; box-shadow:0 6px 22px rgba(8,18,30,.25); }
.eds * { box-sizing:border-box; }
.eds .eds-title { font-weight:800; font-size:1.02rem; margin:0 0 8px; color:#fff; letter-spacing:.01em; }
.eds .eds-stage { position:relative; border-radius:8px; background:#0b1622; overflow:hidden; }
.eds canvas { display:block; width:100%; height:auto; aspect-ratio:720 / 380; cursor:pointer; }
.eds .eds-sub { margin:0; padding:10px 6px 8px; text-align:center; font-size:.97rem; line-height:1.45; min-height:3.9em; color:#eef3f9; }
.eds .eds-sub b { color:var(--amber); font-weight:800; margin-right:.35em; }
.eds .eds-bar { display:flex; align-items:center; gap:4px; padding:2px 0 0; border-top:1px solid #1f3247; }
.eds button { font:inherit; width:44px; height:44px; min-width:44px; padding:0; border:0; border-radius:50%; cursor:pointer;
  background:transparent; color:#dfe8f2; display:inline-flex; align-items:center; justify-content:center; -webkit-tap-highlight-color:transparent; }
.eds button svg { width:22px; height:22px; fill:currentColor; }
.eds button.eds-play { background:var(--amber); color:#1a1306; }
.eds button.eds-play svg { width:24px; height:24px; }
.eds button:hover { color:#fff; background:rgba(255,255,255,.08); }
.eds button.eds-play:hover { background:#ffc979; color:#1a1306; }
.eds button:focus { outline:none; }
.eds button:focus-visible, .eds input:focus-visible { outline:2px solid #7fb4ff; outline-offset:2px; }
.eds button:disabled { opacity:.35; cursor:default; background:transparent; }
.eds .eds-seek { position:relative; flex:1; height:44px; min-width:80px; margin:0 6px; }
.eds .eds-seek input { position:absolute; inset:0; width:100%; height:44px; margin:0; background:transparent; -webkit-appearance:none; appearance:none; cursor:pointer; }
.eds .eds-seek input::-webkit-slider-runnable-track { height:5px; border-radius:3px; background:linear-gradient(to right, var(--amber) var(--p,0%), #34475d var(--p,0%)); }
.eds .eds-seek input::-moz-range-track { height:5px; border-radius:3px; background:linear-gradient(to right, var(--amber) var(--p,0%), #34475d var(--p,0%)); }
.eds .eds-seek input::-webkit-slider-thumb { -webkit-appearance:none; width:16px; height:16px; margin-top:-5.5px; border-radius:50%; background:#fff; border:0; box-shadow:0 0 0 4px rgba(244,184,96,.3); }
.eds .eds-seek input::-moz-range-thumb { width:16px; height:16px; border-radius:50%; background:#fff; border:0; box-shadow:0 0 0 4px rgba(244,184,96,.3); }
.eds .eds-seek i { position:absolute; top:50%; width:2px; height:11px; margin:-5.5px 0 0 -1px; background:#0e1a28; pointer-events:none; }
.eds .eds-time { font-size:.82rem; font-weight:700; color:var(--muted); font-variant-numeric:tabular-nums; min-width:2.8em; text-align:right; padding-right:4px; }
@media (max-width:600px) {
  .eds { padding:10px 8px 6px; }
  .eds .eds-sub { font-size:.92rem; min-height:5.9em; }
  .eds .eds-time { display:none; }
}
</style>"""

ICON = {
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    "prev": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h2.2v14H6zM9.6 12 19 5v14z"/></svg>',
    "next": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.8 5H18v14h-2.2zM14.4 12 5 19V5z"/></svg>',
}

JS = r"""<script id="eds-js">
(function () {
  var root = document.getElementById('eds'); if (!root) return;
  var ST = JSON.parse(root.querySelector('.eds-data').textContent);
  var cv = root.querySelector('canvas'), ctx = cv.getContext('2d'), sub = root.querySelector('.eds-sub');
  var playB = root.querySelector('.eds-play'), prevB = root.querySelector('.eds-prev'), nextB = root.querySelector('.eds-next');
  var seek = root.querySelector('.eds-seek input'), timeEl = root.querySelector('.eds-time');
  var W = 720, H = 380, CX = 360, CY = 198, R0 = 140, RN = 50, RB = 98;
  var k = 0, f = 0, tt = 0, playing = false, last = 0, raf = 0, seen = true, started = false, clock = 0, i;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ss(a, b, x) { var t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function rnd(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function pol(a, r) { return [CX + r * Math.cos(a), CY + r * Math.sin(a)]; }
  function trace(p, close) { ctx.beginPath(); ctx.moveTo(p[0][0], p[0][1]); for (var j = 1; j < p.length; j++) ctx.lineTo(p[j][0], p[j][1]); if (close) ctx.closePath(); }
  function adiff(a, b) { return Math.atan2(Math.sin(a - b), Math.cos(a - b)); }

  // ---------- the timeline: each part animates for its own length, then holds long enough to read its subtitle ----------
  var START = [], TOT = 0;
  ST.forEach(function (s) { s[4] = Math.max(1.6, s[3].length / 16 - s[2]); START.push(TOT); TOT += s[2] + s[4]; });
  root.setAttribute('data-starts', JSON.stringify(START)); root.setAttribute('data-total', TOT.toFixed(3));
  function locate() {
    k = ST.length - 1; for (var j = 1; j < ST.length; j++) if (tt < START[j]) { k = j - 1; break; }
    f = cl((tt - START[k]) / ST[k][2], 0, 1);
  }

  // ---------- the host cell ----------
  var M_DARK = '#33465c', M_MID = '#a9c0d6', LUMEN = '#eef4f9';
  function memR(a, pockets) {
    var r = R0 * (1 + .011 * Math.sin(3 * a + clock * .7) + .007 * Math.sin(5 * a - clock * 1.1));
    pockets.forEach(function (p) { r -= p.d * Math.exp(-Math.pow(adiff(a, p.a) / p.w, 8)); });
    return r;
  }
  function cellPts(pockets) { var o = []; for (var j = 0; j < 260; j++) { var a = j / 260 * 6.2832; o.push(pol(a, memR(a, pockets))); } return o; }
  function cytoplasm(pts, zs) {
    ctx.save(); trace(pts, true); ctx.shadowColor = 'rgba(255,186,110,.45)'; ctx.shadowBlur = 34 * zs; ctx.fillStyle = '#f5c387'; ctx.fill(); ctx.restore();
    trace(pts, true); var g = ctx.createRadialGradient(CX - 30, CY - 34, 8, CX, CY, R0);
    g.addColorStop(0, '#fff3dc'); g.addColorStop(.68, '#fddfb0'); g.addColorStop(1, '#f5c387'); ctx.fillStyle = g; ctx.fill();
  }
  // cytoplasmic streaming: granules circling slowly, faster near the membrane
  var GR = []; for (i = 0; i < 80; i++) GR.push({ a: rnd(i + 7) * 6.2832, r: 62 + 64 * rnd(i + 31), s: .6 + .8 * rnd(i + 61), z: .9 + 1.4 * rnd(i + 3) });
  function streaming(pts) {
    ctx.save(); trace(pts, true); ctx.clip();
    GR.forEach(function (g) { var a = g.a + clock * .06 * g.s * (g.r / 126), p = pol(a, g.r + 3 * Math.sin(clock * .8 + g.a * 3));
      ctx.beginPath(); ctx.arc(p[0], p[1], g.z, 0, 6.2832); ctx.fillStyle = 'rgba(196,120,52,.30)'; ctx.fill(); });
    ctx.restore();
  }
  // membranes drawn in three passes (dark edge, body, lumen) so the folds open into the plasma membrane and join the
  // nuclear envelope without seams
  function membranes(pieces) {
    ctx.save(); ctx.lineJoin = 'round';
    [[11, M_DARK, 9], [8, M_MID, 6], [3, LUMEN, 0]].forEach(function (pass) {
      pieces.forEach(function (p) {
        if (p.pts.length < 2) return; var w = p.closed ? pass[2] : pass[0]; if (!w) return;
        ctx.globalAlpha = p.a == null ? 1 : p.a; ctx.lineCap = p.cap || 'round'; trace(p.pts, p.closed);
        ctx.lineWidth = w; ctx.strokeStyle = pass[1]; ctx.stroke();
      });
    });
    ctx.restore();
  }
  // the lipid heads of the bilayer, one row on each face, set along the membrane's own normal
  function heads(pts) {
    var n = pts.length; ctx.save();
    for (var j = 0; j < n; j += 3) {
      var p = pts[j], a = pts[(j + n - 1) % n], b = pts[(j + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = dy / l, ny = -dx / l;
      ctx.beginPath(); ctx.arc(p[0] - nx * 5.6, p[1] - ny * 5.6, 1.45, 0, 6.2832); ctx.fillStyle = '#cfe0f0'; ctx.fill();
      ctx.beginPath(); ctx.arc(p[0] + nx * 5.6, p[1] + ny * 5.6, 1.3, 0, 6.2832); ctx.fillStyle = '#8aa5c0'; ctx.fill();
    }
    ctx.restore();
  }
  // the DNA tangle, and the haze around it the figure draws
  var DNA = []; for (i = 0; i <= 300; i++) { var t = i / 300 * 6.2832 * 3;
    DNA.push([25 * Math.sin(1.9 * t + .3) * Math.cos(.47 * t) + 6 * Math.sin(5.1 * t), 23 * Math.cos(2.3 * t) * Math.sin(.61 * t + .9) + 6 * Math.cos(4.3 * t)]); }
  function dna(env) {
    ctx.save(); ctx.translate(CX, CY);
    var g = ctx.createRadialGradient(0, 0, 4, 0, 0, RN + 4); g.addColorStop(0, 'rgba(126,163,196,.55)'); g.addColorStop(.75, 'rgba(126,163,196,' + (.2 + .25 * env).toFixed(2) + ')'); g.addColorStop(1, 'rgba(126,163,196,' + (.32 * env).toFixed(2) + ')');
    ctx.beginPath(); ctx.arc(0, 0, RN + 4, 0, 6.2832); ctx.fillStyle = g; ctx.fill();
    ctx.rotate(Math.sin(clock * .3) * .04);
    trace(DNA, false); ctx.lineJoin = 'round'; ctx.lineWidth = 3.4; ctx.strokeStyle = '#34495e'; ctx.stroke();
    ctx.lineWidth = 1.1; ctx.strokeStyle = '#93abc3'; ctx.stroke(); ctx.restore();
  }
  // the four folds: each runs in from the surface to the DNA, branches, and ends in an arc of the future envelope
  var SITES = [-2.1, -1.0, 1.0, 2.1], RANGE = [[-Math.PI, -1.55], [-1.55, 0], [0, 1.55], [1.55, Math.PI]], PORE = .11;
  function folds(fp, np, pockets) {
    var out = [], grow = ss(0, .62, fp), arcG = .32 * ss(.5, 1, fp) + .68 * ss(0, .7, np), det = ss(.3, .85, np), er = ss(.2, .9, np);
    if (fp <= 0) return out;
    SITES.forEach(function (a, j) {
      var rs = memR(a, pockets) + 4.5, re = RN, pts = [], u0 = det * .2, n = 30;
      function at(u) { var r = lerp(rs, re, u), bend = .13 * Math.sin(Math.PI * u) * (j % 2 ? 1 : -1) + er * .025 * Math.sin(u * 19);
        return pol(a + bend, r); }
      for (var s = 0; s <= n; s++) { var u = s / n; if (u < u0 || u > grow) continue; pts.push(at(u)); }
      if (pts.length > 1) out.push({ pts: pts, cap: u0 > 0 ? 'round' : 'butt' });
      // side branches, the beginnings of the ER sacs
      [.35, .62].forEach(function (ub, b) {
        var bl = 15 * ss(.45 + b * .12, .95, fp) + 3 * er; if (grow < ub || bl < 1) return;
        var p0 = at(ub), dir = a + (b ? 1.35 : -1.35) * (j % 2 ? 1 : -1), bp = [];
        for (var q = 0; q <= 6; q++) { var d = bl * q / 6; bp.push([p0[0] + Math.cos(dir) * d + Math.cos(a) * d * .25, p0[1] + Math.sin(dir) * d + Math.sin(a) * d * .25]); }
        out.push({ pts: bp });
      });
      if (arcG > 0 && grow >= 1) {        // the arc around the DNA
        var lo = a - (a - RANGE[j][0] - PORE) * arcG, hi = a + (RANGE[j][1] - a - PORE) * arcG, ap = [];
        for (var q2 = 0; q2 <= 24; q2++) ap.push(pol(lerp(lo, hi, q2 / 24), RN));
        out.push({ pts: ap });
      }
    });
    return out;
  }

  // ---------- the guests ----------
  function capPts(L, h, pinch) {
    var n = 40, top = [], bot = [], r = h / 2, a = L / 2;
    for (var j = 0; j <= n; j++) {
      var x = -a + L * j / n, ax = Math.abs(x), y = r;
      if (ax > a - r) { var d = (ax - (a - r)) / r; y = r * Math.sqrt(Math.max(0, 1 - d * d)); }
      y *= 1 - (pinch || 0) * Math.exp(-Math.pow(x / (r * .7), 2));
      top.push([x, -y]); bot.push([x, y]);
    }
    return top.concat(bot.reverse());
  }
  function inLocal(x, y, ang, s, fn) { ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s); fn(); ctx.restore(); }
  // a whipping flagellum off the trailing end (+x in the body's own frame)
  function flagellum(x0, len, amp, col, w) {
    ctx.beginPath(); for (var q = 0; q <= 22; q++) { var u = q / 22, x = x0 + len * u, y = amp * u * Math.sin(u * 9 - clock * 13);
      if (q) ctx.lineTo(x, y); else ctx.moveTo(x, y); }
    ctx.lineWidth = w; ctx.strokeStyle = col; ctx.stroke();
  }
  function glow(r, rgb, a) {
    var g = ctx.createRadialGradient(0, 0, r * .2, 0, 0, r); g.addColorStop(0, 'rgba(' + rgb + ',' + a.toFixed(3) + ')'); g.addColorStop(1, 'rgba(' + rgb + ',0)');
    ctx.beginPath(); ctx.arc(0, 0, r, 0, 6.2832); ctx.fillStyle = g; ctx.fill();
  }
  var ML = 54, MH = 26, CL = 60, CH = 30;
  // an aerobic bacterium / mitochondrion: salmon, folded inner membrane, its own DNA ring and ribosomes
  function mito(x, y, ang, o) {
    o = o || {}; var L = o.L || ML, pin = o.pinch || 0;
    inLocal(x, y, ang, o.s || 1, function () {
      if (o.glow) glow(L * .78, '255,150,80', o.glow * (.32 + .14 * Math.sin(clock * 2.4 + x * .05)));
      ctx.globalAlpha = o.a == null ? 1 : o.a; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (o.flag) { ctx.globalAlpha *= o.flag; flagellum(L / 2 - 2, 30, 6, '#b4433a', 1.6); ctx.globalAlpha = o.a == null ? 1 : o.a; }
      if (o.ves) { trace(capPts(L + 9, MH + 9, pin), true); ctx.globalAlpha *= o.ves; ctx.lineWidth = 2; ctx.strokeStyle = M_DARK; ctx.stroke(); ctx.globalAlpha = o.a == null ? 1 : o.a; }
      var g = ctx.createLinearGradient(0, -MH / 2, 0, MH / 2); g.addColorStop(0, '#ffd9cf'); g.addColorStop(1, '#ef9584');
      trace(capPts(L, MH, pin), true); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#b4433a'; ctx.stroke();
      trace(capPts(L - 7, MH - 7, pin), true); ctx.fillStyle = '#f8b7aa'; ctx.fill(); ctx.lineWidth = 1.3; ctx.strokeStyle = '#c65446'; ctx.stroke();
      ctx.strokeStyle = '#c65446'; ctx.lineWidth = 1.5;                         // cristae
      for (var x0 = -L / 2 + 11, c = 0; x0 <= L / 2 - 11; x0 += 6.5, c++) {
        if (pin > .25 && Math.abs(x0) < 6) continue;
        var e = (MH - 7) / 2, sgn = c % 2 ? 1 : -1; ctx.beginPath(); ctx.moveTo(x0, sgn * e); ctx.lineTo(x0, sgn * (e - MH * .42)); ctx.stroke();
      }
      ctx.lineWidth = 1.2; ctx.strokeStyle = '#7c2331'; ctx.beginPath(); ctx.arc(L * .2, 1, 3.3, 0, 6.2832); ctx.stroke();      // DNA ring
      ctx.fillStyle = '#7c2331'; [[-L * .22, 3.5], [-L * .06, -4.5], [L * .05, 4.8], [L * .3, -3.2]].forEach(function (p) { ctx.beginPath(); ctx.arc(p[0], p[1], 1.05, 0, 6.2832); ctx.fill(); });
    });
  }
  // a cyanobacterium / chloroplast: green, stacked thylakoids, its own DNA ring
  function chloro(x, y, ang, o) {
    o = o || {}; var L = o.L || CL, pin = o.pinch || 0;
    inLocal(x, y, ang, o.s || 1, function () {
      if (o.glow) glow(L * .8, '150,230,90', o.glow * (.30 + .12 * Math.sin(clock * 1.7 + y * .05)));
      ctx.globalAlpha = o.a == null ? 1 : o.a; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (o.flag) { ctx.globalAlpha *= o.flag; flagellum(L / 2 - 2, 32, 6, '#2f6b1f', 1.6); ctx.globalAlpha = o.a == null ? 1 : o.a; }
      if (o.ves) { trace(capPts(L + 9, CH + 9, pin), true); ctx.globalAlpha *= o.ves; ctx.lineWidth = 2; ctx.strokeStyle = M_DARK; ctx.stroke(); ctx.globalAlpha = o.a == null ? 1 : o.a; }
      var g = ctx.createLinearGradient(0, -CH / 2, 0, CH / 2); g.addColorStop(0, '#cbe895'); g.addColorStop(1, '#6aa944');
      trace(capPts(L, CH, pin), true); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#2f6b1f'; ctx.stroke();
      trace(capPts(L - 7, CH - 7, pin), true); ctx.lineWidth = 1.1; ctx.strokeStyle = '#3f8a2a'; ctx.stroke();
      ctx.lineWidth = .9; ctx.strokeStyle = '#2f6b1f'; ctx.beginPath(); ctx.moveTo(-L * .36, 0); ctx.lineTo(L * .36, 0); ctx.stroke();
      ctx.fillStyle = '#2f6b1f';
      [-L * .26, 0, L * .26].forEach(function (sx) { if (pin > .25 && sx === 0) return; for (var b = 0; b < 4; b++) ctx.fillRect(sx - 5.5, -7.6 + b * 4.2, 11, 2.4); });
      ctx.lineWidth = 1.1; ctx.strokeStyle = '#1f4f16'; ctx.beginPath(); ctx.arc(L * .13, 9, 2.6, 0, 6.2832); ctx.stroke();
    });
  }
  // dividing: one body stretches and pinches, then two bodies move to where they are going
  function divide(fn, p, a0, a1, a2, r1, r2, L, bump, gl) {
    var t1 = ss(.05, .5, p), t2 = ss(.5, 1, p);
    if (t2 <= 0) { var c = pol(a0, RB); fn(c[0], c[1], a0 + Math.PI / 2, { L: L * (1 + .85 * t1), pinch: .9 * t1, ves: 1, glow: gl }); return; }
    var off = L * .47 / RB;
    [[a0 - off, a1, r1], [a0 + off, a2, r2]].forEach(function (d) {
      var a = lerp(d[0], d[1], t2), r = lerp(RB, d[2], t2) + (bump && Math.abs(d[1] - d[0]) > .6 ? bump * Math.sin(Math.PI * t2) : 0), c = pol(a, r);
      fn(c[0], c[1], a + Math.PI / 2, { L: L * (.94 + .06 * t2), ves: 1, glow: gl });
    });
  }
  // one engulfing: swim up, sink into a pocket of membrane, the pocket seals behind it
  function engulf(p, th, start, L, h) {
    var swim = ss(0, .35, p), sink = ss(.35, .75, p), seal = ss(.75, 1, p), wob = (1 - sink) * Math.sin(clock * 4 + th) * .12;
    var touch = R0 + L / 2 + 5, rc, ang, x, y;
    if (sink <= 0) { var s0 = start, s1 = pol(th, touch); x = lerp(s0[0], s1[0], swim); y = lerp(s0[1], s1[1], swim) + Math.sin(clock * 3) * 4 * (1 - swim);
      ang = lerp(th - 1.1, th, swim) + wob; return { x: x, y: y, ang: ang, pocket: null, ves: 0, flag: 1 }; }
    rc = lerp(touch, R0 - 22, sink); rc = lerp(rc, RB, seal); ang = th + (Math.PI / 2) * seal + wob;
    var c = pol(th, rc), d = Math.max(0, R0 - (rc - L / 2 - 8)) * (1 - ss(0, .7, seal));
    return { x: c[0], y: c[1], ang: ang, pocket: d > .5 ? { a: th, d: d, w: (h / 2 + 11) / Math.max(60, R0 - d * .55) } : null, ves: ss(.2, .9, seal), flag: 1 - ss(.35, .6, p) };
  }

  // ---------- the field around the cell ----------
  var MOTES = []; for (i = 0; i < 54; i++) MOTES.push({ x: rnd(i + 200), y: rnd(i + 300), d: .3 + .7 * rnd(i + 400), ph: rnd(i + 500) * 6.28 });
  var FAR = [{ y: 52, v: 15, x: .1, s: .55, ph: 0 }, { y: 336, v: 11, x: .62, s: .45, ph: 2 }, { y: 120, v: -9, x: .85, s: .4, ph: 4 }, { y: 286, v: -13, x: .3, s: .5, ph: 1 }];
  function field(cam) {
    var g = ctx.createRadialGradient(W / 2, H / 2, 40, W / 2, H / 2, W * .62); g.addColorStop(0, '#16283b'); g.addColorStop(1, '#08111b');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    MOTES.forEach(function (m) {
      var x = ((m.x * (W + 40) + clock * 6 * m.d) % (W + 40)) - 20, y = m.y * H + 7 * Math.sin(clock * .35 + m.ph);
      x = W / 2 + (x - W / 2) * (1 + (cam.z - 1) * m.d * .5); y = H / 2 + (y - H / 2) * (1 + (cam.z - 1) * m.d * .5);
      ctx.beginPath(); ctx.arc(x, y, .5 + 1.4 * m.d, 0, 6.2832); ctx.fillStyle = 'rgba(170,205,235,' + (.12 + .3 * m.d * (.7 + .3 * Math.sin(clock + m.ph))).toFixed(3) + ')'; ctx.fill();
    });
    FAR.forEach(function (b) {      // distant bacteria swimming past, out of focus
      var span = W + 160, x = ((b.x * span + clock * b.v) % span + span) % span - 80, y = b.y + 9 * Math.sin(clock * .5 + b.ph), dir = b.v > 0 ? 0 : Math.PI;
      inLocal(x, y, dir + .12 * Math.sin(clock * 1.3 + b.ph), b.s, function () {
        ctx.save(); ctx.scale(-1, 1); ctx.globalAlpha = .26; flagellum(18, 34, 6, '#8fb5d8', 2); ctx.restore();
        trace(capPts(40, 16, 0), true); ctx.fillStyle = 'rgba(120,165,205,.13)'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(140,185,225,.28)'; ctx.stroke();
      });
    });
  }
  function sunlight(a) {           // shafts of light once the cell has a photosynthesizer
    if (a <= 0) return; ctx.save(); ctx.globalCompositeOperation = 'screen';
    for (var b = 0; b < 5; b++) {
      var x0 = -140 + b * 120 + 18 * Math.sin(clock * .25 + b * 1.7), w0 = 34 + 18 * rnd(b + 9), dx = Math.cos(1.0) * 560, dy = Math.sin(1.0) * 560;
      var g = ctx.createLinearGradient(x0, 0, x0 + dx, dy); g.addColorStop(0, 'rgba(255,238,170,' + (a * (.10 + .05 * Math.sin(clock * .6 + b))).toFixed(3) + ')'); g.addColorStop(1, 'rgba(255,238,170,0)');
      ctx.beginPath(); ctx.moveTo(x0, -10); ctx.lineTo(x0 + w0, -10); ctx.lineTo(x0 + w0 * 2.2 + dx, dy); ctx.lineTo(x0 + dx, dy); ctx.closePath(); ctx.fillStyle = g; ctx.fill();
    }
    ctx.restore();
  }

  // ---------- titles and labels ----------
  function lfs() { return cl(14 * 640 / (cv.clientWidth || 640), 14, 23); }
  function label(x, y, text, tx, ty, align) {   // white on a dark halo, multi-line on \n, with a leader to what it names (world point)
    var fs = lfs(), lines = text.split('\n'), lh = fs * 1.12, sp = tx == null ? null : scr(tx, ty);
    ctx.save(); ctx.font = '800 ' + fs + 'px "Red Hat Display", system-ui, sans-serif'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    var tw = Math.max.apply(null, lines.map(function (s) { return ctx.measureText(s).width; }));
    var x0 = align === 'left' ? x : align === 'right' ? x - tw : x - tw / 2, x1 = x0 + tw, y0 = y - lh * lines.length / 2, y1 = y0 + lh * lines.length;
    if (sp) { var sx = cl(sp[0], x0 - 3, x1 + 3), sy = cl(sp[1], y0, y1); if (sx > x0 - 3 && sx < x1 + 3 && sy > y0 && sy < y1) sy = sp[1] < y ? y0 : y1;
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sp[0], sp[1]); ctx.lineWidth = 3.2; ctx.strokeStyle = 'rgba(8,17,27,.75)'; ctx.stroke(); ctx.lineWidth = 1.3; ctx.strokeStyle = '#f2f6fb'; ctx.stroke();
      ctx.beginPath(); ctx.arc(sp[0], sp[1], 3, 0, 6.2832); ctx.fillStyle = '#f2f6fb'; ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = '#0b1622'; ctx.stroke(); }
    ctx.textAlign = 'left';
    lines.forEach(function (s, j) { var w = ctx.measureText(s).width, lx = x0 + (align === 'left' ? 0 : align === 'right' ? tw - w : (tw - w) / 2), ly = y0 + lh * (j + .5);
      ctx.lineWidth = 5; ctx.strokeStyle = 'rgba(8,17,27,.88)'; ctx.strokeText(s, lx, ly); ctx.fillStyle = '#ffffff'; ctx.fillText(s, lx, ly); });
    ctx.restore();
  }
  function note(x, y, text, a) {          // an amber aside with no leader
    var fs = lfs() * .92, lines = text.split('\n'), lh = fs * 1.15;
    ctx.save(); ctx.globalAlpha = a; ctx.font = '700 ' + fs + 'px "Red Hat Display", system-ui, sans-serif'; ctx.textBaseline = 'middle'; ctx.textAlign = 'right'; ctx.lineJoin = 'round';
    lines.forEach(function (s, j) { var ly = y - lh * (lines.length - 1) / 2 + lh * j; ctx.lineWidth = 5; ctx.strokeStyle = 'rgba(8,17,27,.88)'; ctx.strokeText(s, x, ly); ctx.fillStyle = '#f4b860'; ctx.fillText(s, x, ly); });
    ctx.restore();
  }
  function banner() {                     // the part's title card: slides in as each part starts
    var s = cl(640 / (cv.clientWidth || 640), 1, 1.64), a = ss(0, .5, tt - START[k]), dx = (1 - a) * -14;
    ctx.save(); ctx.globalAlpha = a; ctx.textAlign = 'left'; ctx.textBaseline = 'top'; ctx.lineJoin = 'round';
    ctx.font = '800 ' + (10 * s) + 'px "Red Hat Display", system-ui, sans-serif'; var tag = 'PART ' + (k + 1) + ' OF ' + ST.length;
    ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(8,17,27,.85)'; ctx.strokeText(tag, 16 + dx, 13); ctx.fillStyle = '#f4b860'; ctx.fillText(tag, 16 + dx, 13);
    ctx.font = '900 ' + (16 * s) + 'px "Red Hat Display", system-ui, sans-serif';
    ctx.lineWidth = 5; ctx.strokeText(ST[k][1], 16 + dx, 15 + 12 * s); ctx.fillStyle = '#ffffff'; ctx.fillText(ST[k][1], 16 + dx, 15 + 12 * s);
    ctx.restore();
  }
  function arrowTo(x0, y0, x1, y1, col) {        // the figure's fat entry arrow
    var a = Math.atan2(y1 - y0, x1 - x0), l = Math.hypot(x1 - x0, y1 - y0);
    ctx.save(); ctx.translate(x0, y0); ctx.rotate(a); ctx.beginPath();
    ctx.moveTo(0, -4); ctx.lineTo(l - 13, -4); ctx.lineTo(l - 13, -10); ctx.lineTo(l, 0); ctx.lineTo(l - 13, 10); ctx.lineTo(l - 13, 4); ctx.lineTo(0, 4); ctx.closePath();
    ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = 'rgba(10,20,30,.7)'; ctx.stroke(); ctx.restore();
  }

  // ---------- the camera: a world point held at a screen point, at a zoom ----------
  var cam = { fx: CX, fy: CY, sx: CX, sy: CY, z: 1 };
  function scr(x, y) { return [(x - cam.fx) * cam.z + cam.sx, (y - cam.fy) * cam.z + cam.sy]; }
  function camera(em, ec, zp) {
    cam = { fx: CX, fy: CY, sx: CX, sy: CY, z: 1 };
    if (k === 0) cam.z = 1 + .95 * (1 - ss(0, .8, f));                       // open close on the DNA and pull back
    else if (k === 3 || k === 5) {                                           // lean in on the engulfing, then settle
      var p = k === 3 ? em : ec, h = (tt - START[k] - ST[k][2]) / ST[k][4], q = pol(k === 3 ? TH_M : TH_C, R0);
      cam.fx = cam.sx = q[0]; cam.fy = cam.sy = q[1]; cam.z = 1 + .22 * ss(.2, .55, p) * (1 - ss(0, .7, h));
    } else if (k === 7) {                                                    // close in on one mitochondrion
      var tg = pol(MA, RB), e = ss(0, .55, zp); cam.fx = tg[0]; cam.fy = tg[1]; cam.sx = lerp(tg[0], 232, e); cam.sy = lerp(tg[1], 196, e); cam.z = 1 + 2 * e;
    }
  }

  // ---------- the scene ----------
  var TH_M = .02, TH_C = Math.PI - .02, MA = -.34, MB = .34, MC = 1.57, CA = Math.PI + .38, CB = Math.PI - .38;
  var START_M = pol(-.42, 330), START_C = pol(Math.PI + .42, 330);
  var FOOD = []; for (i = 0; i < 12; i++) FOOD.push({ a: rnd(i) * 6.2832, r: 72 + 40 * rnd(i + 50), ph: rnd(i + 90), out: i % 3 === 0 });
  function draw() {
    var dpr = Math.max(1, window.devicePixelRatio || 1), w = cv.clientWidth || 720;
    if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(w * dpr * H / W); }
    var sc = cv.width / W; ctx.setTransform(sc, 0, 0, sc, 0, 0); ctx.clearRect(0, 0, W, H);
    var F = function (n) { return k > n ? 1 : k === n ? f : 0; };
    var fp = F(1), np = F(2), em = F(3), mp = F(4), ec = F(5), ep = F(6), zp = F(7);
    camera(em, ec, zp);
    field(cam);
    var M = em > 0 && em < 1 ? engulf(em, TH_M, START_M, ML, MH) : null, C = ec > 0 && ec < 1 ? engulf(ec, TH_C, START_C, CL, CH) : null;
    var pockets = []; if (M && M.pocket) pockets.push(M.pocket); if (C && C.pocket) pockets.push(C.pocket);
    var mg = ss(0, .3, mp), cg = ss(.8, 1, ec);                               // the glow of a partner at work
    ctx.save(); ctx.translate(cam.sx - cam.fx * cam.z, cam.sy - cam.fy * cam.z); ctx.scale(cam.z, cam.z);
    var pts = cellPts(pockets); cytoplasm(pts, sc * cam.z); streaming(pts);
    dna(ss(.4, 1, np));
    // the guests, under the membrane passes so the pocket's rim lies over them
    var gs = [];
    if (M) gs.push(function () { mito(M.x, M.y, M.ang, { ves: M.ves, flag: M.flag }); });
    else if (em >= 1) {
      if (mp <= 0) { var c0 = pol(TH_M, RB); gs.push(function () { mito(c0[0], c0[1], TH_M + Math.PI / 2, { ves: 1 }); }); }
      else if (ep <= 0) gs.push(function () { divide(mito, ss(.4, 1, mp), TH_M, MA, MB, RB, RB, ML, 0, mg); });
      else { var ca = pol(MA, RB); gs.push(function () { mito(ca[0], ca[1], MA + Math.PI / 2, { ves: 1, glow: mg }); });
        gs.push(function () { divide(mito, ss(.35, 1, ep), MB, MB, MC, RB, RB, ML, 24, mg); }); }
    }
    if (C) gs.push(function () { chloro(C.x, C.y, C.ang, { ves: C.ves, flag: C.flag, glow: cg }); });
    else if (ec >= 1) {
      if (ep <= 0) { var c1 = pol(TH_C, RB); gs.push(function () { chloro(c1[0], c1[1], TH_C + Math.PI / 2, { ves: 1, glow: 1 }); }); }
      else gs.push(function () { divide(chloro, ss(0, .65, ep), TH_C, CA, CB, RB, RB, CL, 0, 1); });
    }
    // membranes: the plasma membrane and the folds, then whatever is inside on top
    membranes([{ pts: pts, closed: true }].concat(folds(fp, np, pockets)));
    heads(pts);
    if (np > .4) {                       // pores in the envelope
      ctx.save(); ctx.globalAlpha = ss(.4, 1, np); ctx.fillStyle = '#c7d6e5';
      RANGE.forEach(function (rg) { var p = pol(rg[0], RN); ctx.beginPath(); ctx.arc(p[0], p[1], 2.2, 0, 6.2832); ctx.fill(); }); ctx.restore();
    }
    // food in, benefit out, while the two settle in
    if (mp > 0 && mp < .55) {
      var ma = pol(TH_M, RB), ex = Math.sin(Math.PI * cl(mp / .55, 0, 1));
      FOOD.forEach(function (d) { var t = (d.ph + clock * .45) % 1, s = pol(d.a, d.r), x0 = d.out ? ma[0] : s[0], y0 = d.out ? ma[1] : s[1], x1 = d.out ? s[0] : ma[0], y1 = d.out ? s[1] : ma[1];
        var al = ex * (d.out ? 1 - t * t : Math.sin(Math.PI * t)); ctx.beginPath(); ctx.arc(lerp(x0, x1, t), lerp(y0, y1, t), d.out ? 3.4 : 3.8, 0, 6.2832);
        ctx.fillStyle = d.out ? 'rgba(246,190,40,' + al.toFixed(2) + ')' : 'rgba(196,104,44,' + al.toFixed(2) + ')'; ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(120,70,20,' + (al * .6).toFixed(2) + ')'; ctx.stroke(); });
    }
    gs.forEach(function (g) { g(); });
    // entry arrows, like the figure's
    if (M && em < .5) { var aa = 1 - ss(.3, .45, em), p0 = pol(-.95, R0 + 70), p1 = pol(-.5, R0 + 24); ctx.save(); ctx.globalAlpha = aa; arrowTo(p0[0], p0[1], p1[0], p1[1], '#f08f80'); ctx.restore(); }
    if (C && ec < .5) { var ab = 1 - ss(.3, .45, ec), q0 = pol(Math.PI + .95, R0 + 70), q1 = pol(Math.PI + .5, R0 + 24); ctx.save(); ctx.globalAlpha = ab; arrowTo(q0[0], q0[1], q1[0], q1[1], '#9cc15a'); ctx.restore(); }
    ctx.restore();
    sunlight(k < 5 ? 0 : k === 5 ? ss(.05, .5, ec) : k === 7 ? .5 * (1 - ss(0, .4, zp)) : .8);
    // the lens: darkened corners
    var vg = ctx.createRadialGradient(W / 2, H / 2, H * .42, W / 2, H / 2, W * .6); vg.addColorStop(0, 'rgba(4,9,15,0)'); vg.addColorStop(1, 'rgba(4,9,15,.55)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);

    banner();
    if (k === 0 && f > .8) { label(120, 140, 'DNA\n(no nucleus)', CX - 22, CY - 14); label(600, 320, 'Plasma membrane', CX + R0 * .72, CY + R0 * .69); }
    if (k === 1 && fp > .35) { var fs1 = pol(-1.0, R0 - 30); label(600, 72, 'Membrane\nfolds inward', fs1[0] + 4, fs1[1]); }
    if (k === 2 && np > .6) { var ne = pol(.5, RN); label(600, 300, 'Nuclear\nenvelope', ne[0] + 5, ne[1] + 4); var er1 = pol(-2.1, RN + 46); label(110, 130, 'Endoplasmic\nreticulum', er1[0] - 4, er1[1] - 2); }
    if (k === 3 && M && em < .75) label(600, 330, 'Aerobic\nbacterium', M.x + 10, M.y + 12);
    if (k === 3 && em > .8) { var mm = pol(TH_M, RB); label(600, 330, 'Kept, not\ndigested', mm[0] + 8, mm[1] + 12); }
    if (k === 4 && mp < .55 && mp > .05) { var bm = pol(TH_M, RB); label(600, 76, 'Both partners\nbenefit', bm[0] + 10, bm[1] - 22); }
    if (k === 4 && mp > .75) { var m1 = pol(MB, RB); label(600, 330, 'Mitochondria', m1[0] + 6, m1[1] + 10); }
    if (k === 5 && C && ec < .75) label(110, 330, 'Cyanobacterium', C.x - 8, C.y + 12);
    if (k === 5 && ec > .8) { var cc = pol(TH_C, RB); label(110, 330, 'Chloroplast', cc[0] - 8, cc[1] + 12); }
    if (k === 6 && ep > .7) {
      var l1 = pol(-1.45, RN - 6); label(432, 32, 'Nucleus', l1[0], l1[1] - 2, 'left');
      var l2 = pol(-2.1, RN + 46); label(100, 130, 'Endoplasmic\nreticulum', l2[0] - 4, l2[1]);
      var l3 = pol(MA, RB); label(625, 110, 'Mitochondria', l3[0] + 20, l3[1] - 6);
      var l4 = pol(CB, RB); label(100, 330, 'Chloroplasts', l4[0] - 18, l4[1] + 6);
      note(704, 318, 'The first eukaryotes:\nabout 2.1 billion\nyears ago', ss(.85, 1, ep));
    }
    if (k === 7 && zp > .55) {
      var ang = MA + Math.PI / 2, ct = pol(MA, RB);
      var loc = function (lx, ly) { return [ct[0] + lx * Math.cos(ang) - ly * Math.sin(ang), ct[1] + lx * Math.sin(ang) + ly * Math.cos(ang)]; };
      var dr = loc(ML * .2 + 3.3, 1), rb = loc(-ML * .22, 3.5), im = loc(-ML * .5 + 11 + 6.5 * 6, -(MH - 7) / 2 + 3);
      var lab = [['Ribosomes like\na prokaryote’s', rb], ['Its own DNA,\na ring like a bacterium’s', dr], ['Inner membrane\nlike a bacterium’s', im]];
      lab.sort(function (a, b) { return scr(a[1][0], a[1][1])[1] - scr(b[1][0], b[1][1])[1]; });
      lab.forEach(function (l, j) { label(565, [78, 200, 322][j], l[0], l[1][0], l[1][1]); });
    }
  }

  // ---------- the player ----------
  var SVG = { play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    pause: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 5h4v14h-4zM13.5 5h4v14h-4z"/></svg>',
    replay: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5V1.5L7 6l5 4.5V7a5.5 5.5 0 1 1-5.5 5.5h-2A7.5 7.5 0 1 0 12 5z"/></svg>' };
  var marks = root.querySelector('.eds-seek'); START.forEach(function (s, j) { if (!j) return; var m = document.createElement('i'); m.style.left = 'calc(8px + (100% - 16px) * ' + (s / TOT).toFixed(4) + ')'; marks.appendChild(m); });
  var shown = -1, icon = '';
  function ui() {
    var p = tt / TOT; seek.value = Math.round(p * 1000); seek.style.setProperty('--p', (p * 100).toFixed(2) + '%');
    seek.setAttribute('aria-valuetext', ST[k][1] + ', part ' + (k + 1) + ' of ' + ST.length);
    if (shown !== k) { shown = k; sub.innerHTML = '<b>' + ST[k][1] + '</b>' + ST[k][3]; if (timeEl) timeEl.textContent = (k + 1) + ' / ' + ST.length; }
    var ic = playing ? 'pause' : tt >= TOT ? 'replay' : 'play';
    if (ic !== icon) { icon = ic; playB.innerHTML = SVG[ic]; playB.setAttribute('aria-label', ic === 'pause' ? 'Pause' : ic === 'replay' ? 'Play again' : 'Play'); }
    prevB.disabled = tt <= 0; nextB.disabled = k >= ST.length - 1;
  }
  function jump(t) { tt = cl(t, 0, TOT); locate(); ui(); draw(); }
  function frame(now) {
    raf = 0; var dt = Math.min(.05, (now - last) / 1000); last = now;
    if (seen && !reduce) clock += dt;
    if (playing && seen) { tt += dt; if (tt >= TOT) { tt = TOT; playing = false; } locate(); ui(); }
    draw();
    if (seen && (playing || !reduce)) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setPlay(v) { playing = v; started = true; ui(); kick(); }
  function toggle() { if (playing) { setPlay(false); return; } if (tt >= TOT) jump(0); setPlay(true); }
  playB.addEventListener('click', toggle);
  cv.addEventListener('click', toggle);
  prevB.addEventListener('click', function () { jump(tt - START[k] > 1.2 || k === 0 ? START[k] : START[k - 1]); setPlay(true); });
  nextB.addEventListener('click', function () { if (k < ST.length - 1) { jump(START[k + 1]); setPlay(true); } });
  seek.addEventListener('input', function () { playing = false; started = true; jump(seek.value / 1000 * TOT); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    seen = es[0].isIntersecting; if (seen && !started && !reduce) setPlay(true); if (seen) kick();
  }, { threshold: .35 }).observe(root);
  else if (!reduce) setPlay(true);
  window.addEventListener('resize', function () { draw(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  if (reduce) { started = true; jump(START[0] + ST[0][2]); } else jump(0);
  kick();
})();
</script>"""


def widget(img):
    return (f'<div class="eds" id="eds">\n<p class="eds-title">From Prokaryote to Eukaryote</p>\n'
            f'<div class="eds-stage"><canvas width="720" height="380" role="img" aria-label="An ancestral prokaryote folds its '
            f'membrane inward to form a nucleus and endoplasmic reticulum, then engulfs an aerobic bacterium that becomes a '
            f'mitochondrion and a cyanobacterium that becomes a chloroplast."></canvas>'
            f'<noscript>{img.strip()}</noscript></div>\n'
            f'<p class="eds-sub" aria-live="polite"></p>\n'
            f'<div class="eds-bar">'
            f'<button type="button" class="eds-play" aria-label="Play">{ICON["play"]}</button>'
            f'<button type="button" class="eds-prev" aria-label="Previous part">{ICON["prev"]}</button>'
            f'<button type="button" class="eds-next" aria-label="Next part">{ICON["next"]}</button>'
            f'<div class="eds-seek"><input type="range" min="0" max="1000" step="1" value="0" '
            f'aria-label="Position in the animation"></div>'
            f'<span class="eds-time" aria-hidden="true"></span></div>\n'
            f'<script type="application/json" class="eds-data">{json.dumps([list(s) for s in STEPS])}</script>\n'
            f'{CSS}\n{JS}\n</div>')
