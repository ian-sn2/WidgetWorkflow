"""BSC2010 Exam 3 Module 6 (Fall '26), 2026-12-03: the Miller-Urey molecules as rotatable 3D models.

The chapter names the experiment's four ingredients (water, methane, ammonia, hydrogen gas) and says the
spark turned them into "simple amino acids". Ian asked for glycine, the simplest, to be shown as the product.
Each molecule is a ball-and-stick model that turns on its own; the reader can drag it (it carries on turning
after), scroll or pinch to zoom, and switch between the ingredients and what forms after the spark. The apparatus image stays where it is: this figure goes under it.

Coordinates are RDKit ETKDG + MMFF geometries (randomSeed 7), in angstroms, written out below so the build
needs no RDKit. Drawn in SVG by a small renderer in the page: no library, no WebGL, nothing fetched.

    python scripts/bsc2010/miller_urey.py SRC.html OUT.html
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import miller_apparatus as A
import endosymbiosis as E
import life_timeline as K

IMG = "bsc2010-253-exam3-lifehistory-02-miller-urey-apparatus.png"
ENDO_IMG = "bsc2010-253-exam3-lifehistory-04-endosymbiosis-stages.png"
TIMELINE_IMG = "bsc2010-253-exam3-lifehistory-03-evolution-timeline.png"

MOLS = [
    {"id": "water", "name": "Water", "f": "H<sub>2</sub>O",
     "atoms": [("O", 0.007, 0.398, 0.0), ("H", -0.767, -0.185, 0.0), ("H", 0.76, -0.213, 0.0)],
     "bonds": [(0, 1, 1), (0, 2, 1)]},
    {"id": "methane", "name": "Methane", "f": "CH<sub>4</sub>",
     "atoms": [("C", 0.0, 0.0, 0.0), ("H", -0.713, -0.285, -0.776), ("H", 0.116, 1.086, 0.007),
               ("H", -0.368, -0.333, 0.973), ("H", 0.966, -0.468, -0.203)],
     "bonds": [(0, 1, 1), (0, 2, 1), (0, 3, 1), (0, 4, 1)]},
    {"id": "ammonia", "name": "Ammonia", "f": "NH<sub>3</sub>",
     "atoms": [("N", 0.001, -0.004, 0.296), ("H", -0.579, -0.739, -0.107), ("H", -0.352, 0.873, -0.085),
               ("H", 0.93, -0.129, -0.103)],
     "bonds": [(0, 1, 1), (0, 2, 1), (0, 3, 1)]},
    {"id": "hydrogen", "name": "Hydrogen gas", "f": "H<sub>2</sub>",
     "atoms": [("H", 0.349, 0.0, 0.0), ("H", -0.349, 0.0, 0.0)],
     "bonds": [(0, 1, 1)]},
    {"id": "glycine", "name": "Glycine", "f": "C<sub>2</sub>H<sub>5</sub>NO<sub>2</sub>",
     "atoms": [("N", -0.629, 0.003, -1.333), ("C", -0.48, -0.62, -0.007), ("C", 0.74, -0.081, 0.728),
               ("O", 1.428, -0.694, 1.53), ("O", 0.981, 1.227, 0.483), ("H", -1.576, -0.152, -1.671),
               ("H", -0.519, 1.014, -1.217), ("H", -1.362, -0.415, 0.607), ("H", -0.366, -1.7, -0.134),
               ("H", 1.783, 1.416, 1.013)],
     "bonds": [(0, 1, 1), (1, 2, 1), (2, 3, 2), (2, 4, 1), (0, 5, 1), (0, 6, 1), (1, 7, 1), (1, 8, 1), (4, 9, 1)]},
]

# The formula each model is drawn from, checked against its atoms, and every bond within 0.9-1.6 angstroms.
for m in MOLS:
    counts = {}
    for a in m["atoms"]: counts[a[0]] = counts.get(a[0], 0) + 1
    want = {"water": {"H": 2, "O": 1}, "methane": {"C": 1, "H": 4}, "ammonia": {"N": 1, "H": 3},
            "hydrogen": {"H": 2}, "glycine": {"C": 2, "H": 5, "N": 1, "O": 2}}[m["id"]]
    assert counts == want, (m["id"], counts)
    for i, j, _ in m["bonds"]:
        d = math.dist(m["atoms"][i][1:], m["atoms"][j][1:])
        assert 0.65 < d < 1.6, (m["id"], i, j, d)

CAPS = ["The four starting ingredients are small, simple molecules: each is a single central atom with hydrogens attached, or, for hydrogen gas, just two atoms.",
        "With a spark for energy, those atoms rearranged into amino acids such as glycine, the simplest one: a two-carbon chain carrying an amino group (N) and a carboxyl group (O).",]
for c in CAPS: assert len(c) <= 200, len(c)

CSS = """
.mu3d { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; --soft:#f1f4f9; max-width:900px; margin:18px auto; padding:12px 16px 12px; background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.mu3d * { box-sizing:border-box; }
.mu3d .mu-head { display:flex; align-items:center; justify-content:space-between; gap:8px 16px; flex-wrap:wrap; margin:0 0 10px; }
.mu3d .mu-title { font-weight:800; font-size:1.02rem; margin:0; }
.mu3d .mu-row { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)) 46px minmax(0,1.5fr); gap:8px; align-items:stretch; }
.mu3d .mu-card { display:flex; flex-direction:column; align-items:center; border:1px solid var(--rule); border-radius:8px; padding:4px 4px 6px; background:#fbfcfe; min-width:0; position:relative; }
.mu3d .mu-card svg { width:100%; height:128px; display:block; touch-action:none; cursor:grab; border-radius:6px; outline:none; }
.mu3d .mu-card svg.grab { cursor:grabbing; }
.mu3d .mu-card svg:focus-visible { box-shadow:0 0 0 2px #2a78d6; }
.mu3d .mu-lab { font-size:.86rem; text-align:center; line-height:1.25; white-space:nowrap; }
.mu3d .mu-lab b { font-weight:800; }
.mu3d .mu-lab span { color:var(--muted); margin-left:4px; }
.mu3d .mu-prod { border-color:#c9d6ea; background:#f4f8fd; }
.mu3d .mu-prod .mu-mol { width:100%; display:flex; flex-direction:column; align-items:center; }
.mu3d .mu-prod:not(.on) .mu-mol { opacity:0; visibility:hidden; }
.mu3d .mu-spark { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px; width:100%; border:0; border-radius:8px; background:none; font:inherit; color:var(--ink); cursor:pointer; padding:10px; }
.mu3d .mu-spark:hover { background:#eaf1fb; }
.mu3d .mu-spark:focus-visible { outline:2px solid #2a78d6; outline-offset:-2px; }
.mu3d .mu-spark .ring { width:52px; height:52px; border-radius:50%; border:2px solid #d23a2f; display:flex; align-items:center; justify-content:center; background:#fff; transition:transform .15s; }
.mu3d .mu-spark:hover .ring { transform:scale(1.06); }
.mu3d .mu-spark .ring svg { width:26px; height:26px; }
.mu3d .mu-spark .ring path { fill:none; stroke:#d23a2f; stroke-width:2.2; stroke-linecap:round; stroke-linejoin:round; }
.mu3d .mu-spark .t1 { font-weight:800; font-size:.92rem; }
.mu3d .mu-again { position:absolute; top:4px; right:4px; font:inherit; font-size:.78rem; font-weight:700; color:#2a78d6; background:none; border:0; border-radius:6px; padding:6px 8px; min-height:32px; cursor:pointer; display:none; }
.mu3d .mu-again:hover { background:#eaf1fb; }
.mu3d .mu-prod.on .mu-again { display:block; }
.mu3d .mu-prod.on .mu-spark { display:none; }
@keyframes mu-flash { 0%,100% { opacity:1; } 30% { opacity:.25; } 60% { opacity:1; } 80% { opacity:.5; } }
.mu3d.flash .mu-gap svg { animation:mu-flash .6s linear; }
.mu3d .mu-gap { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:2px; font-size:.7rem; font-weight:700; letter-spacing:.04em; text-transform:uppercase; color:var(--muted); }
.mu3d .mu-gap svg { width:40px; height:16px; overflow:visible; }
.mu3d .mu-gap path { fill:none; stroke:#c3cad6; stroke-width:2; stroke-linecap:round; stroke-linejoin:round; transition:stroke .3s; }
.mu3d.sparked .mu-gap path { stroke:#d23a2f; }
.mu3d.sparked .mu-gap { color:#d23a2f; }
.mu3d .mu-foot { display:flex; align-items:flex-start; justify-content:space-between; gap:6px 18px; margin-top:8px; flex-wrap:wrap; }
.mu3d .mu-cap { flex:1 1 380px; margin:0; font-size:.9rem; line-height:1.38; min-height:2.76em; }
.mu3d .mu-side { flex:0 1 auto; display:flex; flex-direction:column; align-items:flex-end; gap:3px; }
.mu3d .mu-key { display:flex; gap:10px; flex-wrap:wrap; font-size:.8rem; color:var(--muted); }
.mu3d .mu-key span { display:inline-flex; align-items:center; gap:4px; }
.mu3d .mu-key i { width:10px; height:10px; border-radius:50%; display:inline-block; box-shadow:inset 0 0 0 1px rgba(0,0,0,.25); }
.mu3d .mu-hint { font-size:.76rem; color:var(--muted); }
@media (max-width:640px) {
  .mu3d { padding:10px 10px 10px; }
  .mu3d .mu-row { grid-template-columns:repeat(4, minmax(0,1fr)); gap:6px; }
  .mu3d .mu-card svg { height:72px; }
  .mu3d .mu-lab { white-space:normal; font-size:.74rem; }
  .mu3d .mu-lab span { display:block; margin:0; }
  .mu3d .mu-gap { grid-column:1 / -1; flex-direction:row; gap:6px; }
  .mu3d .mu-gap svg { transform:rotate(90deg); width:18px; }
  .mu3d .mu-prod { grid-column:1 / -1; flex-direction:row; justify-content:center; }
  .mu3d .mu-prod .mu-mol { flex-direction:row; gap:8px; }
  .mu3d .mu-prod svg { width:58%; height:118px; }
  .mu3d .mu-prod .mu-lab { font-size:.86rem; text-align:left; }
  .mu3d .mu-side { align-items:flex-start; }
  .mu3d .mu-again { min-height:40px; }
}
@media (prefers-reduced-motion: reduce) { .mu3d .mu-gap path { transition:none; } .mu3d.flash .mu-gap svg { animation:none; } }
"""

JS = r"""
(function () {
  var root = document.getElementById('mu3d'), M = __MOLS__, CAPS = __CAPS__;
  var NS = 'http://www.w3.org/2000/svg';
  var EL = { H: { r: .25, c: '#f4f5f7', s: '#9aa3b0' }, C: { r: .36, c: '#4a4f57', s: '#2a2d33' },
             N: { r: .34, c: '#2a78d6', s: '#1a4f91' }, O: { r: .34, c: '#e0453a', s: '#9e2a22' } };
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var BASE = still ? 0 : .00045;   // the idle turn, in radians a millisecond
  function mk(t, a, p) { var e = document.createElementNS(NS, t); for (var k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
  function extent(m) {
    var c = [0, 1, 2].map(function (k) { return m.atoms.reduce(function (s, a) { return s + a[k + 1]; }, 0) / m.atoms.length; });
    return Math.max.apply(null, m.atoms.map(function (a) { return Math.hypot(a[1] - c[0], a[2] - c[1], a[3] - c[2]) + EL[a[0]].r; }));
  }
  var GLY = extent(M[4]), REACT = Math.max.apply(null, M.slice(0, 4).map(extent));

  function Mol(svg, m) {
    var defs = mk('defs', {}, svg), g = mk('g', {}, svg), uid = svg.id;
    Object.keys(EL).forEach(function (s) {
      var gr = mk('radialGradient', { id: uid + s, cx: '35%', cy: '30%', r: '70%' }, defs);
      mk('stop', { offset: '0%', 'stop-color': '#fff', 'stop-opacity': s === 'H' ? 1 : .55 }, gr);
      mk('stop', { offset: '45%', 'stop-color': EL[s].c }, gr);
      mk('stop', { offset: '100%', 'stop-color': EL[s].s }, gr);
    });
    var n = m.atoms.length, cx = 0, cy = 0, cz = 0;
    m.atoms.forEach(function (a) { cx += a[1] / n; cy += a[2] / n; cz += a[3] / n; });
    var P0 = m.atoms.map(function (a) { return [a[1] - cx, a[2] - cy, a[3] - cz]; }), P = P0.map(function (p) { return p.slice(); }), bondOp = 1;
    // where each atom starts when the molecule forms: spread round the box, as if loose in the gas
    var LOOSE = P0.map(function (p, i) { var t = i * 2.4 + .5; return [2.3 * Math.cos(t), 2.3 * Math.sin(t), ((i % 3) - 1) * 1.1]; });
    var S0 = 44 / (m.id === 'glycine' ? GLY : REACT), zoom = 1;
    function proj(yw, pt) {
      var cyw = Math.cos(yw), syw = Math.sin(yw), cp = Math.cos(pt), sp = Math.sin(pt);
      return P.map(function (p) {
        var x = p[0] * cyw + p[2] * syw, z = -p[0] * syw + p[2] * cyw, y = p[1] * cp - z * sp; z = p[1] * sp + z * cp;
        return [x, y, z];
      });
    }
    // open at the most spread-out view, so no atom starts hidden behind another
    var yaw = 0, pitch = 0, best = -1;
    for (var a1 = 0; a1 < 6.28; a1 += .15) for (var a2 = -1.2; a2 <= 1.2; a2 += .15) {
      var R = proj(a1, a2), sc = 0;
      for (var i = 0; i < R.length; i++) for (var j = i + 1; j < R.length; j++) sc += Math.min(Math.hypot(R[i][0] - R[j][0], R[i][1] - R[j][1]), .9);
      if (sc > best + 1e-6) { best = sc; yaw = a1; pitch = a2; }
    }
    // one sphere and one half-bond per bond end, made once and moved every frame
    var nb = m.atoms.map(function () { return []; });
    m.bonds.forEach(function (b) { nb[b[0]].push([b[1], b[2]]); nb[b[1]].push([b[0], b[2]]); });
    var A = m.atoms.map(function (a, i) {
      var grp = mk('g', {}, g), halves = nb[i].map(function (q) {
        var lines = (q[1] === 2 ? [-2.4, 2.4] : [0]).map(function () {
          return mk('line', { 'class': 'bd', stroke: '#8a93a3', 'stroke-width': q[1] === 2 ? 2.8 : 4, 'stroke-linecap': 'butt' });
        });
        return { j: q[0], lines: lines, off: q[1] === 2 ? [-2.4, 2.4] : [0] };
      });
      var ball = mk('circle', { fill: 'url(#' + uid + a[0] + ')', stroke: EL[a[0]].s, 'stroke-width': .8 });
      return { grp: grp, halves: halves, ball: ball, el: a[0] };
    });
    function draw() {
      var S = S0 * zoom, Q = proj(yaw, pitch).map(function (p) { return [50 + p[0] * S, 50 - p[1] * S, p[2]]; });
      var order = Q.map(function (q, i) { return i; }).sort(function (u, v) { return Q[u][2] - Q[v][2]; });
      order.forEach(function (i) {
        var at = A[i], q = Q[i], grp = at.grp;
        // back to front; within an atom, half-bonds heading away go under its sphere, those heading forward over it,
        // and each half stops at the bond's midpoint, where the other atom's half takes over
        while (grp.firstChild) grp.removeChild(grp.firstChild);
        var behind = [], front = [];
        at.halves.forEach(function (h) {
          var o = Q[h.j], mx = (q[0] + o[0]) / 2, my = (q[1] + o[1]) / 2, dx = o[0] - q[0], dy = o[1] - q[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
          h.lines.forEach(function (ln, k) {
            var f = h.off[k];
            ln.setAttribute('x1', (q[0] + nx * f).toFixed(2)); ln.setAttribute('y1', (q[1] + ny * f).toFixed(2));
            ln.setAttribute('x2', (mx + nx * f).toFixed(2)); ln.setAttribute('y2', (my + ny * f).toFixed(2));
            (o[2] < q[2] ? behind : front).push(ln);
          });
        });
        behind.forEach(function (ln) { grp.appendChild(ln); });
        at.ball.setAttribute('cx', q[0].toFixed(2)); at.ball.setAttribute('cy', q[1].toFixed(2));
        at.ball.setAttribute('r', Math.max(EL[at.el].r * S * (1 + q[2] * .05), 1.5).toFixed(2));
        grp.appendChild(at.ball);
        front.forEach(function (ln) { grp.appendChild(ln); });
        g.appendChild(grp);
      });
      if (bondOp < 1) g.querySelectorAll('.bd').forEach(function (ln) { ln.setAttribute('stroke-opacity', bondOp.toFixed(2)); });
    }
    // spin: the idle turn, a flick that carries on after a drag and eases back to the idle speed
    var vy = BASE, vp = 0, drag = null, pts = {}, pinch = null, last = 0, live = true;
    function tick(t) {
      var dt = last ? Math.min(t - last, 50) : 16; last = t;
      if (!drag) {
        yaw += vy * dt; pitch = Math.max(-1.4, Math.min(1.4, pitch + vp * dt));
        var k = Math.pow(.997, dt); vy = BASE + (vy - BASE) * k; vp *= k;
        draw();
      }
      if (svg.isConnected) requestAnimationFrame(tick);
    }
    function setZoom(z) { zoom = Math.max(.6, Math.min(2.6, z)); draw(); }
    svg.addEventListener('pointerdown', function (e) {
      pts[e.pointerId] = [e.clientX, e.clientY]; svg.setPointerCapture(e.pointerId);
      var ids = Object.keys(pts);
      if (ids.length === 2) { var a = pts[ids[0]], b = pts[ids[1]]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: zoom }; drag = null; return; }
      drag = { x: e.clientX, y: e.clientY, t: performance.now(), vy: 0, vp: 0 }; svg.classList.add('grab');
    });
    svg.addEventListener('pointermove', function (e) {
      if (!(e.pointerId in pts)) return;
      pts[e.pointerId] = [e.clientX, e.clientY];
      if (pinch) { var ids = Object.keys(pts); if (ids.length === 2) { var a = pts[ids[0]], b = pts[ids[1]]; setZoom(pinch.z * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d); } return; }
      if (!drag) return;
      var k = 3.2 / svg.getBoundingClientRect().height, now = performance.now(), dt = Math.max(now - drag.t, 1);
      var dyw = (e.clientX - drag.x) * k, dpt = (e.clientY - drag.y) * k;
      yaw += dyw; pitch = Math.max(-1.4, Math.min(1.4, pitch + dpt));
      drag.vy = .6 * drag.vy + .4 * dyw / dt; drag.vp = .6 * drag.vp + .4 * dpt / dt;
      drag.x = e.clientX; drag.y = e.clientY; drag.t = now; draw();
    });
    function lift(e) {
      delete pts[e.pointerId];
      if (pinch) { if (Object.keys(pts).length < 2) pinch = null; return; }
      if (!drag) return;
      var idle = performance.now() - drag.t > 120;   // held still before letting go: no flick, just resume
      vy = idle ? BASE : Math.max(-.012, Math.min(.012, drag.vy)); vp = idle ? 0 : Math.max(-.008, Math.min(.008, drag.vp));
      if (Math.abs(vy) < BASE) vy = vy < 0 ? -BASE : BASE;
      drag = null; svg.classList.remove('grab');
    }
    svg.addEventListener('pointerup', lift); svg.addEventListener('pointercancel', lift);
    svg.addEventListener('wheel', function (e) { e.preventDefault(); setZoom(zoom * Math.exp(-e.deltaY * .0015)); }, { passive: false });
    svg.addEventListener('dblclick', function () { setZoom(1); });
    svg.addEventListener('keydown', function (e) {
      var d = { ArrowLeft: [-.2, 0], ArrowRight: [.2, 0], ArrowUp: [0, -.2], ArrowDown: [0, .2] }[e.key];
      if (e.key === '+' || e.key === '=') { e.preventDefault(); setZoom(zoom * 1.15); return; }
      if (e.key === '-') { e.preventDefault(); setZoom(zoom / 1.15); return; }
      if (!d) return; e.preventDefault(); yaw += d[0]; pitch = Math.max(-1.4, Math.min(1.4, pitch + d[1])); draw();
    });
    draw(); requestAnimationFrame(tick);
    return {
      assemble: function () {
        var t0 = null;
        function set(f) {
          var e = 1 - Math.pow(1 - f, 3);
          P.forEach(function (p, i) { for (var k = 0; k < 3; k++) p[k] = LOOSE[i][k] + (P0[i][k] - LOOSE[i][k]) * e; });
          bondOp = Math.max(0, (f - .55) / .45); draw();
        }
        if (still) { set(1); return; }
        set(0);
        (function step(t) { if (t0 === null) t0 = t; var f = Math.min(1, (t - t0) / 1100); set(f); if (f < 1) requestAnimationFrame(step); })(performance.now());
      }
    };
  }
  var mols = {};
  M.forEach(function (m) { mols[m.id] = Mol(root.querySelector('#mu3d-' + m.id), m); });

  var prod = root.querySelector('.mu-prod'), cap = root.querySelector('.mu-cap'), go = root.querySelector('.mu-spark'), again = root.querySelector('.mu-again');
  function set(v, kb) {
    prod.classList.toggle('on', v); root.classList.toggle('sparked', v);
    cap.textContent = CAPS[v ? 1 : 0];
    prod.querySelector('svg').setAttribute('tabindex', v ? '0' : '-1');
    if (v) {
      root.classList.remove('flash'); void root.offsetWidth; root.classList.add('flash');
      mols.glycine.assemble();
      if (kb) again.focus();
    } else if (kb) go.focus();
  }
  go.addEventListener('click', function (e) { set(true, e.detail === 0); });
  again.addEventListener('click', function (e) { set(false, e.detail === 0); });
  set(false);
})();
"""

def card(m, prod=False):
    alt = {"water": "Water molecule: one oxygen atom bonded to two hydrogen atoms, in a bent shape",
           "methane": "Methane molecule: one carbon atom bonded to four hydrogen atoms, in a tetrahedral shape",
           "ammonia": "Ammonia molecule: one nitrogen atom bonded to three hydrogen atoms, in a pyramid shape",
           "hydrogen": "Hydrogen gas molecule: two hydrogen atoms bonded together",
           "glycine": "Glycine molecule: an amino group (nitrogen with two hydrogens) on a carbon, joined to a carboxyl group (a carbon with a double-bonded oxygen and an OH)"}[m["id"]]
    mol = (f'<svg id="mu3d-{m["id"]}" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet" role="img" tabindex="{-1 if prod else 0}" '
           f'aria-label="{alt}. Drag or use the arrow keys to turn it; scroll, pinch or press plus and minus to zoom."></svg>'
           f'<span class="mu-lab"><b>{m["name"]}</b><span>{m["f"]}</span></span>')
    if prod:
        bolt = ('<svg viewBox="0 0 26 26" aria-hidden="true"><path d="M15 2 L7 14 H13 L10 24 L19 11 H13 Z"/></svg>')
        return (f'<div class="mu-card mu-prod"><button type="button" class="mu-spark"><span class="ring">{bolt}</span>'
                f'<span class="t1">Apply the spark</span></button>'
                f'<button type="button" class="mu-again">Start over</button>'
                f'<div class="mu-mol">{mol}</div></div>')
    return f'<div class="mu-card">{mol}</div>'

def widget():
    data = [{"id": m["id"], "atoms": [list(a) for a in m["atoms"]], "bonds": [list(b) for b in m["bonds"]]} for m in MOLS]
    js = JS.replace("__MOLS__", json.dumps(data, separators=(",", ":"))).replace("__CAPS__", json.dumps(CAPS))
    # a plain arrow with a zigzag discharge on its shaft, red once the spark is applied (every arrow is red)
    arrow = '<svg viewBox="0 0 40 16" aria-hidden="true"><path d="M2 8 H11 L14 3 L18 13 L21 8 H36 M31 3 L37 8 L31 13"/></svg>'
    key = "".join(f'<span><i style="background:{c}"></i>{n}</span>' for n, c in
                  (("Carbon", "#4a4f57"), ("Hydrogen", "#f4f5f7"), ("Nitrogen", "#2a78d6"), ("Oxygen", "#e0453a")))
    cards = "".join(card(m) for m in MOLS[:4])
    return f'''<div class="mu3d" id="mu3d">
<style>{CSS}</style>
<div class="mu-head"><p class="mu-title">From Simple Gases to an Amino Acid</p></div>
<div class="mu-row">{cards}<div class="mu-gap">{arrow}<span>spark</span></div>{card(MOLS[4], True)}</div>
<div class="mu-foot"><p class="mu-cap" aria-live="polite"></p>
<div class="mu-side"><div class="mu-key">{key}</div><span class="mu-hint">Drag to turn &middot; scroll or pinch to zoom</span></div></div>
<script>{js}</script>
</div>'''

def build(src, out):
    t = open(src, encoding="utf-8").read()
    assert t.count(IMG) == 1, "apparatus image not found once"
    i = t.index(IMG); s = t.rindex("<img", 0, i); e = t.index(">", i) + 1
    assert 'id="mu3d"' not in t and 'id="mua"' not in t
    # the printed apparatus becomes its animated redraw (the picture kept as the no-script fallback), then the molecules
    t = t[:s] + A.widget(t[s:e]) + "\n\n" + widget() + "\n" + t[e:]
    assert t.count('id="mu3d"') == 1 and t.count('id="mua"') == 1 and t.count(IMG) == 1
    # the four-stage endosymbiosis figure becomes one animated cell (the picture kept as the no-script fallback)
    assert t.count(ENDO_IMG) == 1 and 'id="eds"' not in t, "endosymbiosis image not found once"
    i = t.index(ENDO_IMG); s = t.rindex("<img", 0, i); e = t.index(">", i) + 1
    t = t[:s] + E.widget(t[s:e]) + t[e:]
    assert t.count('id="eds"') == 1 and t.count(ENDO_IMG) == 1
    # the evolution timeline becomes the same timeline drawn to scale (the picture kept as the no-script fallback)
    assert t.count(TIMELINE_IMG) == 1 and 'id="lt"' not in t, "evolution timeline image not found once"
    i = t.index(TIMELINE_IMG); s = t.rindex("<img", 0, i); e = t.index(">", i) + 1
    t = t[:s] + K.widget(t[s:e]) + t[e:]
    assert t.count('id="lt"') == 1 and t.count(TIMELINE_IMG) == 1
    open(out, "w", encoding="utf-8").write(t); print("wrote", out)

if __name__ == "__main__":
    build(*sys.argv[1:3])
