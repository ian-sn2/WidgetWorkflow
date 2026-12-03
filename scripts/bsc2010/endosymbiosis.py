"""BSC2010 Module 6: the origin of eukaryotes as one animated cell (2026-12-03).

Replaces the chapter's endosymbiosis figure (image 04, four cut-away cells in a row). Here it is one cell that changes
in front of the reader, in the figure's own order and colours:
  1. an ancestral prokaryote, its DNA loose in the cytoplasm;
  2. the plasma membrane folds inward toward the DNA;
  3. the folds pinch off and become the nuclear envelope (with pores) and the endoplasmic reticulum;
  4. an aerobic bacterium is engulfed and, instead of being digested, kept inside a membrane;
  5. both partners benefit and the bacterium keeps dividing on its own: it has become a mitochondrion;
  6. later a cyanobacterium is taken in the same way and becomes a chloroplast (mitochondria first: serial
     endosymbiosis);
  7. the ancestral eukaryote, labelled;
  8. a zoom into one mitochondrion for the evidence the chapter lists: its own DNA, prokaryote-like ribosomes and a
     prokaryote-like inner membrane.
Everything is drawn on a canvas each frame from (step, progress), so Back/Next and the step chips jump anywhere.
All step text is original wording written from the chapter's own section on the emergence of eukaryotes.
"""
import json

