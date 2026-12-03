"""The Miller-Urey apparatus, redrawn and animated (BSC2010 Module 6, 2026-12-03).

The printed figure is one flat picture, so it is redrawn as SVG with the same parts, labels and direction of flow:
the boiling flask over its burners, vapour rising up the right-hand tube and across the top, the spark flask with
its electrodes and gas mixture, the condenser coil (a helix round the tube, cold water shimmering through it) where the vapour condenses to droplets, the cooled water running down into
the trap and back to the flask, and the side arm to the vacuum pump. It runs on its own; tapping a part outlines it
and says what it is doing. The water starts clear light blue; each orange droplet (carrying new products) that
passes through the trap tints the trap a little, via pale straw toward amber, up to a cap.

miller_urey.py calls widget(img) and puts the result where the printed figure was, keeping the figure itself as the
<noscript> fallback.
"""

PARTS = {  # one or two sentences each, original wording, nothing the chapter's prose would contradict
    "heat": ("Heated water", "A flask of boiling water stands in for the early ocean. Its vapor rises up the tube and is carried along to the gas flask."),
    "spark": ("Gases and spark", "Water vapor mixes with methane, ammonia and hydrogen gas here, and sparks jumping between the two electrodes supply the energy lightning would have."),
    "cond": ("Condenser", "Cold water flowing through the coil cools whatever leaves the gas flask, so the vapor turns back into liquid droplets, much as rain forms."),
    "trap": ("Trap", "The cooled water collects here, carrying whatever the spark produced. Samples are drawn off at the tap; this is where the amino acids turned up."),
    "pump": ("Vacuum pump", "Used to empty the air out of the apparatus before a run, so only the chosen gases are inside."),
}
REST = ("The Loop", "Water cycles through a closed loop: boiled, mixed with the gases and sparked, cooled back to liquid, and returned to the flask. Tap a part to see what it does.")

CSS = r"""
.mua { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; max-width:900px; margin:18px auto 10px; padding:12px 16px 12px; background:#fff;
  border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.mua * { box-sizing:border-box; }
.mua .ma-head { display:flex; align-items:center; justify-content:space-between; gap:8px; margin:0 0 6px; }
.mua .ma-title { font-weight:800; font-size:1.02rem; margin:0; }
.mua .ma-head { flex-wrap:wrap; }
.mua .ma-key { display:flex; flex-wrap:wrap; gap:4px 16px; margin-left:auto; margin-right:8px; font-size:.86rem; color:var(--muted); }
.mua .ma-key span { display:inline-flex; align-items:center; gap:6px; white-space:nowrap; }
.mua .ma-key svg { width:14px; height:14px; }
@media (max-width:600px) { .mua .ma-title { flex:1 1 0; min-width:0; } .mua .ma-play { flex:none; } .mua .ma-key { order:3; width:100%; margin:0; gap:2px 14px; font-size:.82rem; } }
.mua .ma-play { font:inherit; font-size:.88rem; font-weight:700; min-height:36px; padding:5px 14px; border-radius:8px; cursor:pointer; border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; display:inline-flex; align-items:center; gap:6px; }
.mua .ma-play svg { width:12px; height:12px; fill:currentColor; }
.mua .ma-play:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.mua .ma-stage { position:relative; max-width:700px; margin:0 auto; }
.mua svg.ma-svg { display:block; width:100%; height:auto; overflow:visible; }
.mua .ma-svg text { font-family:"Red Hat Display", system-ui, sans-serif; font-size:12px; font-weight:600; fill:#1c2a44; }
.mua .ma-svg text.sm { font-size:10.5px; font-weight:500; }
.mua .ma-panel { position:absolute; left:41%; top:21%; width:43%; padding:10px 14px; border-left:4px solid #9db4d6; background:#f6f9fd; border-radius:0 8px 8px 0; font-size:.93rem; line-height:1.4; }
.mua .ma-panel b { display:block; font-weight:800; margin-bottom:2px; }
.mua .ma-panel.sel { border-left-color:#2a78d6; }
.mua .ma-hot { cursor:pointer; outline:none; }
.mua .ma-hot .hl { fill:none; stroke:#2a78d6; stroke-width:2.5; opacity:0; }
.mua .ma-hot:focus-visible .hl { opacity:1; }
.mua .ma-hot:focus-visible { outline:none; }
.mua .ma-hot .hit { fill:transparent; stroke:none; }
@media (max-width:600px) {
  .mua { padding:10px 8px; }
  .mua .ma-head { padding:0 4px; }
  .mua .ma-play { min-height:44px; }
  .mua .ma-panel { position:static; width:auto; margin:8px 0 0; }
  .mua .ma-svg text { font-size:17px; }
  .mua .ma-svg text.sm { font-size:12.5px; }
  .mua .ma-svg text.xs { font-size:10.5px; }
}
.mua .ma-svg .narrow { display:none; }
@media (max-width:600px) { .mua .ma-svg .wide { display:none; } .mua .ma-svg .narrow { display:inline; } }
"""

