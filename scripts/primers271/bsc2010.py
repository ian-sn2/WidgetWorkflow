"""BSC2010 Spring '27 (271) primer, FULL edition: figures (2026-12-10).

    python scripts/primers271/bsc2010.py SRC_FULL.html OUT_FULL.html

1. Chapter 2, the sucrose hydrolysis image becomes a short film: sucrose, a water molecule moving in, the glycosidic
   bond breaking with the water split across it (H to glucose's oxygen, OH to fructose), the two sugars parting, and
   the same bond re-formed by condensation, which releases the water again. Exergonic/endergonic and
   catabolic/anabolic are the page's own words for the two directions.
2. Chapter 4, the plant/animal cell Venn diagram becomes a sort: the student places each structure the page names in
   Animal only, Both or Plant only, and is told why when a placement is wrong; "Show all" builds the finished Venn.
   The structures, their regions, the order within each region and the red/green colouring are the original figure's
   own (16 structures); the ring colours of figure 1 (magenta glucose hexagon, green fructose pentagon) are too.
3. Chapter 5 (added from the prose): aerobic respiration as a film through the cell's two compartments, with the
   page's own yields (glycolysis 2 ATP and 2 NADH; citric acid cycle 2 ATP, 2 FADH2 and 6 NADH; 3 ATP per NADH and
   2 per FADH2), ending on fermentation when oxygen is missing. No total is shown, since the page gives none.

The original images are kept untouched in each figure's <noscript>.
"""
import html as H
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bsc_common import Page, film, build_main, check_caption  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def js(name):
    return open(os.path.join(HERE, name), encoding="utf-8").read()


HYD_STEPS = [
    ("suc", "Sucrose", 3.0,
     "Sucrose is a disaccharide: a glucose ring and a fructose ring held together by one glycosidic linkage, a "
     "covalent bond through a shared oxygen atom."),
    ("wat", "Water arrives", 3.2,
     "A water molecule moves in beside the linkage. In hydrolysis the water is a reactant: the reaction uses it up."),
    ("cut", "The bond splits", 3.6,
     "The bond breaks and the water is split across it: one hydrogen joins the oxygen left on glucose, and the "
     "hydroxyl (OH) joins fructose."),
    ("two", "Two sugars", 3.0,
     "Two monosaccharides drift apart, each complete again. Breaking the bond releases energy, so hydrolysis is "
     "exergonic and catabolic."),
    ("con", "Condensation", 4.6,
     "Run backwards, the same bond forms by condensation: an OH and an H leave together as water. That takes energy, so "
     "condensation is endergonic and anabolic."),
]


def hydrolysis(img):
    return film("bh-hyd", "Hydrolysis of Sucrose",
                "Animation: a water molecule splits the glycosidic linkage of sucrose, leaving glucose and fructose, then "
                "the reverse condensation reaction re-forms the bond and releases water.",
                HYD_STEPS, js("bsc2010_hydrolysis.js"), img, wide=(720, 380), narrow=(360, 330))


# ---------------------------------------------------------------------------------------------------------------
# 2. Plant vs animal cell: a sort that builds the Venn diagram
# ---------------------------------------------------------------------------------------------------------------
# (name, region, why) -- region a = animal only, b = both, p = plant only. Every placement is one the page makes.
VENN = [  # the figure's own structures, in its own order within each region
    ("Centrioles", "a", "Animal cells organize the spindle for cell division around a pair of centrioles; plant cells divide without them."),
    ("Lysosomes", "a", "Sacs of hydrolytic enzymes for digestion inside the cell. In a plant cell the central vacuole covers much of that work."),
    ("3 types of cell junctions", "a", "Tight junctions, desmosomes and gap junctions all join animal cells. Plant cells connect only by plasmodesmata."),
    ("Plasma membrane", "b", "Every cell, plant or animal, is bounded by a plasma membrane."),
    ("Cytoskeleton", "b", "Both need this scaffolding of microtubules and filaments to hold their shape and move things around."),
    ("Endoplasmic reticulum", "b", "The ER belongs to the endomembrane system, which both kinds of cell have."),
    ("Golgi apparatus", "b", "The Golgi is part of the shared endomembrane system: it modifies and ships ER products."),
    ("Mitochondria", "b", "Plant cells respire too, so they carry mitochondria as well as chloroplasts."),
    ("Nucleolus", "b", "Both are eukaryotic, and both make their ribosomal subunits in the nucleolus inside the nucleus."),
    ("Peroxisomes", "b", "Both use these small organelles to break down fatty acids and get rid of hydrogen peroxide."),
    ("Ribosomes", "b", "Both build proteins on ribosomes, free in the cytosol or bound to the ER."),
    ("Cell wall", "p", "Only plant cells build a wall outside the membrane; animal cells sit in an extracellular matrix instead."),
    ("Chloroplasts/plastids", "p", "Chloroplasts, one kind of plastid, carry out photosynthesis, which animal cells do not do."),
    ("Glyoxysomes", "p", "Specialized peroxisomes, common in seeds, that turn stored fat into sugar for the growing seedling."),
    ("Central vacuole", "p", "One large water-filled vacuole that stores materials and keeps a plant cell firm."),
    ("Plasmodesmata", "p", "The only junctions plant cells have: channels that let cytoplasm flow between neighbours."),
]
VENN_WRAP = {"3 types of cell junctions": "3 types of|cell junctions", "Chloroplasts/plastids": "Chloroplasts/|plastids",
             "Endoplasmic reticulum": "Endoplasmic|reticulum"}
