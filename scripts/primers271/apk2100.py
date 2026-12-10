"""APK2100A / APK2100N Spring '27 primer (Full): interactive figures for the page's five images (2026-12-10).

The two course pages are byte-identical, so one builder serves both: run it once on each source.

  1. Regional anatomy, anterior + posterior (two images back to back) -> one figure with a Front / Back switch and
     the tap-to-find quiz of scripts/apk2100/chapter25.py: "Quiz me" covers every printed region name with a blank
     chip and asks for one at a time. The pictures stay exactly as printed; the chip boxes were read off the images
     by OCR and checked by eye (apk2100_labels.json, image pixels).
  2. Anatomical planes (four photographs with red lines) -> an animated slicing film on a drawn body in the
     anatomical position: a frontal (coronal) plane on the side view, then transverse, midsagittal and parasagittal
     planes on the front view. Each plane slides in, and the body parts along it with the parts named.
  3. Epithelial tissue types (seven drawings) -> a builder: choose the number of layers (simple, stratified,
     pseudostratified) and the shape of the apical cells (squamous, cuboidal, columnar); the tissue grows row by row
     from its base, the apical row that names it is outlined, and a tour plays all seven in the figure's own order.
  4. Skin layers cross-section -> a layer-by-layer reveal from the hypodermis up: reticular and papillary dermis
     (with dermal papillae), the four strata of thin skin, the hair, oil gland and sweat gland, and then thick skin
     with its stratum lucidum.
No figure carries a number: the page gives none for these.

    python scripts/primers271/apk2100.py SRC_FULL.html OUT_FULL.html
"""
import sys, os, re, json, html as HT
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apk_common import film, apply, check_caption, CSS as FILM_CSS, DRAW

HERE = os.path.dirname(os.path.abspath(__file__))
BOXES = json.load(open(os.path.join(HERE, "apk2100_labels.json")))

# ====================================================================== 1. regional anatomy quiz
RG_CSS = r"""<style>
.p271rg { --navy:#003366; --sky:#e6f2ff; width:78%; max-width:600px; margin:22px auto 24px; padding:12px 14px 12px; background:#fff;
  border:1px solid #d7e0ec; border-radius:12px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:#1c2a44;
  clear:both; box-shadow:0 4px 18px rgba(0,51,102,.08); }
.p271rg * { box-sizing:border-box; }
.p271rg .p271rg-title { font-weight:800; font-size:1.05rem; margin:0 0 8px; color:var(--navy); line-height:1.3; }
.p271rg .p271rg-tabs { display:none; gap:0; margin:0 0 8px; border:1.5px solid var(--navy); border-radius:10px; overflow:hidden; }
.p271rg.js .p271rg-tabs { display:flex; }
.p271rg .p271rg-tabs button { flex:1; font:inherit; font-size:.95rem; font-weight:800; min-height:44px; margin:0; border:0; border-radius:0; cursor:pointer;
  background:#fff; color:var(--navy); padding:6px 8px; -webkit-tap-highlight-color:transparent; }
.p271rg .p271rg-tabs button + button { border-left:1.5px solid var(--navy); }
.p271rg .p271rg-tabs button[aria-pressed="true"] { background:var(--navy); color:#fff; }
.p271rg .p271rg-tabs button { transition:background-color .3s, color .3s; }
.p271rg .p271rg-bar { display:none; flex-wrap:wrap; align-items:center; gap:6px 10px; margin:0 0 8px; padding:6px 8px 6px 12px;
  border:1px solid #d7e0ec; border-radius:10px; background:#f6f9fd; font-size:.95rem; line-height:1.3; min-height:56px; }
.p271rg.js .p271rg-bar { display:flex; }
.p271rg .p271rg-mbox, .p271rg .p271rg-bbox { display:grid; flex:1 1 100%; min-width:0; }
.p271rg .p271rg-mbox { min-height:2.6em; align-items:center; }
.p271rg .p271rg-bbox { min-height:44px; }
.p271rg .p271rg-mbox > *, .p271rg .p271rg-bbox > * { grid-area:1 / 1; }
.p271rg .p271rg-msg { min-width:0; color:#33415c; }
.p271rg .p271rg-in { animation:p271rg-in .3s ease both; }
.p271rg .p271rg-out { animation:p271rg-out .25s ease both; pointer-events:none; }
@keyframes p271rg-in { from { opacity:0; } to { opacity:1; } }
@keyframes p271rg-out { from { opacity:1; } to { opacity:0; } }
.p271rg .p271rg-msg b { color:#0f2a52; }
.p271rg .p271rg-msg .n { color:#5b6b85; font-variant-numeric:tabular-nums; white-space:nowrap; }
.p271rg .p271rg-msg .no { color:#b3261e; }
.p271rg .p271rg-msg .yes { color:#1d7a3e; }
.p271rg .p271rg-btns { display:flex; gap:6px; flex-wrap:wrap; }
.p271rg button.b { font:inherit; font-size:.92rem; font-weight:800; min-height:44px; padding:6px 14px; border-radius:8px; cursor:pointer; margin:0;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; }
.p271rg button.b.pri { background:var(--navy); border-color:var(--navy); color:#fff; }
.p271rg button:focus { outline:none; }
.p271rg button:focus-visible, .p271rg .p271rg-chip:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.p271rg.js .p271rg-views { display:grid; grid-template-columns:minmax(0, 1fr); }
.p271rg .p271rg-view { min-width:0; }
.p271rg.js .p271rg-view { grid-area:1 / 1; opacity:0; visibility:hidden; transition:opacity .35s ease, visibility 0s linear .35s; }
.p271rg.js .p271rg-view.on { opacity:1; visibility:visible; transition:opacity .35s ease, visibility 0s; }
.p271rg .p271rg-scroll { overflow-x:auto; -webkit-overflow-scrolling:touch; border-radius:6px; }
.p271rg .p271rg-stage { position:relative; width:100%; }
.p271rg .p271rg-stage img { width:100% !important; max-width:none !important; margin:0 !important; display:block; float:none !important; }
.p271rg.js .p271rg-stage { min-width:var(--min, 0px); }   /* zoomed for tapping on a phone, in and out of the quiz, so the figure keeps one height */
.p271rg .p271rg-chip { position:absolute; padding:0; margin:0; border:1.5px dashed #7f9cc4; border-radius:5px; background:#e9f0fa; cursor:pointer;
  opacity:0; pointer-events:none; transition:opacity .2s, background-color .2s, border-color .2s; min-height:0; }
.p271rg.quiz .p271rg-chip { opacity:1; pointer-events:auto; }
.p271rg.quiz .p271rg-chip.done { opacity:0; pointer-events:none; }
.p271rg .p271rg-chip.ok { opacity:1 !important; background:transparent; border:2px solid #1d9a4a; }
.p271rg .p271rg-chip.gave { opacity:1 !important; background:transparent; border:2px solid #d98b00; }
.p271rg .p271rg-chip.no { background:#fbe3e1; border-color:#c4473d; border-style:solid; animation:p271rg-shake .32s; }
@keyframes p271rg-shake { 25% { transform:translateX(-3px); } 75% { transform:translateX(3px); } }
@media (prefers-reduced-motion: reduce) { .p271rg .p271rg-chip.no, .p271rg .p271rg-in, .p271rg .p271rg-out { animation:none; }
  .p271rg .p271rg-chip, .p271rg.js .p271rg-view, .p271rg .p271rg-tabs button { transition:none; } }
@media (max-width:600px) { .p271rg { width:100%; padding:10px 8px; } .p271rg .p271rg-bar { padding:6px 6px 6px 10px; } .p271rg .p271rg-mbox { min-height:3.9em; } }
</style>"""

