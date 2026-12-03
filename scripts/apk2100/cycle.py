"""APK2100 Chapter 25: the cycle scrubber, built from what the chapter itself says (2026-12-03).

One slider runs through a single cycle, Start -> Midway -> End, and three drawings move with it:
  * the ovary and uterine tube: a follicle grows in the cortex, releases its oocyte at midway, the fimbriae sweep the
    oocyte into the tube and cilia and muscle move it toward the uterus, and the corpus luteum (on the chapter's ovary
    figure) forms where the follicle was;
  * the uterine lining: the functional layer is shed, the basal layer builds a new one, and with no implantation it
    is shed again;
  * the cervical mucus: thick and sticky, watery about midway (the most likely time to get pregnant).
The chapter gives no hormones, phase names or day numbers, so neither does this (Ian, 2026-12-03: "Chapter 25's
content only"). Stage text is original wording.

chapter25.py inserts widget() just before the "Ligaments of the Internal Genitalia" heading, after the endometrium
and cervix passages it draws on.
"""
import json

STAGES = [  # (from u, title, text); every text <= 200 characters
    (0.00, "Start of the cycle", "With no fertilized egg to support, the functional layer of the endometrium is shed in menstruation. The basal layer stays in place."),
    (0.10, "Before midway", "A follicle grows in the ovary's cortex while cells of the basal layer build a new functional layer. Thick, sticky mucus still blocks the cervical canal."),
    (0.45, "Midway", "The mature follicle releases its oocyte, and cilia on the fimbriae sweep it into the uterine tube. Cervical mucus turns watery: the most likely time to get pregnant."),
    (0.60, "After midway", "Beating cilia and smooth-muscle contractions carry the oocyte toward the uterus. A corpus luteum forms where the follicle was, and the thick, blood-rich lining is ready."),
    (0.92, "End of the cycle", "No fertilized egg implants, so the functional layer is shed again and the cycle starts over."),
]
for _, _, s in STAGES:
    assert len(s) <= 200, len(s)

CSS = r"""
.oc { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; max-width:900px; margin:18px auto; padding:12px 16px 14px; background:#fff;
  border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.oc * { box-sizing:border-box; }
.oc .oc-title { font-weight:800; font-size:1.02rem; margin:0 0 8px; }
.oc .oc-grid { display:grid; grid-template-columns:1.65fr 1fr; gap:10px 14px; align-items:start; }
.oc .oc-col { display:flex; flex-direction:column; gap:8px; }
.oc .oc-pane { border:1px solid var(--rule); border-radius:8px; background:#fdfbfb; padding:6px 8px 4px; }
.oc .oc-pane h5 { margin:0 0 2px; font-size:.82rem; font-weight:800; color:var(--muted); letter-spacing:.02em; }
.oc svg { display:block; width:100%; height:auto; }
.oc svg text { font-family:"Red Hat Display", system-ui, sans-serif; font-size:11px; font-weight:600; fill:#2a3550; }
.oc .oc-ctl { display:flex; align-items:center; gap:12px; margin:12px 0 0; }
.oc .oc-play { flex:none; font:inherit; font-size:.88rem; font-weight:700; min-height:40px; padding:5px 14px; border-radius:8px; cursor:pointer;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; display:inline-flex; align-items:center; gap:6px; }
.oc .oc-play svg { width:12px; height:12px; fill:currentColor; }
.oc .oc-play:focus-visible, .oc input:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.oc .oc-track { flex:1; min-width:0; }
.oc input[type=range] { width:100%; margin:0; height:28px; accent-color:#c4505f; cursor:pointer; }
.oc .oc-ticks { position:relative; height:1.3em; font-size:.8rem; color:var(--muted); margin-top:-2px; }
.oc .oc-ticks span { position:absolute; top:0; }
.oc .oc-ticks span:nth-child(1) { left:0; }
.oc .oc-ticks span:nth-child(2) { left:50%; transform:translateX(-50%); }
.oc .oc-ticks span:nth-child(3) { right:0; }
.oc .oc-say { margin:10px 0 0; padding:8px 12px; border-left:4px solid #c4505f; background:#fbf4f5; border-radius:0 8px 8px 0; font-size:.93rem; line-height:1.4; min-height:3.6em; }
.oc .oc-say b { display:block; font-weight:800; }
@media (max-width:640px) {
  .oc { padding:10px 10px 12px; }
  .oc .oc-grid { grid-template-columns:1fr; }
  .oc .oc-col { flex-direction:row; }
  .oc .oc-col .oc-pane { flex:1; min-width:0; }
  .oc svg text { font-size:15px; }
  .oc .oc-col svg text { font-size:13.5px; }
  .oc .oc-play { min-height:44px; }
  .oc input[type=range] { height:44px; }
}
"""

