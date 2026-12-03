"""MCB4503 Exam 4 Module 13 (Fall '26), 2026-11-09: sharper figures and an interactive phage-family pie.

Four soft figures point at Real-ESRGAN x4 versions (the "-hd" PNGs, uploaded beside the originals); the
phage-family pie becomes a hoverable chart. Seven families under 60 genomes fold into one "Other" slice:
slivers under 1% cannot be hovered or read. Clicking that slice (or its legend row) opens a second pie of
the seven, with a Back button (2026-12-03, after the drill-down pies in Penn State's teaching showcase).

    python scripts/mcb4503/module13.py SRC.html OUT.html
"""
import sys, os, math, html, json

HD = ["01-mycovirus-genome-types", "02-giant-virus-structure", "04-bacteriophage-diversity", "09-archaeal-virus-morphologies2"]
PIE_IMG = "mcb4503-253-exam4-module13-05-phage-family-pie-chart.png"

# Counts as printed on the source chart. The five smallest slices carry no names on the chart; they are matched
# to the legend's last five entries in its own order, largest first, which is how the chart's legend is laid out.
MAIN = [("Siphoviridae", 4759, "#2a78d6"), ("Myoviridae", 1402, "#eb6834"), ("Podoviridae", 1012, "#1baf7a"),
        ("Unclassified", 479, "#eda100"), ("Microviridae", 441, "#e87ba4"), ("Herelleviridae", 199, "#008300")]
TAIL = [("Inoviridae", 57), ("Ackermannviridae", 51), ("Tectiviridae", 16), ("Leviviridae", 11),
        ("Cystoviridae", 5), ("Corticoviridae", 4), ("Plasmaviridae", 1)]
OTHER = ("Other families", sum(n for _, n in TAIL), "#8a8f98")
TOTAL = sum(n for _, n, _ in MAIN) + OTHER[1]
assert TOTAL == 8437, TOTAL

def pct(n): return f"{100 * n / TOTAL:.1f}%"
def fmt(n): return f"{n:,}"

TAIL_COLS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#7b5cc4"]
OTHER_I = len(MAIN)   # index of the "Other families" slice in the top view

def _arcs(slices, total, view):
    """One pie's slices as SVG groups. A share is printed on its own slice only where it fits (10% or more)."""
    cx = cy = 150; r = 140; a = -90.0; out = ""
    for i, (name, n, col) in enumerate(slices):
        sweep = 360 * n / total; a1 = a + sweep
        x0, y0 = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
        d = f"M{cx} {cy} L{x0:.2f} {y0:.2f} A{r} {r} 0 {1 if sweep > 180 else 0} 1 {x1:.2f} {y1:.2f} Z"
        mid = math.radians(a + sweep / 2); lab = ""
        if n / total >= 0.10:
            k = 0.62
            lab = (f'<text x="{cx + r*k*math.cos(mid):.1f}" y="{cy + r*k*math.sin(mid) + 5:.1f}" '
                   f'text-anchor="middle">{100 * n / total:.1f}%</text>')
        drill = ' data-drill="1"' if view == 0 and i == OTHER_I else ""
        out += (f'<g class="pp-s" data-v="{view}" data-i="{i}"{drill} '
                f'style="--dx:{6*math.cos(mid):.2f}px;--dy:{6*math.sin(mid):.2f}px">'
                f'<path d="{d}" fill="{col}"/>{lab}</g>')
        a = a1
    return out