STEPS = [
    ("pro", "Ancestral prokaryote", 3.0,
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
.eds { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; --nav:#2f5d7c; max-width:900px; margin:18px auto; padding:12px 14px 14px;
  background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.eds * { box-sizing:border-box; }
.eds .eds-title { font-weight:800; font-size:1.02rem; margin:0 0 8px; }
.eds button { font:inherit; font-size:.9rem; font-weight:700; min-height:38px; padding:6px 14px; border-radius:8px; cursor:pointer;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; -webkit-tap-highlight-color:transparent; }
.eds button:focus { outline:none; }
.eds button:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.eds button:disabled { opacity:.45; cursor:default; }
.eds .eds-stage { position:relative; border:1px solid var(--rule); border-radius:8px; background:#fbfcfe; overflow:hidden; }
.eds canvas { display:block; width:100%; height:auto; aspect-ratio:720 / 380; }
.eds .eds-chips { display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 0; padding:0; list-style:none; }
.eds .eds-chips button { font-size:.8rem; font-weight:700; min-height:30px; padding:3px 10px; border-radius:999px; color:var(--muted); border-color:var(--rule); background:#f7f8fb; }
.eds .eds-chips button.done { color:var(--ink); background:#eef3fa; border-color:#cfdcee; }
.eds .eds-chips button.cur { color:#fff; background:#1f4e8c; border-color:#1f4e8c; }
.eds .eds-ctl { display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 0; }
.eds .eds-ctl .pri { background:#1f4e8c; border-color:#1f4e8c; color:#fff; min-width:6.2em; }
.eds .eds-say { margin:10px 0 0; padding:8px 12px; border-left:4px solid #7aa34a; background:#f6f9f1; border-radius:0 8px 8px 0;
  font-size:.95rem; line-height:1.42; min-height:4.4em; }
.eds .eds-say b { display:block; font-weight:800; }
.eds .eds-say .n { color:var(--muted); font-weight:600; font-variant-numeric:tabular-nums; }
@media (max-width:600px) {
  .eds { padding:10px 10px 12px; }
  .eds button { min-height:44px; }
  .eds .eds-chips button { min-height:44px; padding:3px 12px; }
  .eds .eds-ctl button { flex:1; }
}
</style>"""

JS = r"""<script id="eds-js">
(function () {
  var root = document.getElementById('eds'); if (!root) return;
  var ST = JSON.parse(root.querySelector('.eds-data').textContent);
  var cv = root.querySelector('canvas'), ctx = cv.getContext('2d'), say = root.querySelector('.eds-say'), chipsEl = root.querySelector('.eds-chips');
  var playB = root.querySelector('.eds-play'), backB = root.querySelector('.eds-back'), nextB = root.querySelector('.eds-next');
  var W = 720, H = 380, CX = 360, CY = 198, R0 = 140, RN = 50, RB = 98;
  var k = 0, f = 0, playing = false, last = 0, raf = 0, seen = true, clock = 0, i;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ss(a, b, x) { var t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function rnd(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function pol(a, r) { return [CX + r * Math.cos(a), CY + r * Math.sin(a)]; }
  function trace(p, close) { ctx.beginPath(); ctx.moveTo(p[0][0], p[0][1]); for (var j = 1; j < p.length; j++) ctx.lineTo(p[j][0], p[j][1]); if (close) ctx.closePath(); }
  function adiff(a, b) { return Math.atan2(Math.sin(a - b), Math.cos(a - b)); }

  // ---------- the host cell ----------
  var BG = '#fbfcfe', M_DARK = '#33465c', M_MID = '#a9c0d6', LUMEN = '#eef4f9';
  function memR(a, pockets) {
    var r = R0 * (1 + .011 * Math.sin(3 * a + clock * .7) + .007 * Math.sin(5 * a - clock * 1.1));
    pockets.forEach(function (p) { r -= p.d * Math.exp(-Math.pow(adiff(a, p.a) / p.w, 8)); });
    return r;
  }
  function cellPts(pockets) { var o = []; for (var j = 0; j < 260; j++) { var a = j / 260 * 6.2832; o.push(pol(a, memR(a, pockets))); } return o; }
  function cytoplasm(pts) {
    trace(pts, true); var g = ctx.createRadialGradient(CX - 30, CY - 34, 8, CX, CY, R0);
    g.addColorStop(0, '#fff3dc'); g.addColorStop(.68, '#fddfb0'); g.addColorStop(1, '#f5c387'); ctx.fillStyle = g; ctx.fill();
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
  var ML = 54, MH = 26, CL = 60, CH = 30;
  // an aerobic bacterium / mitochondrion: salmon, folded inner membrane, its own DNA ring and ribosomes
  function mito(x, y, ang, o) {
    o = o || {}; var L = o.L || ML, pin = o.pinch || 0;
    inLocal(x, y, ang, o.s || 1, function () {
      ctx.globalAlpha = o.a == null ? 1 : o.a; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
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
      ctx.globalAlpha = o.a == null ? 1 : o.a; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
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
  function divide(fn, p, a0, a1, a2, r1, r2, L, bump) {
    var t1 = ss(.05, .5, p), t2 = ss(.5, 1, p);
    if (t2 <= 0) { var c = pol(a0, RB); fn(c[0], c[1], a0 + Math.PI / 2, { L: L * (1 + .85 * t1), pinch: .9 * t1, ves: 1 }); return; }
    var off = L * .47 / RB;
    [[a0 - off, a1, r1], [a0 + off, a2, r2]].forEach(function (d) {
      var a = lerp(d[0], d[1], t2), r = lerp(RB, d[2], t2) + (bump && Math.abs(d[1] - d[0]) > .6 ? bump * Math.sin(Math.PI * t2) : 0), c = pol(a, r);
      fn(c[0], c[1], a + Math.PI / 2, { L: L * (.94 + .06 * t2), ves: 1 });
    });
  }
  // one engulfing: swim up, sink into a pocket of membrane, the pocket seals behind it
  function engulf(p, th, start, L, h) {
    var swim = ss(0, .35, p), sink = ss(.35, .75, p), seal = ss(.75, 1, p), wob = (1 - sink) * Math.sin(clock * 4 + th) * .12;
    var touch = R0 + L / 2 + 5, rc, ang, x, y;
    if (sink <= 0) { var s0 = start, s1 = pol(th, touch); x = lerp(s0[0], s1[0], swim); y = lerp(s0[1], s1[1], swim) + Math.sin(clock * 3) * 4 * (1 - swim);
      ang = lerp(th - 1.1, th, swim) + wob; return { x: x, y: y, ang: ang, pocket: null, ves: 0 }; }
    rc = lerp(touch, R0 - 22, sink); rc = lerp(rc, RB, seal); ang = th + (Math.PI / 2) * seal + wob;
    var c = pol(th, rc), d = Math.max(0, R0 - (rc - L / 2 - 8)) * (1 - ss(0, .7, seal));
    return { x: c[0], y: c[1], ang: ang, pocket: d > .5 ? { a: th, d: d, w: (h / 2 + 11) / Math.max(60, R0 - d * .55) } : null, ves: ss(.2, .9, seal) };
  }

  // ---------- labels ----------
  function label(x, y, text, tx, ty, align) {   // navy, on a halo, multi-line on \n, with a leader to what it names
    var fs = cl(14 * 640 / (cv.clientWidth || 640), 14, 23), lines = text.split('\n'), lh = fs * 1.12;
    ctx.save(); ctx.font = '800 ' + fs + 'px "Red Hat Display", system-ui, sans-serif'; ctx.textBaseline = 'middle';
    var tw = Math.max.apply(null, lines.map(function (s) { return ctx.measureText(s).width; }));
    var x0 = align === 'left' ? x : align === 'right' ? x - tw : x - tw / 2, x1 = x0 + tw, y0 = y - lh * lines.length / 2, y1 = y0 + lh * lines.length;
    if (tx != null) { var sx = cl(tx, x0 - 3, x1 + 3), sy = cl(ty, y0, y1); if (sx > x0 - 3 && sx < x1 + 3 && sy > y0 && sy < y1) sy = ty < y ? y0 : y1;
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(tx, ty); ctx.lineWidth = 1.1; ctx.strokeStyle = '#1c2a44'; ctx.stroke();
      ctx.beginPath(); ctx.arc(tx, ty, 2.3, 0, 6.2832); ctx.fillStyle = '#1c2a44'; ctx.fill(); }
    ctx.textAlign = 'left';
    lines.forEach(function (s, j) { var w = ctx.measureText(s).width, lx = x0 + (align === 'left' ? 0 : align === 'right' ? tw - w : (tw - w) / 2), ly = y0 + lh * (j + .5);
      ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(251,252,254,.95)'; ctx.strokeText(s, lx, ly); ctx.fillStyle = '#1c2a44'; ctx.fillText(s, lx, ly); });
    ctx.restore();
  }
  function banner(text) {
    var fs = cl(15 * 640 / (cv.clientWidth || 640), 15, 24);
    ctx.save(); ctx.font = '900 ' + fs + 'px "Red Hat Display", system-ui, sans-serif'; ctx.textAlign = 'left'; ctx.textBaseline = 'top';
    ctx.lineWidth = 5; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(251,252,254,.95)'; ctx.strokeText(text, 16, 14); ctx.fillStyle = '#2f5d7c'; ctx.fillText(text, 16, 14); ctx.restore();
  }
  function arrowTo(x0, y0, x1, y1, col) {        // the figure's fat entry arrow
    var a = Math.atan2(y1 - y0, x1 - x0), l = Math.hypot(x1 - x0, y1 - y0);
    ctx.save(); ctx.translate(x0, y0); ctx.rotate(a); ctx.beginPath();
    ctx.moveTo(0, -4); ctx.lineTo(l - 13, -4); ctx.lineTo(l - 13, -10); ctx.lineTo(l, 0); ctx.lineTo(l - 13, 10); ctx.lineTo(l - 13, 4); ctx.lineTo(0, 4); ctx.closePath();
    ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = 'rgba(40,50,60,.6)'; ctx.stroke(); ctx.restore();
  }

  // ---------- the scene ----------
  var TH_M = .02, TH_C = Math.PI - .02, MA = -.34, MB = .34, MC = 1.57, CA = Math.PI + .38, CB = Math.PI - .38;
  var START_M = pol(-.42, 300), START_C = pol(Math.PI + .42, 300);
  var FOOD = []; for (i = 0; i < 12; i++) FOOD.push({ a: rnd(i) * 6.2832, r: 72 + 40 * rnd(i + 50), ph: rnd(i + 90), out: i % 3 === 0 });
  function draw() {
    var dpr = Math.max(1, window.devicePixelRatio || 1), w = cv.clientWidth || 720;
    if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(w * dpr * H / W); }
    var sc = cv.width / W; ctx.setTransform(sc, 0, 0, sc, 0, 0); ctx.clearRect(0, 0, W, H);
    var F = function (n) { return k > n ? 1 : k === n ? f : 0; };
    var fp = F(1), np = F(2), em = F(3), mp = F(4), ec = F(5), ep = F(6), zp = F(7);
    var M = em > 0 && em < 1 ? engulf(em, TH_M, START_M, ML, MH) : null, C = ec > 0 && ec < 1 ? engulf(ec, TH_C, START_C, CL, CH) : null;
    var pockets = []; if (M && M.pocket) pockets.push(M.pocket); if (C && C.pocket) pockets.push(C.pocket);
    // the camera: the last step closes in on one mitochondrion
    var z = 1 + 2.0 * ss(0, .55, zp), tgt = pol(MA, RB), SX = 232, SY = 196, e = ss(0, .55, zp);
    function scr(x, y) { return [(x - tgt[0]) * z + lerp(tgt[0], SX, e), (y - tgt[1]) * z + lerp(tgt[1], SY, e)]; }
    ctx.save(); var o0 = scr(0, 0); ctx.translate(o0[0], o0[1]); ctx.scale(z, z);
    var pts = cellPts(pockets); cytoplasm(pts);
    dna(ss(.4, 1, np));
    // the guests, under the membrane passes so the pocket's rim lies over them
    var mg = [];
    if (M) mg.push(function () { mito(M.x, M.y, M.ang, { ves: M.ves }); });
    else if (em >= 1) {
      if (mp <= 0) { var c0 = pol(TH_M, RB); mg.push(function () { mito(c0[0], c0[1], TH_M + Math.PI / 2, { ves: 1 }); }); }
      else if (ep <= 0) mg.push(function () { divide(mito, ss(.4, 1, mp), TH_M, MA, MB, RB, RB, ML); });
      else { var ca = pol(MA, RB); mg.push(function () { mito(ca[0], ca[1], MA + Math.PI / 2, { ves: 1 }); });
        mg.push(function () { divide(mito, ss(.35, 1, ep), MB, MB, MC, RB, RB, ML, 24); }); }
    }
    if (C) mg.push(function () { chloro(C.x, C.y, C.ang, { ves: C.ves }); });
    else if (ec >= 1) {
      if (ep <= 0) { var c1 = pol(TH_C, RB); mg.push(function () { chloro(c1[0], c1[1], TH_C + Math.PI / 2, { ves: 1 }); }); }
      else mg.push(function () { divide(chloro, ss(0, .65, ep), TH_C, CA, CB, RB, RB, CL); });
    }
    // membranes: the plasma membrane and the folds, then whatever is inside on top
    membranes([{ pts: pts, closed: true }].concat(folds(fp, np, pockets)));
    if (np > .4) {                       // pores in the envelope
      ctx.save(); ctx.globalAlpha = ss(.4, 1, np); ctx.fillStyle = '#c7d6e5';
      RANGE.forEach(function (rg) { var p = pol(rg[0], RN); ctx.beginPath(); ctx.arc(p[0], p[1], 2.2, 0, 6.2832); ctx.fill(); }); ctx.restore();
    }
    // food in, benefit out, while the two settle in
    if (mp > 0 && mp < .55) {
      var ma = pol(TH_M, RB), ex = Math.sin(Math.PI * cl(mp / .55, 0, 1));
      FOOD.forEach(function (d, j) { var t = (d.ph + clock * .45) % 1, s = pol(d.a, d.r), x0 = d.out ? ma[0] : s[0], y0 = d.out ? ma[1] : s[1], x1 = d.out ? s[0] : ma[0], y1 = d.out ? s[1] : ma[1];
        var al = ex * (d.out ? 1 - t * t : Math.sin(Math.PI * t)); ctx.beginPath(); ctx.arc(lerp(x0, x1, t), lerp(y0, y1, t), d.out ? 3.4 : 3.8, 0, 6.2832);
        ctx.fillStyle = d.out ? 'rgba(246,190,40,' + al.toFixed(2) + ')' : 'rgba(196,104,44,' + al.toFixed(2) + ')'; ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(120,70,20,' + (al * .6).toFixed(2) + ')'; ctx.stroke(); });
    }
    mg.forEach(function (g) { g(); });
    ctx.restore();

    // entry arrows, like the figure's
    if (M && em < .5) { var aa = 1 - ss(.35, .5, em), p0 = pol(-.95, R0 + 70), p1 = pol(-.5, R0 + 24); ctx.save(); ctx.globalAlpha = aa; arrowTo(p0[0], p0[1], p1[0], p1[1], '#f08f80'); ctx.restore(); }
    if (C && ec < .5) { var ab = 1 - ss(.35, .5, ec), q0 = pol(Math.PI + .95, R0 + 70), q1 = pol(Math.PI + .5, R0 + 24); ctx.save(); ctx.globalAlpha = ab; arrowTo(q0[0], q0[1], q1[0], q1[1], '#9cc15a'); ctx.restore(); }

    // titles and names
    banner(k <= 0 ? 'ANCESTRAL PROKARYOTE' : k <= 2 ? 'INFOLDING OF THE PLASMA MEMBRANE' : k <= 5 ? 'ENDOSYMBIOSIS' : k === 7 && zp > .3 ? 'UP CLOSE: A MITOCHONDRION' : 'ANCESTRAL EUKARYOTE');
    if (k === 0) { label(130, 110, 'DNA\n(no nucleus)', CX - 22, CY - 14); label(600, 320, 'Plasma membrane', CX + R0 * .72, CY + R0 * .69); }
    if (k === 1 && fp > .35) { var fs1 = pol(-1.0, R0 - 30); label(600, 60, 'Membrane\nfolds inward', fs1[0] + 4, fs1[1]); }
    if (k === 2 && np > .6) { var ne = pol(.5, RN); label(600, 300, 'Nuclear\nenvelope', ne[0] + 5, ne[1] + 4); var er1 = pol(-2.1, RN + 46); label(110, 80, 'Endoplasmic\nreticulum', er1[0] - 4, er1[1] - 2); }
    if (k === 3 && M) { if (em < .75) label(600, 330, 'Aerobic\nbacterium', M.x + 10, M.y + 12); }
    if (k === 3 && em > .8) { var mm = pol(TH_M, RB); label(600, 330, 'Kept, not\ndigested', mm[0] + 8, mm[1] + 12); }
    if (k === 4 && mp < .55 && mp > .05) { var bm = pol(TH_M, RB); label(600, 70, 'Both partners\nbenefit', bm[0] + 10, bm[1] - 22); }
    if (k === 4 && mp > .75) { var m1 = pol(MB, RB); label(600, 330, 'Mitochondria', m1[0] + 6, m1[1] + 10); }
    if (k === 5 && C) { if (ec < .75) label(110, 330, 'Cyanobacterium', C.x - 8, C.y + 12); }
    if (k === 5 && ec > .8) { var cc = pol(TH_C, RB); label(110, 330, 'Chloroplast', cc[0] - 8, cc[1] + 12); }
    if (k === 6 && ep > .7) {
      var l1 = pol(-1.45, RN - 6); label(432, 32, 'Nucleus', l1[0], l1[1] - 2, 'left');
      var l2 = pol(-2.1, RN + 46); label(100, 120, 'Endoplasmic\nreticulum', l2[0] - 4, l2[1]);
      var l3 = pol(MA, RB); label(625, 110, 'Mitochondria', l3[0] + 20, l3[1] - 6);
      var l4 = pol(CB, RB); label(100, 330, 'Chloroplasts', l4[0] - 18, l4[1] + 6);
    }
    if (k === 7 && zp > .55) {
      var ang = MA + Math.PI / 2, ct = pol(MA, RB);
      var loc = function (lx, ly) { var wx = ct[0] + lx * Math.cos(ang) - ly * Math.sin(ang), wy = ct[1] + lx * Math.sin(ang) + ly * Math.cos(ang); return scr(wx, wy); };
      var dr = loc(ML * .2 + 3.3, 1), rb = loc(-ML * .22, 3.5), im = loc(-ML * .5 + 11 + 6.5 * 6, -(MH - 7) / 2 + 3);
      var lab = [['Ribosomes like\na prokaryote’s', rb], ['Its own DNA,\na ring like a bacterium’s', dr], ['Inner membrane\nlike a bacterium’s', im]];
      lab.sort(function (a, b) { return a[1][1] - b[1][1]; });
      lab.forEach(function (l, j) { label(565, [70, 196, 322][j], l[0], l[1][0], l[1][1]); });
    }
  }

  // ---------- controls ----------
  function chips() {
    chipsEl.innerHTML = '';
    ST.forEach(function (s, j) {
      var li = document.createElement('li'), b = document.createElement('button'); b.type = 'button';
      b.textContent = s[1]; b.className = j === k ? 'cur' : j < k ? 'done' : '';
      b.addEventListener('click', function () { setPlay(false); go(j, 1); });
      li.appendChild(b); chipsEl.appendChild(li);
    });
  }
  function text() {
    var s = ST[k]; say.innerHTML = '<b>' + s[1] + ' <span class="n">' + (k + 1) + ' of ' + ST.length + '</span></b>' + s[3];
    backB.disabled = k === 0 && f === 0; nextB.disabled = k >= ST.length - 1;
    playB.textContent = playing ? 'Pause' : (k >= ST.length - 1 && f >= 1) ? 'Replay' : 'Play';
  }
  function go(j, ff) { k = j; f = ff; chips(); text(); draw(); }
  function frame(now) {
    raf = 0; var dt = Math.min(.05, (now - last) / 1000); last = now;
    if (seen && !reduce) clock += dt;
    if (playing && seen) {
      f += dt / ST[k][2];
      if (f >= 1) { if (k < ST.length - 1) { k++; f = 0; chips(); } else { f = 1; playing = false; } }
      text();
    }
    draw();
    if (seen && (playing || !reduce)) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setPlay(v) { playing = v; text(); kick(); }
  playB.addEventListener('click', function () {
    if (playing) { setPlay(false); return; }
    if (k >= ST.length - 1 && f >= 1) go(0, 0);
    setPlay(true);
  });
  backB.addEventListener('click', function () { setPlay(false); if (f > 0 && f < 1) go(k, 0); else if (k > 0) go(k - 1, 1); else go(0, 0); });
  nextB.addEventListener('click', function () { setPlay(false); if (k < ST.length - 1) go(k + 1, 1); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; if (seen) kick(); }).observe(root);
  window.addEventListener('resize', function () { draw(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  if (reduce) go(0, 1); else { go(0, 0); setPlay(true); }
})();
</script>"""


def widget(img):
    return (f'<div class="eds" id="eds">\n<p class="eds-title">From Prokaryote to Eukaryote</p>\n'
            f'<div class="eds-stage"><canvas width="720" height="380" role="img" aria-label="An ancestral prokaryote folds its '
            f'membrane inward to form a nucleus and endoplasmic reticulum, then engulfs an aerobic bacterium that becomes a '
            f'mitochondrion and a cyanobacterium that becomes a chloroplast."></canvas>'
            f'<noscript>{img.strip()}</noscript></div>\n'
            f'<ul class="eds-chips" aria-label="Steps"></ul>\n'
            f'<div class="eds-ctl"><button type="button" class="eds-play pri">Play</button>'
            f'<button type="button" class="eds-back">Back</button><button type="button" class="eds-next">Next</button></div>\n'
            f'<p class="eds-say" aria-live="polite"></p>\n'
            f'<script type="application/json" class="eds-data">{json.dumps([list(s) for s in STEPS])}</script>\n'
            f'{CSS}\n{JS}\n</div>')