TUBE_GAS = "M628 252 V40 Q628 18 606 18 H152 Q130 18 130 40 V54"
TUBE_LIQ = "M130 206 V318 Q130 336 148 336 H262 Q276 336 276 350 V372 Q276 386 290 386 H372 Q386 386 386 372 V350 Q386 336 400 336 H572"
TRAP_LIQ = "M276 350 V372 Q276 386 290 386 H372 Q386 386 386 372 V350"
FLOW_GAS = "M628 300 V40 Q628 18 606 18 H152 Q130 18 130 40 V266"        # vapour: flask surface, up, across, through the gas flask, fading out in the condenser
FLOW_LIQ = "M130 238 V318 Q130 336 148 336 H262 Q276 336 276 350 V372 Q276 386 290 386 H372 Q386 386 386 372 V350 Q386 336 400 336 H596"

def svg():
    return _svg().replace('__DROPS__', DROP_DEFS)

def _svg():
    # the condenser coil is a helix round the inner tube: each turn's front half crosses in front of the tube going
    # down-right, its back half returns behind it, so what runs down the tube passes under the coil
    front = " ".join(f"M107 {226 + 9 * k} A23 4.6 0 0 0 153 {230.5 + 9 * k}" for k in range(6))
    back = " ".join(f"M153 {230.5 + 9 * k} A23 4.6 0 0 0 107 {235 + 9 * k}" for k in range(6))
    return f'''<svg class="ma-svg" viewBox="0 0 700 404" role="img" aria-label="Animated Miller-Urey apparatus: water boils in a flask, its vapor rises and crosses to a flask of gases where electrodes spark, a condenser cools it back to liquid, and the liquid collects in a trap before returning to the boiling flask.">
<defs>
  <radialGradient id="ma-glass" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#f4f7fc"/><stop offset="1" stop-color="#b9cbe6"/></radialGradient>
  <radialGradient id="ma-glow"><stop offset="0" stop-color="#ffffff" stop-opacity=".95"/><stop offset=".3" stop-color="#9cc0ff" stop-opacity=".55"/><stop offset="1" stop-color="#5a7dff" stop-opacity="0"/></radialGradient>
  <filter id="ma-blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter>
  <linearGradient id="ma-f1" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ff7a1a"/><stop offset=".5" stop-color="#ff4d1f"/><stop offset="1" stop-color="#d9261c" stop-opacity=".85"/></linearGradient>
  <radialGradient id="ma-hglow"><stop offset="0" stop-color="#ffb347" stop-opacity=".9"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
  __DROPS__
  <clipPath id="ma-bclip"><circle cx="628" cy="312" r="60"/></clipPath>
</defs>
<!-- the circuit: drawn first so the tube passes over it, as in the printed figure -->
<path d="M64 72 H34 V36 H236 V48 M236 62 V72 H196" fill="none" stroke="#e0453a" stroke-width="1.6"/>
<circle cx="236" cy="51" r="3" fill="#fff" stroke="#e0453a" stroke-width="1.4"/><circle cx="236" cy="60" r="3" fill="#fff" stroke="#e0453a" stroke-width="1.4"/>
<path d="M249 44 l-5 9 h5 l-4 9" fill="none" stroke="#e0453a" stroke-width="1.6"/>
<!-- the coil's back halves, behind the tube -->
<path d="{back}" fill="none" stroke="#24458f" stroke-width="3.2" stroke-linecap="round"/>
<!-- glass: outline then inside -->
<g fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path d="{TUBE_GAS}" stroke="#34404f" stroke-width="17"/><path d="{TUBE_LIQ}" stroke="#34404f" stroke-width="17"/>
  <path d="M628 150 H700" stroke="#34404f" stroke-width="13"/>
  <path d="{TUBE_GAS}" stroke="#dde8f5" stroke-width="13"/><path d="{TUBE_LIQ}" stroke="#dde8f5" stroke-width="13"/>
  <path d="M628 150 H700" stroke="#dde8f5" stroke-width="9"/>
  <path class="ma-trapliq" d="{TRAP_LIQ}" stroke="#8fb2e3" stroke-width="13" stroke-linecap="butt"/>
</g>
<!-- burners: each flame is an outer orange tongue, a yellow core and a blue base, flickering on its own rhythm -->
<ellipse class="ma-heat" cx="628" cy="370" rx="34" ry="9" fill="url(#ma-hglow)" opacity=".7"/>
<g class="ma-fl" data-x="610"><path d="M610 397 C601 389 603 380 607 374 C607 380 610 381 611 377 C613 371 610 366 612 360 C618 368 621 377 619 386 C618 392 615 396 610 397 Z" fill="url(#ma-f1)"/>
<path d="M610 397 C605 392 606 386 609 381 C610 385 612 385 613 382 C616 387 616 393 610 397 Z" fill="#ffe27a"/><ellipse cx="610" cy="395.5" rx="4" ry="2.2" fill="#5aa8ff" opacity=".85"/></g>
<g class="ma-fl" data-x="628"><path d="M628 397 C618 388 620 378 625 371 C625 378 628 379 629 374 C631 367 627 361 630 354 C637 363 640 374 638 385 C637 391 633 396 628 397 Z" fill="url(#ma-f1)"/>
<path d="M628 397 C622 391 623 384 627 378 C628 383 630 383 631 379 C635 385 635 392 628 397 Z" fill="#ffe27a"/><ellipse cx="628" cy="395.5" rx="4.5" ry="2.3" fill="#5aa8ff" opacity=".85"/></g>
<g class="ma-fl" data-x="646"><path d="M646 397 C637 389 639 380 643 374 C643 380 646 381 647 377 C649 371 646 366 648 360 C654 368 657 377 655 386 C654 392 651 396 646 397 Z" fill="url(#ma-f1)"/>
<path d="M646 397 C641 392 642 386 645 381 C646 385 648 385 649 382 C652 387 652 393 646 397 Z" fill="#ffe27a"/><ellipse cx="646" cy="395.5" rx="4" ry="2.2" fill="#5aa8ff" opacity=".85"/></g>
<defs><linearGradient id="ma-mt" x1="0" x2="1"><stop offset="0" stop-color="#5d636c"/><stop offset=".45" stop-color="#b9bec6"/><stop offset="1" stop-color="#5d636c"/></linearGradient></defs>
<g fill="url(#ma-mt)" stroke="#4a4f57" stroke-width=".6"><rect x="604" y="397" width="12" height="7" rx="1.2"/><rect x="622" y="397" width="12" height="7" rx="1.2"/><rect x="640" y="397" width="12" height="7" rx="1.2"/></g>
<circle cx="130" cy="130" r="78" fill="url(#ma-glass)" stroke="#34404f" stroke-width="2.5"/>
<circle cx="628" cy="312" r="60" fill="url(#ma-glass)" stroke="#34404f" stroke-width="2.5"/>
<g clip-path="url(#ma-bclip)"><path class="ma-water" fill="#7fa6dd" opacity=".85"/><g class="ma-bub"></g></g>
<!-- stopcocks -->
<g fill="#8b929c" stroke="#4a4f57" stroke-width="1.2"><rect x="670" y="141" width="12" height="18" rx="2"/><rect x="672" y="131" width="8" height="6" rx="1.5" fill="#c9ced6"/>
<rect x="322" y="388" width="18" height="9" rx="2"/><rect x="342" y="389" width="9" height="7" rx="1.5" fill="#c9ced6"/></g>
<!-- electrodes -->
<g stroke-linecap="round"><path d="M64 72 L112 118" stroke="#2b2f36" stroke-width="5"/><path d="M196 72 L148 118" stroke="#2b2f36" stroke-width="5"/>
<path d="M104 110 L113 119 M156 110 L147 119" stroke="#9aa1ab" stroke-width="2.4"/></g>
<circle class="ma-flash" cx="130" cy="130" r="76" fill="#eaf3ff" opacity="0"/>
<circle class="ma-glow" cx="130" cy="120" r="34" fill="url(#ma-glow)" opacity="0"/>
<g class="ma-bolt" opacity="0" fill="none" stroke-linejoin="round" stroke-linecap="round">
  <path stroke="#4b5bff" stroke-width="7" filter="url(#ma-blur)" opacity=".8"/>
  <path stroke="#2f74ff" stroke-width="3"/>
  <path stroke="#ffffff" stroke-width="1.3"/>
</g>
<!-- cold water in and out of the coil -->
<path d="M40 226 H107 M107 280 H40" stroke="#2f55b8" stroke-width="4" fill="none"/>
<path d="M22 221 h10 v-4 l9 9 -9 9 v-4 h-10 z" fill="#8fb0e8" stroke="#2f55b8" stroke-width="1"/>
<path d="M40 275 v-4 l-9 9 9 9 v-4 h10 v-10 z" fill="#8fb0e8" stroke="#2f55b8" stroke-width="1"/>
<!-- moving water and vapour -->
<g class="ma-gas" fill="#3f6fbf"></g><g class="ma-drops"></g>
<!-- the coil's front halves, over everything inside the tube, with the cold water's shimmer running along them -->
<path d="{front}" fill="none" stroke="#2f55b8" stroke-width="3.4" stroke-linecap="round"/>
<path class="ma-cw" d="{front}" fill="none" stroke="#b9d3ff" stroke-width="1.2" stroke-linecap="round" stroke-dasharray="4 16" opacity=".9"/>
<!-- labels -->
<text x="200" y="92">Electrodes</text>
<text x="130" y="150" text-anchor="middle" class="sm"><tspan class="wide">Electrical spark</tspan><tspan class="narrow">Spark</tspan></text>
<text x="130" y="163" text-anchor="middle" class="sm wide">(Lightning)</text>
<text x="130" y="184" text-anchor="middle" class="sm">H&#8322;O-CH&#8324;-NH&#8323;</text>
<text x="130" y="198" text-anchor="middle" class="sm">H&#8322;-CO</text>
<text x="160" y="303">Condenser</text>
<text x="50" y="250" text-anchor="middle" class="sm">Cold</text><text x="50" y="263" text-anchor="middle" class="sm">water</text>
<text x="259" y="372" text-anchor="end" class="sm">Cooled water</text>
<text x="641" y="175" class="sm xs">To vacuum</text><text x="641" y="187" class="sm xs">pump</text>
<!-- the parts a reader can tap: drawn last, transparent, each with its own outline -->
<g class="ma-hot" data-p="spark" tabindex="0" role="button" aria-label="Gases and spark"><circle class="hl" cx="130" cy="130" r="83"/><circle class="hit" cx="130" cy="130" r="80"/></g>
<g class="ma-hot" data-p="heat" tabindex="0" role="button" aria-label="Heated water"><path class="hl" d="M628 247 A65 65 0 1 1 627.9 247 Z M600 366 H658 V404 H600 Z"/><circle class="hit" cx="628" cy="312" r="62"/><rect class="hit" x="598" y="368" width="62" height="36"/></g>
<g class="ma-hot" data-p="cond" tabindex="0" role="button" aria-label="Condenser"><rect class="hl" x="100" y="214" width="60" height="82" rx="8"/><rect class="hit" x="100" y="214" width="60" height="82"/></g>
<g class="ma-hot" data-p="trap" tabindex="0" role="button" aria-label="Trap"><rect class="hl" x="264" y="340" width="134" height="62" rx="10"/><rect class="hit" x="264" y="340" width="134" height="62"/></g>
<g class="ma-hot" data-p="pump" tabindex="0" role="button" aria-label="Vacuum pump"><rect class="hl" x="640" y="126" width="60" height="58" rx="8"/><rect class="hit" x="640" y="126" width="60" height="58"/></g>
<path class="ma-pg" d="{FLOW_GAS}" fill="none" stroke="none"/><path class="ma-pl" d="{FLOW_LIQ}" fill="none" stroke="none"/>
</svg>'''

