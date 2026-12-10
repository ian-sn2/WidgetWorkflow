"""GEB3373 Spring '27 (271) primer, FULL edition: figures (2026-12-10).

    python scripts/primers271/geb3373.py SRC_FULL.html OUT_FULL.html

1. Culture > Hofstede's Six Cultural Dimensions: the dimensions image becomes an interactive figure in its own layout
   (each dimension's name between two arrows, the blue end on the left and the orange end on the right, as the image
   has them). The rows build one by one; tapping a row shows, in one fixed-height panel under the rows (so the figure
   never changes height), what each end means (the page's table) and the page's own examples placed along it: France, Brazil and Japan for power distance, the IVR scores (U.S. and Canada 68,
   India 26, China 24, Egypt 4) on a 0-100 scale for indulgence, and so on.
   The table under the image labels its columns "One End / Other End" in an order that does not always match the
   image's left and right; the figure follows the image's sides and attaches each description to the end it names.
2. Trade Restrictions > Tariffs (added from the prose, sd-graph engine): the SUV paragraph as two markets, imported
   SUVs and U.S.-made SUVs, with a Tariff and a Quota button. The import's supply moves up (tariff, a vertical arrow)
   or left (quota, the section below says so), its price rises along demand, demand for the U.S. substitute shifts
   right, and both prices end higher. Symbolic: the page gives no numbers.
3. Trade Restrictions > Quotas and Tariff-Rate Quotas (added from the prose, sd-graph engine): the tariff-rate quota
   as a step: 2% on the first 100,000 widgets, 100% from widget 100,001 on (the page's own example numbers).

The North/South Korea night photograph stays as it is. Nothing else in the page changes.
"""
import json
import os
import pathlib
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, str(pathlib.Path(HERE).parents[1] / "scripts"))
from bsc_common import Page, build_main, check_caption  # noqa: E402
import embed_engine  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------
# 1. Hofstede
# ---------------------------------------------------------------------------------------------------------------
# name, left end (blue), its meaning, right end (orange), its meaning, examples [(label, position 0-100, row)], note
HOF = [
    ("Power distance", "Power-tolerating", "question those in charge", "Power-respecting", "defer to authority",
     [("France", 9, 0), ("Brazil", 9, 1), ("Japan", 91, 0)], False,
     "An instruction in power-respecting Japan is carried out exactly as given; in France or Brazil it may be "
     "reinterpreted or resisted."),
    ("Group importance", "Individualism", "personal success and freedom", "Collectivism", "the group comes first",
     [("United States", 9, 0), ("Japan", 91, 0)], False,
     "Japan's wa, or group harmony, favors consensus and indirect criticism; American individualism favors debate and "
     "standing out."),
    ("Goal aggressiveness", "Passive goal pursuit", "cooperate for quality of life", "Aggressive goal pursuit",
     "compete for money and status", [("IKEA (Sweden)", 9, 0), ("Amazon (U.S.)", 91, 0)], False,
     "IKEA puts togetherness and caring first among its values; Amazon leads with principles such as a bias for action."),
    ("Uncertainty avoidance", "Uncertainty-accepting", "risk is accepted or preferred", "Uncertainty-avoiding",
     "risk is avoided, even at lower reward", [("Japan", 91, 0), ("Greece", 91, 1)], False,
     "The more a culture avoids uncertainty, the fewer new businesses it starts: Japan and Greece sit at the "
     "low-entrepreneurship end."),
    ("Time orientation", "Short-term/normative", "tradition guides choices", "Long-term/pragmatic",
     "plans for the future guide choices", [("U.S. quarterly earnings", 9, 0), ("Japan's kaizen", 91, 0)], False,
     "Kaizen, continuous improvement, looks years ahead; a focus on the next quarterly earnings report looks only to "
     "the next few months."),
    ("Indulgence level", "Restrained", "self-restraint", "Indulgent", "self-gratification",
     [("Egypt 4", 4, 1), ("China 24, India 26", 25, 0), ("U.S., Canada 68", 68, 0)], True,
     "Indulgence versus restraint (IVR) runs from 0 to 100. Eating out is a treat, so it matters for restaurants."),
]

