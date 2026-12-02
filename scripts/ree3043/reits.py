"""REE3043 Exam 4 REITs (Ian, 2026-12-02): the property-type table becomes a hoverable pie.

    python scripts/ree3043/reits.py SRC_DIR OUTDIR

SRC_DIR holds REE3043-Fall26-REITS-Full.html and the API's API-Balanced.html / API-Concise.html, as Ian
sent them. Each edition's market-cap table is swapped for the same pie (the table stays inside <noscript>),
and the sentence that points at "the table" points at the chart. Nothing else changes.

Each slice's note says what that kind of REIT owns, taken from the Full's own list of sectors.
"""
import sys, os, re, math, html

STEM = "REE3043-263-Exam4-REITs"

# (name, share %, colour, what it owns). Shares as printed (Feb 28, 2025); they are rounded and total 99.
SLICES = [
    ("Retail", 15, "#2a78d6", "Regional malls, outlet centers, shopping centers and power centers."),
    ("Health Care", 13, "#1baf7a", "Hospitals, medical office buildings and senior living facilities."),
    ("Industrial", 12, "#eb6834", "Warehouses, distribution centers and other industrial buildings."),
    ("Telecommunications", 11, "#7b4fc9", "Infrastructure: cell towers, energy pipelines, fiber cables and wireless networks."),
    ("Apartments", 9, "#eda100", "Apartment buildings, the largest piece of the residential group."),
    ("Data Centers", 9, "#0e8fa3", "Facilities where customers keep their data stored securely."),
    ("Self Storage", 7, "#e87ba4", "Storage space rented out to individuals and businesses."),
    ("Mortgage", 4, "#5b6474", "Mortgages and mortgage-backed securities. The one slice that earns interest rather than rent."),
    ("Specialty", 3, "#a0522d", "An unusual mix of property, such as theaters, outdoor advertising and farmland."),
    ("Office", 3, "#1d4f94", "Office real estate, from office parks to skyscrapers."),
    ("Gaming", 3, "#c0392b", "Casino properties."),
    ("Single-Family Homes", 2, "#b8a100", "Rental houses, part of the residential group."),
    ("Lodging/Resorts", 2, "#4fb3e8", "Hotels and resorts."),
    ("Manufactured Homes", 2, "#d4a373", "Manufactured housing, part of the residential group."),
    ("Timber", 2, "#008300", "Timberland they own; they harvest the timber and sell it."),
    ("Diversified", 2, "#9aa6b5", "Several property types at once, such as office and industrial. The market tends to mark these down."),
]
TOTAL = sum(s for _, s, _, _ in SLICES)
assert TOTAL == 99 and len(SLICES) == 16
assert sum(s for _, s, _, _ in SLICES[:4]) == 51   # "the four largest are about half"


