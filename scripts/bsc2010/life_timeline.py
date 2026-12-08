"""BSC2010 Module 6: life's history as a timeline drawn to scale (2026-12-08).

Replaces the chapter's evolution timeline (image 03: gold stars on a navy arrow from Earth's formation 4.5 billion
years ago to the colonization of land 500 million years ago). The printed arrow spaces its stars evenly; this one puts
them where they fall in time, so the reader sees that prokaryotes had the planet to themselves for well over a billion
years and that everything from the Cambrian explosion on sits in the last eighth of the arrow.

A marker runs along the arrow from left to right, and each star appears, labelled the way the figure labels it (the
date above the name, on a leader), as the marker reaches it; the card under the arrow says what happened. After the
colonization of land the arrow zooms in to the last 640 million years, and after the great apes to the last 30
million, because the later dates would otherwise sit on top of each other at the arrow's tip. The arrow is coloured by
the stretch of life it is in (no life yet, prokaryotes only, single-celled eukaryotes, multicellular life, after the
Cambrian explosion), every stretch taken from the prose.

Every date is the chapter's: the figure's seven and the second key-dates list's four (mammals, the primate radiation,
the great apes, the hominids). "Date to know" marks the ten on the two key-dates lists; aerobic respiration is in the
figure but not on a list, which the chapter itself points out. Every date is given in years ago, as the exam asks for
it. The descriptions are original wording.

Replaced 2026-12-08 the same day's 24-hour Earth clock (scripts/bsc2010/earth_clock.py), which Ian rejected: the
module never frames these dates as a day, and clock times are a second number for each event that the exam never uses.
"""
import json

# (years ago, name, description, date to know, the date as the chapter writes it, label above the arrow)
EVENTS = [
    (4.5e9, "Earth forms", "Dust and gas left over from the Sun's formation come together into a planet. For at least half a billion years nothing lives on it.", True, "4.5 billion years ago", False),
    (3.5e9, "First life (fossils)", "The oldest known fossils. Life began somewhere between 3.9 and 3.5 billion years ago; for the exam, life was certainly here by 3.5 billion.", True, "3.5 billion years ago", True),
    (2.2e9, "Aerobic respiration", "Photosynthesis has been adding oxygen to the air, and cells evolve a way to use it: aerobic respiration.", False, "2.2 billion years ago", True),
    (2.1e9, "First eukaryotes", "Single-celled eukaryotes appear. Since life began, about 1.4 billion years earlier, prokaryotes had been the only living things.", True, "2.1 billion years ago", False),
    (1.2e9, "Multicellular eukaryotes", "Eukaryotes built of many cells appear. Multicellularity evolves more than once, leading to algae, plants, fungi and animals.", True, "1.2 billion years ago", True),
    (530e6, "Cambrian explosion", "Most major groups of complex animals appear in the most extreme adaptive radiation known. What caused it is still not understood.", True, "535 to 525 million years ago", False),
    (500e6, "Colonization of land", "Fungi, plants and animals begin to move from the water onto land.", True, "500 million years ago", True),
    (175e6, "Mammals", "Mammals arise: hair or fur, mammary glands, specialized teeth and three tiny ear bones.", True, "175 million years ago", False),
    (65e6, "Primates radiate", "After the mass extinction that ended the dinosaurs, primates spread into many new species.", True, "65 million years ago", True),
    (25e6, "Great apes", "The great apes (hominoids) arise within the primates.", True, "25 million years ago", False),
    (5e6, "Hominids", "Hominids split from the other great apes. This date is still debated.", True, "5 million years ago", True),
]
# the stretches the arrow is coloured by: (from years ago, to years ago, name, colour)
ERAS = [
    (4.5e9, 3.5e9, "No life yet", "#a0663f"),
    (3.5e9, 2.1e9, "Prokaryotes only", "#22b3a1"),
    (2.1e9, 1.2e9, "Single-celled eukaryotes", "#4b8ee6"),
    (1.2e9, 530e6, "Multicellular life", "#9a6ae0"),
    (530e6, 0, "After the Cambrian explosion", "#f2a33a"),
]
END = "The present. Every date on the arrow is given in years ago, which is how the exam asks for it."
for e in EVENTS:
    assert len(e[2]) <= 200, e