JS = r"""
(function () {
  var root = document.getElementById('mua'); if (!root) return;
  var NS = 'http://www.w3.org/2000/svg', P = __PARTS__, REST = __REST__;
  var pg = root.querySelector('.ma-pg'), pl = root.querySelector('.ma-pl'), LG = pg.getTotalLength(), LL = pl.getTotalLength();
  var gasG = root.querySelector('.ma-gas'), dropG = root.querySelector('.ma-drops'), bubG = root.querySelector('.ma-bub');
  var water = root.querySelector('.ma-water'), trap = root.querySelector('.ma-trapliq');
  // where the trap's lowest point lies along the liquid path, so a droplet passing it can be counted
  var sTrap = (function () { var best = 0, bd = 1e9, k; for (k = 0; k <= 400; k++) { var q = pl.getPointAtLength(k / 400 * LL), d = Math.hypot(q.x - 331, q.y - 386); if (d < bd) { bd = d; best = k / 400; } } return best; })();
  // clear blue, then pale straw, then amber: blending blue straight into amber passes through a muddy grey
  var tint = 0, shown = 0, TMAX = .8, STRAW = [214, 204, 162], AMBER = [196, 150, 88];
  function lerp(a, b, k) { return a.map(function (v, j) { return v + (b[j] - v) * k; }); }
  function mix(c, k) { var r = k < .5 ? lerp(c, STRAW, k / .5) : lerp(STRAW, AMBER, (k - .5) / .5); return 'rgb(' + r.map(Math.round).join(',') + ')'; }
  var bolt = root.querySelector('.ma-bolt'), boltP = bolt.querySelectorAll('path'), glow = root.querySelector('.ma-glow'), flash = root.querySelector('.ma-flash');
  var PULSE = [0, 70, 150], PW = [1, .7, .95], pulseAt = 0;
  var cw = root.querySelector('.ma-cw');
  var fl = Array.prototype.slice.call(root.querySelectorAll('.ma-fl')), heat = root.querySelector('.ma-heat');
  var panel = root.querySelector('.ma-panel'), btn = root.querySelector('.ma-play');
  function el(n, a, p) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); p.appendChild(e); return e; }
  var gas = [], drops = [], bubs = [], i;
  for (i = 0; i < 46; i++) gas.push({ s: i / 46, o: Math.random() * 2 - 1, w: Math.random() * 6.28, e: el('rect', { width: 2.6, height: 2.6, rx: .6, opacity: .7 }, gasG) });
  for (i = 0; i < 16; i++) drops.push({ s: i / 16, org: false, e: el('use', { href: '#ma-sw', width: 10, height: 10 }, dropG) });
  for (i = 0; i < 10; i++) bubs.push({ x: 582 + Math.random() * 92, y: 372 - Math.random() * 50, r: 1.5 + Math.random() * 2.2, e: el('circle', { fill: '#eaf2fc', opacity: .85 }, bubG) });
  var t = 0, run = 0, last = null, playing = !matchMedia('(prefers-reduced-motion: reduce)').matches, nextSpark = 400, sparkT = -1e9;
  function at(path, L, s) { return path.getPointAtLength(((s % 1) + 1) % 1 * L); }
  // a lightning arc between the electrode tips: jagged by repeated midpoint displacement, with a fork or two,
  // re-struck twice within a strike so it flickers the way a discharge does
  function bend(a, b, r, n, out) {
    if (n === 0) { out.push(b); return; }
    var m = [(a[0] + b[0]) / 2 + (Math.random() * 2 - 1) * r * .35, (a[1] + b[1]) / 2 + (Math.random() * 2 - 1) * r];
    bend(a, m, r / 2, n - 1, out); bend(m, b, r / 2, n - 1, out);
  }
  function line(pts) { return 'M' + pts.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(' L'); }
  function shape() {
    var main = [[113, 119]]; bend([113, 119], [147, 119], 13, 4, main);
    var d = line(main), forks = 1 + (Math.random() < .5 ? 1 : 0), f;
    for (f = 0; f < forks; f++) {
      var s = main[3 + Math.floor(Math.random() * (main.length - 6))], up = Math.random() < .5 ? -1 : 1, br = [s], k;
      for (k = 1; k <= 3; k++) br.push([s[0] + (Math.random() * 2 - 1) * 4 * k, s[1] + up * (4 + Math.random() * 3) * k]);
      d += ' ' + line(br);
    }
    boltP.forEach(function (p) { p.setAttribute('d', d); });
  }
  function zap() { sparkT = t; pulseAt = 0; shape(); }
  function draw() {
    // the water's surface in the boiling flask
    var d = 'M560 ' + 330, x;
    for (x = 560; x <= 700; x += 6) d += ' L' + x + ' ' + (322 + Math.sin(x / 9 + t / 260) * 1.6).toFixed(2);
    water.setAttribute('d', d + ' L700 380 L560 380 Z');
    bubs.forEach(function (b) { b.e.setAttribute('cx', (b.x + Math.sin(t / 300 + b.r) * 1.5).toFixed(1)); b.e.setAttribute('cy', b.y.toFixed(1)); b.e.setAttribute('r', b.r); });
    gas.forEach(function (g) {
      var p = at(pg, LG, g.s), px = p.x, py = p.y;
      if (px < 140 && py > 56 && py < 204) { var half = Math.sqrt(Math.max(0, 78 * 78 - (py - 130) * (py - 130))) * .8; px += g.o * half * (.55 + .45 * Math.sin(t / 700 + g.w)); }
      else if (py < 250) { px += g.o * (py > 30 && px > 600 ? 3.5 : 0); py += g.o * (px < 600 && py < 30 ? 3.5 : 0); }
      // inside the condenser the vapor thins out as it condenses
      var f = px < 140 && py > 222 ? Math.min(1, (py - 222) / 44) : 0, sz = 2.6 * (1 - .5 * f);
      g.e.setAttribute('width', sz.toFixed(2)); g.e.setAttribute('height', sz.toFixed(2)); g.e.setAttribute('opacity', (.7 * (1 - f)).toFixed(2));
      g.e.setAttribute('x', (px - sz / 2).toFixed(1)); g.e.setAttribute('y', (py - sz / 2).toFixed(1));
    });
    drops.forEach(function (dr) {
      // a droplet forms in the condenser and grows to full size by the time it leaves the coil
      var p = at(pl, LL, dr.s), sc = p.x < 140 && p.y < 284 ? Math.max(.2, Math.min(1, (p.y - 238) / 46)) : 1;
      dr.e.setAttribute('width', (10 * sc).toFixed(2)); dr.e.setAttribute('height', (10 * sc).toFixed(2));
      dr.e.setAttribute('x', (p.x - 5 * sc).toFixed(1)); dr.e.setAttribute('y', (p.y - 5 * sc).toFixed(1)); dr.e.setAttribute('href', dr.org ? '#ma-so' : '#ma-sw'); });
    cw.setAttribute('stroke-dashoffset', (-t / 45).toFixed(1));
    fl.forEach(function (f, j) {
      var x = +f.dataset.x, s = 1 + .1 * Math.sin(t / 83 + j * 2.1) + .06 * Math.sin(t / 31 + j * 1.3) + .03 * Math.sin(t / 13 + j),
          w = 1 - .05 * Math.sin(t / 61 + j * 1.7), k = 4 * Math.sin(t / 140 + j * 2.6);
      f.setAttribute('transform', 'translate(' + x + ' 397) skewX(' + k.toFixed(2) + ') scale(' + w.toFixed(3) + ' ' + s.toFixed(3) + ') translate(' + (-x) + ' -397)');
    });
    heat.setAttribute('opacity', (.55 + .15 * Math.sin(t / 97) + .08 * Math.sin(t / 37)).toFixed(2));
    trap.setAttribute('stroke', mix([143, 178, 227], shown * TMAX));
    var since = t - sparkT, a = 0;
    while (pulseAt < PULSE.length - 1 && since >= PULSE[pulseAt + 1]) { pulseAt++; shape(); }
    PULSE.forEach(function (p, j) { if (since >= p) a = Math.max(a, PW[j] * Math.exp(-(since - p) / 40)); });
    if (a < .02) a = 0;
    bolt.setAttribute('opacity', a.toFixed(2)); glow.setAttribute('opacity', (a * .95).toFixed(2)); flash.setAttribute('opacity', (a * .08).toFixed(2));
  }
  function step(now) {
    if (!playing) { last = null; return; }
    if (last === null) last = now;
    var dt = Math.min(50, now - last); last = now; t += dt; run += dt;
    gas.forEach(function (g) { g.s = (g.s + dt / 9000) % 1; });
    drops.forEach(function (dr) {
      var s = dr.s + dt / 11000;
      if (dr.org && dr.s < sTrap && s >= sTrap) tint = Math.min(1, tint + .06);   // products left behind in the trap
      if (s >= 1) { s -= 1; dr.org = Math.random() < Math.min(.6, run / 40000); }
      dr.s = s;
    });
    shown += (tint - shown) * Math.min(1, dt / 600);
    bubs.forEach(function (b) { b.y -= dt * (.012 + b.r * .004); if (b.y < 324) { b.y = 372 - Math.random() * 6; b.x = 582 + Math.random() * 92; } });
    if (t > nextSpark) { zap(); nextSpark = t + 900 + Math.random() * 1100; }
    draw(); requestAnimationFrame(step);
  }
  function setPlay(on) {
    playing = on; root.classList.toggle('paused', !on);
    btn.innerHTML = on ? '<svg viewBox="0 0 12 12"><rect x="2" y="1" width="3" height="10"/><rect x="7" y="1" width="3" height="10"/></svg>Pause'
                       : '<svg viewBox="0 0 12 12"><path d="M2 1 L11 6 L2 11 Z"/></svg>Play';
    btn.setAttribute('aria-label', on ? 'Pause the animation' : 'Play the animation');
    if (on) requestAnimationFrame(step);
  }
  btn.addEventListener('click', function () { setPlay(!playing); });
  var hots = Array.prototype.slice.call(root.querySelectorAll('.ma-hot')), sel = null;
  function show(p) {
    sel = p; hots.forEach(function (h) { var on = h.dataset.p === p; h.classList.toggle('on', on); h.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    var x = p ? P[p] : REST; panel.innerHTML = '<b>' + x[0] + '</b>' + x[1]; panel.classList.toggle('sel', !!p);
  }
  hots.forEach(function (h) {
    function go() { show(sel === h.dataset.p ? null : h.dataset.p); }
    h.addEventListener('click', go);
    h.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
  root.addEventListener('keydown', function (e) { if (e.key === 'Escape' && sel) show(null); });
  show(null); shape(); sparkT = -1e9; pulseAt = PULSE.length; draw(); setPlay(playing);
  // stop drawing while the figure is off screen
  if ('IntersectionObserver' in window) {
    var want = playing;
    new IntersectionObserver(function (es) { es.forEach(function (e) {
      if (!e.isIntersecting) { want = playing; if (playing) setPlay(false); } else if (want && !playing) setPlay(true);
    }); }).observe(root);
    btn.addEventListener('click', function () { want = playing; });
  }
})();
"""