HOF_CSS = r"""
.@P { --ink:#1c2a44; --muted:#5b6474; --rule:#d6e2f0; --navy:#003366; --sky:#e6f2ff; --lo:#3b3ff0; --hi:#f25a0a; --lo2:#a7a6f2; --hi2:#f4ab88;
  max-width:860px; margin:20px auto; padding:14px 14px 12px; background:#fff; border:1px solid var(--rule); border-radius:12px; box-sizing:border-box;
  font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; box-shadow:0 4px 18px rgba(0,51,102,.08); }
.@P * { box-sizing:border-box; }
.@P .@P-title { font-weight:800; font-size:1.04rem; margin:0 0 2px; color:var(--navy); }
.@P .@P-lede { font-size:.9rem; color:var(--muted); margin:0 0 8px; }
.@P .@P-rows { display:flex; flex-direction:column; gap:4px; }
.@P .@P-row { display:block; width:100%; font:inherit; text-align:left; background:#fff; border:1.5px solid transparent; border-radius:10px; padding:6px 6px;
  cursor:pointer; min-height:44px; color:inherit; -webkit-tap-highlight-color:transparent; opacity:0; transform:translateY(8px);
  transition:opacity .45s, transform .45s, background .25s, border-color .25s; }
.@P.built .@P-row { opacity:1; transform:none; }
.@P .@P-row:hover { background:#f6f9fd; }
.@P .@P-row[aria-expanded=true] { background:#eef4fb; border-color:#9fbbe0; }
.@P .@P-row:focus { outline:none; } .@P .@P-row:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.@P .@P-line { display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:8px; }
.@P .@P-lo, .@P .@P-hi { font-weight:600; font-size:1.18rem; line-height:1.15; }
.@P .@P-lo { color:var(--lo); text-align:right; } .@P .@P-hi { color:var(--hi); }
.@P .@P-mid { display:flex; align-items:center; gap:4px; }
.@P .@P-mid b { font-weight:900; font-size:1.02rem; white-space:nowrap; color:#111; padding:0 2px; }
.@P .@P-ar { flex:0 0 auto; width:44px; height:12px; }
.@P .@P-ar svg { display:block; width:100%; height:100%; }
.@P .@P-ar.l path { stroke:var(--lo2); fill:var(--lo2); } .@P .@P-ar.r path { stroke:var(--hi2); fill:var(--hi2); }
/* one detail panel under the rows: every dimension's detail stacked in one grid cell, so the panel is always as tall
   as the tallest and the figure never changes height; the chosen one crossfades in */
.@P .@P-panel { display:grid; margin:8px 0 0; padding:8px 10px 4px; border:1.5px solid #c5d2e4; border-radius:10px; background:#fbfdff; }
.@P .@P-d { grid-area:1 / 1; opacity:0; visibility:hidden; transform:translateY(6px); transition:opacity .35s ease, transform .35s ease, visibility 0s linear .35s; }
.@P .@P-d.on { opacity:1; visibility:visible; transform:none; transition:opacity .35s ease .12s, transform .35s ease .12s, visibility 0s; }
.@P .@P-d.hint { align-self:center; text-align:center; color:var(--muted); font-weight:700; font-size:.92rem; }
.@P .@P-ends { display:grid; grid-template-columns:1fr 1fr; gap:8px; margin:0; font-size:.88rem; }
.@P .@P-ends p { margin:0; padding:6px 9px; border-radius:8px; line-height:1.35; }
.@P .@P-ends p:first-child { background:#eef0fe; } .@P .@P-ends p:last-child { background:#fff1e8; }
.@P .@P-ends b { font-weight:900; }
.@P .@P-ends p:first-child b { color:var(--lo); } .@P .@P-ends p:last-child b { color:var(--hi); }
.@P .@P-track { position:relative; height:84px; margin:10px 18px 2px; }
.@P .@P-track .bar { position:absolute; left:0; right:0; top:28px; height:6px; border-radius:3px; background:linear-gradient(90deg, var(--lo), #b9b4c8 50%, var(--hi)); }
.@P .@P-track .end { position:absolute; top:66px; font-size:.74rem; font-weight:800; color:var(--muted); }
.@P .@P-chip { position:absolute; transform:translateX(calc(var(--f) * -1%)); font-size:.78rem; font-weight:900; white-space:nowrap; padding:2px 7px; border-radius:99px;
  background:var(--navy); color:#fff; opacity:0; margin-top:-6px; transition:opacity .4s, margin-top .4s; }
.@P .@P-chip.r1 { margin-top:6px; }
.@P .@P-chip::after { content:""; position:absolute; left:calc(var(--f) * 1%); margin-left:-4px; border:4px solid transparent; }
.@P .@P-chip.r0 { top:2px; } .@P .@P-chip.r0::after { top:100%; border-top-color:var(--navy); }
.@P .@P-chip.r1 { top:42px; } .@P .@P-chip.r1::after { bottom:100%; border-bottom-color:var(--navy); }
.@P .@P-d.on .@P-chip { opacity:1; margin-top:0; transition:opacity .4s .3s, margin-top .4s .3s; }
.@P .@P-note { margin:6px 0 4px; font-size:.88rem; line-height:1.4; color:var(--ink); padding:5px 9px; border-left:4px solid var(--navy); background:#f5f9fe; border-radius:0 6px 6px 0; }
.@P .@P-hint { font-size:.84rem; color:var(--muted); margin:8px 0 0; font-weight:700; }
@media (max-width:640px) {
  .@P { padding:10px 8px; margin:16px 0; } .@P .@P-lede { display:none; }
  /* on a phone the rows become a two-column grid of names; the panel below shows the two ends */
  .@P .@P-rows { display:grid; grid-template-columns:1fr 1fr; gap:6px; }
  .@P .@P-row { padding:6px 4px; border-color:#dbe5f1; text-align:center; }
  .@P .@P-line { display:block; } .@P .@P-lo, .@P .@P-hi, .@P .@P-ar { display:none; }
  .@P .@P-mid { justify-content:center; } .@P .@P-mid b { font-size:.9rem; white-space:normal; line-height:1.2; }
  .@P .@P-ends { grid-template-columns:1fr; } .@P .@P-track { margin:10px 8px 2px; }
}
@media (prefers-reduced-motion: reduce) { .@P * { transition:none !important; } }
"""

