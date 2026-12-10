"""REE3043 Chapter 19: the API's Balanced and Concise made from the Full-Table, fixed to the house rules
(Ian, 2026-11-30).

    python scripts/ree3043/chapter19_table_editions.py SRC_DIR OUTDIR

Writes both versions of each, as the Full has: -Table with the verified Centre Point table, and the
plain name with the spreadsheet image in its place.

SRC_DIR holds the Full source and API-Balanced-Table.html / API-Concise-Table.html. Both already carry the
verified Centre Point table; the build asserts every cell against the Full-Table's. The Concise goes back
on the Full's own h1/h2 headings, its subheads end in a colon, and no two calculators sit back to back.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import chapter19 as C
import chapter19_editions as E


def cells(t):
    i = t.index('<table class="financial proforma"')
    s = t[i:t.index("</table>", i)]
    return [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", s, re.S)]


def balanced(src, full):
    t = E.base(src)
    assert E.heads(t) == E.heads(full)
    assert cells(t) == cells(full)
    return t


def concise(src, full):
    t = E.base(src)

    def r(a, b):
        nonlocal t
        t = C.sub1(t, a, b, a[:40])

    r("<h1>Chapter 19 — Investment Decisions: NPV and IRR</h1>\n\n<h2>DCF Framework Overview</h2>", "<h1>Introduction</h1>")
    r("  <li>Standard holding period: <b>10 years</b> (textbook uses 5 for simplicity)</li>\n</ul>",
      "</ul>\n\n<h1>Investment Valuation Using Discounted Cash Flow Models</h1>\n\n"
      "<p>A DCF analysis has three parts: a yearly cash flow forecast, the net proceeds from sale, and a discount rate. "
      "The standard holding period is <b>10 years</b> (the textbook uses 5 for simplicity).</p>")
    r("<h2>Centre Point Pro Forma</h2>", "<h2>Centre Point Example</h2>")
    r(">Minus Vacancy &amp; Collections, VC<", ">Minus Vacancy &amp; Collections Costs, VC<")
    r(">Residual Value/Net Proceeds from Sale<", ">Residual Value/Net Proceeds from Sale of Property<")
    r("<h2>Before-Tax Cash Flows (BTCF) and Equity Reversion (BTER)</h2>", "<h2>Calculating Before-Tax Cash Flows and Before-Tax Equity Reversion</h2>")
    r("<h2>Net Present Value (NPV)</h2>", "<h2>Calculating the Net Present Value</h2>")
    r("<h2>Internal Rate of Return (IRR)</h2>", "<h1>Calculating the Internal Rate of Return</h1>")
    r("<h3>IRR Decision Rule</h3>", "<h2>The Use of the Internal Rate of Return</h2>\n\n<h3>IRR Decision Rule</h3>")
    r("<h2>Impact of Leverage on Returns and Risk</h2>", "<h1>The Impact of Leverage on Expected Returns and Risk</h1>")
    r("<h2>After-Tax Cash Flows</h2>", "<h1>Income Taxes and Investor Cash Flows</h1>")
    r("<h3>Tax Impact Summary</h3>", "<h2>Summary</h2>")
    r("<h2>Practice Problems</h2>", """<h1>More Detailed Cash Flow Projections</h1>

<p>Real pro formas break revenue, vacancies, operating expenses, capital expenditures and debt service into far more categories than Centre Point's simple one.</p>

<h1>Varying the Assumptions</h1>

<p><b>Sensitivity analysis</b> recalculates NPV and IRR under base, best- and worst-case inputs; a <b>Monte Carlo simulation</b> gives key inputs probability distributions and produces a distribution of IRRs.</p>