DROP_DEFS = """
  <radialGradient id="ma-dw" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#e6f1ff"/><stop offset=".35" stop-color="#6c9be6"/><stop offset="1" stop-color="#1f4aa6"/></radialGradient>
  <radialGradient id="ma-do" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#fff0d6"/><stop offset=".35" stop-color="#e5a04f"/><stop offset="1" stop-color="#9a5418"/></radialGradient>
  <symbol id="ma-sw" viewBox="-5 -5 10 10" overflow="visible"><circle r="4.2" fill="url(#ma-dw)" stroke="#173c8a" stroke-width=".5"/><ellipse cx="-1.5" cy="-1.7" rx="1.3" ry=".8" fill="#fff" opacity=".85" transform="rotate(-30 -1.5 -1.7)"/></symbol>
  <symbol id="ma-so" viewBox="-5 -5 10 10" overflow="visible"><circle r="4.2" fill="url(#ma-do)" stroke="#7a3f10" stroke-width=".5"/><circle cx=".9" cy="1" r=".75" fill="#6b3410"/><circle cx="2.1" cy="-.3" r=".55" fill="#6b3410"/><circle cx="-.4" cy="2.3" r=".5" fill="#6b3410"/><ellipse cx="-1.5" cy="-1.7" rx="1.3" ry=".8" fill="#fff" opacity=".85" transform="rotate(-30 -1.5 -1.7)"/></symbol>"""

def key_item(sym, grad, label):
    return (f'<span><svg viewBox="-5 -5 10 10" aria-hidden="true"><use href="#{sym}" width="10" height="10" x="-5" y="-5"/></svg>{label}</span>')

KEY = ('<div class="ma-key">' + key_item("ma-sw", "ma-dw", "Water") +
       key_item("ma-so", "ma-do", "Water with new organic molecules") + '</div>')

def widget(img):
    import json
    js = JS.replace("__PARTS__", json.dumps(PARTS)).replace("__REST__", json.dumps(REST))
    return (f'<div class="mua" id="mua">\n<style>{CSS}</style>\n'
            f'<div class="ma-head"><p class="ma-title">The Miller-Urey Apparatus</p>{KEY}<button type="button" class="ma-play"></button></div>\n'
            f'<div class="ma-stage">{svg()}<div class="ma-panel" aria-live="polite"></div></div>\n'
            f'<noscript>{img}</noscript>\n<script>{js}</script>\n</div>')