def ovary_svg():
    small = "".join(f'<g transform="translate({x} {y})"><circle r="{r}" fill="#fbeecd" stroke="#d6b56c" stroke-width="1"/><circle r="1.3" fill="#e2808a"/></g>'
                    for x, y, r in ((44, 112, 4), (58, 150, 3.6), (118, 154, 4), (38, 136, 3.2), (66, 92, 3.4), (100, 82, 3)))
    return f'''<svg viewBox="0 0 420 200" role="img" aria-label="An ovary beside the funnel of a uterine tube; a follicle grows, releases its oocyte and becomes the corpus luteum, and the oocyte travels down the tube.">
<path d="M198 56 C240 30 290 40 330 60 S395 95 414 92" fill="none" stroke="#b9737d" stroke-width="17" stroke-linecap="round"/>
<path class="oc-tube" d="M198 56 C240 30 290 40 330 60 S395 95 414 92" fill="none" stroke="#efb3ba" stroke-width="14" stroke-linecap="round"/>
<path d="M198 56 C240 30 290 40 330 60 S395 95 414 92" fill="none" stroke="#fbe4e7" stroke-width="5" stroke-linecap="round"/>
<g class="oc-fim" stroke="#e3929c" stroke-width="4.2" stroke-linecap="round" fill="none">
  <path d="M200 56 Q186 46 172 44"/><path d="M200 57 Q184 54 168 58"/><path d="M201 59 Q187 64 174 72"/>
  <path d="M203 61 Q193 72 186 84"/><path d="M199 54 Q190 40 182 32"/>
</g>
<g class="oc-cil" stroke="#b9737d" stroke-width=".9" stroke-linecap="round"></g>
<ellipse cx="92" cy="122" rx="72" ry="46" fill="#f4cfd3" stroke="#b9737d" stroke-width="2"/>
<ellipse cx="92" cy="128" rx="36" ry="17" fill="#f9e3e5"/>
<path d="M60 130 Q78 120 92 130 T124 126 M66 134 Q82 140 96 133 T122 136" fill="none" stroke="#c4505f" stroke-width="1.3" opacity=".7"/>
<path d="M64 126 Q80 116 94 124 T120 120" fill="none" stroke="#4d73c4" stroke-width="1.2" opacity=".6"/>
{small}
<path class="oc-cl" fill="#f2c64d" stroke="#c99a1a" stroke-width="1.2" opacity="0"/>
<g class="oc-fol"><circle class="oc-fo" fill="#fbeecd" stroke="#d6b56c" stroke-width="1.4"/><circle class="oc-fa" fill="#fffaf0"/></g>
<circle class="oc-egg" r="3.6" fill="#f08f9c" stroke="#c4505f" stroke-width="1.2"/>
<text x="92" y="186" text-anchor="middle">Ovary</text>
<text x="206" y="98">Fimbriae</text>
<text x="290" y="26" text-anchor="middle">Uterine tube</text>
<text x="414" y="118" text-anchor="end" class="oc-sm">to uterus</text>
<text class="oc-tag" text-anchor="middle" opacity="0"></text>
<text class="oc-etag" text-anchor="middle" opacity="0">Oocyte</text>
</svg>'''