VENN_ORDER = [12, 3, 0, 15, 5, 11, 8, 2, 13, 6, 1, 14, 9, 4, 10, 7]   # the order the cards are dealt: mixed, not grouped
assert sorted(VENN_ORDER) == list(range(len(VENN)))

VENN_CSS = r"""
.bh-venn { --ink:#1c2a44; --muted:#5b6474; --rule:#d6e2f0; --navy:#003366; --sky:#e6f2ff; --an:#c62828; --pl:#2e7d32;
  max-width:860px; margin:20px auto; padding:14px 14px 12px; background:#fff; border:1px solid var(--rule); border-radius:12px;
  box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; box-shadow:0 4px 18px rgba(0,51,102,.08); }
.bh-venn * { box-sizing:border-box; }
.bh-venn .bh-venn-title { font-weight:800; font-size:1.04rem; margin:0 0 2px; color:var(--navy); }
.bh-venn .bh-venn-lede { font-size:.9rem; color:var(--muted); margin:0 0 10px; }
.bh-venn .bh-venn-deal { display:flex; flex-wrap:wrap; align-items:center; gap:8px; }
.bh-venn .bh-venn-card { flex:1 1 220px; min-height:44px; display:grid; place-items:center; align-items:center; justify-content:center; padding:6px 14px; border-radius:10px;
  background:var(--sky); border:2px dashed #9fbbe0; font-weight:900; font-size:1.08rem; color:var(--navy); text-align:center; }
.bh-venn .bh-venn-card.shake { animation:bh-venn-shake .42s; border-color:#c62828; }
.bh-venn .bh-venn-card.done { border-style:solid; border-color:#9fbbe0; color:var(--muted); font-weight:700; font-size:.95rem; }
@keyframes bh-venn-shake { 20% { transform:translateX(-7px); } 45% { transform:translateX(6px); } 70% { transform:translateX(-4px); } 90% { transform:translateX(2px); } }
.bh-venn .bh-venn-go { display:flex; gap:6px; flex:2 1 300px; }
/* text that changes crossfades: two layers in one grid cell, the old fading out as the new fades in */
.bh-venn .sw { grid-area:1 / 1; transition:opacity .3s ease; } .bh-venn .sw.off { opacity:0; }
.bh-venn .bh-venn-n { display:inline-grid; }
.bh-venn button { transition:background .2s, opacity .2s, color .2s; font:inherit; font-size:.92rem; font-weight:800; min-height:44px; padding:6px 12px; border-radius:9px; cursor:pointer; flex:1;
  border:1.5px solid #c5d2e4; background:#fff; color:var(--navy); -webkit-tap-highlight-color:transparent; line-height:1.15; }
.bh-venn button[data-r=a] { color:var(--an); border-color:#efb3b3; }
.bh-venn button[data-r=p] { color:var(--pl); border-color:#b4d7b6; }
.bh-venn button[data-r=b] { color:#5a3d8a; border-color:#cdbfe3; }
.bh-venn button:hover:not(:disabled) { background:#f4f8fd; }
.bh-venn button:focus { outline:none; }
.bh-venn button:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.bh-venn button:disabled { opacity:.4; cursor:default; }
.bh-venn .bh-venn-say { display:grid; transition:background-color .3s, border-color .3s; margin:8px 0 6px; min-height:2.9em; font-size:.93rem; line-height:1.42; padding:5px 10px; border-left:4px solid var(--rule); border-radius:0 6px 6px 0; }
.bh-venn .bh-venn-say.ok { border-left-color:#2e7d32; background:#f1f8f1; }
.bh-venn .bh-venn-say.no { border-left-color:#c62828; background:#fdf2f1; }
.bh-venn .bh-venn-say b { font-weight:900; }
.bh-venn svg { display:block; width:100%; height:auto; }
.bh-venn svg .rg { cursor:pointer; transition:fill-opacity .25s, fill .25s; }
.bh-venn svg .rg.flash-ok { fill-opacity:.42; }
.bh-venn svg .rg.flash-no { fill:#c62828 !important; fill-opacity:.25; }
.bh-venn svg text { font-family:"Red Hat Display", system-ui, sans-serif; }
.bh-venn svg .it { font-weight:800; fill:var(--ink); opacity:0; transition:opacity .45s, transform .45s, fill .45s; transform-box:fill-box; transform-origin:center; transform:scale(.6); }
.bh-venn svg .it.on { opacity:1; transform:none; }
.bh-venn svg .it.new { fill:var(--navy); }
.bh-venn .bh-venn-foot { display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin:8px 0 0; }
.bh-venn .bh-venn-n { flex:1 1 auto; font-size:.86rem; font-weight:800; color:var(--muted); }
.bh-venn .bh-venn-foot button { flex:0 0 auto; }
.bh-venn .bh-venn-wide { display:block; } .bh-venn .bh-venn-tall { display:none; }
@media (max-width:600px) {
  .bh-venn { padding:10px 8px 10px; margin:16px 0; }
  .bh-venn .bh-venn-wide { display:none; } .bh-venn .bh-venn-tall { display:block; }
  .bh-venn .bh-venn-go button { padding:6px 4px; font-size:.86rem; }
  .bh-venn .bh-venn-lede { display:none; }
  .bh-venn { display:flex; flex-direction:column; } .bh-venn .bh-venn-tall { order:2; } .bh-venn .bh-venn-say { order:3; } .bh-venn .bh-venn-foot { order:4; }
}
@media (prefers-reduced-motion: reduce) { .bh-venn svg .it, .bh-venn .sw, .bh-venn button, .bh-venn .bh-venn-say { transition:none; } .bh-venn .bh-venn-card.shake { animation:none; } }
"""


