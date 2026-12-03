"""MCB4503 Module 13: the lytic and lysogenic cycles as one animation with a fork (2026-12-03).

Replaces the chapter's infectious-cycles figure (image 06). One phage lands on one cell: its tail fibers grip the
surface, the tail contracts and the genome is ejected into the cytoplasm. There the animation stops at a fork and the
reader picks a path:
  * Lytic: the genome is copied as a concatemer, procapsids form and are filled and tailed, holins and endolysins
    open the cell, and the new phages burst out.
  * Lysogenic: the genome joins the host chromosome as a prophage, the cell divides and both daughters carry it,
    then one daughter is induced, turns lytic and bursts while its sister keeps the prophage.
Everything is drawn on a canvas each frame from (path, step, progress), so Back/Next/the step chips can jump
anywhere. The drawing follows the figure's own look: peach cells with a fuzzy wall, a pink chromosome ring, a purple
prophage arc, green tailed phages with a purple genome coiled in the head.

All step text is original wording from the chapter's own sections (infectious cycles, attachment and entry,
assembly, release). Nothing here comes from outside the chapter.
"""
import json, html as H

SHARED = [
    ("attach", "Attachment", 3.2,
     "The phage's tail fibers grip a receptor on the cell surface (on a gram-negative cell, the lipopolysaccharide). "
     "The tail is how a phage finds its host."),
    ("eject", "Genome ejection", 4.2,
     "The tail contracts and opens a channel, and the tightly packed DNA surges out of the capsid into the cytoplasm: "
     "ejection, not injection, like a cork leaving champagne."),
    ("fork", "Which path?", 0,
     "The phage genome is inside. From here it either takes over the cell or hides in its chromosome. Choose a path."),
]
PATHS = {
    "lytic": [
        ("rep", "Replication", 4.6,
         "Lytic cycle (virulent). The phage runs the host's machinery to copy its genome many times, as a concatemer: "
         "genome units linked end to end."),
        ("asm", "Assembly", 5.6,
         "A procapsid forms and matures, the DNA is packed into it, and the tail is added last. Only finished virions "
         "can leave the cell."),
        ("lysis", "Lysis", 4.6,
         "Holins punch holes in the inner membrane, endolysins break down the peptidoglycan, and the cell bursts, "
         "releasing the new phages. The host dies."),
        ("end", "Outcome", 0,
         "Exam tip: because lytic phages kill their host, they are the only kind to use in phage therapy. A lysogenic "
         "phage could change the bacterium instead of killing it."),
    ],
    "lysogenic": [
        ("int", "Integration", 4.6,
         "Lysogenic cycle (avirulent). The phage genome joins the host chromosome as a prophage (or stays beside it as "
         "an extrachromosomal element). The cell lives on."),
        ("div", "Vertical transfer", 6.2,
         "When the cell copies its chromosome and divides, the prophage is copied with it, so both daughter cells "
         "inherit it."),
        ("ind", "Induction", 3.8,
         "A trigger induces the prophage in one cell: it leaves the chromosome, and that cell switches to the lytic "
         "cycle, from avirulent to virulent."),
        ("burst", "Lytic again", 6.4,
         "The induced cell builds new phages and bursts. Its sister, which was not induced, keeps the prophage and "
         "carries on."),
    ],
}
for _, _, _, s in SHARED + PATHS["lytic"] + PATHS["lysogenic"]:
    assert len(s) <= 200, (len(s), s)