RG_JS = r"""<script>
(function () {
  var root = document.getElementById('p271rg'); if (!root) return;
  root.classList.add('js');
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
  var views = root.querySelectorAll('.p271rg-view'), tabs = root.querySelectorAll('.p271rg-tabs button');
  var mbox = root.querySelector('.p271rg-mbox'), bbox = root.querySelector('.p271rg-bbox'), msg = root.querySelector('.p271rg-msg'), btns = root.querySelector('.p271rg-btns');
  function retire(el) { var o = el.cloneNode(true); o.classList.remove('p271rg-in'); o.classList.add('p271rg-out'); o.removeAttribute('role'); o.setAttribute('aria-hidden', 'true');
    o.querySelectorAll('button').forEach(function (b) { b.tabIndex = -1; }); el.parentNode.appendChild(o); setTimeout(function () { if (o.parentNode) o.parentNode.removeChild(o); }, 300); }
  function setMsg(h) { if (msg.innerHTML === h) return; if (msg.innerHTML) retire(msg); msg.innerHTML = h; msg.classList.remove('p271rg-in'); void msg.offsetWidth; msg.classList.add('p271rg-in'); }
  function newBtns() { if (btns.children.length) retire(btns); btns.innerHTML = ''; btns.classList.remove('p271rg-in'); void btns.offsetWidth; btns.classList.add('p271rg-in'); }
  var v = 0, chips = [], names = [], order = [], k = 0, wrong = 0, gave = 0, live = false, lock = false;
  function btn(label, fn, pri) { var b = document.createElement('button'); b.type = 'button'; b.className = 'b' + (pri ? ' pri' : ''); b.textContent = label; b.addEventListener('click', fn); btns.appendChild(b); return b; }
  function setView(i) {
    v = i; for (var j = 0; j < views.length; j++) { views[j].classList.toggle('on', j === i); tabs[j].setAttribute('aria-pressed', j === i ? 'true' : 'false'); }
    chips = Array.prototype.slice.call(views[i].querySelectorAll('.p271rg-chip')); names = [];
    var seen = {}; chips.forEach(function (c) { if (!seen[c.dataset.n]) { seen[c.dataset.n] = 1; names.push(c.dataset.n); } });
    idle();
  }
  function idle() {
    live = false; root.classList.remove('quiz'); newBtns();
    root.querySelectorAll('.p271rg-chip').forEach(function (c) { c.className = 'p271rg-chip'; c.tabIndex = -1; });
    setMsg('Hide the <b>' + names.length + '</b> region names on the ' + (v ? 'back' : 'front') + ' view and find them one at a time.');
    btn('Quiz me', start, true);
  }
  function start() {
    live = true; order = shuffle(names.slice()); k = 0; wrong = 0; gave = 0;
    root.classList.add('quiz'); chips.forEach(function (c) { c.className = 'p271rg-chip'; c.tabIndex = 0; });
    newBtns(); btn('Show me', give); btn('End', idle); ask('');
    var sc = views[v].querySelector('.p271rg-scroll'); if (sc) sc.scrollLeft = 0;
  }
  function ask(pre) { if (k >= order.length) { finish(); return; } setMsg(pre + 'Find: <b>' + esc(order[k]) + '</b> <span class="n">' + (k + 1) + ' of ' + names.length + '</span>'); }
  function finish() {
    live = false; newBtns(); var miss = wrong + gave;
    setMsg('<span class="yes"><b>All ' + names.length + ' found.</b></span> ' + (miss ? (wrong ? wrong + ' wrong tap' + (wrong > 1 ? 's' : '') : '') + (wrong && gave ? ', ' : '') + (gave ? gave + ' shown' : '') + '.' : 'No wrong taps.'));
    btn('Again', start, true); btn('Done', idle);
  }
  function of(n) { return chips.filter(function (c) { return c.dataset.n === n; }); }
  function mark(n, cls) { of(n).forEach(function (c) { c.classList.add(cls); c.tabIndex = -1; }); lock = true;
    setTimeout(function () { of(n).forEach(function (c) { c.classList.remove(cls); c.classList.add('done'); }); lock = false; }, 650); }
  function give() { if (!live || lock) return; gave++; mark(order[k], 'gave'); k++; ask('That one is shown in orange. '); }
  function pick(c) {
    if (!live || lock || !c || c.classList.contains('done')) return;
    var n = order[k];
    if (c.dataset.n === n) { mark(n, 'ok'); k++; ask('<span class="yes">Yes.</span> '); return; }
    wrong++; c.classList.remove('no'); void c.offsetWidth; c.classList.add('no'); setTimeout(function () { c.classList.remove('no'); }, 700);
    setMsg('<span class="no">That is <b>' + esc(c.dataset.n) + '</b>.</span> Find: <b>' + esc(n) + '</b> <span class="n">' + (k + 1) + ' of ' + names.length + '</span>');
  }
  views.forEach(function (vw) { vw.querySelector('.p271rg-stage').addEventListener('click', function (e) {
    if (!live) return;
    if (e.detail === 0 && e.target.classList.contains('p271rg-chip')) { pick(e.target); return; }
    var best = null, bd = 1e9, x = e.clientX, y = e.clientY;
    chips.forEach(function (c) { if (c.classList.contains('done')) return; var r = c.getBoundingClientRect(),
      dx = Math.max(r.left - x, 0, x - r.right), dy = Math.max(r.top - y, 0, y - r.bottom), d = Math.hypot(dx, dy); if (d <= 16 && d < bd) { bd = d; best = c; } });
    if (best) pick(best);
  }); });
  tabs.forEach(function (t, i) { t.addEventListener('click', function () { setView(i); }); });
  root.addEventListener('keydown', function (e) { if (e.key === 'Escape' && live) { e.preventDefault(); idle(); } });
  setView(0);
})();
</script>"""