CSS = r"""<style id="lt-css">
.lt { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; max-width:1000px; margin:18px auto; padding:12px 14px 14px;
  background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.lt * { box-sizing:border-box; }
.lt .lt-title { font-weight:800; font-size:1.02rem; margin:0 0 4px; }
.lt canvas { display:block; width:100%; height:330px; cursor:pointer; }
.lt .lt-under { display:grid; grid-template-columns:minmax(0, 1.3fr) minmax(0, 1fr); gap:14px; align-items:start; margin-top:6px; }
.lt .lt-card { border:1px solid #e6ddc8; background:#fffaf0; border-radius:10px; padding:10px 12px; min-height:6.6em; }
.lt .lt-when { font-size:.82rem; font-weight:800; color:#14213d; letter-spacing:.02em; }
.lt .lt-name { font-size:1.12rem; font-weight:900; margin:2px 0 4px; color:#c0262d; }
.lt .lt-star { display:inline-block; font-size:.72rem; font-weight:800; color:#7a4f00; background:#ffe1a1; border-radius:999px; padding:1px 8px; margin-left:6px; vertical-align:2px; }
.lt .lt-text { font-size:.95rem; line-height:1.42; margin:0; }
.lt .lt-key { display:flex; flex-wrap:wrap; gap:4px 12px; margin:10px 0 0; font-size:.8rem; font-weight:700; }
.lt .lt-key i { display:inline-block; width:12px; height:12px; border-radius:3px; vertical-align:-1px; margin-right:5px; }
.lt button.lt-b { font:inherit; font-size:.9rem; font-weight:700; min-height:40px; padding:6px 14px; border-radius:8px; cursor:pointer; white-space:nowrap;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; -webkit-tap-highlight-color:transparent; }
.lt button.lt-b:focus { outline:none; }
.lt button.lt-b:focus-visible, .lt input:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.lt button.lt-b:disabled { opacity:.45; cursor:default; }
.lt .lt-ctl { display:flex; flex-wrap:wrap; align-items:center; gap:6px 8px; }
.lt .lt-ctl .pri { background:#1f4e8c; border-color:#1f4e8c; color:#fff; min-width:6.2em; }
.lt .lt-ctl input { flex:1 1 100%; min-width:120px; height:40px; margin:0; accent-color:#1f4e8c; }
@media (max-width:640px) {
  .lt { padding:10px 10px 12px; }
  .lt canvas { height:320px; }
  .lt .lt-under { grid-template-columns:1fr; gap:8px; }
  .lt .lt-ctl { order:-1; }
  .lt button.lt-b { min-height:44px; flex:1; }
  .lt .lt-ctl input { height:44px; }
}
</style>"""