CSS = r"""<style id="phc-css">
.phc { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; --ly:#c2410c; --lg:#7b2d8e; max-width:900px; margin:18px auto; padding:12px 14px 14px;
  background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.phc * { box-sizing:border-box; }
.phc .phc-head { display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px; margin:0 0 8px; }
.phc .phc-title { font-weight:800; font-size:1.02rem; margin:0; flex:1 1 14em; }
.phc button { font:inherit; font-size:.9rem; font-weight:700; min-height:38px; padding:6px 14px; border-radius:8px; cursor:pointer;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; -webkit-tap-highlight-color:transparent; }
.phc button:focus { outline:none; }
.phc button:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.phc button:disabled { opacity:.45; cursor:default; }
.phc .phc-paths { display:flex; gap:6px; }
.phc .phc-path[data-p=lytic] { color:var(--ly); border-color:#f1c3ab; }
.phc .phc-path[data-p=lysogenic] { color:var(--lg); border-color:#dcc0e4; }
.phc .phc-path[data-p=lytic].on { background:var(--ly); border-color:var(--ly); color:#fff; }
.phc .phc-path[data-p=lysogenic].on { background:var(--lg); border-color:var(--lg); color:#fff; }
.phc .phc-path.ask { animation:phc-ask 1.1s ease-in-out infinite; }
@keyframes phc-ask { 50% { box-shadow:0 0 0 5px rgba(42,120,214,.25); } }
.phc .phc-stage { position:relative; border:1px solid var(--rule); border-radius:8px; background:#fbfcfe; overflow:hidden; }
.phc canvas { display:block; width:100%; height:auto; aspect-ratio:720 / 360; }
.phc .phc-chips { display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 0; padding:0; list-style:none; }
.phc .phc-chips button { font-size:.8rem; font-weight:700; min-height:30px; padding:3px 10px; border-radius:999px; color:var(--muted); border-color:var(--rule); background:#f7f8fb; }
.phc .phc-chips button.done { color:var(--ink); background:#eef3fa; border-color:#cfdcee; }
.phc .phc-chips button.cur { color:#fff; background:#1f4e8c; border-color:#1f4e8c; }
.phc .phc-ctl { display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 0; }
.phc .phc-ctl .pri { background:#1f4e8c; border-color:#1f4e8c; color:#fff; min-width:6.2em; }
.phc .phc-say { margin:10px 0 0; padding:8px 12px; border-left:4px solid #1f4e8c; background:#f4f7fc; border-radius:0 8px 8px 0;
  font-size:.95rem; line-height:1.42; min-height:4.4em; }
.phc .phc-say b { display:block; font-weight:800; }
.phc .phc-say .n { color:var(--muted); font-weight:600; font-variant-numeric:tabular-nums; }
.phc.lytic .phc-say { border-left-color:var(--ly); background:#fdf5f0; }
.phc.lysogenic .phc-say { border-left-color:var(--lg); background:#f8f2fa; }
@media (max-width:600px) {
  .phc { padding:10px 10px 12px; }
  .phc button { min-height:44px; }
  .phc .phc-chips button { min-height:44px; padding:3px 12px; }
  .phc .phc-paths { width:100%; }
  .phc .phc-paths button { flex:1; }
  .phc .phc-ctl button { flex:1; }
}
@media (prefers-reduced-motion: reduce) { .phc .phc-path.ask { animation:none; } }
</style>"""