VENN_LAYOUT = {
    "wide": dict(vb=(720, 380), A=(255, 200, 215, 165), P=(465, 200, 215, 165), size=15, wrap=("a",),
                 tA=(150, 100), tP=(570, 100), tB=(360, 92),
                 a=lambda i: (148, 160 + i * 44), b=lambda i: (360, 118 + i * 24), p=lambda i: (574, 144 + i * 31)),
    "tall": dict(vb=(360, 500), A=(180, 170, 165, 160), P=(180, 330, 165, 160), size=14, wrap=(),
                 tA=(180, 40), tP=(180, 470), tB=(180, 190),
                 a=lambda i: (180, 82 + i * 30), b=lambda i: (180, 202 + i * 15.5), p=lambda i: (180, 352 + i * 21)),
}


def venn_svg(kind):
    L = VENN_LAYOUT[kind]
    W, Hh = L["vb"]
    (ax, ay, arx, ary), (px, py, prx, pry) = L["A"], L["P"]
    s = kind[0]
    out = [f'<svg class="bh-venn-{kind}" viewBox="0 0 {W} {Hh}" role="img" aria-label="Venn diagram: animal cells on one side, '
           f'plant cells on the other, structures both share in the overlap">',
           f'<defs><clipPath id="bhv-cA{s}"><ellipse cx="{ax}" cy="{ay}" rx="{arx}" ry="{ary}"/></clipPath>'
           f'<mask id="bhv-nP{s}"><rect width="{W}" height="{Hh}" fill="#fff"/><ellipse cx="{px}" cy="{py}" rx="{prx}" ry="{pry}" fill="#000"/></mask>'
           f'<mask id="bhv-nA{s}"><rect width="{W}" height="{Hh}" fill="#fff"/><ellipse cx="{ax}" cy="{ay}" rx="{arx}" ry="{ary}" fill="#000"/></mask></defs>',
           f'<ellipse cx="{ax}" cy="{ay}" rx="{arx}" ry="{ary}" fill="#f4c7c7" fill-opacity=".75"/>',
           f'<ellipse cx="{px}" cy="{py}" rx="{prx}" ry="{pry}" fill="#c3ecd9" fill-opacity=".75"/>',
           f'<ellipse class="rg" data-r="a" cx="{ax}" cy="{ay}" rx="{arx}" ry="{ary}" fill="#d64545" fill-opacity="0" mask="url(#bhv-nP{s})"/>',
           f'<ellipse class="rg" data-r="p" cx="{px}" cy="{py}" rx="{prx}" ry="{pry}" fill="#2e7d32" fill-opacity="0" mask="url(#bhv-nA{s})"/>',
           f'<ellipse class="rg" data-r="b" cx="{px}" cy="{py}" rx="{prx}" ry="{pry}" fill="#6a4c9c" fill-opacity="0" clip-path="url(#bhv-cA{s})"/>',
           f'<ellipse cx="{ax}" cy="{ay}" rx="{arx}" ry="{ary}" fill="none" stroke="#d64545" stroke-width="2.5" pointer-events="none"/>',
           f'<ellipse cx="{px}" cy="{py}" rx="{prx}" ry="{pry}" fill="none" stroke="#1a9a55" stroke-width="2.5" pointer-events="none"/>',
           f'<text x="{L["tA"][0]}" y="{L["tA"][1]}" text-anchor="middle" font-size="{L["size"] + 3}" font-weight="900" fill="#c62828" pointer-events="none">Animals</text>',
           f'<text x="{L["tP"][0]}" y="{L["tP"][1]}" text-anchor="middle" font-size="{L["size"] + 3}" font-weight="900" fill="#1b7a45" pointer-events="none">Plants</text>',
           f'<text x="{L["tB"][0]}" y="{L["tB"][1]}" text-anchor="middle" font-size="{L["size"] - 2}" font-weight="900" fill="#6a4c9c" pointer-events="none" letter-spacing=".06em">BOTH</text>']
    n = {"a": 0, "b": 0, "p": 0}
    for i, (name, r, _) in enumerate(VENN):
        x, y = L[r](n[r]); n[r] += 1
        parts = VENN_WRAP.get(name, name).split("|") if r in L["wrap"] else [name]
        lh = L["size"] * 1.15
        spans = "".join(f'<tspan x="{x}" y="{y + (k - (len(parts) - 1) / 2) * lh:.1f}">{H.escape(s_)}</tspan>' for k, s_ in enumerate(parts))
        out.append(f'<text class="it" data-i="{i}" x="{x}" y="{y}" text-anchor="middle" dominant-baseline="middle" '
                   f'font-size="{L["size"]}" pointer-events="none">{spans}</text>')
    out.append("</svg>")
    return "".join(out)