def lining_svg():
    return '''<svg viewBox="0 0 262 150" role="img" aria-label="Layers of the uterine wall: myometrium, basal layer and a functional layer that thickens and is shed.">
<rect x="8" y="8" width="150" height="30" fill="#d98b8b"/>
<path d="M8 16 H158 M8 23 H158 M8 30 H158" stroke="#c07272" stroke-width="1" opacity=".8"/>
<rect x="8" y="38" width="150" height="12" fill="#b9475a"/>
<g class="oc-func"><path class="oc-fl" fill="#ef9aa6"/><g class="oc-gl" fill="none" stroke="#d26d7c" stroke-width="1.3"></g></g>
<g class="oc-drops" fill="#b3263a"></g>
<text x="166" y="27">Myometrium</text>
<text x="166" y="48">Basal layer</text>
<text class="oc-fll" x="166">Functional</text><text class="oc-fll2" x="166">layer</text>
</svg>'''

def mucus_svg():
    import random
    rnd = random.Random(4)
    strands = "".join(f'<path d="M{rnd.uniform(12,160):.0f} {rnd.uniform(18,46):.0f} L{rnd.uniform(12,160):.0f} {rnd.uniform(18,46):.0f}"/>' for _ in range(34))
    return f'''<svg viewBox="0 0 262 66" role="img" aria-label="The cervical canal holding mucus that is thick and sticky most of the cycle and watery about midway.">
<rect x="8" y="4" width="156" height="12" rx="3" fill="#e9b3ba"/><rect x="8" y="48" width="156" height="12" rx="3" fill="#e9b3ba"/>
<rect x="8" y="16" width="156" height="32" fill="#f7fbff"/>
<g class="oc-thick" stroke="#7f98bd" stroke-width="1.4" stroke-linecap="round">{strands}</g>
<g class="oc-thin" fill="none" stroke="#9fc0ea" stroke-width="1.6" stroke-linecap="round"></g>
<text class="oc-m1" x="172" y="30"></text><text class="oc-m2" x="172" y="44"></text>
</svg>'''