JS = r"""<script id="lt-js">
(function () {
  var root = document.getElementById('lt'); if (!root) return;
  var D = JSON.parse(root.querySelector('.lt-data').textContent), EV = D.ev, ERA = D.era;
  var cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
  var playB = root.querySelector('.lt-play'), prevB = root.querySelector('.lt-prev'), nextB = root.querySelector('.lt-next'), seek = root.querySelector('.lt-ctl input');
  var whenEl = root.querySelector('.lt-when'), nameEl = root.querySelector('.lt-name'), textEl = root.querySelector('.lt-text');
  var START = 4.6e9, FONT = '"Red Hat Display", system-ui, sans-serif';
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ss(a, b, x) { var t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }

  // ---------- the playback script: run left to right, hold on each event, zoom twice ----------
  var KF = [[0, START, START]], g = 0, cur = START, win = START, HOLD = 1.7, ZOOM = 2.4;
  function run(to, secs) {
    var rate = (cur - to) / secs;
    EV.forEach(function (e) { if (e[0] <= cur + 1 && e[0] > to && e.g == null) { g += (cur - e[0]) / rate; cur = e[0]; KF.push([g, cur, win]); e.g = g; g += HOLD; KF.push([g, cur, win]); } });
    g += (cur - to) / rate; cur = to; KF.push([g, cur, win]);
  }
  function zoom(to) { g += ZOOM; win = to; KF.push([g, cur, win]); }
  run(4.2e8, 17); zoom(6.4e8); run(2.2e7, 7); zoom(3e7); run(0, 5); g += HOLD; KF.push([g, 0, win]);
  var TOT = g;
  function at(gg) {                    // the marker (years ago) and the window shown (years) at playback time gg
    for (var j = 1; j < KF.length; j++) if (gg <= KF[j][0]) {
      var a = KF[j - 1], b = KF[j], u = b[0] > a[0] ? (gg - a[0]) / (b[0] - a[0]) : 1;
      if (a[2] !== b[2]) u = ss(0, 1, u);
      return { a: a[1] + (b[1] - a[1]) * u, w: Math.exp(Math.log(a[2]) + (Math.log(b[2]) - Math.log(a[2])) * u), zooming: a[2] !== b[2] };
    }
    return { a: 0, w: win, zooming: false };
  }
  function fmt(a, short) {
    if (a <= 0) return 'Now';
    if (a >= 1e9) return (Math.round(a / 1e7) / 100).toString() + (short ? ' BYA' : ' billion years ago');
    return (a >= 1e8 ? Math.round(a / 1e6) : Math.round(a / 1e5) / 10).toLocaleString('en-US') + (short ? ' MYA' : ' million years ago');
  }
  function curEvent(a) { var c = -1; EV.forEach(function (e, j) { if (e[0] >= a - 1) c = j; }); return c; }

  // ---------- drawing ----------
  var pg = 0, playing = false, started = false, last = 0, raf = 0, seen = true, clock = 0;
  function star(x, y, r, fill, stroke) {
    ctx.beginPath(); for (var j = 0; j < 10; j++) { var t = -Math.PI / 2 + j * Math.PI / 5, rr = j % 2 ? r * .45 : r; ctx.lineTo(x + rr * Math.cos(t), y + rr * Math.sin(t)); }
    ctx.closePath(); ctx.fillStyle = fill; ctx.fill(); if (stroke) { ctx.lineWidth = 1.2; ctx.strokeStyle = stroke; ctx.stroke(); }
  }
  function wrap(txt, maxW) {          // at most two lines
    var ws = txt.split(' '), lines = [''];
    ws.forEach(function (w) { var t = lines[lines.length - 1] ? lines[lines.length - 1] + ' ' + w : w;
      if (ctx.measureText(t).width > maxW && lines[lines.length - 1]) lines.push(w); else lines[lines.length - 1] = t; });
    return lines;
  }
  function draw() {
    var dpr = Math.max(1, window.devicePixelRatio || 1), W = cv.clientWidth || 900, H = cv.clientHeight || 330;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
    var small = W < 600, st = at(pg), A = st.a, Wn = st.w, X0 = small ? 18 : 34, X1 = W - (small ? 26 : 40), Y = Math.round(H * (small ? .5 : .5));
    var ci = curEvent(A), fs = small ? 12 : 14, lab = small ? 104 : 138;
    function X(a) { return X0 + (1 - a / Wn) * (X1 - X0); }
    // where we are and how much of history is showing
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    ctx.font = '700 ' + (small ? 11 : 12) + 'px ' + FONT; ctx.fillStyle = '#5b6474';
    ctx.fillText(st.zooming ? 'Zooming in…' : Wn > 1e9 ? 'ALL OF EARTH\'S HISTORY' : 'THE LAST ' + fmt(Wn).replace(' years ago', '').toUpperCase() + ' YEARS', X0, 16);
    ctx.textAlign = small ? 'left' : 'right'; ctx.font = '900 ' + (small ? 15 : 19) + 'px ' + FONT; ctx.fillStyle = '#14213d';
    ctx.fillText(fmt(A), small ? X0 : W - 6, small ? 36 : 20);
    // the arrow: coloured by stretch, faint ahead of the marker
    var xm = X(A);
    ERA.forEach(function (e) {
      var a = Math.max(X0, X(e[0])), b = X(e[1]); if (b <= X0) return;
      ctx.globalAlpha = .18; ctx.fillStyle = e[3]; ctx.fillRect(a, Y - 4, b - a, 8);
      if (xm > a) { ctx.globalAlpha = 1; ctx.fillRect(a, Y - 4, Math.min(b, xm) - a, 8); }
      ctx.globalAlpha = 1;
    });
    if (Wn < START - 1) {                              // history off to the left
      var gr = ctx.createLinearGradient(0, 0, X0 + 26, 0); gr.addColorStop(0, '#fff'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = gr; ctx.fillRect(0, Y - 6, X0 + 26, 12);
      ctx.textAlign = 'left'; ctx.font = '700 11px ' + FONT; ctx.fillStyle = '#8b93a1'; ctx.fillText('◀ earlier', 2, Y + 20);
    }
    ctx.beginPath(); ctx.moveTo(X1 + 4, Y - 11); ctx.lineTo(X1 + 20, Y); ctx.lineTo(X1 + 4, Y + 11);
    ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = '#14213d'; ctx.stroke();
    ctx.beginPath(); ctx.moveTo(X1 - 2, Y); ctx.lineTo(X1 + 16, Y); ctx.lineWidth = 8; ctx.lineCap = 'butt'; ctx.stroke();
    // the scale along the bottom, for whatever window is showing
    ctx.textAlign = 'center'; ctx.font = '700 ' + (small ? 10.5 : 11.5) + 'px ' + FONT;
    (small ? [1e9, 2e8, 1e7, 1e6] : [1e9, 1e8, 1e7, 1e6]).forEach(function (u) {
      var sp = u / Wn * (X1 - X0), ta = ss(5, 12, sp), la = ss(small ? 50 : 52, small ? 66 : 80, sp) * (1 - ss(small ? 260 : 420, small ? 420 : 700, sp));
      if (ta <= .01) return;
      for (var n = Math.floor(Wn / u + 1e-9); n >= 0; n--) {
        var a = n * u, x = X(a); if (x < X0 - .5) continue;
        ctx.globalAlpha = ta * .6; ctx.fillStyle = '#9aa3b2'; ctx.fillRect(x - .5, H - 30, 1, 6);
        if (la > .01 && n > 0 && x < X1 - 30) { ctx.globalAlpha = la; ctx.fillStyle = '#6b7383'; ctx.fillText(fmt(a, true), cl(x, X0 + 14, X1), H - 10); }
      }
      ctx.globalAlpha = 1;
    });
    ctx.globalAlpha = .6; ctx.fillStyle = '#9aa3b2'; ctx.fillRect(X0, H - 25, X1 - X0, 1); ctx.globalAlpha = 1;
    ctx.fillStyle = '#6b7383'; ctx.fillText('Now', X1, H - 10);
    // the marker
    if (A > 0) { ctx.fillStyle = 'rgba(255,107,74,.16)'; ctx.fillRect(xm - 5, Y - 26, 10, 52); ctx.fillStyle = '#ff6b4a'; ctx.fillRect(xm - 1.5, Y - 24, 3, 48); }
    // the stars: future ones faint and unlabelled; past ones gold, labelled as the figure does where the label has room
    var boxes = [], order = [];
    EV.forEach(function (e, j) { if (X(e[0]) >= X0 - 1) order.push(j); });
    order.sort(function (p, q) { return (q === ci) - (p === ci) || q - p; });
    order.forEach(function (j) {
      var e = EV[j], x = X(e[0]); if (e[0] < A - 1) return;
      var up = e[5], dir = up ? -1 : 1, yTop = up ? Y - 30 - (small ? 74 : 86) : Y + 30;
      ctx.font = '900 ' + fs + 'px ' + FONT; var avail = W - 14 - x, lines = wrap(e[1], avail >= (small ? 70 : 84) ? Math.min(lab, avail) : lab);
      ctx.font = '800 ' + (fs - 1) + 'px ' + FONT; var dw = ctx.measureText(e[4].replace(/ years ago$/, '').replace(' billion', ' BYA').replace(' million', ' MYA')).width;
      ctx.font = '900 ' + fs + 'px ' + FONT;
      var tw = Math.max(dw, Math.max.apply(null, lines.map(function (l) { return ctx.measureText(l).width; })));
      var right = x + 10 + tw > W - 4, bx = right ? x - 10 - tw : x + 10, bh = small ? 74 : 86, box = [bx - 4, yTop - 2, bx + tw + 4, yTop + bh];
      var hit = boxes.some(function (b) { return !(box[2] < b[0] || box[0] > b[2] || box[3] < b[1] || box[1] > b[3]); });
      if (hit) return; boxes.push(box);
      var ly = up ? yTop + (small ? 12 : 14) : yTop + bh - 10 - (lines.length - 1) * (fs + 3) - (fs + 4);
      var fade = j === ci ? ss(0, .5, pg - (e.g || 0)) : 1;
      ctx.globalAlpha = fade;
      ctx.beginPath(); ctx.moveTo(x, Y + dir * 14); ctx.lineTo(x, ly - 4); ctx.lineTo(x + (right ? -6 : 6), ly - 4);
      ctx.lineWidth = 2.2; ctx.lineJoin = 'round'; ctx.strokeStyle = '#14213d'; ctx.stroke();
      ctx.textAlign = right ? 'right' : 'left'; ctx.textBaseline = 'alphabetic';
      ctx.font = '800 ' + (fs - 1) + 'px ' + FONT; ctx.fillStyle = '#14213d';
      ctx.fillText(e[4].replace(/ years ago$/, '').replace(' billion', ' BYA').replace(' million', ' MYA'), right ? x - 10 : x + 10, ly);
      ctx.font = '900 ' + fs + 'px ' + FONT; ctx.fillStyle = '#c0262d';
      lines.forEach(function (l, k) { ctx.fillText(l, right ? x - 10 : x + 10, ly + (fs + 4) + k * (fs + 3)); });
      ctx.globalAlpha = 1;
    });
    EV.forEach(function (e, j) {
      var x = X(e[0]); if (x < X0 - 1) return; var past = e[0] >= A - 1;
      if (j === ci && A > 0) { ctx.beginPath(); ctx.arc(x, Y, 15 + 3 * Math.sin(clock * 4), 0, 6.2832); ctx.fillStyle = 'rgba(255,190,60,.25)'; ctx.fill(); }
      star(x, Y, past ? (small ? 11 : 13) : 6, past ? '#f2b62e' : 'rgba(242,182,46,.35)', past ? '#8a5a12' : null);
    });
  }

  // ---------- the card and the controls ----------
  var shown = null;
  function ui() {
    var st = at(pg), ci = curEvent(st.a), key = pg >= TOT - 1e-6 ? 'end' : ci;
    if (key !== shown) {
      shown = key;
      if (key === 'end') { whenEl.textContent = 'Now'; nameEl.textContent = 'The present'; textEl.textContent = D.end; }
      else if (ci < 0) { whenEl.textContent = ''; nameEl.textContent = 'Press Play'; textEl.textContent = 'The marker runs from Earth\'s formation to the present, stopping at each event.'; }
      else { var e = EV[ci]; whenEl.textContent = e[4];
        nameEl.innerHTML = e[1] + (e[3] ? '<span class="lt-star">★ Date to know</span>' : ''); textEl.textContent = e[2]; }
    }
    seek.value = Math.round(pg / TOT * 1000);
    playB.textContent = playing ? 'Pause' : pg >= TOT ? 'Replay' : 'Play';
    prevB.disabled = ci <= 0 && pg - (EV[0].g || 0) < .6; nextB.disabled = pg >= TOT;
  }
  function jumpTo(x) { pg = cl(x, 0, TOT); ui(); draw(); kick(); }
  function frame(now) {
    raf = 0; var dt = Math.min(.05, (now - last) / 1000); last = now;
    if (seen && !reduce) clock += dt;
    if (playing && seen) { pg += dt; if (pg >= TOT) { pg = TOT; playing = false; } ui(); }
    draw();
    if (seen && (playing || !reduce)) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setPlay(v) { playing = v; started = true; ui(); kick(); }
  function toggle() { if (playing) { setPlay(false); return; } if (pg >= TOT) pg = 0; setPlay(true); }
  playB.addEventListener('click', toggle); cv.addEventListener('click', toggle);
  prevB.addEventListener('click', function () {
    var ci = curEvent(at(pg).a), here = ci >= 0 && pg - EV[ci].g > .6 && pg < TOT ? ci : ci - 1;
    if (pg >= TOT) here = EV.length - 1;
    started = true; playing = false; jumpTo(here >= 0 ? EV[here].g + .01 : 0);
  });
  nextB.addEventListener('click', function () {
    var nx = -1; EV.forEach(function (e, j) { if (nx < 0 && e.g > pg + .02) nx = j; });
    started = true; playing = false; jumpTo(nx >= 0 ? EV[nx].g + .01 : TOT);
  });
  seek.addEventListener('input', function () { started = true; playing = false; jumpTo(seek.value / 1000 * TOT); });
  root.setAttribute('data-total', TOT.toFixed(3));
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    seen = es[0].isIntersecting; if (seen && !started && !reduce) setPlay(true); if (seen) kick();
  }, { threshold: .35 }).observe(root);
  else if (!reduce) setPlay(true);
  window.addEventListener('resize', draw);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  if (reduce) { started = true; pg = TOT; }
  ui(); draw(); kick();
})();
</script>"""