def _rows(slices, total, view):
    rows = ""
    for i, (name, n, col) in enumerate(slices):
        nm = name if name in ("Unclassified", "Other families") else f"<i>{name}</i>"
        share = f"{100 * n / total:.1f}%"
        if view == 0 and i == OTHER_I:
            rows += (f'<div class="pp-row pp-drill" data-v="0" data-i="{i}" data-drill="1" tabindex="0" role="button" '
                     f'aria-label="Other families: {fmt(n)} genomes, {share}. Open to see the seven families.">'
                     f'<span class="pp-sw" style="background:{col}"></span>'
                     f'<span class="pp-nm">{nm}<span class="pp-open">Open the seven families &rsaquo;</span></span>'
                     f'<span class="pp-n">{fmt(n)}</span><span class="pp-p">{share}</span></div>')
        else:
            rows += (f'<div class="pp-row" data-v="{view}" data-i="{i}" tabindex="0" role="button" '
                     f'aria-label="{html.escape(name)}: {fmt(n)} genomes, {share}">'
                     f'<span class="pp-sw" style="background:{col}"></span><span class="pp-nm">{nm}</span>'
                     f'<span class="pp-n">{fmt(n)}</span><span class="pp-p">{share}</span></div>')
    return rows

CSS = """
.phage-pie { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; max-width:760px; margin:18px auto; padding:16px 18px 12px; background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.phage-pie * { box-sizing:border-box; }
.phage-pie .pp-title { font-weight:800; font-size:1.02rem; margin:0 0 2px; text-align:center; }
.phage-pie .pp-lede { font-size:.86rem; color:var(--muted); margin:0 0 10px; text-align:center; }
.phage-pie .pp-crumb { display:flex; align-items:center; gap:10px; min-height:44px; margin:0 0 6px; }
.phage-pie .pp-back { min-height:44px; padding:0 14px; border:1px solid var(--rule); border-radius:8px; background:#f1f4f9; color:var(--ink); font:inherit; font-weight:700; font-size:.88rem; white-space:nowrap; flex:none; cursor:pointer; }
.phage-pie .pp-back:hover { background:#e4e9f2; }
.phage-pie .pp-back:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.phage-pie .pp-where { font-size:.9rem; color:var(--muted); }
.phage-pie .pp-where b { color:var(--ink); }
.phage-pie .pp-view[hidden], .phage-pie .pp-crumb[hidden] { display:none; }
.phage-pie .pp-view { animation:pp-in .28s ease-out; }
@keyframes pp-in { from { opacity:0; transform:scale(.94); } to { opacity:1; transform:none; } }
.phage-pie .pp-body { display:flex; gap:22px; align-items:center; }
.phage-pie svg { flex:0 0 46%; width:46%; height:auto; display:block; overflow:visible; }
.phage-pie .pp-s path { stroke:#fff; stroke-width:2; transition:opacity .15s, transform .15s; cursor:pointer; }
.phage-pie .pp-s text { font-size:14px; font-weight:800; fill:#fff; pointer-events:none; transition:opacity .15s; paint-order:stroke; stroke:rgba(0,0,0,.25); stroke-width:2px; }
.phage-pie svg, .phage-pie svg *, .phage-pie svg:focus, .phage-pie .pp-s:focus, .phage-pie .pp-s path:focus { outline:none; }
.phage-pie .pp-s.on path { transform:translate(var(--dx), var(--dy)); }
.phage-pie .pp-view.has-on .pp-s:not(.on) { opacity:.28; }
.phage-pie .pp-side { flex:1 1 auto; min-width:0; }
.phage-pie .pp-read { min-height:3.1em; margin:0 0 8px; padding:6px 10px; border-left:4px solid var(--rule); font-size:.92rem; line-height:1.35; }
.phage-pie .pp-read b { font-weight:800; }
.phage-pie .pp-row { display:grid; grid-template-columns:14px 1fr auto 3.6em; gap:8px; align-items:start; padding:4px 6px; border-radius:6px; font-size:.9rem; line-height:1.3; cursor:pointer; outline:none; }
.phage-pie .pp-row:hover, .phage-pie .pp-row.on, .phage-pie .pp-row:focus-visible { background:#f1f4f9; }
.phage-pie .pp-row:focus-visible { box-shadow:0 0 0 2px #2a78d6 inset; }
.phage-pie .pp-sw { width:12px; height:12px; border-radius:3px; margin-top:3px; }
.phage-pie .pp-n, .phage-pie .pp-p { text-align:right; font-variant-numeric:tabular-nums; }
.phage-pie .pp-p { color:var(--muted); }
.phage-pie .pp-open { display:block; font-size:.8rem; font-weight:700; color:#2a78d6; margin-top:2px; }
.phage-pie .pp-src { font-size:.78rem; color:var(--muted); text-align:right; margin:10px 0 0; }
@media (max-width:600px) { .phage-pie .pp-body { flex-direction:column; gap:10px; } .phage-pie svg { width:78%; flex-basis:auto; } .phage-pie .pp-side { width:100%; } .phage-pie .pp-row { min-height:44px; align-items:center; } }
@media (prefers-reduced-motion: reduce) { .phage-pie .pp-s path, .phage-pie .pp-s text { transition:none; } .phage-pie .pp-view { animation:none; } }
"""

