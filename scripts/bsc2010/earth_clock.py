"""BSC2010 Module 6: Earth's history as one 24-hour day (2026-12-08).

Replaces the chapter's evolution timeline (image 03, stars on an arrow from 4.5 billion years ago to the colonization
of land). Earth forms at midnight and the present is the next midnight, so one hour stands for 187.5 million years,
one minute for 3.125 million and one second for about 52,000. The hand sweeps the day; a ring behind it fills in the
colour of each stretch of life (no life yet, prokaryotes only, single-celled eukaryotes, multicellular life, after the
Cambrian explosion), and the clock pauses on each event to say what happened.

Everything after the dinosaurs is squeezed into the last hour, so at 23:00 the dial zooms in until the whole face is
the last hour, and at 23:59 again until it is the last minute: hominids, Homo erectus, Homo sapiens and farming all
arrive in that minute. The ticks and numerals are drawn from the window being shown, so the zoom is continuous.

Every date is from the chapter: the 03 figure's seven, the 01 figure's asteroid strikes and carbon fixation, the
prose's oxygen rise, tetrapods, Homo erectus, Homo sapiens and farming, and the two key-dates lists (the stars mark
those ten). The clock times are arithmetic on those dates. The descriptions are original wording.
"""
import json

# (years ago, clock name, description, star = a date on one of the chapter's key-dates lists, the date as written)
EVENTS = [
    (4.5e9, "Earth forms", "Dust left over from the Sun's formation gathers into a planet, and the clock starts at midnight.", True, "4.5 billion years ago"),
    (3.9e9, "Asteroid strikes", "Heavy impacts boil Earth's water. Anything alive at this point would have been wiped out.", False, "3.9 billion years ago"),
    (3.7e9, "Carbon fixation", "Isotope data hint that living things were already fixing carbon, though this date is rough.", False, "3.7 billion years ago"),
    (3.5e9, "Oldest fossils", "The oldest known fossils. Life began somewhere between 3.9 and 3.5 billion years ago, about a billion years after Earth formed.", True, "3.5 billion years ago"),
    (2.7e9, "Oxygen builds up", "Photosynthetic prokaryotes have been releasing oxygen, and it starts to build up in the atmosphere.", False, "2.7 billion years ago"),
    (2.2e9, "Aerobic respiration", "With oxygen in the air, cells evolve aerobic respiration.", False, "2.2 billion years ago"),
    (2.1e9, "First eukaryotes", "Single-celled eukaryotes appear. Until now, well past noon, prokaryotes were the only life on Earth.", True, "2.1 billion years ago"),
    (1.2e9, "Multicellular eukaryotes", "Eukaryotes built of many cells appear. Multicellularity evolves more than once.", True, "1.2 billion years ago"),
    (530e6, "Cambrian explosion", "Most major animal groups appear within about 25 million years, which is eight minutes on this clock.", True, "535 to 525 million years ago"),
    (500e6, "Life moves onto land", "Fungi, plants and animals begin to colonize land.", True, "500 million years ago"),
    (365e6, "Tetrapods", "Four-limbed animals evolve from lobe-finned fishes.", False, "365 million years ago"),
    (175e6, "Mammals", "Mammals arise. The day has less than an hour left, so the dial zooms in on the last hour.", True, "175 million years ago"),
    (65e6, "Primates radiate", "After the mass extinction that ended the dinosaurs, primates spread into many new forms.", True, "65 million years ago"),
    (25e6, "Great apes", "The great apes (hominoids) arise, eight minutes before midnight.", True, "25 million years ago"),
    (5e6, "Hominids", "Hominids split from the other great apes, about a minute and a half before midnight.", True, "5 million years ago"),
    (2e6, "Homo erectus", "Homo erectus evolves in Africa, 38 seconds before midnight.", False, "2 million years ago"),
    (2e5, "Homo sapiens", "Modern humans appear in East Africa, less than four seconds before midnight.", False, "200,000 years ago"),
    (1e4, "Farming", "People begin farming, a fifth of a second before midnight.", False, "10,000 years ago"),
]
# the stretches the ring is coloured by: (from years ago, to years ago, name, colour)
ERAS = [
    (4.5e9, 3.5e9, "No life yet", "#a0663f"),
    (3.5e9, 2.1e9, "Prokaryotes only", "#22b3a1"),
    (2.1e9, 1.2e9, "Single-celled eukaryotes", "#4b8ee6"),
    (1.2e9, 530e6, "Multicellular life", "#9a6ae0"),
    (530e6, 0, "After the Cambrian explosion", "#f2a33a"),
]
END = "Midnight: the present. Everything humans have done fits in the last few seconds of Earth's day."
for e in EVENTS:
    assert len(e[2]) <= 200, e