JS = r"""<script id="phc-js">
(function () {
  var root = document.getElementById('phc'); if (!root) return;
  var D = JSON.parse(root.querySelector('.phc-data').textContent);
  var cv = root.querySelector('canvas'), ctx = cv.getContext('2d'), say = root.querySelector('.phc-say'), chipsEl = root.querySelector('.phc-chips');
  var pathBtns = root.querySelectorAll('.phc-path'), playB = root.querySelector('.phc-play'), backB = root.querySelector('.phc-back'), nextB = root.querySelector('.phc-next');
  var W = 720, H = 360, CY = 212;
  var path = null, k = 0, f = 0, playing = false, last = 0, raf = 0, seen = true, clock = 0, scale = 1;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function steps() { return D.shared.concat(path ? D.paths[path] : []); }
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ss(a, b, x) { var t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function rnd(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

  // ---------- drawing primitives ----------
  function capsulePts(c) {               // outline of a rod-shaped cell, optionally pinched in the middle
    var n = 64, top = [], r = c.h / 2, a = c.L / 2, i;
    for (i = 0; i <= n; i++) {
      var x = -a + c.L * i / n, ax = Math.abs(x), y = r;
      if (ax > a - r) { var d = (ax - (a - r)) / r; y = r * Math.sqrt(Math.max(0, 1 - d * d)); }
      y *= 1 - (c.pinch || 0) * Math.exp(-Math.pow(x / (r * .6), 2));
      top.push([c.cx + x, c.cy - y]);
    }
    var pts = top.slice();
    for (i = n - 1; i > 0; i--) pts.push([top[i][0], 2 * c.cy - top[i][1]]);
    return pts;
  }
  function trace(pts, close) { ctx.beginPath(); pts.forEach(function (p, i) { if (i) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); if (close) ctx.closePath(); }
  function cellGrad(c) {
    var g = ctx.createLinearGradient(c.cx - c.L / 2, 0, c.cx + c.L / 2, 0);
    g.addColorStop(0, '#f5a88c'); g.addColorStop(1, '#fcdcce'); return g;
  }
  function drawCell(c, holes) {
    var pts = capsulePts(c), inner = capsulePts({ cx: c.cx, cy: c.cy, L: c.L - 16, h: c.h - 16, pinch: c.pinch });
    ctx.save(); ctx.globalAlpha = c.alpha == null ? 1 : c.alpha;
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    trace(pts, true); ctx.setLineDash([1.5, 4.5]); ctx.lineWidth = 13; ctx.strokeStyle = '#f6b39c'; ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = cellGrad(c); ctx.fill();
    ctx.lineWidth = 6; ctx.strokeStyle = '#e3623f'; ctx.stroke();
    trace(inner, true); ctx.lineWidth = 1.6; ctx.strokeStyle = 'rgba(232,120,88,.75)'; ctx.stroke();
    if (holes) {                         // holins: pores opening in the membrane
      for (var i = 0; i < 12; i++) {
        var p = inner[Math.floor((i + .5) / 12 * inner.length)], r = 3.2 * holes * (.7 + .5 * rnd(i));
        ctx.beginPath(); ctx.arc(p[0], p[1], r, 0, 6.283); ctx.fillStyle = '#7a1f12'; ctx.fill();
      }
    }
    ctx.restore();
  }
  function burstCell(c, t) {              // the wall in pieces, flying apart and fading
    var pts = capsulePts(c), n = pts.length, pieces = 14, i, j;
    ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.globalAlpha = (1 - t) * .55; trace(pts, true); ctx.fillStyle = cellGrad(c); ctx.fill(); ctx.globalAlpha = 1;
    for (i = 0; i < pieces; i++) {
      var a = Math.floor(i * n / pieces) + 1, b = Math.floor((i + 1) * n / pieces) - 1, seg = [];
      for (j = a; j <= b; j++) seg.push(pts[j % n]);
      var m = seg[Math.floor(seg.length / 2)], dx = m[0] - c.cx, dy = (m[1] - c.cy) * 1.6, d = Math.hypot(dx, dy) || 1;
      var go = 46 * t * (.7 + .6 * rnd(i + 3)), rot = (rnd(i + 9) - .5) * 1.1 * t;
      var mx = dx / d * go, lim = mx > 0 ? W - 14 - m[0] : m[0] - 14;   // pieces stay inside the frame
      if (Math.abs(mx) > lim) mx = (mx > 0 ? 1 : -1) * Math.max(0, lim);
      ctx.save(); ctx.globalAlpha = 1 - .75 * t;
      ctx.translate(m[0] + mx, m[1] + dy / d * go); ctx.rotate(rot); ctx.translate(-m[0], -m[1]);
      trace(seg, false); ctx.setLineDash([1.5, 4.5]); ctx.lineWidth = 12; ctx.strokeStyle = '#f6b39c'; ctx.stroke(); ctx.setLineDash([]);
      ctx.lineWidth = 6; ctx.strokeStyle = '#e3623f'; ctx.stroke();
      ctx.restore();
    }
    ctx.restore();
  }
  function arcPts(x, y, r, spread) { var o = [], i; for (i = 0; i < 28; i++) { var a = Math.PI + (i / 27 - .5) * spread; o.push([x + r * Math.cos(a), y + r * Math.sin(a)]); } return o; }
  function drawChromo(x, y, r, pro, alpha) {
    ctx.save(); ctx.globalAlpha = alpha == null ? 1 : alpha;
    ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.lineWidth = 5.5; ctx.strokeStyle = '#ea5a82'; ctx.stroke();
    ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.lineWidth = 1.4; ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.stroke();
    if (pro > 0) { trace(arcPts(x, y, r, 1.1 * pro), false); ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.strokeStyle = '#8e2a9e'; ctx.stroke(); }
    ctx.restore();
  }
  function strand(pts, a, w) {           // phage DNA: a purple strand with a lighter twist along it
    if (pts.length < 2) return;
    ctx.save(); ctx.globalAlpha = a == null ? 1 : a; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    trace(pts, false); ctx.lineWidth = w || 4.5; ctx.strokeStyle = '#8e2a9e'; ctx.stroke();
    ctx.setLineDash([3, 4]); ctx.lineWidth = 1.6; ctx.strokeStyle = '#e7a6ef'; ctx.stroke(); ctx.restore();
  }
  function hexPts(r) { var o = [], i; for (i = 0; i < 6; i++) { var a = -Math.PI / 2 + i * Math.PI / 3; o.push([r * Math.cos(a), r * Math.sin(a)]); } return o; }
  // a tailed phage standing on its baseplate at (x, y); o.sheath 1 = extended, o.dna 0..1 = genome in the head
  function drawPhage(x, y, s, o) {
    o = o || {}; var sh = o.sheath == null ? 1 : o.sheath, fib = o.fib == null ? 1 : o.fib, dna = o.dna == null ? 1 : o.dna, tail = o.tail == null ? 1 : o.tail;
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s, s); ctx.globalAlpha = o.alpha == null ? 1 : o.alpha;
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    var top = -4 - 26 * sh, hy = top - 4 - 15;
    if (tail > 0) {
      ctx.save(); ctx.globalAlpha *= tail;
      for (var side = -1; side <= 1; side += 2) for (var j = 0; j < 3; j++) {         // tail fibers
        var kx = side * (10 + 5 * j) * (.55 + .45 * fib), ky = -6 + 6 * fib + j, fx = side * (7 + 7 * j) * (.6 + .4 * fib), fy = 10 + 6 * fib;
        ctx.beginPath(); ctx.moveTo(side * 5, -2); ctx.lineTo(kx, ky); ctx.lineTo(fx, fy);
        ctx.lineWidth = 2.1; ctx.strokeStyle = '#2b7a2b'; ctx.stroke();
      }
      if (sh < .99) { ctx.fillStyle = '#4c8f2a'; ctx.fillRect(-1.8, -2, 3.6, 10 * (1 - sh) / .55); }  // the inner tube pushed through
      var g = ctx.createLinearGradient(-6, 0, 6, 0); g.addColorStop(0, '#3f9a2c'); g.addColorStop(.45, '#8fd257'); g.addColorStop(1, '#3a8a26');
      ctx.fillStyle = g; ctx.fillRect(-6, top, 12, -4 - top);                                // the sheath
      ctx.strokeStyle = 'rgba(30,90,25,.45)'; ctx.lineWidth = .8;
      for (var yy = top + 3; yy < -4; yy += 3.2) { ctx.beginPath(); ctx.moveTo(-6, yy); ctx.lineTo(6, yy); ctx.stroke(); }
      ctx.fillStyle = '#2b6e22'; ctx.fillRect(-9, -5, 18, 4);                                 // baseplate
      ctx.fillStyle = '#5aa83a'; ctx.fillRect(-7, top - 4, 14, 4);                            // collar
      ctx.restore();
    }
    var hp = hexPts(15).map(function (p) { return [p[0], p[1] + hy]; }), hg = ctx.createLinearGradient(-15, hy - 15, 15, hy + 15);
    hg.addColorStop(0, '#c4e86a'); hg.addColorStop(.55, '#7cc243'); hg.addColorStop(1, '#3d8f2a');
    ctx.save(); ctx.globalAlpha *= o.head == null ? 1 : o.head;
    trace(hp, true); ctx.fillStyle = hg; ctx.fill(); ctx.lineWidth = 1.6; ctx.strokeStyle = '#2f6b1f'; ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.lineWidth = .8;
    hp.forEach(function (p) { ctx.beginPath(); ctx.moveTo(0, hy); ctx.lineTo(p[0], p[1]); ctx.stroke(); });
    if (dna > 0) {                        // the genome coiled inside the head
      ctx.beginPath(); var n = Math.round(60 * dna);
      for (var i = 0; i <= n; i++) { var t = i / 60, a = t * 4.2 * 6.283, r = 1.5 + 8.2 * t; if (i) ctx.lineTo(r * Math.cos(a), hy + r * Math.sin(a)); else ctx.moveTo(r * Math.cos(a), hy + r * Math.sin(a)); }
      ctx.lineWidth = 2.4; ctx.strokeStyle = '#ea5a82'; ctx.stroke(); ctx.lineWidth = 1.2; ctx.strokeStyle = '#8e2a9e'; ctx.stroke();
    }
    ctx.restore(); ctx.restore();
  }
  function label(x, y, text, tx, ty, align) {   // a navy name on a white halo, with a leader to what it names
    var fs = cl(14 * 640 / (cv.clientWidth || 640), 14, 24);
    ctx.save(); ctx.font = '800 ' + fs + 'px "Red Hat Display", system-ui, sans-serif'; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle';
    var tw = ctx.measureText(text).width, x0 = align === 'left' ? x : align === 'right' ? x - tw : x - tw / 2, x1 = x0 + tw, y0 = y - fs * .62, y1 = y + fs * .62;
    if (tx != null) { var sx = cl(tx, x0 - 3, x1 + 3), sy = cl(ty, y0, y1); if (sx > x0 - 3 && sx < x1 + 3 && sy > y0 && sy < y1) sy = ty < y ? y0 : y1;
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(tx, ty);
      ctx.lineWidth = 1.1; ctx.strokeStyle = '#1c2a44'; ctx.stroke(); ctx.beginPath(); ctx.arc(tx, ty, 2.3, 0, 6.283); ctx.fillStyle = '#1c2a44'; ctx.fill(); }
    ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(251,252,254,.95)'; ctx.strokeText(text, x, y); ctx.fillStyle = '#1c2a44'; ctx.fillText(text, x, y);
    ctx.restore();
  }
  function banner(text, col) {
    var fs = cl(15 * 640 / (cv.clientWidth || 640), 15, 25);
    ctx.save(); ctx.font = '900 ' + fs + 'px "Red Hat Display", system-ui, sans-serif'; ctx.textAlign = 'left'; ctx.textBaseline = 'top';
    ctx.fillStyle = col; ctx.fillText(text, 16, 14); ctx.restore();
  }

  // ---------- the scene ----------
  var CELL = { cx: 360, cy: CY, L: 400, h: 150 }, CHR = [470, CY + 4, 30];
  var ENTRY = [360, CY - 69];
  function ejected(t) {                   // the phage genome inside the cell, drawn up to fraction t
    var o = [], n = Math.round(44 * t), i;
    for (i = 0; i <= n; i++) { var u = i / 44; o.push([ENTRY[0] - 70 * u + 13 * Math.sin(u * 15), ENTRY[1] + 6 + 62 * u - 10 * Math.sin(u * 4)]); }
    return o;
  }
  function concat(c, t, amp) {            // a long chain of genome copies meandering through the cytoplasm
    var o = [], n = Math.round(160 * t), i, a = c.L / 2 - 46;
    for (i = 0; i <= n; i++) { var u = i / 160; o.push([c.cx - a + 2 * a * u, c.cy - 8 + amp * Math.sin(u * 6.283 * (c.L > 300 ? 3.5 : 2.2))]); }
    return o;
  }
  function ticks(pts, every) {             // the joins between genome units in the concatemer
    ctx.save(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 2;
    for (var i = every; i < pts.length - 1; i += every) { var p = pts[i], q = pts[i + 1], dx = q[0] - p[0], dy = q[1] - p[1], d = Math.hypot(dx, dy) || 1;
      ctx.beginPath(); ctx.moveTo(p[0] - dy / d * 4, p[1] + dx / d * 4); ctx.lineTo(p[0] + dy / d * 4, p[1] - dx / d * 4); ctx.stroke(); }
    ctx.restore();
  }
  function slots(c, n) { var o = [], i, span = c.L - 120; for (i = 0; i < n; i++) o.push([c.cx - span / 2 + span * (n === 1 ? .5 : i / (n - 1)), c.cy + 50]); return o; }
  // build inside cell c over a = 0..1 (procapsid, packing, tail), n phages
  function assembly(c, a, n, sc) {
    slots(c, n).forEach(function (p, i) {
      var d = i * (n > 1 ? .14 / (n - 1) : 0), pc = ss(0 + d, .25 + d, a), pk = ss(.3 + d, .6 + d, a), tl = ss(.6 + d, .85 + d, a);
      if (pc > 0) drawPhage(p[0], p[1], sc, { head: pc, dna: pk, tail: tl, sheath: 1, fib: .9 });
    });
  }
  function flyer(c, n, i, t) {            // where new phage i of n is, t after the burst
    var p = slots(c, n)[i], ang = -Math.PI / 2 + (i / Math.max(1, n - 1) - .5) * 2.6 + (rnd(i + 20) - .5) * .4, go = 140 * ss(0, 1, t) * (.75 + .5 * rnd(i + 30));
    var hx = Math.cos(ang) * go * 1.2, room = hx > 0 ? W - 44 - p[0] : p[0] - (c.xmin || 44);   // stay inside the frame
    if (Math.abs(hx) > room) hx = (hx > 0 ? 1 : -1) * Math.max(0, room);
    return [p[0] + hx, Math.max(44, p[1] + Math.sin(ang) * go * .85 - 20 * t)];
  }
  function flyers(c, n, sc, t) {          // new phages leaving a burst cell
    for (var i = 0; i < n; i++) { var q = flyer(c, n, i, t); drawPhage(q[0], q[1], sc, { rot: (rnd(i + 40) - .5) * 1.4 * t, fib: 1 }); }
  }
  function infector(f0, f1) {             // the attaching phage: f0 = attach progress, f1 = ejection progress
    var y = lerp(92, ENTRY[1] - 5, ss(0, .8, f0)), wob = (1 - ss(0, .8, f0)) * Math.sin(clock * 3) * 6;
    drawPhage(ENTRY[0] + wob, y, 1.25, { fib: ss(.65, 1, f0), sheath: 1 - .45 * ss(0, .3, f1), dna: 1 - ss(.15, .9, f1), rot: wob * .01 });
  }

  function draw() {
    var r = Math.max(1, window.devicePixelRatio || 1), w = cv.clientWidth || 720;
    if (cv.width !== Math.round(w * r)) { cv.width = Math.round(w * r); cv.height = Math.round(w * r * H / W); }
    scale = cv.width / W; ctx.setTransform(scale, 0, 0, scale, 0, 0);
    ctx.clearRect(0, 0, W, H);
    var st = steps(), id = st[k][0], P = path, sk = k;
    var F = function (n) { return sk > n ? 1 : sk === n ? f : 0; };   // progress of step n
    var att = F(0), ej = F(1);
    if (sk <= 2 || !P) {
      if (P) banner(P === 'lytic' ? 'LYTIC CYCLE' : 'LYSOGENIC CYCLE', P === 'lytic' ? '#c2410c' : '#7b2d8e');
      drawCell(CELL); drawChromo(CHR[0], CHR[1], CHR[2], 0);
      strand(ejected(ss(.15, .95, ej)));
      infector(att, ej);
      if (sk === 0) { label(210, 36, 'Phage', ENTRY[0] - 16, lerp(92, ENTRY[1] - 5, ss(0, .8, att)) - 62); label(560, 110, 'Tail fibers', ENTRY[0] + 22, ENTRY[1] - 2, 'left'); label(600, 330, 'Host chromosome', CHR[0] + 22, CHR[1] + 22); }
      if (sk === 1 && ej > .4) label(160, 110, 'Phage DNA', ENTRY[0] - 45, ENTRY[1] + 30);
      if (sk === 2) { label(160, 110, 'Phage DNA', ENTRY[0] - 45, ENTRY[1] + 30); label(600, 330, 'Host chromosome', CHR[0] + 22, CHR[1] + 22); }
      return;
    }
    var coatFade = 1 - ss(0, .5, F(3));
    if (P === 'lytic') {
      banner('LYTIC CYCLE', '#c2410c');
      var rep = F(3), asm = F(4), ly = F(5);
      if (ly < .45) {
        drawCell(CELL, ss(0, .3, ly)); drawChromo(CHR[0], CHR[1], CHR[2], 0, 1 - .5 * rep);
        var chain = concat(CELL, ss(0, 1, rep) * (1 - ss(.25, .85, asm)), 26);
        strand(ejected(1), 1 - ss(0, .4, rep)); strand(chain, ss(0, .25, rep), 3.6); ticks(chain, 16);
        assembly(CELL, asm, 5, .82);
      } else {
        var bt = ss(.45, 1, ly); burstCell(CELL, bt); flyers(CELL, 5, .82, bt);
      }
      if (coatFade > 0) drawPhage(ENTRY[0], ENTRY[1] - 5, 1.25, { sheath: .55, dna: 0, fib: 1, alpha: coatFade });
      if (sk === 3) label(150, 80, 'Concatemer', CELL.cx - 130, CELL.cy - 8 + 26 * Math.sin(.15 * 6.283 * 3.5) - 2);
      if (sk === 4 && asm < .5) label(150, 80, 'Procapsid', slots(CELL, 5)[0][0], slots(CELL, 5)[0][1] - 52);
      if (sk === 4 && asm >= .5) label(150, 80, 'New phage', slots(CELL, 5)[0][0] - 6, slots(CELL, 5)[0][1] - 60);
      if (sk === 5 && ly < .45) label(150, 80, 'Holins open pores', capsulePts({ cx: 360, cy: CY, L: 384, h: 134 })[7][0], capsulePts({ cx: 360, cy: CY, L: 384, h: 134 })[7][1]);
      if (sk >= 5 && ly >= .6) { var q5 = flyer(CELL, 5, 3, ss(.45, 1, ly)); label(560, 338, 'New phages released', q5[0] + 6, q5[1] + 4); }
      return;
    }
    // lysogenic
    banner('LYSOGENIC CYCLE', '#7b2d8e');
    var it = F(3), dv = F(4), ind = F(5), bu = F(6);
    if (sk === 3 || dv === 0) {
      drawCell(CELL);
      var from = ejected(1), to = arcPts(CHR[0], CHR[1], CHR[2], 1.1), m = ss(.15, .85, it), mid = [];
      for (var i = 0; i < 28; i++) { var p = from[Math.round(i / 27 * (from.length - 1))]; mid.push([lerp(p[0], to[i][0], m), lerp(p[1], to[i][1], m)]); }
      drawChromo(CHR[0], CHR[1], CHR[2], ss(.8, 1, it));
      if (it < 1) strand(mid, 1 - ss(.85, 1, it));
      if (coatFade > 0) drawPhage(ENTRY[0], ENTRY[1] - 5, 1.25, { sheath: .55, dna: 0, fib: 1, alpha: coatFade });
      if (it > .6) label(560, 90, 'Prophage', CHR[0] - CHR[2] - 3, CHR[1] - 6, 'left');
      return;
    }
    // division: copy the chromosome, stretch, pinch, part
    var A = ss(0, .2, dv), B = ss(.2, .6, dv), C = ss(.6, .82, dv), E = ss(.82, 1, dv);
    var Lnow = lerp(400, 600, B), pinch = lerp(0, .55, B) + .45 * C;
    var d1 = [190, CY + 4], d2 = [530, CY + 4];
    var cL = [lerp(CHR[0], 320, B), lerp(CHR[0], 360 + 150 + 20, B)];
    if (E === 0) {
      drawCell({ cx: 360, cy: CY, L: Lnow, h: 150, pinch: Math.min(.995, pinch) });
      drawChromo(cL[0] + (E ? 0 : 0) - (1 - A) * 0, CHR[1], CHR[2], 1); if (A > 0) drawChromo(cL[1], CHR[1], CHR[2], A, A);
      if (dv > .3 && dv < .82) label(360, 338, 'Chromosome and prophage copied', cL[1], CHR[1] + CHR[2] + 4);
      return;
    }
    var left = { cx: lerp(210, d1[0], E), cy: CY, L: lerp(300, 280, E), h: lerp(150, 140, E) }, right = { cx: lerp(510, d2[0], E), cy: CY, L: lerp(300, 280, E), h: lerp(150, 140, E) };
    var lc = [lerp(320, left.cx + 50, E), CHR[1]], rc = [lerp(530, right.cx + 50, E), CHR[1]];
    drawCell(left); drawChromo(lc[0], lc[1], 28, 1);
    if (sk === 4) { drawCell(right); drawChromo(rc[0], rc[1], 28, 1); if (E > .6) label(360, 338, 'Each daughter cell has the prophage', rc[0] - 28, rc[1] + 4); return; }
    // induction in the right daughter, then lytic growth and a burst
    var sq = [];
    var exS = ss(.1, .9, ind), ar = arcPts(rc[0], rc[1], 28, 1.1);
    for (i = 0; i < 28; i++) { var u = i / 27; sq.push([lerp(ar[i][0], rc[0] - 70 + 50 * u, exS), lerp(ar[i][1], rc[1] - 20 + 10 * Math.sin(u * 9), exS)]); }
    if (bu < .55) {
      drawCell(right, ss(.45, .55, bu) * .9); drawChromo(rc[0], rc[1], 28, 0, 1 - .4 * ss(0, .3, bu));
      if (bu === 0) strand(sq); else {
        var ch = concat(right, ss(0, .25, bu) * (1 - ss(.25, .5, bu)), 18); strand(sq, 1 - ss(0, .15, bu)); strand(ch, ss(0, .1, bu), 3.4); ticks(ch, 16);
        assembly(right, ss(.2, .5, bu), 3, .72);
      }
      if (sk === 5) label(560, 80, 'Prophage leaves', sq[14][0], sq[14][1] - 4);
    } else {
      var bt2 = ss(.55, 1, bu); right.xmin = left.cx + left.L / 2 + 50; burstCell(right, bt2); flyers(right, 3, .72, bt2);
    }
    if (sk === 6 && bu > .7) label(190, 338, 'Sister keeps the prophage', lc[0] - 28, lc[1] + 4);
    if (sk === 6 && bu > .7) { var q6 = flyer(right, 3, 2, ss(.55, 1, bu)); label(640, 338, 'New phages', q6[0] + 4, q6[1] + 4); }
  }

  // ---------- controls ----------
  function chips() {
    var st = steps(); chipsEl.innerHTML = '';
    st.forEach(function (s, i) {
      var li = document.createElement('li'), b = document.createElement('button'); b.type = 'button';
      b.textContent = s[1]; b.className = i === k ? 'cur' : i < k ? 'done' : '';
      b.addEventListener('click', function () { setPlay(false); go(i, s[2] ? 1 : 0); });
      li.appendChild(b); chipsEl.appendChild(li);
    });
  }
  function text() {
    var st = steps(), s = st[k];
    var total = D.shared.length + D.paths.lytic.length;
    say.innerHTML = '<b>' + s[1] + ' <span class="n">' + (k + 1) + ' of ' + total + '</span></b>' + s[3];
    pathBtns.forEach(function (b) { b.classList.toggle('on', b.dataset.p === path); b.classList.toggle('ask', s[0] === 'fork'); });
    root.classList.toggle('lytic', path === 'lytic'); root.classList.toggle('lysogenic', path === 'lysogenic');
    backB.disabled = k === 0 && f === 0; nextB.disabled = k >= st.length - 1 || s[0] === 'fork';
    var end = !!path && k >= st.length - 1 && (!st[k][2] || f >= 1);
    playB.textContent = playing ? 'Pause' : end ? 'Replay' : 'Play';
  }
  function go(i, ff) { k = i; f = ff; chips(); text(); draw(); }
  function frame(now) {
    raf = 0; var dt = Math.min(.05, (now - last) / 1000); last = now;
    if (seen) clock += dt;
    if (playing && seen) {
      var st = steps(), s = st[k];
      if (s[2]) { f += dt / s[2]; if (f >= 1) { f = 1; if (k < st.length - 1) { k++; f = 0; chips(); } } }
      if (!st[k][2]) { playing = false; }
      text();
    }
    draw();
    if (playing || (k === 0 && !reduce)) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setPlay(v) { playing = v; text(); kick(); }
  playB.addEventListener('click', function () {
    var st = steps();
    if (playing) { setPlay(false); return; }
    if (st[k][0] === 'fork') { choose('lytic'); return; }
    if (path && k >= st.length - 1 && (!st[k][2] || f >= 1)) { path = null; go(0, 0); }
    setPlay(true);
  });
  backB.addEventListener('click', function () { setPlay(false); if (f > 0 && f < 1 && steps()[k][2]) go(k, 0); else if (k > 0) go(k - 1, steps()[k - 1][2] ? 1 : 0); else go(0, 0); });
  nextB.addEventListener('click', function () { setPlay(false); var st = steps(); if (k < st.length - 1 && st[k][0] !== 'fork') go(k + 1, st[k + 1][2] ? 1 : 0); });
  function choose(p) {
    path = p;
    var fork = D.shared.length - 1;
    if (k < fork) { chips(); text(); draw(); return; }      // picked early: the path starts when the fork is reached
    go(fork + 1, 0); if (!reduce) setPlay(true); else go(fork + 1, 1);
  }
  pathBtns.forEach(function (b) { b.addEventListener('click', function () { var was = playing; choose(b.dataset.p); if (was && k < D.shared.length - 1) setPlay(true); }); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; if (seen) kick(); }).observe(root);
  window.addEventListener('resize', function () { draw(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  go(0, 0); if (!reduce) setPlay(true);
})();
</script>"""