<h1>Additional Practice Problems</h1>""")
    r("<h3>Study Question 19-4: Before-Tax Equity Reversion</h3>", "<h2>Study Question 19-4</h2>\n<p><i>Before-tax equity reversion.</i></p>")
    r("<h3>Study Question 19-7: Unlevered IRR and NPV</h3>", "<h2>Study Question 19-7</h2>\n<p><i>Unlevered IRR and NPV.</i></p>")
    r("<h3>Study Question 19-9: Levered NPV and IRR</h3>", "<h2>Study Question 19-9</h2>\n<p><i>Levered NPV and IRR.</i></p>")
    # no two calculators back to back: each answer under its own calculator
    r('data-solve="IRR"></div>\n<div class="hp10bii-cf" data-cf="-720000,130000,136500,143325,976091.25" data-iyr="14" data-solve="NPV"></div>\n'
      "<p><b>IRR = 21.88%</b> &gt; 14% → Accept. <b>NPV = $173,732</b> → Accept.</p>",
      'data-solve="IRR"></div>\n<p><b>IRR = 21.88%</b> &gt; 14% → Accept.</p>\n'
      '<div class="hp10bii-cf" data-cf="-720000,130000,136500,143325,976091.25" data-iyr="14" data-solve="NPV"></div>\n'
      "<p><b>NPV = $173,732</b> → Accept.</p>")
    r('data-iyr="12" data-solve="NPV"></div>\n<div class="hp10bii-cf" data-cf="-211187.50,48492,53768,59282,65043,366108" data-solve="IRR"></div>\n'
      "<p><b>NPV ≈ $166,244</b> → Accept. <b>Levered IRR = 31.09%</b> &gt; 12% → Accept.</p>",
      'data-iyr="12" data-solve="NPV"></div>\n<p><b>NPV ≈ $166,244</b> → Accept.</p>\n'
      '<div class="hp10bii-cf" data-cf="-211187.50,48492,53768,59282,65043,366108" data-solve="IRR"></div>\n'
      "<p><b>Levered IRR = 31.09%</b> &gt; 12% → Accept.</p>")
    r("25% × $775,000 = $193,750 + 3% × $581,250 = $17,437.50 → Total = <b>$211,187.50</b>",
      "down payment 25% × $775,000 = $193,750, plus up-front costs 3% × $581,250 = $17,437.50; total = <b>$211,187.50</b>")
    t = re.sub(r"(<h3[^>]*>)(.*?)(?<!:)</h3>", r"\1\2:</h3>", t)

    assert E.heads(t) == E.heads(full) + [("2", "Glossary"), ("2", "Key Takeaways")], E.heads(t)
    h3 = re.findall(r"<h3[^>]*>(.*?)</h3>", t)
    assert h3 and all(h.endswith(":") for h in h3)
    assert cells(t) == cells(full)
    assert not re.search(r'class="hp10bii[^"]*"[^>]*></div>\s*<div class="hp10bii', t)
    assert "<img" not in t and "Good luck" not in t
    return t


def with_image(t, full_img):
    """The image version: the spreadsheet picture in place of the table and its side boxes, and no table CSS.
    An empty full_img drops the pro forma altogether (the Concise)."""
    i = t.index('<div class="pf-wrap">')
    end = "</table>\n</div>\n</div>\n"
    j = t.index(end, t.index('<div class="pf-side">')) + len(end)
    t = t[:i] + (full_img + "\n" if full_img else "") + t[j:]
    while ".pf-wrap {" in t or ".pf-side {" in t:
        k = t.index(".pf-wrap {") if ".pf-wrap {" in t else t.index(".pf-side {")
        a = t.rindex("<style>", 0, k)
        b = t.index("</style>", k) + len("</style>\n")
        body = t[a:b]
        assert "proforma" in body or "pf-side" in body
        # strip only the table rules when the block also styles the rest of the page
        rest = re.sub(r"/\* sized to fit[^*]*\*/\n|(?:table\.financial\.proforma|\.pf-wrap|\.pf-side)[^{]*\{[^}]*\}\n?|@media \(max-width: 720px\) \{(?:[^{}]*\{[^}]*\})*\s*\}\n?", "", body)
        t = t[:a] + ("" if re.fullmatch(r"<style>\s*</style>\n?", rest) else rest) + t[b:]
    assert "financial proforma" not in t and "pf-" not in t and t.count(C.IMG) == (1 if full_img else 0)
    return t


def concise_no_proforma(t):
    t = with_image(t, "")
    t = C.sub1(t, "<h2>Centre Point Example</h2>\n\n",
               "<h2>Centre Point Example</h2>\n\n<p>Centre Point's pro forma projects NOI for six years; Year 6's NOI sets "
               "the sale price at the end of the 5-year holding period.</p>\n\n", "cp lead")
    t = C.sub1(t, "V_5 = \\frac{\\text{NOI}_6}{R_t} = \\frac{\\$103{,}291}{0.0875} = \\$1{,}180{,}469\n\\]\n",
               "V_5 = \\frac{\\text{NOI}_6}{R_t} = \\frac{\\$103{,}291}{0.0875} = \\$1{,}180{,}469\n\\]\n\n"
               "<p>Minus 4% selling expenses ($47,219) = <b>net selling proceeds of $1,133,250</b>.</p>\n", "v5")
    assert round(1180469 * 0.04) == 47219 and 1180469 - 47219 == 1133250
    return re.sub(r"\n{3,}", "\n\n", t)


def main(src_dir, out):
    os.makedirs(out, exist_ok=True)
    full_image = C.fix(open(os.path.join(src_dir, "REE3043-Fall26-Exam4-Chapter19-FULL.html"), encoding="utf-8").read())
    i = full_image.index(C.IMG)
    img = full_image[i:full_image.index("/>", i) + 2]
    full = C.with_table(full_image)
    for name, fn, f in (("Balanced", balanced, "API-Balanced-Table.html"), ("Concise", concise, "API-Concise-Table.html")):
        html = fn(open(os.path.join(src_dir, f), encoding="utf-8").read(), full)
        # the Concise carries no pro forma (Ian, 2026-11-30): it uses only the NOI row, which its own
        # BTCF table has, and the sale price, which the V5 line and the selling-cost line below give
        versions = (("-Table", html), ("", with_image(html, img))) if name == "Balanced" else (("", concise_no_proforma(html)),)
        for suffix, page in versions:
            p = os.path.join(out, "REE3043-263-Exam4-Chapter19-%s%s.html" % (name, suffix))
            open(p, "w", encoding="utf-8").write(page)
            print(os.path.basename(p), len(C.words(page)), "words")


if __name__ == "__main__":
    main(*sys.argv[1:3])