CSS = r"""<style id="ec-css">
.ec { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; max-width:900px; margin:18px auto; padding:12px 14px 14px;
  background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.ec * { box-sizing:border-box; }
.ec .ec-title { font-weight:800; font-size:1.02rem; margin:0 0 8px; }
.ec .ec-grid { display:grid; grid-template-columns:minmax(0, 1.05fr) minmax(0, 1fr); gap:14px; align-items:start; }
.ec canvas { display:block; width:100%; height:auto; aspect-ratio:1 / 1; max-width:470px; margin:0 auto; cursor:pointer; }
.ec .ec-card { border:1px solid #e6ddc8; background:#fffaf0; border-radius:10px; padding:10px 12px; min-height:7.6em; }
.ec .ec-when { font-size:.8rem; font-weight:800; color:#8a5a12; letter-spacing:.02em; font-variant-numeric:tabular-nums; }
.ec .ec-name { font-size:1.12rem; font-weight:900; margin:2px 0 4px; }
.ec .ec-star { display:inline-block; font-size:.72rem; font-weight:800; color:#7a4f00; background:#ffe1a1; border-radius:999px; padding:1px 8px; margin-left:6px; vertical-align:2px; }
.ec .ec-text { font-size:.95rem; line-height:1.42; margin:0; }
.ec .ec-log { list-style:none; margin:10px 0 0; padding:0; font-size:.8rem; }
.ec .ec-log li { break-inside:avoid; }
.ec .ec-log button { all:unset; box-sizing:border-box; display:flex; gap:6px; width:100%; padding:1px 6px; line-height:1.3; border-radius:5px; cursor:pointer; color:#a2a9b5; font-weight:600; }
.ec .ec-log button b { font-variant-numeric:tabular-nums; font-weight:700; min-width:4.6em; }
.ec .ec-log button.past { color:var(--ink); }
.ec .ec-log button.cur { background:#1c2a44; color:#fff; }
.ec .ec-log button:focus-visible { outline:2px solid #2a78d6; }
.ec .ec-key { display:flex; flex-wrap:wrap; gap:4px 12px; margin:10px 0 0; font-size:.8rem; font-weight:700; }
.ec .ec-key i { display:inline-block; width:12px; height:12px; border-radius:3px; vertical-align:-1px; margin-right:5px; }
.ec .ec-key .st { color:#d99a12; font-style:normal; margin-right:4px; }
.ec .ec-scale { font-size:.85rem; color:var(--muted); margin:8px 0 0; line-height:1.4; }
.ec button.ec-b { font:inherit; font-size:.9rem; font-weight:700; min-height:40px; padding:6px 14px; border-radius:8px; cursor:pointer; white-space:nowrap;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; -webkit-tap-highlight-color:transparent; }
.ec button.ec-b:focus { outline:none; }
.ec button.ec-b:focus-visible, .ec input:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.ec button.ec-b:disabled { opacity:.45; cursor:default; }
.ec .ec-ctl { display:flex; flex-wrap:wrap; align-items:center; gap:6px 8px; margin:10px 0 0; }
.ec .ec-ctl .pri { background:#1f4e8c; border-color:#1f4e8c; color:#fff; min-width:6.2em; }
.ec .ec-ctl input { flex:1; min-width:120px; height:40px; margin:0; accent-color:#1f4e8c; }
@media (max-width:640px) {
  .ec { padding:10px 10px 12px; }
  .ec .ec-grid { grid-template-columns:1fr; gap:8px; }
  .ec .ec-log { display:none; }
  .ec button.ec-b { min-height:44px; flex:1; }
  .ec .ec-ctl input { flex-basis:100%; height:44px; }
}
</style>"""