VENN_JS = r"""
(function () {
  var root = document.getElementById('bh-venn'); if (!root) return;
  var D = JSON.parse(root.querySelector('.bh-venn-data').textContent), IT = D.items, ORD = D.order;
  var card = root.querySelector('.bh-venn-card'), say = root.querySelector('.bh-venn-say'), nEl = root.querySelector('.bh-venn-n');
  var go = root.querySelectorAll('.bh-venn-go button'), allB = root.querySelector('.bh-venn-all'), resetB = root.querySelector('.bh-venn-reset');
  var NAME = { a: 'Animal only', b: 'Both', p: 'Plant only' };
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var placed = {}, timer = 0, tries = 0;
  // crossfade an element's text: two stacked layers, the new one fades in over the old
  function swap(el, html) {
    if (!el._sw) { el._sw = [document.createElement('span'), document.createElement('span')]; el.innerHTML = '';
      el._sw.forEach(function (s, i) { s.className = 'sw' + (i ? ' off' : ''); el.appendChild(s); }); el._on = 0; el._sw[0].innerHTML = html; return; }
    var a = el._sw[el._on], b = el._sw[1 - el._on]; if (a.innerHTML === html) return;
    b.innerHTML = html; a.classList.add('off'); b.classList.remove('off'); el._on = 1 - el._on;
  }
  // the box under the buttons is as tall as its longest message, measured at the current width, so nothing below moves
  var SAYS = [D.hello, D.all];
  IT.forEach(function (it) { SAYS.push('<b>It goes in ' + NAME[it[1]] + '.</b> ' + it[2]); SAYS.push('<b>' + NAME[it[1]] + '.</b> ' + it[2]); });
  ['a', 'b', 'p'].forEach(function (r) { SAYS.push('<b>Not ' + NAME[r] + '.</b> Think about what it does, and whether both kinds of cell need that, then try again.'); });
  var CARDS = IT.map(function (it) { return it[0]; }).concat(['All sorted: this is the finished diagram.']);
  function reserve(el, list) {
    var probe = el.cloneNode(false); probe.removeAttribute('aria-live'); probe.style.cssText = 'position:absolute;visibility:hidden;left:-9999px;min-height:0;width:' + el.getBoundingClientRect().width + 'px';
    el.parentNode.appendChild(probe); var h = 0; list.forEach(function (x) { probe.innerHTML = x; h = Math.max(h, probe.getBoundingClientRect().height); });
    probe.className += ' done'; list.forEach(function (x) { probe.innerHTML = x; h = Math.max(h, probe.getBoundingClientRect().height); });
    el.parentNode.removeChild(probe); el.style.minHeight = Math.ceil(h) + 'px';
  }
  function fit() { if (!root.offsetWidth) return; reserve(say, SAYS); reserve(card, CARDS); }
  function cur() { for (var j = 0; j < ORD.length; j++) if (!placed[ORD[j]]) return ORD[j]; return -1; }
  function count() { return Object.keys(placed).length; }
  function flash(r, ok) {
    root.querySelectorAll('.rg[data-r=' + r + ']').forEach(function (el) { var c = ok ? 'flash-ok' : 'flash-no'; el.classList.add(c); setTimeout(function () { el.classList.remove(c); }, 650); });
  }
  function place(i, quiet) {
    placed[i] = 1;
    root.querySelectorAll('.it').forEach(function (el) { el.classList.remove('new'); });
    root.querySelectorAll('.it[data-i="' + i + '"]').forEach(function (el) { el.classList.add('on'); if (!quiet) el.classList.add('new'); });
  }
  function ui() {
    var c = cur(), n = count();
    card.classList.toggle('done', c < 0);
    swap(card, c < 0 ? 'All sorted: this is the finished diagram.' : H(IT[c][0]));
    go.forEach(function (b) { b.disabled = c < 0; });
    allB.disabled = c < 0; resetB.disabled = n === 0;
    swap(nEl, n + ' of ' + IT.length + ' placed');
    root.setAttribute('data-placed', n);
  }
  function choose(r) {
    var i = cur(); if (i < 0 || timer) return;
    if (IT[i][1] === r) {
      place(i); flash(r, true); tries = 0;
      say.className = 'bh-venn-say ok'; swap(say, '<b>' + NAME[r] + '.</b> ' + IT[i][2]);
    } else {
      tries++; flash(r, false); card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake');
      say.className = 'bh-venn-say no';
      swap(say, tries > 1 ? '<b>It goes in ' + NAME[IT[i][1]] + '.</b> ' + IT[i][2] : '<b>Not ' + NAME[r] + '.</b> Think about what it does, and whether both kinds of cell need that, then try again.');
    }
    ui();
  }
  go.forEach(function (b) { b.addEventListener('click', function () { choose(b.dataset.r); }); });
  root.querySelectorAll('svg').forEach(function (svg) {
    svg.addEventListener('click', function (e) {
      var pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; var m = svg.getScreenCTM(); if (!m) return; var q = pt.matrixTransform(m.inverse());
      function inE(el) { var cx = +el.getAttribute('cx'), cy = +el.getAttribute('cy'), rx = +el.getAttribute('rx'), ry = +el.getAttribute('ry'); return Math.pow((q.x - cx) / rx, 2) + Math.pow((q.y - cy) / ry, 2) <= 1; }
      var a = inE(svg.querySelector('.rg[data-r=a]')), p = inE(svg.querySelector('.rg[data-r=p]'));
      if (a || p) choose(a && p ? 'b' : a ? 'a' : 'p');
    });
  });
  allB.addEventListener('click', function () {
    if (timer) return; say.className = 'bh-venn-say'; swap(say, D.all);
    (function next() { var i = cur(); if (i < 0) { timer = 0; ui(); return; } place(i); flash(IT[i][1], true); ui(); timer = setTimeout(next, reduce ? 0 : 280); })();
  });
  resetB.addEventListener('click', function () {
    clearTimeout(timer); timer = 0; placed = {}; tries = 0;
    root.querySelectorAll('.it').forEach(function (el) { el.classList.remove('on', 'new'); });
    say.className = 'bh-venn-say'; swap(say, D.hello); ui();
  });
  function H(s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; }
  swap(say, D.hello); ui(); fit();
  window.addEventListener('resize', fit); if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
})();
"""