HOF_JS = r"""
(function () {
  var root = document.getElementById('@P'); if (!root) return;
  var rows = root.querySelectorAll('.@P-row'), reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function build() {
    if (root.classList.contains('built')) return;
    rows.forEach(function (r, i) { r.style.transitionDelay = reduce ? '0s' : (i * 0.16) + 's'; });
    root.classList.add('built');
    setTimeout(function () { rows.forEach(function (r) { r.style.transitionDelay = ''; }); }, 1400);
  }
  var ds = root.querySelectorAll('.@P-d');           // ds[0] is the hint, ds[i + 1] dimension i
  rows.forEach(function (r) {
    r.addEventListener('click', function () {
      var open = r.getAttribute('aria-expanded') === 'true', i = open ? -1 : +r.dataset.i;
      rows.forEach(function (o) { o.setAttribute('aria-expanded', 'false'); });
      r.setAttribute('aria-expanded', open ? 'false' : 'true');
      ds.forEach(function (d, j) { d.classList.toggle('on', j === i + 1); d.setAttribute('aria-hidden', j === i + 1 ? 'false' : 'true'); });
      root.setAttribute('data-open', i);
    });
  });
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { build(); io.disconnect(); } }); }, { threshold: .3 });
    io.observe(root);
  } else build();
  setTimeout(build, 4000);   // never leave it empty, whatever the observer does
})();
"""

ARROW_L = '<svg viewBox="0 0 44 12"><path d="M43 6 H 9" stroke-width="2.6" fill="none"/><path d="M1 6 L 11 1 L 11 11 Z"/></svg>'
ARROW_R = '<svg viewBox="0 0 44 12"><path d="M1 6 H 35" stroke-width="2.6" fill="none"/><path d="M43 6 L 33 1 L 33 11 Z"/></svg>'


def anchor(pos):
    """Where along a chip its pointer sits: the middle, or nearer the end a chip at the edge of the scale would run off."""
    return 50 if 20 <= pos <= 80 else (12 + pos if pos < 20 else 88 - (100 - pos))