def pie():
    cx = cy = 150; r = 140; a = -90.0; g = ""
    for i, (name, s, col, _) in enumerate(SLICES):
        sweep = 360 * s / TOTAL; a1 = a + sweep
        x0, y0 = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
        d = f"M{cx} {cy} L{x0:.2f} {y0:.2f} A{r} {r} 0 {1 if sweep > 180 else 0} 1 {x1:.2f} {y1:.2f} Z"
        mid = math.radians(a + sweep / 2); lab = ""
        if s >= 9:   # a share is printed on its slice only where it fits; the legend carries every one
            lab = f'<text x="{cx + r*.66*math.cos(mid):.1f}" y="{cy + r*.66*math.sin(mid) + 5:.1f}" text-anchor="middle">{s}%</text>'
        g += (f'<g class="rp-s" data-i="{i}" style="--dx:{6*math.cos(mid):.2f}px;--dy:{6*math.sin(mid):.2f}px">'
              f'<path d="{d}" fill="{col}"/>{lab}</g>')
        a = a1
    rows = "".join(
        f'<div class="rp-row" data-i="{i}" tabindex="0" role="button" aria-label="{html.escape(n)}: {s}% of listed REIT market cap">'
        f'<span class="rp-sw" style="background:{c}"></span><span>{html.escape(n)}</span><span class="rp-p">{s}%</span></div>'
        for i, (n, s, c, _) in enumerate(SLICES))
    data = "[" + ",".join('["%s",%d,"%s"]' % (n.replace('"', '\\"'), s, w.replace('"', '\\"')) for n, s, _, w in SLICES) + "]"
    label = ", ".join(f"{n} {s}%" for n, s, _, _ in SLICES)
    return f'''<div class="reit-pie" id="reit-pie" lang="en">
<style>
.reit-pie {{ --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; width:78%; max-width:820px; margin:18px auto; padding:16px 18px 12px; background:#fff; border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }}
.reit-pie * {{ box-sizing:border-box; }}
.reit-pie .rp-title {{ font-weight:800; font-size:1.02rem; margin:0 0 2px; text-align:center; }}
.reit-pie .rp-lede {{ font-size:.86rem; color:var(--muted); margin:0 0 10px; text-align:center; }}
.reit-pie .rp-body {{ display:flex; gap:20px; align-items:flex-start; }}
.reit-pie .rp-left {{ flex:0 0 46%; width:46%; }}
.reit-pie svg {{ width:100%; height:auto; display:block; overflow:visible; }}
.reit-pie .rp-s path {{ stroke:#fff; stroke-width:1.5; transition:opacity .15s, transform .15s; cursor:pointer; }}
.reit-pie .rp-s text {{ font-size:14px; font-weight:800; fill:#fff; pointer-events:none; paint-order:stroke; stroke:rgba(0,0,0,.3); stroke-width:2px; }}
.reit-pie svg, .reit-pie svg *, .reit-pie svg:focus {{ outline:none; }}
.reit-pie .rp-s.on path {{ transform:translate(var(--dx), var(--dy)); }}
.reit-pie.has-on .rp-s:not(.on) {{ opacity:.25; }}
.reit-pie .rp-read {{ min-height:5.6em; margin:12px 0 0; padding:6px 10px; border-left:4px solid var(--rule); font-size:.92rem; line-height:1.35; }}
.reit-pie .rp-read b {{ font-weight:800; }}
.reit-pie .rp-side {{ flex:1 1 auto; min-width:0; }}
.reit-pie .rp-row {{ display:grid; grid-template-columns:14px 1fr 3em; gap:8px; align-items:center; padding:3px 6px; border-radius:6px; font-size:.88rem; line-height:1.25; cursor:pointer; outline:none; }}
.reit-pie .rp-row:hover, .reit-pie .rp-row.on {{ background:#f1f4f9; }}
.reit-pie .rp-row:focus-visible {{ box-shadow:0 0 0 2px #2a78d6 inset; }}
.reit-pie .rp-sw {{ width:12px; height:12px; border-radius:3px; }}
.reit-pie .rp-p {{ text-align:right; font-variant-numeric:tabular-nums; color:var(--muted); }}
.reit-pie .rp-src {{ font-size:.76rem; color:var(--muted); text-align:right; margin:10px 0 0; }}
@media (max-width:600px) {{ .reit-pie {{ width:100%; }} .reit-pie .rp-body {{ flex-direction:column; gap:6px; }} .reit-pie .rp-left {{ width:100%; flex-basis:auto; }} .reit-pie svg {{ width:72%; margin:0 auto; }} .reit-pie .rp-side {{ width:100%; display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); column-gap:4px; }} .reit-pie .rp-row {{ min-height:44px; font-size:.82rem; grid-template-columns:12px minmax(0,1fr) 2.4em; gap:5px; padding:3px 4px; }} .reit-pie .rp-row span:nth-child(2) {{ hyphens:auto; -webkit-hyphens:auto; overflow-wrap:anywhere; }} }}
@media (prefers-reduced-motion: reduce) {{ .reit-pie .rp-s path {{ transition:none; }} }}
</style>
<p class="rp-title">Listed REIT Market Cap by Property Type</p>
<p class="rp-lede">Each type's share of the total market cap of all public, listed REITs, February 28, 2025.</p>
<div class="rp-body">
<div class="rp-left">
<svg viewBox="-10 -10 320 320" role="img" aria-label="Pie chart of listed REIT market cap by property type: {label}">{g}</svg>
<p class="rp-read" aria-live="polite"></p>
</div>
<div class="rp-side">
{rows}
</div>
</div>
<p class="rp-src">Shares are rounded, so they total {TOTAL}%.</p>
<script>
(function () {{
  var root = document.getElementById('reit-pie'), D = {data};
  var read = root.querySelector('.rp-read'), pinned = null;
  function rest() {{ read.innerHTML = 'The four largest types, <b>retail, health care, industrial and telecommunications</b>, make up about half of the market cap of listed REITs.'; read.style.borderLeftColor = ''; }}
  function show(i) {{
    root.classList.toggle('has-on', i !== null);
    root.querySelectorAll('[data-i]').forEach(function (el) {{ el.classList.toggle('on', i !== null && +el.dataset.i === i); }});
    if (i === null) {{ rest(); return; }}
    var d = D[i];
    read.innerHTML = '<b>' + d[0] + ' REITs: ' + d[1] + '%</b> of listed REIT market cap. ' + d[2];
    read.style.borderLeftColor = root.querySelector('.rp-row[data-i="' + i + '"] .rp-sw').style.background;
  }}
  root.querySelectorAll('[data-i]').forEach(function (el) {{
    var i = +el.dataset.i;
    el.addEventListener('mouseenter', function () {{ if (pinned === null) show(i); }});
    el.addEventListener('mouseleave', function () {{ if (pinned === null) show(null); }});
    el.addEventListener('click', function () {{ pinned = (pinned === i) ? null : i; show(pinned); }});
    el.addEventListener('keydown', function (e) {{ if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); pinned = (pinned === i) ? null : i; show(pinned); }} }});
    el.addEventListener('focus', function () {{ if (pinned === null) show(i); }});
    el.addEventListener('blur', function () {{ if (pinned === null) show(null); }});
  }});
  rest();
}})();
</script>
</div>'''