def venn(img):
    data = {"items": [list(v) for v in VENN], "order": VENN_ORDER,
            "hello": "Sort each structure into the diagram. Use the three buttons, or tap the part of the diagram where it belongs.",
            "all": "Everything a plant cell and an animal cell share sits in the overlap: far more than what sets them apart."}
    return (f'<div class="bh-venn" id="bh-venn">\n<style>{VENN_CSS}</style>\n'
            f'<p class="bh-venn-title">Animal Cell, Plant Cell, or Both?</p>\n'
            f'<p class="bh-venn-lede">Place each structure, and the diagram fills in.</p>\n'
            f'<div class="bh-venn-deal"><div class="bh-venn-card" aria-live="polite"></div>'
            f'<div class="bh-venn-go" role="group" aria-label="Where does it belong?">'
            f'<button type="button" data-r="a">Animal only</button><button type="button" data-r="b">Both</button>'
            f'<button type="button" data-r="p">Plant only</button></div></div>\n'
            f'<p class="bh-venn-say" aria-live="polite"></p>\n'
            f'{venn_svg("wide")}{venn_svg("tall")}<noscript>{img}</noscript>\n'
            f'<div class="bh-venn-foot"><span class="bh-venn-n"></span>'
            f'<button type="button" class="bh-venn-all">Show all</button><button type="button" class="bh-venn-reset">Start over</button></div>\n'
            f'<script type="application/json" class="bh-venn-data">{json.dumps(data)}</script>\n'
            f'<script>{VENN_JS}</script>\n</div>')