def regional(img_a, img_b):
    views = []
    for i, img in enumerate((img_a, img_b)):
        f = re.search(r'src="[^"]*/([^"/]+)"', img).group(1)
        e = BOXES[f]; W, Hh = e["size"]
        line = sorted(l[4] for l in e["labels"])[len(e["labels"]) // 4]
        minw = min(760, round(W * 10.5 / line))
        pad = .006 * W
        chips = []
        for j, (name, x, y, w, h) in enumerate(e["labels"]):
            l, t = max(0, x - pad), max(0, y - pad); r, b = min(W, x + w + pad), min(Hh, y + h + pad)
            chips.append('<button type="button" class="p271rg-chip" tabindex="-1" data-n="%s" aria-label="Hidden label %d" '
                         'style="left:%.2f%%;top:%.2f%%;width:%.2f%%;height:%.2f%%"></button>'
                         % (HT.escape(name), j + 1, 100 * l / W, 100 * t / Hh, 100 * (r - l) / W, 100 * (b - t) / Hh))
        views.append('<div class="p271rg-view%s" data-v="%d" style="--min:%dpx"><div class="p271rg-scroll"><div class="p271rg-stage">\n%s\n%s\n</div></div></div>'
                     % (" on" if i == 0 else "", i, minw, img.strip(), "\n".join(chips)))
    return ('<div class="p271rg" id="p271rg">\n<div class="p271rg-title">Regional Terms: Find Each Region</div>\n'
            '<div class="p271rg-tabs" role="group" aria-label="View"><button type="button" aria-pressed="true">Front (anterior)</button>'
            '<button type="button" aria-pressed="false">Back (posterior)</button></div>\n'
            '<div class="p271rg-bar"><div class="p271rg-mbox"><span class="p271rg-msg" role="status" aria-live="polite"></span></div>'
            '<div class="p271rg-bbox"><span class="p271rg-btns"></span></div></div>\n'
            '<div class="p271rg-views">' + "\n".join(views) + "</div>\n" + RG_CSS + "\n" + RG_JS + "\n</div>")


# ====================================================================== 2. planes
PLANE_PARTS = [
    ("Anatomical position", 1.2, 3.0, "Every plane is described on a body in the anatomical position, so a named cut means the same thing on any body."),
    ("Frontal (coronal) plane", 2.6, 3.8, "Seen from the side, the frontal (coronal) plane runs from shoulder to shoulder and separates anterior (front) from posterior (back)."),
    ("Transverse (horizontal) plane", 2.6, 3.8, "The transverse (horizontal) plane cuts straight across, parallel to the ground, separating superior (upper) from inferior (lower) parts."),
    ("Midsagittal plane", 2.4, 3.6, "A midsagittal plane runs down the exact midline, from front to back, leaving equal right and left halves."),
    ("Parasagittal plane", 2.4, 4.2, "A parasagittal plane runs parallel to the midsagittal one but off to one side, so the right and left parts are unequal."),
]

PLANE_JS = r"""
  var SKIN = '#f0c0a4', LINE = '#3a2a26', HAIR = '#5a3d2b';
  var FRONT = { polys: [
      [[-.98,-6.48],[-.5,-6.74],[.5,-6.74],[.98,-6.48],[.82,-5.5],[.6,-4.6],[.74,-3.95],[.68,-3.5],[0,-3.36],[-.68,-3.5],[-.74,-3.95],[-.6,-4.6],[-.82,-5.5]],
      [[-.18,-7.12],[.18,-7.12],[.21,-6.6],[-.21,-6.6]] ],
    ells: [[0,-7.58,.4,.5],[-1.34,-3.46,.14,.27],[1.34,-3.46,.14,.27],[-.33,-.12,.2,.12],[.33,-.12,.2,.12]],
    lines: [[[-.9,-6.38],[-1.18,-5.0],[-1.32,-3.76],.3],[[.9,-6.38],[1.18,-5.0],[1.32,-3.76],.3],
            [[-.38,-3.75],[-.35,-2.0],[-.31,-.24],.5],[[.38,-3.75],[.35,-2.0],[.31,-.24],.5]] };
  var SIDE = { polys: [
      [[-.36,-6.68],[.28,-6.68],[.46,-6.1],[.5,-5.6],[.36,-4.8],[.42,-4.1],[.38,-3.5],[-.36,-3.42],[-.55,-3.85],[-.42,-4.6],[-.36,-5.5],[-.42,-6.2]],
      [[-.16,-7.12],[.16,-7.12],[.2,-6.6],[-.2,-6.6]], [[.4,-7.66],[.56,-7.42],[.41,-7.36]] ],
    ells: [[.02,-7.58,.43,.5],[.05,-3.48,.13,.27],[.16,-.12,.32,.12]],
    lines: [[[0,-3.75],[.04,-2.0],[-.02,-.24],.52],[[0,-6.4],[-.05,-4.95],[.04,-3.78],.3]] };
  function smooth(ctx, pts, X, Y) {   // a closed curve through the midpoints, so corners round off
    var n = pts.length, m = function (i) { var a = pts[i % n], b = pts[(i + 1) % n]; return [(X(a[0]) + X(b[0])) / 2, (Y(a[1]) + Y(b[1])) / 2]; };
    var s = m(0); ctx.beginPath(); ctx.moveTo(s[0], s[1]);
    for (var i = 1; i <= n; i++) { var p = pts[i % n], q = m(i); ctx.quadraticCurveTo(X(p[0]), Y(p[1]), q[0], q[1]); } ctx.closePath();
  }
  function body(ctx, B, cx, fy, u, side) {
    var X = function (x) { return cx + x * u; }, Y = function (y) { return fy + y * u; };
    function shapes(pass) {
      B.lines.forEach(function (l) { ctx.beginPath(); ctx.moveTo(X(l[0][0]), Y(l[0][1])); ctx.lineTo(X(l[1][0]), Y(l[1][1])); ctx.lineTo(X(l[2][0]), Y(l[2][1]));
        ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = l[3] * u + (pass ? 0 : 4); ctx.strokeStyle = pass ? SKIN : LINE; ctx.stroke(); });
      B.polys.forEach(function (p) { smooth(ctx, p, X, Y); if (pass) { ctx.fillStyle = SKIN; ctx.fill(); } else { ctx.lineWidth = 4; ctx.strokeStyle = LINE; ctx.lineJoin = 'round'; ctx.stroke(); } });
      B.ells.forEach(function (e) { ctx.beginPath(); ctx.ellipse(X(e[0]), Y(e[1]), e[2] * u, e[3] * u, 0, 0, 6.283); if (pass) { ctx.fillStyle = SKIN; ctx.fill(); } else { ctx.lineWidth = 4; ctx.strokeStyle = LINE; ctx.stroke(); } });
    }
    shapes(0); shapes(1);
    // hair and face
    ctx.fillStyle = HAIR; ctx.beginPath();
    if (!side) { ctx.ellipse(X(0), Y(-7.62), .43 * u, .5 * u, 0, Math.PI * 1.02, Math.PI * 1.98); ctx.quadraticCurveTo(X(0), Y(-7.82), X(-.42), Y(-7.6)); }
    else { ctx.ellipse(X(.02), Y(-7.6), .46 * u, .52 * u, 0, Math.PI * .62, Math.PI * 1.72); ctx.quadraticCurveTo(X(-.05), Y(-7.6), X(-.18), Y(-7.12)); }
    ctx.fill();
    ctx.fillStyle = LINE;
    if (!side) { [-.14, .14].forEach(function (e) { ctx.beginPath(); ctx.arc(X(e), Y(-7.56), u * .045, 0, 6.283); ctx.fill(); });
      ctx.beginPath(); ctx.moveTo(X(-.1), Y(-7.32)); ctx.quadraticCurveTo(X(0), Y(-7.27), X(.1), Y(-7.32)); ctx.lineWidth = 2; ctx.strokeStyle = LINE; ctx.stroke();
      ctx.beginPath(); ctx.arc(X(0), Y(-4.35), u * .05, 0, 6.283); ctx.fill(); }
    else { ctx.beginPath(); ctx.arc(X(.26), Y(-7.58), u * .045, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(X(.28), Y(-7.3)); ctx.lineTo(X(.4), Y(-7.3)); ctx.lineWidth = 2; ctx.strokeStyle = LINE; ctx.stroke(); }
  }
  function planeV(ctx, X, top, bot, a) { var d = 9, e = 11; ctx.save(); ctx.globalAlpha = a; ctx.beginPath(); ctx.moveTo(X - d, top + e); ctx.lineTo(X + d, top - e); ctx.lineTo(X + d, bot - e); ctx.lineTo(X - d, bot + e); ctx.closePath();
    ctx.fillStyle = 'rgba(214,40,40,.22)'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#c62828'; ctx.stroke(); ctx.restore(); }
  function planeH(ctx, x0, x1, Y, a) { var d = 22, e = 7; ctx.save(); ctx.globalAlpha = a; ctx.beginPath(); ctx.moveTo(x0, Y + e); ctx.lineTo(x1 - d, Y + e); ctx.lineTo(x1, Y - e); ctx.lineTo(x0 + d, Y - e); ctx.closePath();
    ctx.fillStyle = 'rgba(214,40,40,.22)'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#c62828'; ctx.stroke(); ctx.restore(); }
  function split(ctx, L, vert, at, gap, draw) {   // draw the body twice, clipped either side of the cut and pushed apart
    ctx.save(); ctx.translate(vert ? -gap : 0, vert ? 0 : -gap); ctx.beginPath(); if (vert) ctx.rect(-50, -50, at + 50, L.H + 100); else ctx.rect(-50, -50, L.W + 100, at + 50); ctx.clip(); draw(); ctx.restore();
    ctx.save(); ctx.translate(vert ? gap : 0, 0); ctx.beginPath(); if (vert) ctx.rect(at, -50, L.W, L.H + 100); else ctx.rect(-50, at, L.W + 100, L.H); ctx.clip(); draw(); ctx.restore();
  }
  var NAMES = ['', 'Frontal (coronal) plane', 'Transverse (horizontal) plane', 'Midsagittal plane', 'Parasagittal plane'];
  var SIDES = [null, ['Posterior\n(back)', 'Anterior\n(front)'], ['Superior\n(upper)', 'Inferior\n(lower)'], ['Right\nhalf', 'Left\nhalf'], ['Right\n(larger)', 'Left\n(smaller)']];
  var FIG = { draw: function (ctx, S, k, f, L) {
    var n = L.nar, fy = L.H - (n ? 22 : 20), u = n ? 40 : 40.5, cx = L.W / 2, top = fy - 8.35 * u, bot = fy + .25 * u, fs = n ? 14 : 15;
    var s = S(k);
    var drawFront = function () { body(ctx, FRONT, cx, fy, u, false); }, drawSide = function () { body(ctx, SIDE, cx, fy, u, true); };
    function sideOf(j) { return j === 1; }
    function vertOf(j) { return j !== 2; }
    function atOf(j) { return j === 1 ? cx + .02 * u : j === 2 ? fy - 4.25 * u : j === 3 ? cx : cx + .55 * u; }
    function gapOf(j) { return j === 2 ? (n ? 22 : 26) : (n ? 13 : 18); }
    function posture(a) {   // the anatomical-position notes on the opening figure
      text(ctx, 'palms\nforward', cx + 1.95 * u, fy - 3.4 * u, { size: fs - 1, color: '#5b6474', a: a });
      text(ctx, 'feet\ntogether', cx + .75 * u, fy - .55 * u, { size: fs - 1, color: '#5b6474', a: a }); }
    function bodyAt(j, gap, a) { if (a <= 0) return; var d = j > 0 && sideOf(j) ? drawSide : drawFront; ctx.save(); ctx.globalAlpha = a;
      if (j > 0 && gap > .2) split(ctx, L, vertOf(j), atOf(j), gap, d); else d(); ctx.restore(); }
    function marks(j, pin, nameA, gap, labA) {   // part j's plane, its name and the two sides it makes
      if (j < 1) return; var at = atOf(j), vert = vertOf(j), sd = SIDES[j];
      if (pin > 0) { if (vert) planeV(ctx, lerp(L.W + 30, at, pin), top, bot, Math.min(1, pin * 3)); else planeH(ctx, cx - 2.1 * u, cx + 2.1 * u, lerp(-20, at, pin), Math.min(1, pin * 3)); }
      if (vert) text(ctx, NAMES[j], at, top - 22, { size: fs + 1, weight: 900, color: '#c62828', align: 'center', a: nameA });
      else text(ctx, n ? 'Transverse\n(horizontal)\nplane' : 'Transverse\n(horizontal) plane', cx - 2.1 * u - 8, at, { size: fs + 1, weight: 900, color: '#c62828', align: 'right', a: nameA });
      if (labA <= 0) return;
      if (vert) { var my = fy - 5.4 * u;
        text(ctx, sd[0], at - gap - (j === 1 ? .7 : j === 4 ? 2.1 : 1.45) * u - 8, my, { size: fs, weight: 800, color: '#003366', align: 'right', a: labA });
        text(ctx, sd[1], at + gap + (j === 1 ? .7 : j === 4 ? .9 : 1.45) * u + 8, my, { size: fs, weight: 800, color: '#003366', align: 'left', a: labA }); }
      else { text(ctx, sd[0], cx + 1.35 * u + 12, at - gap - 1.1 * u, { size: fs, weight: 800, color: '#003366', a: labA });
        text(ctx, sd[1], cx + .7 * u + 14, at + 1.6 * u, { size: fs, weight: 800, color: '#003366', a: labA }); }
    }
    if (k === 0) { bodyAt(0, 0, seg(s, 0, .7)); posture(seg(s, .6, 1)); return; }
    // each part first closes the previous cut (its halves slide back together, its plane and names fade), then makes its own
    var j = k - 1, c = seg(s, 0, .3), t = cl((s - .3) / .7, 0, 1);
    var gPrev = j > 0 ? gapOf(j) * (1 - c) : 0, pin = seg(t, .05, .45), gp = seg(t, .55, 1), gNew = gp * gapOf(k);
    var sameView = (j > 0 ? sideOf(j) : false) === sideOf(k), v = seg(s, .25, .45);
    if (sameView) { if (s < .3) bodyAt(j, gPrev, 1); else bodyAt(k, gNew, 1); }
    else { bodyAt(j, gPrev, 1 - v); bodyAt(k, gNew, v); }
    if (j === 0) posture(1 - c); else if (c < 1) { ctx.save(); ctx.globalAlpha = 1 - c; marks(j, 1, 1, gPrev, 1); ctx.restore(); }
    marks(k, pin, seg(t, .3, .5), gNew, seg(gp, .4, 1));
  } };
"""

# ====================================================================== 3. epithelia builder
EP_TYPES = [  # key, name, layers, shape, caption (the image's own order)
    ("simple-squamous", "Simple Squamous", "simple", "squamous",
     "One layer of thin, flat cells with flattened nuclei. It is the thinnest epithelium, so materials cross it easily."),
    ("simple-cuboidal", "Simple Cuboidal", "simple", "cuboidal",
     "One layer of cells about as tall as they are wide, each with a round nucleus near its centre."),
    ("simple-columnar", "Simple Columnar", "simple", "columnar",
     "One layer of cells much taller than they are wide, with oval nuclei lined up near the base."),
    ("pseudo-columnar", "Pseudostratified Columnar", "pseudo", "columnar",
     "Nuclei sit at different heights, so it looks layered, yet every cell touches the base: it is a single layer. Its tall cells often carry cilia."),
    ("strat-squamous", "Stratified Squamous", "strat", "squamous",
     "Many layers. The deep cells are rounder, but the tissue is named for the flat cells at its apical surface."),
    ("strat-cuboidal", "Stratified Cuboidal", "strat", "cuboidal",
     "Usually two layers of cube-shaped cells. The apical row is cuboidal, which gives the name."),
    ("strat-columnar", "Stratified Columnar", "strat", "columnar",
     "More than one layer, with columnar cells at the apical surface over smaller, rounder cells beneath them."),
]

EP_CSS = r"""
.p271ep { --navy:#003366; --sky:#e6f2ff; width:78%; max-width:780px; margin:22px auto 24px; padding:12px 14px 10px; background:#fff; border:1px solid #d7e0ec;
  border-radius:12px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:#1c2a44; clear:both; box-shadow:0 4px 18px rgba(0,51,102,.08); }
.p271ep * { box-sizing:border-box; }
.p271ep .p271ep-title { font-weight:800; font-size:1.05rem; margin:0 0 8px; color:var(--navy); line-height:1.3; }
.p271ep .p271ep-ctl { display:grid; grid-template-columns:auto 1fr; gap:6px 10px; align-items:center; margin:0 0 10px; }
.p271ep .p271ep-lab { font-size:.78rem; font-weight:800; text-transform:uppercase; letter-spacing:.05em; color:#5b6474; }
.p271ep .p271ep-grp { display:flex; border:1.5px solid var(--navy); border-radius:10px; overflow:hidden; }
.p271ep .p271ep-grp button { flex:1 1 0; font:inherit; font-size:.92rem; font-weight:800; min-height:44px; margin:0; padding:4px 6px; border:0; border-radius:0;
  background:#fff; color:var(--navy); cursor:pointer; line-height:1.15; -webkit-tap-highlight-color:transparent; }
.p271ep .p271ep-grp button + button { border-left:1.5px solid var(--navy); }
.p271ep .p271ep-grp button[aria-pressed="true"] { background:var(--navy); color:#fff; }
.p271ep .p271ep-grp button:disabled { color:#a9b4c4; background:#f3f5f8; cursor:not-allowed; }
.p271ep button:focus { outline:none; }
.p271ep button:focus-visible { outline:2px solid #2a78d6; outline-offset:-3px; }
.p271ep .p271ep-stage { border-radius:8px; background:#fbfdff; border:1px solid #e3eaf3; overflow:hidden; }
.p271ep canvas { display:block; width:100%; height:auto; }
.p271ep .p271ep-caps { display:grid; padding:10px 4px 6px; }
.p271ep .p271ep-cap { grid-area:1 / 1; visibility:hidden; opacity:0; font-size:.98rem; line-height:1.45; transition:opacity .35s ease, visibility 0s linear .35s; }
.p271ep .p271ep-cap.on { visibility:visible; opacity:1; transition:opacity .35s ease, visibility 0s; }
.p271ep .p271ep-grp button { transition:background-color .3s, color .3s; }
@media (prefers-reduced-motion: reduce) { .p271ep .p271ep-cap, .p271ep .p271ep-cap.on, .p271ep .p271ep-grp button { transition:none; } }
.p271ep .p271ep-cap b { color:var(--navy); font-weight:800; margin-right:.35em; }
.p271ep .p271ep-bar { display:flex; align-items:center; gap:8px; border-top:1px solid #e3eaf3; padding:6px 0 0; }
.p271ep .p271ep-tour { font:inherit; font-size:.92rem; font-weight:800; min-height:44px; padding:6px 16px 6px 12px; border-radius:22px; border:0; cursor:pointer;
  background:var(--navy); color:#fff; display:inline-flex; align-items:center; gap:6px; margin:0; }
.p271ep .p271ep-tour svg { width:20px; height:20px; fill:currentColor; }
.p271ep .p271ep-n { margin-left:auto; font-size:.85rem; font-weight:700; color:#5b6474; font-variant-numeric:tabular-nums; }
@media (max-width:600px) { .p271ep { width:100%; padding:10px 8px 8px; } .p271ep .p271ep-ctl { grid-template-columns:1fr; gap:4px; }
  .p271ep .p271ep-lab { display:none; } .p271ep .p271ep-grp button { font-size:.84rem; } .p271ep .p271ep-cap { font-size:.93rem; } }
"""

EP_JS = r"""
  var root = document.getElementById('p271ep'); if (!root) return;
  var TYPES = JSON.parse(root.querySelector('.p271ep-data').textContent);
  var cv = root.querySelector('canvas'), ctx = cv.getContext('2d'), caps = root.querySelectorAll('.p271ep-cap'), nEl = root.querySelector('.p271ep-n');
  var lb = root.querySelectorAll('[data-l]'), sb = root.querySelectorAll('[data-s]'), tourB = root.querySelector('.p271ep-tour');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cur = 0, prev = -1, t0 = 0, raf = 0, touring = false, tourT = 0, seen = false, started = false, LW = 720, LH = 300, nar = false;
  var FILL = '#fde3bf', EDGE = '#d9a46f', NUC = '#c98472', NUCE = '#a8604f';
  function rnd(seed) { var s = seed; return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }
  function rowCells(r, y0, h, wAvg, x0, x1, shift, seed, nuc) {
    var R = rnd(seed), out = [], x = x0 - wAvg * shift;
    while (x < x1) { var w = wAvg * (.86 + .28 * R()); out.push({ x: x, y: y0 - h, w: w, h: h, nuc: nuc, j: R() }); x += w; }
    return { cells: out, h: h, base: y0 };
  }
  function layout(t) {   // rows from the base up; the last row is the apical one
    var key = TYPES[t][0], n = nar, base = LH - 26, x0 = n ? 14 : 40, x1 = LW - (n ? 14 : 40), rows = [], y = base, s = n ? .8 : 1;
    function add(h, w, sh, nuc) { var r = rowCells(rows.length, y, h * s, w * s, x0, x1, sh, 7 + rows.length * 13 + t * 31, nuc); rows.push(r); y -= h * s; }
    if (key === 'simple-squamous') add(24, 120, .3, 'flat');
    if (key === 'simple-cuboidal') add(60, 60, .2, 'round');
    if (key === 'simple-columnar') add(150, 46, .3, 'oval');
    if (key === 'strat-squamous') { add(28, 32, .1, 'round'); add(26, 42, .6, 'round'); add(22, 54, .2, 'oval-h'); add(16, 76, .7, 'flat'); add(12, 104, .3, 'flat'); }
    if (key === 'strat-cuboidal') { add(52, 54, .1, 'round'); add(52, 54, .6, 'round'); }
    if (key === 'strat-columnar') { add(36, 40, .1, 'round'); add(112, 44, .55, 'oval'); }
    if (key === 'pseudo-columnar') rows.push({ pseudo: true, h: 150 * s, base: base });
    return { rows: rows, base: base, x0: x0, x1: x1, top: y, s: s };
  }
  function cell(c, apical) {
    var r = Math.min(7, c.h * .3, c.w * .2);
    rr(ctx, c.x + .8, c.y + .8, c.w - 1.6, c.h - 1.6, r); ctx.fillStyle = FILL; ctx.fill(); ctx.lineWidth = 1.6; ctx.strokeStyle = EDGE; ctx.stroke();
    var cx = c.x + c.w / 2, cy = c.y + c.h / 2, rx, ry;
    if (c.nuc === 'flat') { rx = c.w * .2; ry = Math.max(2.6, c.h * .18); }
    else if (c.nuc === 'round') { rx = ry = Math.min(c.w, c.h) * .22; cx += (c.j - .5) * c.w * .12; }
    else if (c.nuc === 'oval-h') { rx = c.w * .2; ry = c.h * .26; }
    else { rx = c.w * .2; ry = Math.min(c.h * .12, rx * 1.8); cy = c.y + c.h * .68 + (c.j - .5) * c.h * .08; }
    ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, 6.283); ctx.fillStyle = NUC; ctx.fill(); ctx.lineWidth = 1.2; ctx.strokeStyle = NUCE; ctx.stroke();
  }
  function pseudo(G, p) {   // tall cells reaching the apex alternating with short ones that stop below it; every one on the base
    var R = rnd(99), x = G.x0 - 20, h = 150 * G.s, b = G.base, tall = [], shortC = [];
    while (x < G.x1 + 20) { var w = (40 + R() * 10) * G.s; tall.push([x, w, R()]); shortC.push([x + w, (66 + R() * 14) * G.s, R()]); x += w; }
    ctx.save(); ctx.translate(0, b); ctx.scale(1, p); ctx.translate(0, -b);
    tall.forEach(function (c) { var x0 = c[0], w = c[1], nb = 9 * G.s;
      ctx.beginPath(); ctx.moveTo(x0 + 2, b - h + 4); ctx.quadraticCurveTo(x0 + w / 2, b - h - 3, x0 + w - 2, b - h + 4); ctx.lineTo(x0 + w - 2, b - h * .42); ctx.lineTo(x0 + w - nb, b); ctx.lineTo(x0 + nb, b); ctx.lineTo(x0 + 2, b - h * .42); ctx.closePath();
      ctx.fillStyle = FILL; ctx.fill(); ctx.lineWidth = 1.6; ctx.strokeStyle = EDGE; ctx.stroke();
      ctx.beginPath(); ctx.ellipse(x0 + w / 2, b - h * (.5 + c[2] * .25), 7 * G.s, 13 * G.s, 0, 0, 6.283); ctx.fillStyle = NUC; ctx.fill(); ctx.strokeStyle = NUCE; ctx.lineWidth = 1.2; ctx.stroke(); });
    shortC.forEach(function (c) { var xm = c[0], hh = c[1], hw = 12 * G.s;
      ctx.beginPath(); ctx.moveTo(xm - hw, b); ctx.quadraticCurveTo(xm - hw * .7, b - hh * .6, xm, b - hh); ctx.quadraticCurveTo(xm + hw * .7, b - hh * .6, xm + hw, b); ctx.closePath();
      ctx.fillStyle = '#fbd7ad'; ctx.fill(); ctx.lineWidth = 1.6; ctx.strokeStyle = EDGE; ctx.stroke();
      ctx.beginPath(); ctx.ellipse(xm, b - hh * .38, 6 * G.s, 9 * G.s, 0, 0, 6.283); ctx.fillStyle = NUC; ctx.fill(); ctx.strokeStyle = NUCE; ctx.lineWidth = 1.2; ctx.stroke(); });
    ctx.restore();
    var ca = seg(p, .8, 1); if (ca > 0) { ctx.save(); ctx.globalAlpha = ca; ctx.strokeStyle = '#e2b47c'; ctx.lineWidth = 1.4; ctx.lineCap = 'round';
      tall.forEach(function (c) { for (var i = 1; i < 6; i++) { var cxx = c[0] + c[1] * i / 6, yy = b - h + 1; ctx.beginPath(); ctx.moveTo(cxx, yy); ctx.bezierCurveTo(cxx - 3, yy - 6, cxx + 3, yy - 11, cxx + 1, yy - 17 * G.s); ctx.stroke(); } });
      ctx.restore(); }
  }
  function tissue(t, prog, alpha) {
    var G = layout(t); ctx.save(); ctx.globalAlpha = alpha;
    ctx.beginPath(); ctx.rect(G.x0, 0, G.x1 - G.x0, LH); ctx.clip();
    if (G.rows[0].pseudo) pseudo(G, prog);
    else G.rows.forEach(function (r, i) { var n = G.rows.length, p = reduce ? 1 : seg(prog, i / (n + 1) * .9, i / (n + 1) * .9 + .45); if (p <= 0) return;
      ctx.save(); ctx.translate(0, r.base); ctx.scale(1, p); ctx.translate(0, -r.base); r.cells.forEach(function (c) { cell(c, i === n - 1); }); ctx.restore(); });
    ctx.restore();
    ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = '#b98a5e'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(G.x0, G.base); ctx.lineTo(G.x1, G.base); ctx.stroke(); ctx.restore();
    return G;
  }
  function draw() {
    var w = cv.clientWidth || 600; nar = w < 540; LW = nar ? 380 : 720; LH = nar ? 330 : 310; cv.style.aspectRatio = LW + ' / ' + LH;
    var dpr = Math.min(window.devicePixelRatio || 1, 2.5), pw = Math.round(w * dpr), ph = Math.round(w * LH / LW * dpr);
    if (cv.width !== pw || cv.height !== ph) { cv.width = pw; cv.height = ph; } ctx.setTransform(pw / LW, 0, 0, pw / LW, 0, 0); ctx.clearRect(0, 0, LW, LH);
    var tt = reduce ? 1 : cl((performance.now() - t0) / 1100, 0, 1);
    if (prev >= 0 && tt < .3) tissue(prev, 1, 1 - seg(tt, 0, .25));
    var G = tissue(cur, seg(tt, .15, 1), 1), T = TYPES[cur], fs = nar ? 14 : 15, aa = seg(tt, .55, 1);
    function heading(T, a) { if (a <= 0) return;
      text(ctx, T[1], G.x0, nar ? 24 : 28, { size: nar ? 20 : 24, weight: 900, color: '#003366', a: a });
      var desc = (T[2] === 'simple' ? 'one layer' : T[2] === 'strat' ? 'more than one layer' : 'one layer that looks like several') + ' · ' + (T[3] === 'squamous' ? 'flat' : T[3] === 'cuboidal' ? 'cube-shaped' : 'tall') + ' apical cells';
      text(ctx, desc, G.x0, nar ? 50 : 56, { size: fs, weight: 700, color: '#5b6474', a: a }); }
    if (prev >= 0) heading(TYPES[prev], 1 - seg(tt, 0, .28));
    heading(T, prev >= 0 ? seg(tt, .2, .5) : 1);
    // the apical surface, and the row that names the tissue (the previous tissue's marks fade with it)
    function marks(G, aa) { if (aa <= 0) return;
      var topY = G.rows[0].pseudo ? G.base - G.rows[0].h : G.top;
      if (!G.rows[0].pseudo) { var ar = G.rows[G.rows.length - 1]; ctx.save(); ctx.globalAlpha = aa; ctx.beginPath(); ctx.rect(G.x0, 0, G.x1 - G.x0, LH); ctx.clip();
        ctx.strokeStyle = '#003366'; ctx.lineWidth = 2.6; ar.cells.forEach(function (c) { rr(ctx, c.x + .8, c.y + .8, c.w - 1.6, c.h - 1.6, Math.min(7, c.h * .3, c.w * .2)); ctx.stroke(); }); ctx.restore(); }
      var ax = G.x1 - (nar ? 4 : 10), ay = topY - (G.rows[0].pseudo ? 30 : 14);
      arrow(ctx, ax, ay - 16, ax, ay - 2, { color: '#003366', w: 2.2, head: 8, a: aa });
      text(ctx, 'apical surface', ax - 8, ay - 12, { size: fs - 1, weight: 800, color: '#003366', align: 'right', a: aa });
      if (G.rows[0].pseudo) text(ctx, 'every cell rests on the base', (G.x0 + G.x1) / 2, G.base + 14, { size: fs - 1, weight: 800, color: '#003366', align: 'center', a: aa }); }
    if (prev >= 0) marks(layout(prev), 1 - seg(tt, 0, .25));
    marks(G, aa);
    if (!reduce && tt < 1) raf = requestAnimationFrame(draw); else raf = 0;
  }
  function show(i, user) {
    if (user && touring) stopTour();
    if (i === cur && started) return;
    prev = started ? cur : -1; cur = i; started = true; t0 = performance.now();
    var T = TYPES[i];
    lb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.l === T[2] ? 'true' : 'false'); });
    sb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.s === T[3] ? 'true' : 'false'); b.disabled = T[2] === 'pseudo' && b.dataset.s !== 'columnar'; });
    for (var j = 0; j < caps.length; j++) caps[j].classList.toggle('on', j === i);
    nEl.textContent = (i + 1) + ' of 7';
    if (!raf) raf = requestAnimationFrame(draw);
  }
  function find(l, s) { for (var i = 0; i < TYPES.length; i++) if (TYPES[i][2] === l && TYPES[i][3] === s) return i; return -1; }
  lb.forEach(function (b) { b.addEventListener('click', function () { var l = b.dataset.l, s = l === 'pseudo' ? 'columnar' : TYPES[cur][3]; show(find(l, s), true); }); });
  sb.forEach(function (b) { b.addEventListener('click', function () { if (b.disabled) return; show(find(TYPES[cur][2], b.dataset.s), true); }); });
  var PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>', STOP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7h10v10H7z"/></svg>';
  function stopTour() { touring = false; clearTimeout(tourT); tourB.innerHTML = PLAY + 'Tour all seven'; }
  function step() { if (!touring) return; if (cur >= TYPES.length - 1) { stopTour(); return; } show(cur + 1); tourT = setTimeout(step, 3600); }
  function startTour() { touring = true; tourB.innerHTML = STOP + 'Stop tour'; if (cur === TYPES.length - 1 || !started) { started = true; prev = -1; cur = -1; show(0); } else show(cur + 1); tourT = setTimeout(step, 3600); }
  tourB.addEventListener('click', function () { if (touring) stopTour(); else startTour(); });
  stopTour();
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; if (seen && !started && !reduce) startTour(); }, { threshold: .35 }).observe(root);
  window.addEventListener('resize', function () { if (!raf) draw(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (!raf) draw(); });
  show(0); started = !reduce ? false : true; if (reduce) draw();
  root.p271ep = { show: show, stopTour: stopTour, n: TYPES.length };
"""


def epithelia(img):
    for t in EP_TYPES:
        check_caption(t[4])
    caps = "".join('<div class="p271ep-cap%s"><b>%s</b>%s</div>' % (" on" if i == 0 else "", HT.escape(t[1]), HT.escape(t[4])) for i, t in enumerate(EP_TYPES))
    data = json.dumps([[t[0], t[1], t[2], t[3]] for t in EP_TYPES])
    ctl = ('<div class="p271ep-ctl"><span class="p271ep-lab">Layers</span><div class="p271ep-grp" role="group" aria-label="Number of cell layers">'
           '<button type="button" data-l="simple">Simple</button><button type="button" data-l="strat">Stratified</button>'
           '<button type="button" data-l="pseudo">Pseudo&shy;stratified</button></div>'
           '<span class="p271ep-lab">Apical cells</span><div class="p271ep-grp" role="group" aria-label="Shape of the apical cells">'
           '<button type="button" data-s="squamous">Squamous</button><button type="button" data-s="cuboidal">Cuboidal</button>'
           '<button type="button" data-s="columnar">Columnar</button></div></div>')
    return ('<div class="p271ep" id="p271ep">\n<div class="p271ep-title">Build an Epithelium: Layers × Cell Shape</div>\n%s\n'
            '<div class="p271ep-stage"><canvas width="720" height="310" role="img" aria-label="Epithelial tissue drawn from the base up, '
            'named by its number of layers and the shape of its apical cells." style="aspect-ratio:720 / 310"></canvas><noscript>%s</noscript></div>\n'
            '<div class="p271ep-caps" aria-live="polite">%s</div>\n'
            '<div class="p271ep-bar"><button type="button" class="p271ep-tour"></button><span class="p271ep-n" aria-hidden="true"></span></div>\n'
            '<script type="application/json" class="p271ep-data">%s</script>\n<style>%s</style>\n<script>\n(function () {\n%s\n%s\n})();\n</script>\n</div>'
            % (ctl, img.strip(), caps, data, EP_CSS, DRAW, EP_JS))


# ====================================================================== 4. skin layers
SKIN_PARTS = [
    ("Hypodermis", 1.4, 3.4, "Build from the deepest layer up. The hypodermis is mostly fat cells; it anchors the skin to what lies beneath but is not part of the skin."),
    ("Reticular dermis", 1.4, 3.4, "The reticular dermis is the deep, thick part of the dermis: tough connective tissue threaded with the blood vessels the epidermis lacks."),
    ("Papillary dermis", 1.4, 3.6, "The papillary dermis rises into dermal papillae, bumps that interlock with the epidermis and bring small blood vessels close beneath it."),
    ("Stratum basale", 1.2, 3.4, "The epidermis starts with the stratum basale, a single row of cells resting on the papillae. Its cells divide to supply every layer above."),
    ("Stratum spinosum", 1.2, 3.0, "Above it, the stratum spinosum is several cells thick, made of cells pushed up from the basale."),
    ("Stratum granulosum", 1.2, 3.0, "In the stratum granulosum the cells flatten and fill with granules as they begin to die."),
    ("Stratum corneum", 1.2, 3.6, "The stratum corneum is layer upon layer of flat, dead cells. Thin skin, which covers most of the body, stops here: four layers."),
    ("Hair and glands", 1.8, 4.2, "Hair follicles, oil glands and sweat glands grow down from the epidermis into the dermis. The hair shaft shows above the surface; the root lies below."),
    ("Thick skin", 1.8, 4.4, "Palms, soles and fingertips have thick skin: a clear stratum lucidum and a much thicker corneum make five layers, and no hair grows there."),
]

SKIN_JS = r"""
  var FIG = { draw: function (ctx, S, k, f, L) {
    var n = L.nar, W = L.W, H = L.H;
    var bx0 = n ? 100 : 196, bx1 = n ? 268 : 506, yB = H - 18, fs = n ? 13 : 15;
    var tH = n ? 66 : 74, tR = n ? 92 : 104, tP = n ? 34 : 38, amp = n ? 10 : 13;
    var thick = S(8), basal = (n ? 9 : 10), spin = (n ? 22 : 26), gran = (n ? 9 : 10), luc = (n ? 8 : 9) * thick, corn = (n ? 13 : 15) + (n ? 16 : 20) * thick;
    var yH = yB - tH, yR = yH - tR, yPbase = yR - tP;          // tops of hypodermis and reticular; mid-line of the papillae
    function pap(x) { var u = (x - bx0) / (bx1 - bx0) * (n ? 4 : 6); return yPbase + amp * Math.cos(u * 6.283); }   // papillae crests point up (lower y)
    var epi = basal + spin + gran + luc + corn, surf = yPbase - amp - (epi - amp * .2);
    function bound(c) { return function (x) { var b = pap(x); return b + (surf - b) * c; }; }  // a boundary c of the way from the papillae to the flat surface
    var cum = [0, basal / (epi + amp), (basal + spin) / (epi + amp), (basal + spin + gran) / (epi + amp), (basal + spin + gran + luc) / (epi + amp), 1];
    function region(lo, hi, p) {   // lo/hi: functions of x giving the lower and upper boundary; p: how far the upper one has risen
      ctx.beginPath(); for (var x = bx0; x <= bx1; x += 3) ctx.lineTo(x, lo(x)); ctx.lineTo(bx1, lo(bx1));
      for (x = bx1; x >= bx0; x -= 3) { var y = lo(x) + (hi(x) - lo(x)) * p; ctx.lineTo(x, y); } ctx.lineTo(bx0, lo(bx0) + (hi(bx0) - lo(bx0)) * p); ctx.closePath();
    }
    function flat(y) { return function () { return y; }; }
    function rnd(seed) { var s = seed; return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }
    var s = []; for (var j = 0; j < 9; j++) s.push(S(j));
    // hypodermis: fat cells
    if (s[0] > 0) { region(flat(yB), flat(yH), s[0]); ctx.save(); ctx.clip(); ctx.fillStyle = '#f8dc7c'; ctx.fillRect(bx0, yH - 4, bx1 - bx0, tH + 8);
      var R = rnd(5), rr0 = n ? 11 : 13; for (var yy = yB - rr0 * .7; yy > yH - rr0; yy -= rr0 * 1.6) for (var xx = bx0 + (Math.round(yy) % 2 ? rr0 : 0); xx < bx1 + rr0; xx += rr0 * 1.9) {
        ctx.beginPath(); ctx.ellipse(xx + R() * 3, yy, rr0 * (.85 + R() * .2), rr0 * .75, 0, 0, 6.283); ctx.fillStyle = '#fbe9a8'; ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = '#e0b847'; ctx.stroke(); }
      ctx.restore(); }
    // reticular dermis: fibres and vessels
    if (s[1] > 0) { region(flat(yH), flat(yR), s[1]); ctx.save(); ctx.clip(); ctx.fillStyle = '#eea7a0'; ctx.fillRect(bx0, yR - 4, bx1 - bx0, tR + 8);
      ctx.strokeStyle = 'rgba(190,90,90,.35)'; ctx.lineWidth = 1.6; for (var i = 0; i < 9; i++) { var y0 = yR + 8 + i * tR / 9; ctx.beginPath(); for (var x = bx0; x <= bx1; x += 6) ctx.lineTo(x, y0 + 3 * Math.sin(x / 13 + i)); ctx.stroke(); }
      [['#d32f2f', 0], ['#2f5fd3', 7]].forEach(function (v) { ctx.beginPath(); for (var x = bx0; x <= bx1; x += 4) ctx.lineTo(x, yH - 10 - v[1] + 4 * Math.sin(x / 30 + v[1])); ctx.lineWidth = 4; ctx.strokeStyle = v[0]; ctx.stroke(); });
      ctx.restore(); }
    // papillary dermis, its top wavy
    if (s[2] > 0) { region(flat(yR), pap, s[2]); ctx.save(); ctx.clip(); ctx.fillStyle = '#f6c2bb'; ctx.fillRect(bx0, yPbase - amp - 4, bx1 - bx0, tP + amp * 2 + 8);
      var per = (bx1 - bx0) / (n ? 4 : 6); ctx.strokeStyle = '#d32f2f'; ctx.lineWidth = 2;
      for (var c = 0; c < (n ? 4 : 6) + 1; c++) { var px = bx0 + c * per; ctx.beginPath(); ctx.moveTo(px - 5, yR); ctx.lineTo(px - 4, pap(px) + 7); ctx.arc(px, pap(px) + 7, 4, Math.PI, 0); ctx.lineTo(px + 5, yR); ctx.stroke(); }
      ctx.restore(); }
    // the epidermis, stratum by stratum
    var EP = [['Stratum basale', '#c8506f', 3], ['Stratum spinosum', '#e98aa0', 4], ['Stratum granulosum', '#f0b3c2', 5], ['Stratum lucidum', '#fdf0f3', 8], ['Stratum corneum', '#f5d6dd', 6]];
    var lab = [];
    for (var e = 0; e < 5; e++) {
      var p = EP[e][2] === 8 ? (thick > 0 ? 1 : 0) : s[EP[e][2]]; if (p <= 0) continue; if (e === 3 && luc < .5) continue;
      var lo = bound(cum[e]), hi = bound(cum[e + 1]);
      region(lo, hi, p); ctx.save(); ctx.clip(); ctx.fillStyle = EP[e][1]; ctx.fillRect(bx0, surf - 40, bx1 - bx0, yR - surf + 60);
      var R2 = rnd(11 + e);
      if (e === 0 || e === 1) { var cs = e ? (n ? 9 : 10) : (n ? 6 : 7); for (var x = bx0; x <= bx1; x += cs * 1.9) { for (var q = 0; q < (e ? 3 : 1); q++) { var yy2 = lo(x) + (hi(x) - lo(x)) * (e ? (q + .5) / 3 : .5);
          ctx.beginPath(); ctx.ellipse(x + (q % 2) * cs, yy2, cs, e ? cs * .78 : cs * .9, 0, 0, 6.283); ctx.lineWidth = 1; ctx.strokeStyle = e ? '#c96b82' : '#9c2f4c'; ctx.stroke();
          ctx.beginPath(); ctx.arc(x + (q % 2) * cs, yy2, e ? 2.2 : 2.4, 0, 6.283); ctx.fillStyle = e ? '#a8475f' : '#7a1f37'; ctx.fill(); } } }
      if (e === 2) { for (var x = bx0; x <= bx1; x += 5) { var yy3 = lo(x) + (hi(x) - lo(x)) * (.25 + R2() * .5); ctx.beginPath(); ctx.arc(x, yy3, 1.4, 0, 6.283); ctx.fillStyle = '#7a3a52'; ctx.fill(); } }
      if (e === 4) { ctx.strokeStyle = 'rgba(170,110,125,.55)'; ctx.lineWidth = 1; var nl = Math.max(3, Math.round(corn / 3.6)); for (var i2 = 1; i2 < nl; i2++) { ctx.beginPath(); ctx.moveTo(bx0, lo(bx0) + (hi(bx0) - lo(bx0)) * i2 / nl * p); ctx.lineTo(bx1, lo(bx1) + (hi(bx1) - lo(bx1)) * i2 / nl * p); ctx.stroke(); } }
      ctx.restore();
      var mx = bx1, my = (lo(bx1) + hi(bx1)) / 2; lab.push([EP[e][0], my, e === 3 ? 1 : EP[e][2] === 8 ? 1 : seg(p, .5, 1), e]);
    }
    // accessory structures (part 7), fading from the hair and oil gland in thick skin (part 8)
    var acc = s[7], hairA = acc * (1 - seg(thick, 0, .5)), fx = lerp(bx0, bx1, n ? .38 : .36);
    if (acc > 0) {
      var sweatX = lerp(bx0, bx1, n ? .78 : .74), sy = yH - (n ? 22 : 26);
      ctx.save(); ctx.globalAlpha = seg(acc, 0, .6); ctx.strokeStyle = '#e8c13c'; ctx.lineWidth = n ? 4 : 5; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(sweatX, surf); for (var y = surf; y < sy - 10; y += 3) ctx.lineTo(sweatX + 4 * Math.sin((y - surf) / 6), y); ctx.stroke();
      for (var c2 = 0; c2 < 3; c2++) { ctx.beginPath(); ctx.ellipse(sweatX + (c2 - 1) * 6, sy + (c2 % 2) * 4, n ? 8 : 10, n ? 6 : 7, c2, 0, 6.283); ctx.stroke(); }
      ctx.restore();
      ctx.save(); ctx.globalAlpha = seg(hairA, 0, .6);
      var a = -0.28, fl = (yH + 4) - surf;   // the follicle runs from the surface down into the deep dermis, leaning
      var bx = fx + Math.tan(-a) * fl, by = yH + 4;
      ctx.beginPath(); ctx.moveTo(fx - 9, surf); ctx.lineTo(bx - 10, by - 12); ctx.quadraticCurveTo(bx, by + 10, bx + 10, by - 12); ctx.lineTo(fx + 9, surf); ctx.closePath();
      ctx.fillStyle = '#f3dcc6'; ctx.fill(); ctx.lineWidth = 1.6; ctx.strokeStyle = '#b07a5a'; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(bx, by - 8); ctx.lineTo(fx, surf); var tipx = fx - (n ? 26 : 34), tipy = surf - (n ? 46 : 58); ctx.quadraticCurveTo(fx - 6, surf - 30, tipx, tipy);
      ctx.lineWidth = n ? 4 : 5; ctx.strokeStyle = '#3b2216'; ctx.stroke();
      ctx.beginPath(); ctx.arc(bx, by - 6, 7, 0, 6.283); ctx.fillStyle = '#c98a6a'; ctx.fill();
      var gx = lerp(fx, bx, .38) + 14, gy = lerp(surf, by, .38);
      for (var l2 = 0; l2 < 3; l2++) { ctx.beginPath(); ctx.arc(gx + 6 + l2 * 7, gy - 4 + (l2 % 2) * 9, n ? 6 : 7, 0, 6.283); ctx.fillStyle = '#f2d46b'; ctx.fill(); ctx.lineWidth = 1.2; ctx.strokeStyle = '#c9a52c'; ctx.stroke(); }
      ctx.restore();
    }
    // labels: layer braces on the left, strata (or accessory structures) on the right
    var LX = bx0 - 8, la = function (j) { return seg(s[j], .5, 1); };
    function lbrace(y0, y1, name, a) { if (a <= 0) return; brace(ctx, LX, y0, y1, -1, { a: a, depth: 8, color: '#003366' }); text(ctx, name, LX - 14, (y0 + y1) / 2, { size: fs + (n ? 0 : 1), weight: 900, color: '#003366', align: 'right', a: a }); }
    lbrace(yH + 2, yB - 2, n ? 'Hypo-\ndermis' : 'Hypodermis', la(0));
    lbrace(yPbase + 2, yH - 2, 'Dermis', Math.max(la(1), 0) * (s[2] > 0 ? 1 : 1));
    if (s[3] > 0) lbrace(surf + 2, yPbase - 2, n ? 'Epi-\ndermis' : 'Epidermis', la(3));
    // the dermis's two parts, named under its brace (inside the block the fibres and capillary loops run under the words)
    if (s[2] > 0 && !n) text(ctx, 'papillary', LX - 14, yR - tP / 2, { size: 12, weight: 700, color: '#7a2b2b', align: 'right', a: la(2) * (1 - acc) });
    if (s[1] > 0 && !n) text(ctx, 'reticular', LX - 14, yH - 20, { size: 12, weight: 700, color: '#7a2b2b', align: 'right', a: la(1) * (1 - acc) });
    if (s[6] > 0) { var skA = seg(s[6], .6, 1); text(ctx, 'Skin = epidermis + dermis', n ? 8 : bx0 - 8, n ? 16 : 22, { size: fs, weight: 900, color: '#003366', align: n ? 'left' : 'right', a: skA * (1 - acc * .0) }); }
    var RX = bx1 + 10, strA = 1 - seg(acc, 0, .5) + seg(thick, 0, .5) * (1 - 0);
    strA = (1 - seg(s[7], 0, .4)) + seg(s[8], .35, .75);   // strata names give way to the hair and glands, and return for thick skin
    // strata labels spread so they never touch, each led back to its band
    var ys = lab.map(function (l) { return l[1]; }), gapY = n ? 15 : 17;
    for (var i3 = ys.length - 1; i3 > 0; i3--) if (ys[i3 - 1] - ys[i3] < gapY) ys[i3 - 1] = ys[i3] + gapY;  // lab[0] is the deepest
    for (i3 = 1; i3 < ys.length; i3++) if (ys[i3 - 1] - ys[i3] < gapY) ys[i3] = ys[i3 - 1] - gapY;
    lab.forEach(function (l, i) { var a2 = l[2] * strA * (l[3] === 3 ? seg(thick, .3, 1) : 1); if (a2 <= 0) return; var ty = ys[i];
      ctx.save(); ctx.globalAlpha = a2; ctx.strokeStyle = '#7d8695'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(bx1 - 2, l[1]); ctx.lineTo(RX + 4, ty); ctx.stroke(); ctx.restore();
      var P = EP[l[3]][2], hl = seg(s[P], 0, .3) * (P === 8 ? 1 : 1 - seg(s[P + 1], 0, .3)), nm = n ? l[0].replace('Stratum ', 'S. ') : l[0];   // the stratum being added is bold
      if (hl < 1) text(ctx, nm, RX + 8, ty, { size: n ? 13 : 14, weight: 700, color: '#4a5568', a: a2 * (1 - hl) });
      if (hl > 0) text(ctx, nm, RX + 8, ty, { size: n ? 13 : 14, weight: 900, color: '#003366', a: a2 * hl }); });
    if (k === 7 || k === 8) { var aA = k === 7 ? seg(acc, .5, 1) : 1;
      var items = [['Hair shaft', fx - (n ? 20 : 26), surf - (n ? 36 : 44), hairA], ['Hair root', lerp(fx, fx + Math.tan(.28) * (yH + 4 - surf), .75), lerp(surf, yH, .75), hairA],
        ['Oil gland', lerp(fx, fx + Math.tan(.28) * (yH + 4 - surf), .38) + 34, lerp(surf, yH, .38) - 2, hairA], ['Sweat gland', lerp(bx0, bx1, n ? .78 : .74) + 10, yH - (n ? 22 : 26), seg(acc, 0, .6)]];
      if (k === 8) aA = 1;
      var ry0 = n ? surf - 30 : surf - 40;
      items.forEach(function (it, i) { var a3 = aA * (k === 8 ? (i < 3 ? 1 - seg(thick, 0, .35) : 1) : it[3] > 0 ? 1 : 0); if (a3 <= 0) return; var ty = i === 0 ? ry0 : i === 3 ? it[2] : lerp(surf + 20, yH - 30, (i - 1) / 2);
        if (k === 8 && i === 3) ty = it[2];
        ctx.save(); ctx.globalAlpha = a3; ctx.strokeStyle = '#003366'; ctx.lineWidth = 1.3; ctx.beginPath(); ctx.moveTo(it[1], it[2]); ctx.lineTo(RX + 4, ty); ctx.stroke(); ctx.restore();
        text(ctx, it[0], RX + 8, ty, { size: n ? 13 : 14, weight: 900, color: '#003366', a: a3 }); });
    }
    if (k === 8) text(ctx, 'Thick skin', bx0, surf - (n ? 24 : 30), { size: fs + 2, weight: 900, color: '#c62828', a: seg(thick, .5, 1) });
  } };
"""


def build(src, out):
    t = open(src, encoding="utf-8").read()
    imgs = re.findall(r"<img\b[^>]*>", t, re.S)
    assert len(imgs) == 5, len(imgs)
    def img(name):
        h = [i for i in imgs if name in i]; assert len(h) == 1, name; return h[0]
    a, b = img("01-regional-anatomy-anterior"), img("02-regional-anatomy-posterior")
    pair = re.search(re.escape(a) + r"\s*" + re.escape(b), t).group(0)   # the two sit back to back
    planes = img("03-anatomical-planes")
    items = [
        ("apk2100-regions", pair, regional(a, b), None),
        ("apk2100-planes", planes, film("p271pl", "Cutting the Body Along Its Planes", PLANE_PARTS,
            "A body in the anatomical position is cut by a frontal (coronal) plane, a transverse plane, a midsagittal plane "
            "and a parasagittal plane, and its parts move apart along each cut.", planes, PLANE_JS, W=720, H=420, nW=380, nH=420), None),
        ("apk2100-epithelia", img("04-epithelial-tissue-types"), epithelia(img("04-epithelial-tissue-types")), None),
        ("apk2100-skin", img("05-skin-layers-cross-section"), film("p271sk", "The Skin, Layer by Layer", SKIN_PARTS,
            "A cross-section of skin built from the hypodermis up through the reticular and papillary dermis and the strata "
            "of the epidermis, then hair, oil and sweat glands, then thick skin.", img("05-skin-layers-cross-section"), SKIN_JS,
            W=720, H=420, nW=380, nH=420), None),
    ]
    apply(src, out, items, FIXES)


# mechanical prose fixes only (Ian, 2026-12-10): spelling, a wrong word, a misplaced comma. Meaning unchanged.
FIXES = [
    ("which are the spaces the separate the internal organs", "which are the spaces that separate the internal organs", 1),
    ("Finally, you will llearn about the two major types", "Finally, you will learn about the two major types", 1),
    ("<strong>Ribosomes</strong>, which are involves in protein synthesis.", "<strong>Ribosomes</strong>, which are involved in protein synthesis.", 1),
    ("junctions are gap junction,s tight junctions, and desmosomes.", "junctions are gap junctions, tight junctions, and desmosomes.", 1),
]


if __name__ == "__main__":
    build(*sys.argv[1:3])
