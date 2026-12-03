"""BSC2010 Module 4 (Phylogenetics, part 1): radiometric dating as a half-life clock (2026-12-03).

Replaces the chapter's static carbon-14 decay graph. A fossil shark tooth sits in layers of sedimentary rock, holding
256 carbon-14 atoms. As the clock runs, atoms flash and turn into nitrogen-14, the decay curve draws itself beside
them, and the clock stops for a beat at each half-life: 128 left at 5,700 years, 64 at 11,400, 32 at 17,100 and 16 at
22,800, which are the chapter's own 1/2, 1/4, 1/8 and 1/16. The atoms are ordered so the count is exact at every
half-life rather than random. "Date a fossil" shows a tooth with some carbon-14 left and asks how old it is; the
answer is then played out.

Every number is from the chapter: the 5,700-year half-life, the four fractions and their years, carbon-14 decaying
to nitrogen-14, the 100-to-60,000-year range, and potassium-40 and uranium-238 for 10 million to 4.5 billion years.
The chapter mentions fossil shark teeth found near Gainesville, which is why the sample is a tooth.

    python scripts/bsc2010/half_life.py SRC.html OUT.html
"""
import sys

CSS = r"""<style id="hlf-css">
.hlf { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; --c14:#a43cc9; --n14:#5d7a99; max-width:900px; margin:18px auto; padding:12px 14px 14px;
  background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.hlf * { box-sizing:border-box; }
.hlf .hlf-title { font-weight:800; font-size:1.02rem; margin:0 0 8px; }
.hlf .hlf-stats { display:grid; grid-template-columns:repeat(3, 1fr); gap:6px; margin:0 0 8px; }
.hlf .hlf-stats div { background:#f6f3fa; border:1px solid #e7dcf0; border-radius:8px; padding:6px 10px; }
.hlf .hlf-stats span { display:block; font-size:.74rem; font-weight:700; color:var(--muted); text-transform:uppercase; letter-spacing:.03em; }
.hlf .hlf-stats b { display:block; font-size:1.25rem; font-weight:900; font-variant-numeric:tabular-nums; color:#5a1f74; line-height:1.2; }
.hlf .hlf-stage { position:relative; border:1px solid var(--rule); border-radius:8px; background:#fbfcfe; overflow:hidden; }
.hlf canvas { display:block; width:100%; height:auto; aspect-ratio:720 / 360; }
.hlf .hlf-key { display:flex; flex-wrap:wrap; gap:4px 16px; margin:8px 0 0; font-size:.85rem; font-weight:700; }
.hlf .hlf-key i { display:inline-block; width:13px; height:13px; border-radius:50%; vertical-align:-2px; margin-right:6px; }
.hlf .hlf-key .c14 { background:radial-gradient(circle at 35% 35%, #f6c6ff, #a43cc9 70%); box-shadow:0 0 5px #c36ae6; }
.hlf .hlf-key .n14 { background:radial-gradient(circle at 35% 35%, #c9d6e4, #5d7a99 70%); }
.hlf button { font:inherit; font-size:.9rem; font-weight:700; min-height:38px; padding:6px 14px; border-radius:8px; cursor:pointer;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; -webkit-tap-highlight-color:transparent; }
.hlf button:focus { outline:none; }
.hlf button:focus-visible, .hlf input:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.hlf button:disabled { opacity:.45; cursor:default; }
.hlf .hlf-ctl { display:flex; flex-wrap:wrap; align-items:center; gap:6px 8px; margin:10px 0 0; }
.hlf .hlf-ctl .pri { background:#1f4e8c; border-color:#1f4e8c; color:#fff; min-width:6.2em; }
.hlf .hlf-ask { color:#7b2d8e; border-color:#dcc0e4; }
.hlf .hlf-scrub { flex:1 1 200px; display:flex; align-items:center; gap:8px; font-size:.8rem; font-weight:700; color:var(--muted); }
.hlf .hlf-scrub input { flex:1; accent-color:#a43cc9; min-height:38px; margin:0; }
.hlf .hlf-quiz { margin:10px 0 0; padding:10px 12px; border-radius:8px; background:#f8f2fa; border:1px solid #ead8f1; }
.hlf .hlf-quiz[hidden] { display:none; }
.hlf .hlf-q { margin:0 0 8px; font-weight:700; line-height:1.4; }
.hlf .hlf-opts { display:grid; grid-template-columns:repeat(4, 1fr); gap:6px; }
.hlf .hlf-opts button { color:var(--ink); }
.hlf .hlf-opts button.right { background:#e5f4e7; border-color:#3f9a52; color:#1f6b31; }
.hlf .hlf-opts button.wrong { background:#fbe9e7; border-color:#cf5a45; color:#9c2f1d; }
.hlf .hlf-why { margin:8px 0 0; line-height:1.42; }
.hlf .hlf-say { margin:10px 0 0; padding:8px 12px; border-left:4px solid #a43cc9; background:#faf6fc; border-radius:0 8px 8px 0;
  font-size:.95rem; line-height:1.42; min-height:3.2em; }
.hlf .hlf-note { margin:8px 0 0; font-size:.85rem; color:var(--muted); line-height:1.4; }
@media (max-width:600px) {
  .hlf { padding:10px 10px 12px; }
  .hlf button { min-height:44px; }
  .hlf .hlf-stats b { font-size:1.05rem; }
  .hlf .hlf-stats div { padding:5px 7px; }
  .hlf .hlf-stats span { font-size:.66rem; }
  .hlf .hlf-ctl > button { flex:1; }
  .hlf .hlf-ctl > .hlf-ask { flex-basis:100%; }
  .hlf .hlf-stats b { font-size:.98rem; }
  .hlf .hlf-scrub { flex-basis:100%; }
  .hlf .hlf-scrub input { min-height:44px; }
  .hlf .hlf-opts { grid-template-columns:repeat(2, 1fr); }
}
</style>"""