def hofstede(img):
    pre = "gb-hof"
    out = [f'<div class="{pre}" id="{pre}">', f'<style>{HOF_CSS.replace("@P", pre)}</style>',
           f'<p class="{pre}-title">Hofstede\'s Six Cultural Dimensions</p>',
           f'<p class="{pre}-lede">Each dimension is a spectrum between two ends.</p>', f'<div class="{pre}-rows">']
    details = []
    for i, (nm, lo, lom, hi, him, ex, numeric, note) in enumerate(HOF):
        check_caption(note)
        chips = "".join(f'<span class="{pre}-chip r{row}" style="left:{pos}%;--f:{anchor(pos)}">{lab}</span>' for lab, pos, row in ex)
        ends = (f'<span class="end" style="left:-4px">0</span><span class="end" style="right:-4px">100</span>' if numeric else
                f'<span class="end" style="left:0">{lo}</span><span class="end" style="right:0">{hi}</span>')
        out.append(
            f'<button type="button" class="{pre}-row" data-i="{i}" aria-expanded="false" aria-controls="{pre}-d{i}">'
            f'<span class="{pre}-line"><span class="{pre}-lo">{lo}</span>'
            f'<span class="{pre}-mid"><span class="{pre}-ar l" aria-hidden="true">{ARROW_L}</span><b>{nm}</b>'
            f'<span class="{pre}-ar r" aria-hidden="true">{ARROW_R}</span></span>'
            f'<span class="{pre}-hi">{hi}</span></span></button>')
        details.append(
            f'<div class="{pre}-d" id="{pre}-d{i}" aria-hidden="true">'
            f'<div class="{pre}-ends"><p><b>{lo}:</b> {lom}</p><p><b>{hi}:</b> {him}</p></div>'
            f'<div class="{pre}-track" aria-hidden="true"><span class="bar"></span>{ends}{chips}</div>'
            f'<p class="{pre}-note">{note}</p></div>')
    out.append('</div>')
    out.append(f'<div class="{pre}-panel" aria-live="polite"><p class="{pre}-d hint on">Tap a dimension to see what its two ends '
               f'mean and where the examples sit.</p>' + "".join(details) + '</div>')
    out.append(f'<p class="{pre}-hint">The dimensions describe a culture without judging it: neither end is the better one.</p>')
    out.append(f'<noscript>{img}</noscript>')
    out.append(f'<script>{HOF_JS.replace("@P", pre)}</script></div>')
    return "\n".join(out)


# ---------------------------------------------------------------------------------------------------------------
# 2. A tariff or a quota on imported SUVs (sd-graph)
# ---------------------------------------------------------------------------------------------------------------
def _line(a, b):
    """Straight symbolic lines: crossing of p = a1 + b1 q and p = a2 + b2 q."""
    (a1, b1), (a2, b2) = a, b
    q = (a2 - a1) / (b1 - b2)
    return round(q, 3), round(a1 + b1 * q, 3)


D_IMP, S_IMP, S_UP = (100, -1), (0, 1), (30, 1)          # p = 100 - q ; p = q ; p = q + 30
D_US, D_US2, S_US = (100, -1), (130, -1), (0, 1)
E1 = _line(D_IMP, S_IMP)
E2 = _line(D_IMP, S_UP)
U1 = _line(D_US, S_US)
U2 = _line(D_US2, S_US)
assert E1 == (50, 50) and E2 == (35, 65) and U1 == (50, 50) and U2 == (65, 65)

SUV_STEPS = {
    "tariff": [
        "Each market starts at its own equilibrium. The two goods are close substitutes, so what happens to one reaches the other.",
        "The tariff adds a tax to every imported SUV, so at each quantity sellers now need a higher price: supply moves up by the tax.",
        "Imported SUVs cost more (P₂) and fewer are bought (Q₂). Demand itself has not moved: this is a slide along it.",
        "Buyers who give up the import turn to U.S.-made SUVs, so demand for them shifts right.",
        "The U.S. market settles at a higher price and a higher quantity. Both the import and its substitute now cost more.",
    ],
    "quota": [
        "Each market starts at its own equilibrium. The two goods are close substitutes, so what happens to one reaches the other.",
        "The quota caps how many SUVs may come in, so less is supplied at every price: the import supply curve shifts left.",
        "Imported SUVs cost more (P₂) and fewer are bought (Q₂). From here on, the quota plays out just as a tariff does.",
        "Buyers who give up the import turn to U.S.-made SUVs, so demand for them shifts right.",
        "The U.S. market settles at a higher price and a higher quantity. Both the import and its substitute now cost more.",
    ],
}


