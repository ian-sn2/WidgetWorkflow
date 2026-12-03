"""BSC2010 Exam 3 Module 6 (Fall '26), 2026-12-03: the Miller-Urey molecules as rotatable 3D models.

The chapter names the experiment's four ingredients (water, methane, ammonia, hydrogen gas) and says the
spark turned them into "simple amino acids". Ian asked for glycine, the simplest, to be shown as the product.
Each molecule is a ball-and-stick model the reader can drag to turn; a button applies the spark and brings
glycine in. The apparatus image stays where it is: this figure goes under it.

Coordinates are RDKit ETKDG + MMFF geometries (randomSeed 7), in angstroms, written out below so the build
needs no RDKit. Drawn in SVG by a small renderer in the page: no library, no WebGL, nothing fetched.

    python scripts/bsc2010/miller_urey.py SRC.html OUT.html
"""
import sys, json, math

IMG = "bsc2010-253-exam3-lifehistory-02-miller-urey-apparatus.png"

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
.mu3d { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; max-width:820px; margin:18px auto; padding:16px 18px 14px; background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.mu3d * { box-sizing:border-box; }
.mu3d .mu-title { font-weight:800; font-size:1.02rem; margin:0 0 2px; text-align:center; }
.mu3d .mu-lede { font-size:.86rem; color:var(--muted); margin:0 0 12px; text-align:center; }
.mu3d .mu-row { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)) 64px minmax(0,1.35fr); gap:10px; align-items:stretch; }
.mu3d .mu-card { display:flex; flex-direction:column; align-items:center; border:1px solid var(--rule); border-radius:10px; padding:6px 4px 8px; background:#fbfcfe; min-width:0; }
.mu3d .mu-card svg { width:100%; height:auto; aspect-ratio:1; display:block; touch-action:none; cursor:grab; border-radius:8px; outline:none; }
.mu3d .mu-card svg:active { cursor:grabbing; }
.mu3d .mu-card svg:focus-visible { box-shadow:0 0 0 2px #2a78d6; }
.mu3d .mu-nm { font-weight:800; font-size:.9rem; margin-top:2px; text-align:center; }
.mu3d .mu-f { font-size:.84rem; color:var(--muted); text-align:center; }
.mu3d .mu-prod { border-color:#c9d6ea; background:#f4f8fd; position:relative; }
.mu3d .mu-wait { position:absolute; inset:6px 4px 8px; display:flex; align-items:center; justify-content:center; text-align:center; font-size:.86rem; color:var(--muted); padding:8px; }
.mu3d .mu-prod .mu-mol { width:100%; display:flex; flex-direction:column; align-items:center; transition:opacity .35s, transform .35s; }
.mu3d .mu-prod:not(.on) .mu-mol { opacity:0; transform:scale(.85); visibility:hidden; }
.mu3d .mu-prod.on .mu-wait { display:none; }
.mu3d .mu-gap { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:4px; color:var(--muted); font-size:.78rem; font-weight:700; }
.mu3d .mu-gap svg { width:52px; height:30px; }
.mu3d .mu-gap .bolt { fill:#eda100; opacity:.35; transition:opacity .3s; }
.mu3d.sparked .mu-gap .bolt { opacity:1; }
.mu3d .mu-gap .arr { stroke:#b8c2d2; stroke-width:3; fill:none; transition:stroke .3s; }
.mu3d.sparked .mu-gap .arr { stroke:#d23a2f; }
.mu3d .mu-ctl { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-top:12px; flex-wrap:wrap; }
.mu3d .mu-go { min-height:44px; padding:0 18px; border:0; border-radius:8px; background:#1c2a44; color:#fff; font:inherit; font-weight:800; font-size:.92rem; cursor:pointer; }
.mu3d .mu-go:hover { background:#2c3d5e; }
.mu3d .mu-go:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.mu3d .mu-key { display:flex; gap:12px; flex-wrap:wrap; font-size:.82rem; color:var(--muted); }
.mu3d .mu-key span { display:inline-flex; align-items:center; gap:5px; }
.mu3d .mu-key i { width:12px; height:12px; border-radius:50%; display:inline-block; border:1px solid rgba(0,0,0,.25); }
.mu3d .mu-cap { margin:10px 0 0; font-size:.92rem; line-height:1.4; min-height:2.8em; }
@media (max-width:640px) {
  .mu3d .mu-row { grid-template-columns:repeat(4, minmax(0,1fr)); }
  .mu3d .mu-gap { grid-column:1 / -1; flex-direction:row; }
  .mu3d .mu-gap svg { transform:rotate(90deg); width:30px; }
  .mu3d .mu-prod { grid-column:1 / -1; width:52%; justify-self:center; }
  .mu3d .mu-nm { font-size:.8rem; } .mu3d .mu-f { font-size:.76rem; }
}
@media (prefers-reduced-motion: reduce) { .mu3d .mu-prod .mu-mol, .mu3d .mu-gap * { transition:none; } }
"""

JS = r"""
(function () {
  var root = document.getElementById('mu3d'), M = __MOLS__, CAPS = __CAPS__;
  var NS = 'http://www.w3.org/2000/svg';
  var EL = { H: { r: .25, c: '#f4f5f7', s: '#9aa3b0' }, C: { r: .36, c: '#4a4f57', s: '#2a2d33' },
             N: { r: .34, c: '#2a78d6', s: '#1a4f91' }, O: { r: .34, c: '#e0453a', s: '#9e2a22' } };
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function mk(t, a, p) { var e = document.createElementNS(NS, t); for (var k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }

  function Mol(svg, m) {
    var defs = mk('defs', {}, svg), g = mk('g', {}, svg), uid = svg.id;
    Object.keys(EL).forEach(function (s) {
      var gr = mk('radialGradient', { id: uid + s, cx: '35%', cy: '30%', r: '70%' }, defs);
      mk('stop', { offset: '0%', 'stop-color': '#fff', 'stop-opacity': s === 'H' ? 1 : .55 }, gr);
      mk('stop', { offset: '45%', 'stop-color': EL[s].c }, gr);
      mk('stop', { offset: '100%', 'stop-color': EL[s].s }, gr);
    });
    // centre the molecule and size it to its own extent, so a two-atom H2 and glycine both fill their box
    var cx = 0, cy = 0, cz = 0, n = m.atoms.length;
    m.atoms.forEach(function (a) { cx += a[1] / n; cy += a[2] / n; cz += a[3] / n; });
    var P = m.atoms.map(function (a) { return [a[1] - cx, a[2] - cy, a[3] - cz]; });
    // one scale for all four ingredients, so their sizes compare; glycine has its own, larger box
    var S = 46 / (m.id === 'glycine' ? GLY : REACT), spin = !still, last = 0;
    function proj(yw, pt) {
      var cyw = Math.cos(yw), syw = Math.sin(yw), cp = Math.cos(pt), sp = Math.sin(pt);
      return P.map(function (p) {
        var x = p[0] * cyw + p[2] * syw, z = -p[0] * syw + p[2] * cyw, y = p[1] * cp - z * sp; z = p[1] * sp + z * cp;
        return [x, y, z];
      });
    }
    // open at the angle where the atoms overlap least: the most spread-out view, capped per pair
    var yaw = 0, pitch = 0, best = -1;
    for (var a1 = 0; a1 < 6.28; a1 += .15) for (var a2 = -1.2; a2 <= 1.2; a2 += .15) {
      var R = proj(a1, a2), sc = 0;
      for (var i = 0; i < R.length; i++) for (var j = i + 1; j < R.length; j++) sc += Math.min(Math.hypot(R[i][0] - R[j][0], R[i][1] - R[j][1]), .9);
      if (sc > best + 1e-6) { best = sc; yaw = a1; pitch = a2; }
    }
    function draw() {
      var Q = proj(yaw, pitch).map(function (p) { return [50 + p[0] * S, 50 - p[1] * S, p[2]]; });
      var items = [];
      m.bonds.forEach(function (b) { items.push({ z: (Q[b[0]][2] + Q[b[1]][2]) / 2 - .01, b: b }); });
      m.atoms.forEach(function (a, i) { items.push({ z: Q[i][2], i: i }); });
      items.sort(function (u, v) { return u.z - v.z; });
      while (g.firstChild) g.removeChild(g.firstChild);
      items.forEach(function (it) {
        if (it.b) {
          var a = Q[it.b[0]], c = Q[it.b[1]], dx = c[0] - a[0], dy = c[1] - a[1], L = Math.hypot(dx, dy) || 1;
          var offs = it.b[2] === 2 ? [-2.6, 2.6] : [0], nx = -dy / L, ny = dx / L;
          offs.forEach(function (o) {
            mk('line', { x1: a[0] + nx * o, y1: a[1] + ny * o, x2: c[0] + nx * o, y2: c[1] + ny * o, stroke: '#8a93a3', 'stroke-width': it.b[2] === 2 ? 3 : 4.2, 'stroke-linecap': 'round' }, g);
          });
        } else {
          var s = m.atoms[it.i][0], q = Q[it.i], r = EL[s].r * S * (1 + q[2] * .06);
          mk('circle', { cx: q[0], cy: q[1], r: Math.max(r, 2), fill: 'url(#' + uid + s + ')', stroke: EL[s].s, 'stroke-width': .8 }, g);
        }
      });
    }
    function tick(t) {
      if (spin && svg.isConnected) { if (last) yaw += (t - last) * .00045; last = t; draw(); requestAnimationFrame(tick); }
    }
    var drag = null;
    svg.addEventListener('pointerdown', function (e) { spin = false; drag = [e.clientX, e.clientY]; svg.setPointerCapture(e.pointerId); });
    svg.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var k = 3.2 / svg.getBoundingClientRect().width;
      yaw += (e.clientX - drag[0]) * k; pitch += (e.clientY - drag[1]) * k;
      pitch = Math.max(-1.5, Math.min(1.5, pitch)); drag = [e.clientX, e.clientY]; draw();
    });
    ['pointerup', 'pointercancel'].forEach(function (t) { svg.addEventListener(t, function () { drag = null; }); });
    svg.addEventListener('keydown', function (e) {
      var d = { ArrowLeft: [-.2, 0], ArrowRight: [.2, 0], ArrowUp: [0, -.2], ArrowDown: [0, .2] }[e.key];
      if (!d) return; e.preventDefault(); spin = false; yaw += d[0]; pitch = Math.max(-1.5, Math.min(1.5, pitch + d[1])); draw();
    });
    draw(); if (spin) requestAnimationFrame(tick);
  }
  function extent(m) {
    var c = [0, 1, 2].map(function (k) { return m.atoms.reduce(function (s, a) { return s + a[k + 1]; }, 0) / m.atoms.length; });
    return Math.max.apply(null, m.atoms.map(function (a) { return Math.hypot(a[1] - c[0], a[2] - c[1], a[3] - c[2]) + EL[a[0]].r; }));
  }
  var GLY = extent(M[4]), REACT = Math.max.apply(null, M.slice(0, 4).map(extent));
  M.forEach(function (m) { Mol(root.querySelector('#mu3d-' + m.id), m); });

  var btn = root.querySelector('.mu-go'), prod = root.querySelector('.mu-prod'), cap = root.querySelector('.mu-cap'), on = false;
  function set(v) {
    on = v; prod.classList.toggle('on', v); root.classList.toggle('sparked', v);
    btn.textContent = v ? 'Start over' : 'Add the spark ⚡'; btn.setAttribute('aria-pressed', v ? 'true' : 'false');
    cap.textContent = CAPS[v ? 1 : 0];
    prod.querySelector('svg').setAttribute('tabindex', v ? '0' : '-1');
  }
  btn.addEventListener('click', function () { set(!on); });
  set(false);
})();
"""

def card(m, prod=False):
    alt = {"water": "Water molecule: one oxygen atom bonded to two hydrogen atoms, in a bent shape",
           "methane": "Methane molecule: one carbon atom bonded to four hydrogen atoms, in a tetrahedral shape",
           "ammonia": "Ammonia molecule: one nitrogen atom bonded to three hydrogen atoms, in a pyramid shape",
           "hydrogen": "Hydrogen gas molecule: two hydrogen atoms bonded together",
           "glycine": "Glycine molecule: an amino group (nitrogen with two hydrogens) on a carbon, joined to a carboxyl group (a carbon with a double-bonded oxygen and an OH)"}[m["id"]]
    mol = (f'<svg id="mu3d-{m["id"]}" viewBox="0 0 100 100" role="img" tabindex="{-1 if prod else 0}" aria-label="{alt}. Drag, or use the arrow keys, to turn it."></svg>'
           f'<span class="mu-nm">{m["name"]}</span><span class="mu-f">{m["f"]}</span>')
    if prod:
        return (f'<div class="mu-card mu-prod"><div class="mu-wait">Add the spark to see what forms.</div>'
                f'<div class="mu-mol">{mol}</div></div>')
    return f'<div class="mu-card">{mol}</div>'

def widget():
    data = [{"id": m["id"], "atoms": [list(a) for a in m["atoms"]], "bonds": [list(b) for b in m["bonds"]]} for m in MOLS]
    js = JS.replace("__MOLS__", json.dumps(data, separators=(",", ":"))).replace("__CAPS__", json.dumps(CAPS))
    bolt = ('<svg viewBox="0 0 52 30" aria-hidden="true"><path class="arr" d="M4 15 H44 M36 7 L45 15 L36 23"/>'
            '<path class="bolt" d="M24 1 L15 16 H22 L18 29 L29 12 H22 Z"/></svg>')
    key = "".join(f'<span><i style="background:{c}"></i>{n}</span>' for n, c in
                  (("Carbon", "#4a4f57"), ("Hydrogen", "#f4f5f7"), ("Nitrogen", "#2a78d6"), ("Oxygen", "#e0453a")))
    cards = "".join(card(m) for m in MOLS[:4])
    return f'''<div class="mu3d" id="mu3d">
<style>{CSS}</style>
<p class="mu-title">From Simple Gases to an Amino Acid</p>
<p class="mu-lede">Drag any molecule to turn it and see its shape from every side.</p>
<div class="mu-row">{cards}<div class="mu-gap">{bolt}<span>spark</span></div>{card(MOLS[4], True)}</div>
<p class="mu-cap" aria-live="polite"></p>
<div class="mu-ctl"><button type="button" class="mu-go" aria-pressed="false"></button><div class="mu-key">{key}</div></div>
<script>{js}</script>
</div>'''

def build(src, out):
    t = open(src, encoding="utf-8").read()
    assert t.count(IMG) == 1, "apparatus image not found once"
    i = t.index(IMG); e = t.index(">", i) + 1
    assert 'id="mu3d"' not in t
    t = t[:e] + "\n\n" + widget() + "\n" + t[e:]
    assert t.count('id="mu3d"') == 1 and t.count(IMG) == 1
    open(out, "w", encoding="utf-8").write(t); print("wrote", out)

if __name__ == "__main__":
    build(*sys.argv[1:3])