JS = r"""<script id="hlf-js">
(function () {
  var root = document.getElementById('hlf'); if (!root) return;
  var cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
  var q = function (s) { return root.querySelector(s); };
  var playB = q('.hlf-play'), resetB = q('.hlf-reset'), range = q('.hlf-scrub input'), askB = q('.hlf-ask'), say = q('.hlf-say');
  var quizEl = q('.hlf-quiz'), qText = q('.hlf-q'), opts = q('.hlf-opts'), why = q('.hlf-why');
  var sY = q('.hlf-stats .y'), sH = q('.hlf-stats .h'), sC = q('.hlf-stats .c');
  var T = 5700, N = 256, TMAX = 22800, XMAX = 24300, RATE = 1900, HOLD = 1.0;
  var FR = ['all', '1/2', '1/4', '1/8', '1/16'];
  var t = 0, playing = false, hold = 0, clock = 0, last = 0, raf = 0, seen = true, quiz = null;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function fmt(n) { return Math.round(n).toLocaleString('en-US'); }
  function rnd(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

  // ---------- the tooth, and 256 atoms inside it ----------
  function toothPts() {                      // reference size 300 x 330: a serrated blade on a two-lobed root, built as
    var h = [], j;                           // its right half and mirrored, so the two sides match
    for (j = 0; j <= 60; j++) { var u = j / 60, m = 1 - u, x0 = 150, y0 = 0, cx = 186, cy = 128, x1 = 284, y1 = 232;
      var x = m * m * x0 + 2 * m * u * cx + u * u * x1, y = m * m * y0 + 2 * m * u * cy + u * u * y1;
      var dx = 2 * m * (cx - x0) + 2 * u * (x1 - cx), dy = 2 * m * (cy - y0) + 2 * u * (y1 - cy), d = Math.hypot(dx, dy) || 1, s = 2.2 * Math.abs(Math.sin(u * 52)) * Math.sin(Math.PI * u);
      h.push([x + dy / d * s, y - dx / d * s]); }
    for (j = 1; j <= 22; j++) { var a = -1.15 + j / 22 * 2.6; h.push([250 + 42 * Math.cos(a), 270 + 40 * Math.sin(a)]); }   // the root lobe
    var e = h[h.length - 1];
    for (j = 1; j <= 12; j++) { var c = j / 12; h.push([e[0] + (150 - e[0]) * c, e[1] + (284 - e[1]) * c - 10 * Math.sin(Math.PI * c)]); }  // into the notch
    var o = h.slice();
    for (j = h.length - 2; j >= 1; j--) o.push([300 - h[j][0], h[j][1]]);
    return o;
  }
  function lerpN(a, b, u) { return a + (b - a) * u; }
  var TP = toothPts(), ATOMS = [], SP = 0;
  (function () {
    var oc = document.createElement('canvas').getContext('2d'), p = new Path2D(), s, pts;
    TP.forEach(function (v, j) { if (j) p.lineTo(v[0], v[1]); else p.moveTo(v[0], v[1]); }); p.closePath();
    for (s = 26; s > 6; s -= .25) {
      pts = [];
      for (var r = 0, y = s * .7; y < 330; y += s * .866, r++) for (var x = s * .6 + (r % 2) * s / 2; x < 300; x += s)
        if (oc.isPointInPath(p, x, y) && oc.isPointInPath(p, x + s * .42, y) && oc.isPointInPath(p, x - s * .42, y) && oc.isPointInPath(p, x, y - s * .42) && oc.isPointInPath(p, x, y + s * .42)) pts.push([x, y]);
      if (pts.length >= N) break;
    }
    pts.sort(function (a, b) { return Math.hypot(a[0] - 150, a[1] - 170) - Math.hypot(b[0] - 150, b[1] - 170); });
    SP = s; ATOMS = pts.slice(0, N).map(function (v) { return { x: v[0], y: v[1] }; });
    // a fixed shuffle decides the order of decay; atom k decays when the expected count passes its rank, so exactly
    // half are left at one half-life, a quarter at two, and so on
    var order = ATOMS.map(function (_, j) { return j; });
    for (var j = N - 1; j > 0; j--) { var k = Math.floor(rnd(j + 7) * (j + 1)), tmp = order[j]; order[j] = order[k]; order[k] = tmp; }
    order.forEach(function (ai, rank) { ATOMS[ai].td = -T * Math.log2(1 - (rank + .5) / N); ATOMS[ai].flash = -9; ATOMS[ai].ph = rnd(ai + 300) * 6.28; });
  })();
  function left(tt) { var n = 0; ATOMS.forEach(function (a) { if (a.td > tt) n++; }); return n; }

  // ---------- layout: side by side when wide, stacked on a phone ----------
  var L = null, sprites = {};
  function layout() {
    var w = cv.clientWidth || 720, wide = w >= 560, dpr = Math.max(1, window.devicePixelRatio || 1);
    var nl = wide ? { wide: 1, W: 720, H: 360, panel: [10, 10, 320, 340], tooth: [170, 184, 212], g: [430, 702, 46, 286] }
                  : { wide: 0, W: 360, H: 640, panel: [8, 8, 344, 300], tooth: [180, 162, 206], g: [74, 336, 368, 560] };
    nl.sc = w * dpr / nl.W;
    if (!L || L.W !== nl.W || L.sc !== nl.sc) {
      L = nl; cv.style.aspectRatio = L.W + ' / ' + L.H;
      cv.width = Math.round(w * dpr); cv.height = Math.round(w * dpr * L.H / L.W);
      var r = SP * (L.tooth[2] / 300) * .4;
      sprites.c = sprite(r, '#fbd8ff', '#b54ad8', '#6d1b8f', true); sprites.n = sprite(r * .92, '#e3ebf3', '#7d98b6', '#3f5a78', false); sprites.r = r;
    }
  }
  function sprite(r, a, b, c, glow) {
    var pad = glow ? r * 1.1 : 1, s = Math.ceil((r + pad) * 2 * L.sc), oc = document.createElement('canvas'); oc.width = oc.height = s;
    var g = oc.getContext('2d'), m = s / 2, R = r * L.sc;
    if (glow) { var hg = g.createRadialGradient(m, m, R * .6, m, m, R + pad * L.sc); hg.addColorStop(0, 'rgba(214,120,255,.55)'); hg.addColorStop(1, 'rgba(214,120,255,0)'); g.fillStyle = hg; g.fillRect(0, 0, s, s); }
    var bg = g.createRadialGradient(m - R * .35, m - R * .35, R * .1, m, m, R); bg.addColorStop(0, a); bg.addColorStop(.6, b); bg.addColorStop(1, c);
    g.beginPath(); g.arc(m, m, R, 0, 6.2832); g.fillStyle = bg; g.fill();
    return { c: oc, s: s / L.sc };
  }

  // ---------- drawing ----------
  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function txt(s, x, y, size, col, align, weight, base) { ctx.font = (weight || 800) + ' ' + size + 'px "Red Hat Display", system-ui, sans-serif'; ctx.fillStyle = col; ctx.textAlign = align || 'left'; ctx.textBaseline = base || 'middle'; ctx.fillText(s, x, y); }
  function sediment() {
    var p = L.panel; ctx.save(); rr(p[0], p[1], p[2], p[3], 10); ctx.clip();
    var cols = ['#f1e6cf', '#dcc6a0', '#eadbbd', '#cdb38a', '#e3d1af', '#c8ab80', '#dcc59f'], n = cols.length, hgt = p[3] / n;
    for (var b = 0; b < n; b++) {
      ctx.beginPath(); ctx.moveTo(p[0], p[1] + p[3]);
      for (var x = 0; x <= p[2]; x += 8) ctx.lineTo(p[0] + x, b ? p[1] + hgt * b + 5 * Math.sin(x / 37 + b * 1.7) + 3 * Math.sin(x / 13 + b) : p[1] - 2);
      ctx.lineTo(p[0] + p[2], p[1] + p[3]); ctx.closePath(); ctx.fillStyle = cols[b]; ctx.fill();
    }
    ctx.fillStyle = 'rgba(120,95,60,.18)';
    for (var g = 0; g < 140; g++) { ctx.beginPath(); ctx.arc(p[0] + rnd(g) * p[2], p[1] + rnd(g + 500) * p[3], .7 + rnd(g + 900) * 1.3, 0, 6.2832); ctx.fill(); }
    ctx.restore();
    ctx.lineWidth = 1; ctx.strokeStyle = '#cdbb98'; rr(p[0] + .5, p[1] + .5, p[2] - 1, p[3] - 1, 10); ctx.stroke();
    txt('Fossil shark tooth', p[0] + 12, p[1] + 16, 13, '#5a4630', 'left', 800);
    txt('in sedimentary rock', p[0] + 12, p[1] + 31, 11.5, '#7a6448', 'left', 700);
  }
  function tooth() {
    var k = L.tooth[2] / 300, ox = L.tooth[0] - 150 * k, oy = L.tooth[1] - 165 * k;
    ctx.save(); ctx.translate(ox, oy); ctx.scale(k, k);
    ctx.beginPath(); TP.forEach(function (v, j) { if (j) ctx.lineTo(v[0], v[1]); else ctx.moveTo(v[0], v[1]); }); ctx.closePath();
    ctx.save(); ctx.shadowColor = 'rgba(60,40,20,.35)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 4;
    var g = ctx.createLinearGradient(60, 0, 250, 300); g.addColorStop(0, '#5a5550'); g.addColorStop(.5, '#38332f'); g.addColorStop(1, '#26221f'); ctx.fillStyle = g; ctx.fill(); ctx.restore();
    ctx.save(); ctx.clip(); ctx.beginPath(); ctx.moveTo(-10, 246); ctx.quadraticCurveTo(150, 218, 310, 246); ctx.lineTo(310, 340); ctx.lineTo(-10, 340); ctx.closePath();   // the root, brown under the enamel
    var rg = ctx.createLinearGradient(0, 230, 0, 330); rg.addColorStop(0, '#7a6048'); rg.addColorStop(1, '#5a4634'); ctx.fillStyle = rg; ctx.fill();
    ctx.beginPath(); ctx.moveTo(-10, 246); ctx.quadraticCurveTo(150, 218, 310, 246); ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(25,20,16,.7)'; ctx.stroke();
    var hl = ctx.createLinearGradient(80, 0, 170, 0); hl.addColorStop(0, 'rgba(255,255,255,0)'); hl.addColorStop(.5, 'rgba(255,255,255,.08)'); hl.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = hl; ctx.fillRect(0, 0, 300, 250); ctx.restore();
    ctx.beginPath(); TP.forEach(function (v, j) { if (j) ctx.lineTo(v[0], v[1]); else ctx.moveTo(v[0], v[1]); }); ctx.closePath();
    ctx.lineWidth = 2.2; ctx.strokeStyle = '#1d1a17'; ctx.stroke();
    // atoms
    var sc = sprites, z = 1 / k;
    ATOMS.forEach(function (a, j) {
      var on = a.td > t, sp = on ? sc.c : sc.n, s = sp.s * z;
      ctx.globalAlpha = on ? .86 + .14 * Math.sin(clock * 2.6 + a.ph) : 1;
      ctx.drawImage(sp.c, a.x - s / 2, a.y - s / 2, s, s);
      var fu = (clock - a.flash) / .5;
      if (fu >= 0 && fu < 1) {                // the moment of decay: a ring and a spark flying off
        var R = sc.r * z; ctx.globalAlpha = 1 - fu;
        ctx.beginPath(); ctx.arc(a.x, a.y, R * (1 + 1.8 * fu), 0, 6.2832); ctx.lineWidth = 2 * z; ctx.strokeStyle = '#fff2a8'; ctx.stroke();
        var an = a.ph * 3, d0 = R * (1.2 + 5 * fu), d1 = d0 + R * 2.2;
        ctx.beginPath(); ctx.moveTo(a.x + Math.cos(an) * d0, a.y + Math.sin(an) * d0); ctx.lineTo(a.x + Math.cos(an) * d1, a.y + Math.sin(an) * d1);
        ctx.lineWidth = 1.6 * z; ctx.strokeStyle = '#ffe066'; ctx.stroke();
      }
    });
    ctx.globalAlpha = 1; ctx.restore();
  }
  function graph() {
    var g = L.g, x0 = g[0], x1 = g[1], y0 = g[2], y1 = g[3], fs = L.wide ? 12 : 13;
    function gx(v) { return x0 + (x1 - x0) * v / XMAX; } function gy(p) { return y1 - (y1 - y0) * p; }
    ctx.save();
    ctx.fillStyle = '#fffdf2'; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
    // guides at each half-life (light), then the axes
    ctx.setLineDash([2, 3]); ctx.lineWidth = 1; ctx.strokeStyle = '#d4d8de';
    for (var n = 1; n <= 4; n++) { ctx.beginPath(); ctx.moveTo(gx(n * T), y0); ctx.lineTo(gx(n * T), y1); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(x0, gy(.5)); ctx.lineTo(x1, gy(.5)); ctx.stroke(); ctx.setLineDash([]);
    ctx.lineWidth = 1.6; ctx.strokeStyle = '#1c2a44'; ctx.beginPath(); ctx.moveTo(x0, y0 - 6); ctx.lineTo(x0, y1); ctx.lineTo(x1 + 4, y1); ctx.stroke();
    txt('100%', x0 - 7, gy(1), fs, '#1c2a44', 'right'); txt('50%', x0 - 7, gy(.5), fs, '#1c2a44', 'right'); txt('0', x0 - 7, y1, fs, '#1c2a44', 'right');
    for (n = 1; n <= 4; n++) { txt(fmt(n * T), gx(n * T), y1 + 13, L.wide ? 11.5 : 12, '#1c2a44', 'center'); }
    txt('Years since death', (x0 + x1) / 2, y1 + 32, fs + 1, '#1c2a44', 'center');
    ctx.save(); ctx.translate(x0 - (L.wide ? 46 : 44), (y0 + y1) / 2); ctx.rotate(-Math.PI / 2); txt('Carbon-14 left', 0, 0, fs + 1, '#1c2a44', 'center'); ctx.restore();
    // the whole curve, faint, so the reader sees where it is heading
    var curve = function (to) { ctx.beginPath(); for (var v = 0; v <= to; v += 120) { var X = gx(v), Y = gy(Math.pow(2, -v / T)); if (v) ctx.lineTo(X, Y); else ctx.moveTo(X, Y); } ctx.lineTo(gx(to), gy(Math.pow(2, -to / T))); };
    curve(XMAX); ctx.setLineDash([4, 4]); ctx.lineWidth = 1.5; ctx.strokeStyle = '#d9c3e4'; ctx.stroke(); ctx.setLineDash([]);
    if (quiz && !quiz.done) {                // a question: show only how much is left
      var p = quiz.n ? Math.pow(2, -quiz.n) : 1, yy = gy(p);
      ctx.setLineDash([5, 4]); ctx.lineWidth = 1.6; ctx.strokeStyle = '#a43cc9'; ctx.beginPath(); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.stroke(); ctx.setLineDash([]);
      txt(left(quiz.n * T) + ' of 256 left', x1 - 2, yy - 10, fs, '#6d1b8f', 'right');
      ctx.restore(); return;
    }
    if (t > 0) {                              // the part drawn so far, filled underneath
      curve(t); ctx.lineTo(gx(t), y1); ctx.lineTo(x0, y1); ctx.closePath(); ctx.fillStyle = 'rgba(164,60,201,.10)'; ctx.fill();
      curve(t); ctx.lineWidth = 3.2; ctx.strokeStyle = '#a43cc9'; ctx.lineJoin = 'round'; ctx.stroke();
    }
    for (n = 1; n <= 4; n++) if (t >= n * T - .5) {
      var X = gx(n * T), Y = gy(Math.pow(2, -n));
      ctx.setLineDash([3, 3]); ctx.lineWidth = 1.1; ctx.strokeStyle = '#a07fb2'; ctx.beginPath(); ctx.moveTo(X, y1); ctx.lineTo(X, Y); ctx.lineTo(x0, Y); ctx.stroke(); ctx.setLineDash([]);
      ctx.beginPath(); ctx.arc(X, Y, 4.2, 0, 6.2832); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#6d1b8f'; ctx.stroke();
      ctx.save(); ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(255,253,242,.95)'; ctx.font = '900 ' + (fs + 3) + 'px "Red Hat Display", system-ui, sans-serif'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      ctx.strokeText(FR[n], X + 7, Y - 12); ctx.fillStyle = '#5a1f74'; ctx.fillText(FR[n], X + 7, Y - 12); ctx.restore();
    }
    var cx = gx(t), cy = gy(Math.pow(2, -t / T));
    ctx.beginPath(); ctx.arc(cx, cy, 6.5, 0, 6.2832); ctx.fillStyle = '#a43cc9'; ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = '#fff'; ctx.stroke();
    ctx.restore();
  }
  function draw() {
    layout();
    ctx.setTransform(L.sc, 0, 0, L.sc, 0, 0); ctx.clearRect(0, 0, L.W, L.H);
    sediment(); tooth(); graph();
  }

  // ---------- numbers and words ----------
  var lastSaid = -1;
  function stats() {
    var hidden = quiz && !quiz.done, n = left(t), h = t / T, whole = Math.abs(h - Math.round(h)) < 1e-6;
    sY.textContent = hidden ? '?' : fmt(t);
    sH.textContent = hidden ? '?' : (whole ? Math.round(h) : h.toFixed(1));
    sC.textContent = n + ' of 256' + (whole && h >= 1 && !hidden ? ' (' + FR[Math.round(h)] + ')' : '');
    range.value = hidden ? 0 : t; range.setAttribute('aria-valuetext', hidden ? 'hidden while you answer' : fmt(t) + ' years, ' + n + ' carbon-14 atoms left');
    var m = Math.floor(t / T + 1e-6);
    if (!hidden && m !== lastSaid) { lastSaid = m;
      say.textContent = m === 0 ? 'At death the tooth holds its full share of carbon-14 (256 atoms here). From now on none is replaced, and each atom will in time decay to nitrogen-14.'
        : 'After ' + m + ' half-li' + (m > 1 ? 'ves' : 'fe') + ' (' + fmt(m * T) + ' years), ' + FR[m] + ' of the carbon-14 is left: ' + left(m * T) + ' of 256 atoms. The rest are now nitrogen-14.'; }
    playB.textContent = playing ? 'Pause' : t >= TMAX ? 'Replay' : 'Play';
  }
  function flashes(from, to) { if (to <= from) return; ATOMS.forEach(function (a) { if (a.td > from && a.td <= to) a.flash = clock - rnd(a.ph) * .08; }); }
  function setT(v, flash) { v = Math.max(0, Math.min(TMAX, v)); if (flash) flashes(t, v); t = v; stats(); }

  // ---------- the loop ----------
  function frame(now) {
    raf = 0; var dt = Math.min(.05, (now - last) / 1000); last = now;
    if (seen) clock += dt;
    if (playing && seen) {
      if (hold > 0) hold -= dt;
      else {
        var nt = t + RATE * dt, nextH = (Math.floor(t / T + 1e-6) + 1) * T;
        if (nt >= nextH && nextH <= TMAX) { setT(nextH, true); hold = HOLD; if (nextH >= TMAX) { playing = false; finish(); } }
        else setT(nt, true);
      }
    }
    draw();
    if (seen && (playing || !reduce)) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setPlay(v) { playing = v; stats(); kick(); }
  function finish() { stats(); if (quiz && quiz.replay && t >= quiz.n * T) { quiz.replay = false; } }

  playB.addEventListener('click', function () {
    if (playing) { setPlay(false); return; }
    if (quiz) endQuiz();
    if (t >= TMAX) { setT(0); lastSaid = -1; stats(); }
    hold = 0; setPlay(true);
  });
  resetB.addEventListener('click', function () { if (quiz) endQuiz(); playing = false; setT(0); lastSaid = -1; stats(); draw(); kick(); });
  range.addEventListener('input', function () { if (quiz) endQuiz(); playing = false; setT(+range.value, true); kick(); });

  // ---------- date a fossil ----------
  var lastN = 0;
  askB.addEventListener('click', function () {
    var n; do { n = 1 + Math.floor(Math.random() * 4); } while (n === lastN); lastN = n;
    playing = false; quiz = { n: n, done: false }; setT(n * T); quizEl.hidden = false; why.textContent = '';
    qText.textContent = 'This fossil tooth still has ' + left(n * T) + ' of its 256 carbon-14 atoms. How long ago did the shark die?';
    opts.innerHTML = '';
    [1, 2, 3, 4].forEach(function (k) {
      var b = document.createElement('button'); b.type = 'button'; b.textContent = fmt(k * T) + ' years';
      b.addEventListener('click', function () { answer(k, b); }); opts.appendChild(b);
    });
    say.textContent = 'Count the halvings from 256 to what is left; each one is 5,700 years.';
    stats(); draw(); kick();
  });
  function answer(k, b) {
    if (!quiz || quiz.done) return;
    var n = quiz.n, chain = [256]; for (var j = 1; j <= n; j++) chain.push(256 >> j);
    Array.prototype.forEach.call(opts.children, function (o, j) { o.disabled = true; if (j + 1 === n) o.classList.add('right'); });
    if (k !== n) b.classList.add('wrong');
    why.textContent = (k === n ? 'Right. ' : 'Not quite. ') + left(n * T) + ' of 256 is ' + FR[n] + ': ' + n + ' halving' + (n > 1 ? 's' : '') + ' (' + chain.join(' → ') + '), so ' + n + ' × 5,700 = ' + fmt(n * T) + ' years. Watch it happen:';
    quiz.done = true; lastSaid = -1; setT(0); hold = .6; quiz.stopAt = n * T; setPlay(true);
  }
  function endQuiz() { quiz = null; quizEl.hidden = true; lastSaid = -1; }
  // stop a replayed answer where the question was
  var baseSetT = setT;
  setT = function (v, flash) { if (quiz && quiz.done && quiz.stopAt != null && v >= quiz.stopAt) { v = quiz.stopAt; baseSetT(v, flash); playing = false; quiz.stopAt = null; stats(); return; } baseSetT(v, flash); };

  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; if (seen) kick(); }).observe(root);
  window.addEventListener('resize', function () { draw(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  stats(); draw(); kick();
})();
</script>"""