def widget(img):
    data = {"ev": [list(e) for e in EVENTS], "era": [list(e) for e in ERAS], "end": END}
    key = "".join(f'<span><i style="background:{c}"></i>{n}</span>' for _, _, n, c in ERAS)
    return (f'<div class="lt" id="lt">\n<p class="lt-title">From Life\'s Origins to Today, Drawn to Scale</p>\n'
            f'<canvas role="img" aria-label="A timeline drawn to scale from Earth\'s formation 4.5 billion years ago to the '
            f'present, with a star at each major event in the history of life."></canvas>'
            f'<noscript>{img.strip()}</noscript>\n'
            f'<div class="lt-under"><div><div class="lt-card" aria-live="polite"><div class="lt-when"></div><div class="lt-name"></div><p class="lt-text"></p></div>\n'
            f'<div class="lt-key">{key}</div></div>\n'
            f'<div class="lt-ctl"><button type="button" class="lt-b lt-play pri">Play</button>'
            f'<button type="button" class="lt-b lt-prev">&#9664; Prev</button><button type="button" class="lt-b lt-next">Next &#9654;</button>'
            f'<input type="range" min="0" max="1000" step="1" value="0" aria-label="Position on the timeline"></div></div>\n'
            f'<script type="application/json" class="lt-data">{json.dumps(data)}</script>\n'
            f'{CSS}\n{JS}\n</div>')