def suv_config():
    ax = {"x": "Q", "y": "P", "xmax": 110, "ymax": 110}

    def imp(kind):
        s2 = {"id": "S2", "label": "S + Tariff" if kind == "tariff" else "S + Quota", "pts": [[10, 40], [60, 90]],
              "color": "red", "from": "S", "at": 1}
        moves = [{"from": [55, 59], "to": [55, 81], "at": 1, "offset": 0}] if kind == "tariff" else []
        if kind == "tariff":
            s2["shiftArrow"] = False
        else:
            s2["arrowP"] = 80
        return {"heading": "Imported SUVs", "axes": ax,
                "curves": [{"id": "D", "label": "D", "pts": [[10, 90], [90, 10]]},
                           {"id": "S", "label": "S", "pts": [[10, 10], [95, 95]]}, s2],
                "points": [{"q": E1[0], "p": E1[1], "pl": "P₁", "ql": "Q₁"},
                           {"q": E2[0], "p": E2[1], "pl": "P₂", "ql": "Q₂", "color": "red", "at": 2}],
                "moves": moves}

    us = {"heading": "U.S.-Made SUVs", "axes": ax,
          "curves": [{"id": "D1", "label": "D₁", "pts": [[10, 90], [90, 10]]},
                     {"id": "S", "label": "S", "pts": [[10, 10], [92, 92]]},
                     {"id": "D2", "label": "D₂", "pts": [[40, 90], [100, 30]], "color": "red", "from": "D1", "at": 3, "arrowP": 80}],
          "points": [{"q": U1[0], "p": U1[1], "pl": "P₁", "ql": "Q₁"},
                     {"q": U2[0], "p": U2[1], "pl": "P₂", "ql": "Q₂", "color": "red", "at": 4}]}
    cfg = {"title": "A Tariff or a Quota on Imported SUVs",
           "lede": "Pick a policy, then step through both markets.",
           "scenarios": {k: {"label": "Tariff" if k == "tariff" else "Quota", "panels": [imp(k), us], "steps": SUV_STEPS[k]}
                         for k in ("tariff", "quota")},
           "panels": [imp("tariff"), us], "steps": SUV_STEPS["tariff"]}
    for st in SUV_STEPS.values():
        for s in st:
            check_caption(s)
    return cfg


# ---------------------------------------------------------------------------------------------------------------
# 3. A tariff-rate quota
# ---------------------------------------------------------------------------------------------------------------
TRQ_CAPTION = ("The rate barely leaves the axis until the threshold, then jumps almost to the top. That cliff, not any "
               "legal cap, is what holds imports near 100,000.")


def trq_config():
    check_caption(TRQ_CAPTION)
    return {"title": "A Tariff-Rate Quota on Canadian Widgets",
            "axes": {"x": "Widgets Imported", "y": "Tariff Rate", "xmax": 200000, "ymax": 112, "pct": "y",
                     "xticks": [100000], "yticks": [2, 100]},
            "curves": [{"id": "in", "label": "", "pts": [[0, 2], [100000, 2]], "color": "navy"},
                       {"id": "over", "label": "", "pts": [[100000, 100], [200000, 100]], "color": "red"},
                       {"id": "jump", "label": "", "pts": [[100000, 2], [100000, 100]], "thin": True, "dashed": True}],
            "points": [{"q": 30000, "p": 2, "dot": False, "guides": False, "showP": False, "showQ": False,
                        "label": "In-quota: 2%", "dx": 0, "dy": -16},
                       {"q": 150000, "p": 100, "dot": False, "guides": False, "showP": False, "showQ": False,
                        "label": "Over-quota: 100%", "dx": 0, "dy": 18}],
            "caption": TRQ_CAPTION}


def sdg(cfg):
    return '<div class="sdg"><script type="application/json">\n' + json.dumps(cfg, ensure_ascii=False, indent=1) + "\n</script></div>"


SUV_ANCHOR = "The result: prices rise for both the import and its domestic substitute.</p>"
TRQ_ANCHOR = "Canada sets over-quota tariffs of roughly 300% on butter and cheese.</p>"


def build(src):
    p = Page(src)
    p.replace_img("hofstedeculturaldimension.png", hofstede)
    p.insert_after(SUV_ANCHOR, sdg(suv_config()))
    p.insert_after(TRQ_ANCHOR, sdg(trq_config()))
    p.add_head(embed_engine.blocks())
    return p


if __name__ == "__main__":
    build_main(build)