def table_rows(tab):
    """(name, share) for every row of the property-type table, whatever its markup."""
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", tab, re.S):
        c = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if c:
            out.append((c[0], int(c[1].rstrip("%"))))
    return out


def swap(t, pointer):
    """Swap the property-type table for the pie; the table stays inside <noscript>."""
    m = re.findall(r"<td>(?:<(?:b|strong)>)?Retail(?:</(?:b|strong)>)?</td>", t)
    assert len(m) == 1, m
    i = t.index(m[0])
    s = t.rindex("<table>", 0, i); e = t.index("</table>", i) + len("</table>")
    tab = t[s:e]
    got = table_rows(tab)
    assert [s_ for _, s_ in got] == [s_ for _, s_, _, _ in SLICES], got
    assert [n.split("/")[0] for n, _ in got] == [n.split("/")[0] for n, _, _, _ in SLICES], got
    t = t[:s] + pie() + "\n<noscript>\n" + tab + "\n</noscript>" + t[e:]
    if pointer:
        a, b = pointer
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    assert t.count('id="reit-pie"') == 1
    return t


def main(src, out):
    os.makedirs(out, exist_ok=True)
    jobs = (("Full", "REE3043-Fall26-REITS-Full.html",
             ("The accompanying table shows the relative importance", "The accompanying chart shows the relative importance")),
            ("Balanced", "API-Balanced.html",
             ("The table below shows the relative importance", "The chart below shows the relative importance")),
            ("Concise", "API-Concise.html", None))
    for name, f, pointer in jobs:
        t = swap(open(os.path.join(src, f), encoding="utf-8").read(), pointer)
        if name == "Full":
            assert t.count("The numbers in the right-hand column") == 1
            t = t.replace("The numbers in the right-hand column show the percentage of each classification of REIT",
                          "The numbers show the percentage of each classification of REIT")
        p = os.path.join(out, "%s-%s.html" % (STEM, name))
        open(p, "w", encoding="utf-8").write(t)
        print(p)


if __name__ == "__main__":
    main(*sys.argv[1:3])