def widget(fallback):
    return (f'<div class="hlf" id="hlf">\n<p class="hlf-title">The Carbon-14 Half-Life Clock</p>\n'
            f'<div class="hlf-stats" aria-hidden="true"><div><span>Years since death</span><b class="y">0</b></div>'
            f'<div><span>Half-lives</span><b class="h">0</b></div><div><span>Carbon-14 left</span><b class="c">256 of 256</b></div></div>\n'
            f'<div class="hlf-stage"><canvas width="720" height="360" role="img" aria-label="A fossil shark tooth holding 256 carbon-14 '
            f'atoms beside a decay curve. Half the atoms are left after 5,700 years, a quarter after 11,400, an eighth after 17,100 '
            f'and a sixteenth after 22,800."></canvas><noscript>{fallback.strip()}</noscript></div>\n'
            f'<div class="hlf-key"><span><i class="c14"></i>Carbon-14 (parent)</span><span><i class="n14"></i>Nitrogen-14 (daughter)</span></div>\n'
            f'<div class="hlf-ctl"><button type="button" class="hlf-play pri">Play</button><button type="button" class="hlf-reset">Reset</button>'
            f'<button type="button" class="hlf-ask">Date a fossil</button>'
            f'<label class="hlf-scrub"><span>Years</span><input type="range" min="0" max="22800" step="100" value="0" aria-label="Years since death"></label></div>\n'
            f'<div class="hlf-quiz" hidden><p class="hlf-q"></p><div class="hlf-opts"></div><p class="hlf-why" aria-live="polite"></p></div>\n'
            f'<p class="hlf-say" aria-live="polite"></p>\n'
            f'<p class="hlf-note">Carbon-14 suits things about 100 to 60,000 years old. For anything older, scientists turn to '
            f'potassium-40 or uranium-238, whose half-lives run to billions of years, covering 10 million to 4.5 billion years.</p>\n'
            f'{CSS}\n{JS}\n</div>')


START = '<!-- FIGURE: Carbon-14 decay curve'

def build(src, out):
    t = open(src, encoding="utf-8").read()
    assert t.count(START) == 1 and 'id="hlf"' not in t, "decay-curve figure not found once"
    s = t.index(START); d = t.index('<div class="sn-figure decay-graph"', s)
    e = t.index('</svg>', d); e = t.index('</div>', e) + len('</div>')
    fig = t[d:e]
    assert fig.count('<svg') == 1
    # the comment naming the figure stays; the figure becomes the clock, and the drawn graph is its no-script fallback
    t = t[:d] + widget(fig) + t[e:]
    assert t.count('id="hlf"') == 1 and t.count('class="sn-figure decay-graph"') == 1
    open(out, "w", encoding="utf-8").write(t); print("wrote", out)

if __name__ == "__main__":
    build(*sys.argv[1:3])