JS = r"""<script id="ec-js">
(function () {
  var root = document.getElementById('ec'); if (!root) return;
  var D = JSON.parse(root.querySelector('.ec-data').textContent), EV = D.ev, ERA = D.era;
  var cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
  var playB = root.querySelector('.ec-play'), prevB = root.querySelector('.ec-prev'), nextB = root.querySelector('.ec-next'), seek = root.querySelector('.ec-ctl input');
  var whenEl = root.querySelector('.ec-when'), nameEl = root.querySelector('.ec-name'), textEl = root.querySelector('.ec-text'), logEl = root.querySelector('.ec-log');
  var S = 500, C = 250, R = 184, AGE = 4.5e9, DAY = 1440;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ss(a, b, x) { var t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function tOf(age) { return DAY * (1 - age / AGE); }                     // minutes after midnight
  EV.forEach(function (e) { e.t = tOf(e[0]); });
  ERA.forEach(function (e) { e.a = tOf(e[0]); e.b = tOf(e[1]); });

  // ---------- the playback script: run, hold on each event, zoom at 23:00 and 23:59 ----------
  var KF = [[0, 0, DAY]], g = 0, cur = 0, len = DAY, HOLD = 1.6, ZOOM = 2.4;
  function run(to, secs) {
    var rate = (to - cur) / secs;
    EV.forEach(function (e) { if (e.t >= cur - 1e-9 && e.t < to && !e.g) { g += (e.t - cur) / rate; cur = e.t; KF.push([g, cur, len]); e.g = g; g += HOLD; KF.push([g, cur, len]); } });
    g += (to - cur) / rate; cur = to; KF.push([g, cur, len]);
  }
  function zoom(to) { g += ZOOM; len = to; KF.push([g, cur, len]); }
  run(1380, 21); zoom(60); run(1439, 9); zoom(1); run(DAY, 8.5); g += HOLD; KF.push([g, DAY, 1]);
  var TOT = g;
  function at(gg) {                    // clock time and dial window at playback time gg
    for (var j = 1; j < KF.length; j++) if (gg <= KF[j][0]) {
      var a = KF[j - 1], b = KF[j], u = b[0] > a[0] ? (gg - a[0]) / (b[0] - a[0]) : 1;
      if (a[2] !== b[2]) u = ss(0, 1, u);
      return { t: a[1] + (b[1] - a[1]) * u, len: Math.exp(Math.log(a[2]) + (Math.log(b[2]) - Math.log(a[2])) * u), zooming: a[2] !== b[2] };
    }
    return { t: DAY, len: 1, zooming: false };
  }

  // ---------- drawing ----------
  var pg = 0, playing = false, started = false, last = 0, raf = 0, seen = true, clock = 0;
  function ang(t, st, L) { return (t - st) / L * 6.2832 - Math.PI / 2; }
  function fsz(n, cap) { return n * cl(440 / (cv.clientWidth || 440), 1, cap || 1.55); }
  function star(x, y, r, fill, stroke) {
    ctx.beginPath(); for (var j = 0; j < 10; j++) { var a = -Math.PI / 2 + j * Math.PI / 5, rr = j % 2 ? r * .45 : r; ctx.lineTo(x + rr * Math.cos(a), y + rr * Math.sin(a)); }
    ctx.closePath(); ctx.fillStyle = fill; ctx.fill(); if (stroke) { ctx.lineWidth = 1.2; ctx.strokeStyle = stroke; ctx.stroke(); }
  }
  function hms(t) {
    var s = Math.round(t * 60 * 10) / 10; if (s >= 86400) return '24:00:00';
    var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), sec = Math.floor(s % 60);
    return (h < 10 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m + ':' + (sec < 10 ? '0' : '') + sec;
  }
  function agoTxt(t) {
    var a = AGE * (1 - t / DAY);
    if (a >= 1e9) return [(a / 1e9).toFixed(2) + ' billion', 'years ago'];
    if (a >= 1e6) return [Math.round(a / 1e6).toLocaleString('en-US') + ' million', 'years ago'];
    if (a >= 1000) return [(Math.round(a / 1000) * 1000).toLocaleString('en-US'), 'years ago'];
    return ['Now', ''];
  }
  function curEvent(t) { var c = -1; EV.forEach(function (e, j) { if (e.t <= t + 1e-6) c = j; }); return c; }
  function draw() {
    var dpr = Math.max(1, window.devicePixelRatio || 1), w = cv.clientWidth || S;
    if (cv.width !== Math.round(w * dpr)) { cv.width = cv.height = Math.round(w * dpr); }
    var sc = cv.width / S; ctx.setTransform(sc, 0, 0, sc, 0, 0); ctx.clearRect(0, 0, S, S);
    var st = at(pg), t = st.t, L = st.len, s0 = DAY - L, ci = curEvent(t), r1 = R * .58, r2 = R - 12;
    // face
    var g0 = ctx.createRadialGradient(C, C - 30, 20, C, C, R + 14); g0.addColorStop(0, '#22344b'); g0.addColorStop(1, '#0c1522');
    ctx.beginPath(); ctx.arc(C, C, R + 12, 0, 6.2832); ctx.fillStyle = g0; ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = '#3c516b'; ctx.stroke();
    // the era ring: faint ahead of the hand, solid behind it
    ERA.forEach(function (e) {
      var a = Math.max(e.a, s0), b = e.b; if (b <= a) return;
      [[a, b, .16], [a, Math.min(b, t), .92]].forEach(function (p) {
        if (p[1] <= p[0]) return; ctx.beginPath(); ctx.arc(C, C, r2, ang(p[0], s0, L), ang(p[1], s0, L)); ctx.arc(C, C, r1, ang(p[1], s0, L), ang(p[0], s0, L), true); ctx.closePath();
        ctx.globalAlpha = p[2]; ctx.fillStyle = e[3]; ctx.fill(); ctx.globalAlpha = 1; });
    });
    // ticks and numerals for whatever window is showing: hours, minutes, seconds
    var circ = 6.2832 * R;
    [[60, 9, 2.2, '#c9d6e5'], [1, 5, 1.2, '#8ea3ba'], [1 / 60, 5, 1.2, '#8ea3ba']].forEach(function (u) {
      var sp = u[0] / L * circ; if (sp < 3) return; var al = ss(3, 9, sp);
      for (var n = Math.ceil(s0 / u[0] - 1e-9); n * u[0] <= DAY + 1e-9; n++) { var a = ang(n * u[0], s0, L), c = Math.cos(a), s = Math.sin(a);
        ctx.beginPath(); ctx.moveTo(C + c * (R + 10), C + s * (R + 10)); ctx.lineTo(C + c * (R + 10 - u[1]), C + s * (R + 10 - u[1])); ctx.globalAlpha = al; ctx.lineWidth = u[2]; ctx.strokeStyle = u[3]; ctx.stroke(); }
      ctx.globalAlpha = 1;
    });
    ctx.font = '800 ' + fsz(13, 1.4) + 'px "Red Hat Display", system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    [[180, function (v) { return String(Math.round(v / 60) % 24); }], [15, function (v) { return hms(v).slice(0, 5); }],
     [.25, function (v) { return Math.round(v * 60) % 60 + ' s'; }]].forEach(function (u) {
      var sp = u[0] / L * circ, al = ss(46, 80, sp) * (1 - ss(520, 900, sp)); if (al <= .01) return;
      for (var n = Math.ceil(s0 / u[0] - 1e-9); n * u[0] < DAY - 1e-9; n++) {
        var v = n * u[0], a = ang(v, s0, L);
        ctx.globalAlpha = al; ctx.fillStyle = '#5b6474'; ctx.fillText(u[1](v), C + Math.cos(a) * (R + 36), C + Math.sin(a) * (R + 34)); }
      ctx.globalAlpha = 1;
    });
    // events on the rim: a star for each date to know, a dot for the rest; lit once the hand has passed
    EV.forEach(function (e, j) {
      if (e.t < s0 - 1e-9) return; var a = ang(e.t, s0, L), x = C + Math.cos(a) * (R - 4), y = C + Math.sin(a) * (R - 4), past = e.t <= t + 1e-6;
      if (j === ci) { var pr = 11 + 3 * Math.sin(clock * 4); ctx.beginPath(); ctx.arc(x, y, pr, 0, 6.2832); ctx.fillStyle = 'rgba(255,214,120,.28)'; ctx.fill(); }
      if (e[3]) star(x, y, past ? 9 : 7, past ? '#ffcf4d' : 'rgba(255,207,77,.25)', past ? '#8a5a12' : null);
      else { ctx.beginPath(); ctx.arc(x, y, past ? 4.2 : 3.2, 0, 6.2832); ctx.fillStyle = past ? '#ffffff' : 'rgba(255,255,255,.22)'; ctx.fill(); }
    });
    // the hand
    var ha = ang(t, s0, L), hx = C + Math.cos(ha) * (R - 16), hy = C + Math.sin(ha) * (R - 16);
    ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(C - Math.cos(ha) * 18, C - Math.sin(ha) * 18); ctx.lineTo(hx, hy);
    ctx.lineWidth = 7; ctx.strokeStyle = 'rgba(0,0,0,.35)'; ctx.stroke(); ctx.lineWidth = 3.5; ctx.strokeStyle = '#ffffff'; ctx.stroke();
    ctx.beginPath(); ctx.arc(hx, hy, 5, 0, 6.2832); ctx.fillStyle = '#ff6b4a'; ctx.fill();
    // the centre: what just happened, the time, how long ago
    ctx.beginPath(); ctx.arc(C, C, r1 - 3, 0, 6.2832); ctx.fillStyle = '#0d1724'; ctx.fill();
    var ago = agoTxt(t), zl = L > 700 ? 'The whole day' : L > 2 ? 'The last hour' : 'The last minute';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = '700 ' + fsz(11.5) + 'px "Red Hat Display", system-ui, sans-serif'; ctx.fillStyle = '#9fb0c4';
    ctx.fillText(st.zooming ? 'Zooming in…' : zl.toUpperCase(), C, C - 62);
    ctx.font = '900 ' + fsz(34, 1.18) + 'px "Red Hat Display", system-ui, sans-serif'; ctx.fillStyle = '#ffffff'; ctx.fillText(hms(t), C, C - 30);
    ctx.font = '800 ' + fsz(15) + 'px "Red Hat Display", system-ui, sans-serif'; ctx.fillStyle = '#ffd27a';
    ctx.fillText(ago[0], C, C + 10); ctx.font = '700 ' + fsz(13) + 'px "Red Hat Display", system-ui, sans-serif'; ctx.fillStyle = '#c9d6e5'; ctx.fillText(ago[1], C, C + 10 + fsz(17));
    if (ci >= 0 && t < DAY) { ctx.font = '800 ' + fsz(12.5) + 'px "Red Hat Display", system-ui, sans-serif'; ctx.fillStyle = '#7fd3c8'; ctx.fillText(EV[ci][1], C, C + 64); }
  }

  // ---------- the panel ----------
  var shown = null, LOGB = [];
  EV.forEach(function (e, j) {
    var li = document.createElement('li'), b = document.createElement('button'); b.type = 'button';
    b.innerHTML = '<b>' + hms(e.t).slice(0, e.t > 1439 ? 8 : 5) + '</b>' + e[1]; b.addEventListener('click', function () { started = true; playing = false; jumpTo(e.g + .01); });
    li.appendChild(b); logEl.appendChild(li); LOGB.push(b);
  });
  function ui() {
    var st = at(pg), ci = curEvent(st.t), key = st.t >= DAY - 1e-9 ? 'end' : ci;
    if (key !== shown) {
      shown = key;
      if (key === 'end') { whenEl.textContent = '24:00:00 · now'; nameEl.textContent = 'Midnight'; textEl.textContent = D.end; }
      else { var e = EV[ci]; whenEl.textContent = hms(e.t) + ' · ' + e[4];
        nameEl.innerHTML = e[1] + (e[3] ? '<span class="ec-star">★ Date to know</span>' : ''); textEl.textContent = e[2]; }
      LOGB.forEach(function (b, j) { b.className = j === ci && key !== 'end' ? 'cur' : j <= ci ? 'past' : ''; });
    }
    seek.value = Math.round(pg / TOT * 1000);
    playB.textContent = playing ? 'Pause' : pg >= TOT ? 'Replay' : 'Play';
    prevB.disabled = ci <= 0 && pg < .5; nextB.disabled = pg >= TOT;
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
    var ci = curEvent(at(pg).t), here = ci >= 0 && pg - EV[ci].g > .6 && pg < TOT ? ci : ci - 1;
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
    return (f'<div class="ec" id="ec">\n<p class="ec-title">Earth\'s History as One Day</p>\n'
            f'<div class="ec-grid"><div><canvas width="500" height="500" role="img" aria-label="A 24-hour clock on which Earth '
            f'forms at midnight and the present is the next midnight; life\'s major events are marked on its rim."></canvas>'
            f'<noscript>{img.strip()}</noscript>\n'
            f'<div class="ec-ctl"><button type="button" class="ec-b ec-play pri">Play</button>'
            f'<button type="button" class="ec-b ec-prev">&#9664; Prev</button><button type="button" class="ec-b ec-next">Next &#9654;</button>'
            f'<input type="range" min="0" max="1000" step="1" value="0" aria-label="Time of day on the clock"></div></div>\n'
            f'<div><div class="ec-card" aria-live="polite"><div class="ec-when"></div><div class="ec-name"></div><p class="ec-text"></p></div>\n'
            f'<ol class="ec-log" aria-label="Events"></ol>\n'
            f'<div class="ec-key">{key}<span><i class="st">★</i>A date to know</span></div>\n'
            f'<p class="ec-scale">On this clock one hour stands for 187.5 million years, one minute for about 3.1 million years '
            f'and one second for about 52,000 years.</p></div></div>\n'
            f'<script type="application/json" class="ec-data">{json.dumps(data)}</script>\n'
            f'{CSS}\n{JS}\n</div>')