# ---------------------------------------------------------------------------------------------------------------
# 3. Aerobic respiration (added from the Chapter 5 prose)
# ---------------------------------------------------------------------------------------------------------------
RESP_STEPS = [
    ("two", "Two compartments", 2.6,
     "Aerobic respiration runs in two places: glycolysis in the cytosol, and everything after it inside the "
     "mitochondrion, on and around its folded inner membrane."),
    ("gly", "Glycolysis", 3.6,
     "In the cytosol, six-carbon glucose is split into two three-carbon pyruvates. The net gain is small: two ATP and "
     "two NADH."),
    ("pox", "Pyruvate oxidation", 4.0,
     "Each pyruvate moves into the matrix, loses one carbon as CO₂ and becomes two-carbon acetyl-CoA, passing "
     "electrons to NADH on the way."),
    ("tca", "Citric acid cycle", 5.0,
     "Acetyl-CoA feeds the cycle in the matrix, and its carbons leave as CO₂. The cycle yields two ATP, two "
     "FADH₂ and six NADH."),
    ("oxp", "Oxidative phosphorylation", 5.6,
     "NADH and FADH₂ hand their electrons down the chain to oxygen, making water. The proton gradient this "
     "builds drives ATP synthase, the main source of ATP."),
    ("fer", "Without oxygen", 4.4,
     "With no oxygen to take the electrons, only glycolysis can run. Fermentation turns pyruvate into lactate or "
     "ethanol to give back the NAD⁺ that glycolysis needs."),
]

RESP_ANCHOR = "Oxidative phosphorylation is, therefore, the main producer of ATP in cellular respiration.</li>\n</ul>"


def respiration():
    return film("bh-resp", "Aerobic Respiration, Stage by Stage",
                "Animation: glucose is split into pyruvate in the cytosol; pyruvate becomes acetyl-CoA in the "
                "mitochondrial matrix and enters the citric acid cycle; NADH and FADH2 feed the electron transport "
                "chain and ATP synthase; without oxygen, fermentation regenerates NAD+.",
                RESP_STEPS, js("bsc2010_respiration.js"), None, wide=(720, 380), narrow=(360, 420))


def build(src):
    p = Page(src)
    p.replace_img("BSC2010-252b-Overview-01-sucrose-hydrolysis-reaction.png", hydrolysis)
    p.replace_img("BSC2010-252b-Overview-02-animal-plant-cell-venn-diagram.png", venn)
    p.insert_after(RESP_ANCHOR, respiration())
    return p


if __name__ == "__main__":
    build_main(build)