JS = r"""
(function () {
  var root = document.getElementById('oc-cycle'); if (!root) return;
  var NS = 'http://www.w3.org/2000/svg', ST = __STAGES__;
  function q(s) { return root.querySelector(s); }
  function el(n, a, p) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); p.appendChild(e); return e; }
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ss(a, b, x) { var t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  var tube = q('.oc-tube'), TL = tube.getTotalLength();
  var fol = q('.oc-fol'), fo = q('.oc-fo'), fa = q('.oc-fa'), egg = q('.oc-egg'), clp = q('.oc-cl'), tag = q('.oc-tag'), etag = q('.oc-etag');
  var flp = q('.oc-fl'), gl = q('.oc-gl'), drops = q('.oc-drops'), fll = q('.oc-fll'), fll2 = q('.oc-fll2');
  var thick = q('.oc-thick'), thin = q('.oc-thin'), m1 = q('.oc-m1'), m2 = q('.oc-m2'), cil = q('.oc-cil');
  var say = q('.oc-say'), range = q('input'), btn = q('.oc-play');
  var glands = [], i; for (i = 0; i < 7; i++) glands.push(el('path', {}, gl));
  var dr = []; for (i = 0; i < 7; i++) dr.push({ x: 16 + i * 20 + (i % 2) * 6, p: i / 7, e: el('ellipse', { rx: 1.8, ry: 2.6 }, drops) });
  var waves = []; for (i = 0; i < 4; i++) waves.push(el('path', {}, thin));
  var cils = [], tips = [[172, 44], [168, 58], [174, 72], [186, 84], [182, 32]];
  tips.forEach(function (p) { for (var k = 0; k < 3; k++) cils.push({ x: p[0] + (k - 1) * 3, y: p[1] + (k - 1) * 2, e: el('line', {}, cil) }); });
  var u = 0, clock = 0, playing = false, last = null, stage = -1;
  function lining(u) { // functional layer thickness, 0..1, continuous round the loop
    if (u < .1) return .45 - .35 * ss(0, .1, u);
    if (u < .55) return .1 + .9 * ss(.1, .55, u);
    if (u < .92) return 1;
    return 1 - .55 * ss(.92, 1, u);
  }
  function render() {
    // ovary: a follicle grows and moves to the surface, releases its oocyte, and becomes the corpus luteum
    var g = ss(0, .45, u), fx = 104 + 34 * g, fy = 92 + 4 * g, fr = 5 + 14 * g, burst = ss(.46, .52, u);
    fo.setAttribute('cx', fx); fo.setAttribute('cy', fy); fo.setAttribute('r', fr);
    fa.setAttribute('cx', fx - fr * .15); fa.setAttribute('cy', fy + fr * .1); fa.setAttribute('r', fr * .58 * ss(.12, .4, u));
    fol.setAttribute('opacity', (1 - burst).toFixed(2));
    var c = u > .5 ? ss(.5, .6, u) * (1 - ss(.82, .95, u)) : 0, cr = 9 + 6 * ss(.5, .7, u) - 5 * ss(.8, .95, u), d = '', k;
    for (k = 0; k <= 12; k++) { var a = k / 12 * 6.283, rr = cr * (1 + .14 * Math.sin(a * 5)); d += (k ? 'L' : 'M') + (138 + rr * Math.cos(a)).toFixed(1) + ' ' + (97 + rr * .85 * Math.sin(a)).toFixed(1); }
    clp.setAttribute('d', d + 'Z'); clp.setAttribute('opacity', c.toFixed(2));
    // the oocyte: inside the follicle, out across to the fimbriae, then down the tube
    var ex, ey, eo = 1;
    if (u < .48) { ex = fx + fr * .35; ey = fy - fr * .25; eo = ss(.02, .1, u); }
    else if (u < .57) { var t = ss(.48, .57, u); ex = 138 + (194 - 138) * t; ey = 92 - 36 * t - 14 * Math.sin(t * 3.14); }
    else { var p = tube.getPointAtLength(ss(.57, .9, u) * TL); ex = p.x; ey = p.y; eo = 1 - ss(.9, .96, u); }
    egg.setAttribute('cx', ex.toFixed(1)); egg.setAttribute('cy', ey.toFixed(1)); egg.setAttribute('opacity', eo.toFixed(2));
    etag.setAttribute('x', ex.toFixed(1)); etag.setAttribute('y', (ey - 9).toFixed(1)); etag.setAttribute('opacity', (u > .5 && u < .9 ? 1 : 0));
    var tg = u < .3 ? 'Follicle' : u < .47 ? 'Mature follicle' : u < .56 ? 'Ovulation' : u < .9 ? 'Corpus luteum' : '';
    tag.textContent = tg; tag.setAttribute('opacity', tg ? 1 : 0);
    // the follicle's name sits above it, clear of the medulla; ovulation and the corpus luteum are named beside the ovary
    if (u < .47) { tag.setAttribute('text-anchor', 'end'); tag.setAttribute('x', (fx + fr * .3).toFixed(1)); tag.setAttribute('y', (fy - fr - 5).toFixed(1)); }
    else { tag.setAttribute('text-anchor', 'start'); tag.setAttribute('x', 170); tag.setAttribute('y', 128); }
    cils.forEach(function (s, j) { var a = Math.sin(clock / 120 + j) * .6 - 2.2; s.e.setAttribute('x1', s.x); s.e.setAttribute('y1', s.y); s.e.setAttribute('x2', (s.x + 4 * Math.cos(a)).toFixed(1)); s.e.setAttribute('y2', (s.y + 4 * Math.sin(a)).toFixed(1)); });
    // lining: the functional layer, glands running through it, a ragged edge and drops while it is shed
    var T = lining(u), h = 6 + 64 * T, y0 = 50, shed = u < .1 ? 1 - ss(.06, .1, u) : ss(.92, .97, u), top = '', x;
    var edge = []; for (x = 8; x <= 158; x += 6) edge.push([x, y0 + h + (shed ? Math.sin(x * 1.7) * 3.5 * shed : Math.sin(x / 11) * 1.2)]);
    flp.setAttribute('d', 'M8 ' + y0 + ' H158 ' + edge.slice().reverse().map(function (p) { return 'L' + p[0] + ' ' + p[1].toFixed(1); }).join(' ') + ' Z');
    glands.forEach(function (gp, j) { var gx = 18 + j * 21, dd = 'M' + gx + ' ' + y0; for (var s = 1; s <= 6; s++) dd += ' L' + (gx + (s % 2 ? 3 : -3) * T) + ' ' + (y0 + h * .85 * s / 6).toFixed(1); gp.setAttribute('d', dd); gp.setAttribute('opacity', (.3 + .7 * T).toFixed(2)); });
    dr.forEach(function (o) { var t = (o.p + clock / 1400) % 1; o.e.setAttribute('cx', o.x); o.e.setAttribute('cy', (y0 + h + 2 + t * (146 - y0 - h)).toFixed(1)); o.e.setAttribute('opacity', (shed * (1 - t)).toFixed(2)); });
    var ly = y0 + Math.max(h / 2, 17); fll.setAttribute('y', (ly - 1).toFixed(1)); fll2.setAttribute('y', (ly + 12).toFixed(1));
    // cervical mucus: a mesh of sticky strands, giving way to a thin watery flow about midway
    var w = ss(.36, .46, u) * (1 - ss(.56, .66, u));
    thick.setAttribute('opacity', (1 - .9 * w).toFixed(2)); thin.setAttribute('opacity', w.toFixed(2));
    waves.forEach(function (wp, j) { var yy = 22 + j * 7, dd = 'M10 ' + yy; for (var xx = 10; xx <= 162; xx += 8) dd += ' L' + xx + ' ' + (yy + Math.sin(xx / 10 + clock / 300 + j) * 1.6).toFixed(1); wp.setAttribute('d', dd); });
    m1.textContent = w > .5 ? 'Watery:' : 'Thick and'; m2.textContent = w > .5 ? 'canal open' : 'sticky';
    var s = 0; ST.forEach(function (x, j) { if (u >= x[0]) s = j; });
    if (s !== stage) { stage = s; say.innerHTML = '<b>' + ST[s][1] + '</b>' + ST[s][2]; }
    range.value = Math.round(u * 1000);
    range.setAttribute('aria-valuetext', ST[s][1]);
  }
  function step(now) {
    if (!playing) { last = null; return; }
    if (last === null) last = now;
    var dt = Math.min(50, now - last); last = now; clock += dt;
    u = (u + dt / 18000) % 1; render(); requestAnimationFrame(step);
  }
  function setPlay(on) {
    playing = on;
    btn.innerHTML = on ? '<svg viewBox="0 0 12 12"><rect x="2" y="1" width="3" height="10"/><rect x="7" y="1" width="3" height="10"/></svg>Pause'
                       : '<svg viewBox="0 0 12 12"><path d="M2 1 L11 6 L2 11 Z"/></svg>Play';
    btn.setAttribute('aria-label', on ? 'Pause the cycle' : 'Play the cycle');
    if (on) requestAnimationFrame(step);
  }
  btn.addEventListener('click', function () { setPlay(!playing); });
  range.addEventListener('input', function () { if (playing) setPlay(false); u = range.value / 1000; render(); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { es.forEach(function (e) { if (!e.isIntersecting && playing) setPlay(false); }); }).observe(root);
  render(); setPlay(false);
})();
"""

def widget():
    js = JS.replace("__STAGES__", json.dumps([[a, b, c] for a, b, c in STAGES]))
    return (f'<div class="oc" id="oc-cycle">\n<style>{CSS}</style>\n<p class="oc-title">One Cycle in the Ovary, Uterine Tube and Uterus</p>\n'
            f'<div class="oc-grid"><div class="oc-pane"><h5>Ovary and Uterine Tube</h5>{ovary_svg()}</div>\n'
            f'<div class="oc-col"><div class="oc-pane"><h5>Uterine Lining</h5>{lining_svg()}</div>'
            f'<div class="oc-pane"><h5>Cervical Mucus</h5>{mucus_svg()}</div></div></div>\n'
            f'<div class="oc-ctl"><button type="button" class="oc-play"></button><div class="oc-track">'
            f'<input type="range" min="0" max="1000" value="0" step="1" aria-label="Point in the cycle">'
            f'<div class="oc-ticks"><span>Start</span><span>Midway</span><span>End</span></div></div></div>\n'
            f'<p class="oc-say" aria-live="polite"></p>\n<script>{js}</script>\n</div>')