JS = """
(function () {
  var root = document.getElementById('phage-pie'), D = __DATA__, TOTAL = __TOTAL__, OTHER = __OTHER__;
  var views = root.querySelectorAll('.pp-view'), crumb = root.querySelector('.pp-crumb'), lede = root.querySelector('.pp-lede');
  var cur = 0, pinned = null;
  function fmt(n) { return n.toLocaleString('en-US'); }
  function pc(n, t) { return (100 * n / t).toFixed(1) + '%'; }
  function nm(s) { return (s === 'Unclassified' || s === 'Other families') ? s : '<i>' + s + '</i>'; }
  function rest() {
    var r = views[cur].querySelector('.pp-read');
    r.innerHTML = cur === 0
      ? '<b>' + fmt(TOTAL) + '</b> sequenced phage genomes in all. <i>Siphoviridae</i> alone make up more than half.'
      : '<b>' + fmt(OTHER) + '</b> genomes in seven small families, ' + pc(OTHER, TOTAL) + ' of all ' + fmt(TOTAL) + '. <i>Inoviridae</i> and <i>Ackermannviridae</i> are three quarters of them.';
    r.style.borderLeftColor = '';
  }
  function show(i) {
    var v = views[cur];
    v.classList.toggle('has-on', i !== null);
    v.querySelectorAll('[data-i]').forEach(function (el) { el.classList.toggle('on', i !== null && +el.dataset.i === i); });
    if (i === null) { rest(); return; }
    var d = D[cur][i], r = v.querySelector('.pp-read');
    var sw = v.querySelector('.pp-row[data-i="' + i + '"] .pp-sw');
    if (cur === 0) {
      r.innerHTML = '<b>' + nm(d[0]) + '</b>: ' + fmt(d[1]) + ' genomes, ' + pc(d[1], TOTAL) + ' of the total' +
        (i === __OTHER_I__ ? '. Click or tap to open the seven families inside it.' : '.');
    } else {
      r.innerHTML = '<b>' + nm(d[0]) + '</b>: ' + fmt(d[1]) + (d[1] === 1 ? ' genome, ' : ' genomes, ') + pc(d[1], OTHER) +
        ' of the other families and ' + pc(d[1], TOTAL) + ' of all ' + fmt(TOTAL) + '.';
    }
    r.style.borderLeftColor = sw.style.background;
  }
  function go(v, focusBack) {
    show(null); pinned = null; cur = v;
    views.forEach(function (el, k) { el.hidden = k !== v; });
    crumb.hidden = v === 0; lede.hidden = v !== 0;
    rest();
    if (v === 1 && focusBack) crumb.querySelector('.pp-back').focus();
    if (v === 0 && focusBack) views[0].querySelector('.pp-row[data-drill]').focus();
  }
  function act(el, kb) {
    var i = +el.dataset.i;
    if (el.dataset.drill) { go(1, kb); return; }
    pinned = (pinned === i) ? null : i; show(pinned);
  }
  root.querySelectorAll('.pp-view [data-i]').forEach(function (el) {
    var i = +el.dataset.i;
    el.addEventListener('mouseenter', function () { if (pinned === null) show(i); });
    el.addEventListener('mouseleave', function () { if (pinned === null) show(null); });
    el.addEventListener('click', function () { act(el, false); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); act(el, true); } });
    el.addEventListener('focus', function () { if (pinned === null) show(i); });
    el.addEventListener('blur', function () { if (pinned === null) show(null); });
  });
  crumb.querySelector('.pp-back').addEventListener('click', function (e) { go(0, e.detail === 0); });
  root.addEventListener('keydown', function (e) { if (e.key === 'Escape' && cur === 1) go(0, true); });
  go(0, false);
})();
"""