def widget(img):
    data = {"shared": [list(s) for s in SHARED], "paths": {k: [list(s) for s in v] for k, v in PATHS.items()}}
    return (f'<div class="phc" id="phc">\n<div class="phc-head"><p class="phc-title">Lytic and Lysogenic Cycles</p>'
            f'<div class="phc-paths" role="group" aria-label="Choose a path">'
            f'<button type="button" class="phc-path" data-p="lytic">Lytic</button>'
            f'<button type="button" class="phc-path" data-p="lysogenic">Lysogenic</button></div></div>\n'
            f'<div class="phc-stage"><canvas width="720" height="360" role="img" aria-label="One phage infects a bacterial cell, then either '
            f'destroys it in the lytic cycle or joins its chromosome as a prophage in the lysogenic cycle."></canvas>'
            f'<noscript>{img.strip()}</noscript></div>\n'
            f'<ul class="phc-chips" aria-label="Steps"></ul>\n'
            f'<div class="phc-ctl"><button type="button" class="phc-play pri">Play</button>'
            f'<button type="button" class="phc-back">Back</button><button type="button" class="phc-next">Next</button></div>\n'
            f'<p class="phc-say" aria-live="polite"></p>\n'
            f'<script type="application/json" class="phc-data">{json.dumps(data)}</script>\n</div>')