def pie_widget():
    top = MAIN + [OTHER]
    sub = [(n, c, col) for (n, c), col in zip(TAIL, TAIL_COLS)]
    data = [[[n, c] for n, c, _ in top], [[n, c] for n, c, _ in sub]]
    js = (JS.replace("__DATA__", json.dumps(data)).replace("__TOTAL__", str(TOTAL))
            .replace("__OTHER__", str(OTHER[1])).replace("__OTHER_I__", str(OTHER_I)))
    tail_aria = ", ".join(f"{n} {fmt(c)}" for n, c in TAIL)
    return f'''<div class="phage-pie" id="phage-pie">
<style>{CSS}</style>
<p class="pp-title">Sequenced Phage Genomes by Family</p>
<p class="pp-lede">Hover over or tap a slice or a family name to see its count. Open <b>Other families</b> to see the seven inside it.</p>
<div class="pp-crumb" hidden><button type="button" class="pp-back">&lsaquo; All families</button><span class="pp-where">All families &rsaquo; <b>Other families</b> ({fmt(OTHER[1])} genomes)</span></div>
<div class="pp-view" data-view="0">
<div class="pp-body">
<svg viewBox="-10 -10 320 320" role="img" aria-label="Pie chart of {fmt(TOTAL)} sequenced phage genomes by family: Siphoviridae {fmt(4759)}, Myoviridae {fmt(1402)}, Podoviridae {fmt(1012)}, unclassified {fmt(479)}, Microviridae {fmt(441)}, Herelleviridae {fmt(199)}, and seven other families {fmt(OTHER[1])}">{_arcs(top, TOTAL, 0)}</svg>
<div class="pp-side"><p class="pp-read" aria-live="polite"></p>
{_rows(top, TOTAL, 0)}
</div></div></div>
<div class="pp-view" data-view="1" hidden>
<div class="pp-body">
<svg viewBox="-10 -10 320 320" role="img" aria-label="Pie chart of the {fmt(OTHER[1])} genomes in the seven other families: {tail_aria}">{_arcs(sub, OTHER[1], 1)}</svg>
<div class="pp-side"><p class="pp-read" aria-live="polite"></p>
{_rows(sub, OTHER[1], 1)}
</div></div></div>
<p class="pp-src">From <i>Phage Diversity, Genomics, &amp; Phylogeny</i>, Nature (3 Feb 2020)</p>
<script>{js}</script>
</div>'''

def build(src, out):
    t = open(src, encoding="utf-8").read()
    # the current house head: font links and the v6 stylesheet in place of v5, and the live study-guide script,
    # which builds the table of contents, in place of content/sn25-v5.js
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "mar3023"))
    from pricing import modern_head
    t = modern_head(t)
    assert "sn25-v5" not in t, "old head left"
    assert t.count("<u>not</u>") == 1; t = t.replace("<u>not</u>", "<b>not</b>")   # the house format never underlines
    for n in HD:
        old = f"mcb4503-253-exam4-module13-{n}.png"; assert t.count(old) == 1, old
        t = t.replace(old, f"mcb4503-253-exam4-module13-{n}-hd.png")
    i = t.index(PIE_IMG); s = t.rindex("<img", 0, i); e = t.index("/>", i) + 2
    t = t[:s] + pie_widget() + t[e:]
    assert PIE_IMG not in t and t.count('id="phage-pie"') == 1
    open(out, "w", encoding="utf-8").write(t); print("wrote", out)

if __name__ == "__main__":
    build(*sys.argv[1:3])
