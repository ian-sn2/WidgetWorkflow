"""REE3043 Chapter 19: the Balanced and Concise the API made, fixed to the house rules (Ian, 2026-11-30).

    python scripts/ree3043/chapter19_editions.py SRC_DIR OUTDIR

SRC_DIR holds the Full source and API-Balanced.html / API-Concise.html. Both editions get the doctype,
the plain-text arithmetic of the Full (MathJax kept for the V5 fraction and E(R_j)), and the verified
Centre Point table in place of the spreadsheet image. The Concise is put back on the Full's own h1/h2
headings (its subheads end in a colon) and no two calculators sit back to back.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import chapter19 as C


def heads(h):
    return [(m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()) for m in re.finditer(r"<h([12])[^>]*>(.*?)</h\1>", h, re.S)]


def base(t):
    if not t.lstrip().lower().startswith("<!doctype"):
        t = "<!DOCTYPE html>\n" + t
    t = re.sub(r"<!-- [A-Z ]+AUDIT:.*?-->\n?", "", t)
    return re.sub(r"\n{3,}", "\n\n", t)


def balanced(src, full):
    t = base(src)
    t = C.sub1(t, "the lecture slides", "class", "slides") if "the lecture slides" in t else t
    t = C.plain_math(t, expect=None, inline="\\(12 \\times" in t)
    t = C.with_table(t)
    assert heads(t) == heads(full), [x for x in heads(full) if x not in heads(t)]
    return t


def concise(src, full):
    t = base(src)
    r = lambda a, b: C.sub1(t, a, b, a[:40])
    t = r("<h1>Chapter 19 — NPV and IRR: Investment Decisions</h1>\n\n<h2>DCF Framework</h2>", "<h1>Introduction</h1>")
    t = r("<p>Even if held briefly, project 10 years", "<h1>Investment Valuation Using Discounted Cash Flow Models</h1>\n\n<p>Even if held briefly, project 10 years")
    t = r("<h2>Centre Point Pro Forma</h2>", "<h2>Centre Point Example</h2>")
    t = r("<h3>Terminal (Residual) Value</h3>", "<h3>Terminal (Residual) Value:</h3>")
    t = r("<h2>Before-Tax Cash Flows (BTCFs) and Before-Tax Equity Reversion (BTER)</h2>", "<h2>Calculating Before-Tax Cash Flows and Before-Tax Equity Reversion</h2>")
    t = r("<h3>Effective Borrowing Cost</h3>", "<h3>Effective Borrowing Cost:</h3>")
    t = r("<h2>Net Present Value (NPV)</h2>", "<h2>Calculating the Net Present Value</h2>")
    t = r("<h2>Internal Rate of Return (IRR)</h2>", "<h1>Calculating the Internal Rate of Return</h1>")
    t = r("<ul>\n    <li>If \\(r \\geq y_e\\) → <b>accept</b></li>", "<h2>The Use of the Internal Rate of Return</h2>\n\n<ul>\n    <li>If \\(r \\geq y_e\\) → <b>accept</b></li>")
    t = r("<h3>IRR Limitations</h3>", "<h3>IRR Limitations:</h3>")
    t = r("<h2>Leverage: Impact on Returns and Risk</h2>", "<h1>The Impact of Leverage on Expected Returns and Risk</h1>")
    t = r("<h2>After-Tax Cash Flows</h2>", "<h1>Income Taxes and Investor Cash Flows</h1>")
    t = r("<table>\n    <tr><th>Metric</th><th>Before-Tax</th><th>After-Tax</th></tr>", "<h2>Summary</h2>\n\n<table>\n    <tr><th>Metric</th><th>Before-Tax</th><th>After-Tax</th></tr>")
    # two of the Full's h1s had nothing in the API's Concise; a line each, from the Full
    t = r("<h2>Practice Problems</h2>", """<h1>More Detailed Cash Flow Projections</h1>

<p>Real pro formas break revenue, vacancies, operating expenses, capital expenditures and debt service into far more categories than Centre Point's simple one.</p>

<h1>Varying the Assumptions</h1>

<p><b>Sensitivity analysis</b> recalculates NPV and IRR under base, best- and worst-case inputs; a <b>Monte Carlo simulation</b> gives key inputs probability distributions and produces a distribution of IRRs.</p>

<h1>Additional Practice Problems</h1>""")
    t = r("<h3>Study Question 19-4 — Before-Tax Equity Reversion</h3>", "<h2>Study Question 19-4</h2>")
    t = r("<h3>Study Question 19-7 — Unlevered IRR and NPV</h3>", "<h2>Study Question 19-7</h2>")
    t = r("<h3>Study Question 19-9 — Levered IRR and NPV</h3>", "<h2>Study Question 19-9</h2>")
    # never two calculators back to back
    t = r('<div class="hp10bii-cf" data-cf="-720000,130000,136500,143325,976091.25" data-solve="IRR"></div>\n<div class="hp10bii-cf" data-cf="-720000,130000,136500,143325,976091.25" data-iyr="14" data-solve="NPV"></div>',
          '<p><b>IRR:</b></p>\n\n<div class="hp10bii-cf" data-cf="-720000,130000,136500,143325,976091.25" data-solve="IRR"></div>\n\n<p><b>NPV</b> at the 14% required return:</p>\n\n<div class="hp10bii-cf" data-cf="-720000,130000,136500,143325,976091.25" data-iyr="14" data-solve="NPV"></div>')
    t = r('<div class="hp10bii-cf" data-cf="-211187.50,48492,53768,59282,65043,366108" data-iyr="12" data-solve="NPV"></div>\n<div class="hp10bii-cf" data-cf="-211187.50,48492,53768,59282,65043,366108" data-solve="IRR"></div>',
          '<p><b>NPV</b> at the 12% required return:</p>\n\n<div class="hp10bii-cf" data-cf="-211187.50,48492,53768,59282,65043,366108" data-iyr="12" data-solve="NPV"></div>\n\n<p><b>Levered IRR:</b></p>\n\n<div class="hp10bii-cf" data-cf="-211187.50,48492,53768,59282,65043,366108" data-solve="IRR"></div>')
    t = C.plain_math(t, expect=None, inline=False)
    # the verified table, without the notes and sale boxes the Concise already states
    i = t.index(C.IMG); j = t.index("/>", i) + 2
    tab = C.table_html(); tab = tab[:tab.index('<div class="pf-side">')]
    t = t[:i] + tab + t[j:]
    t = C.sub1(t, "</head>", C.TABLE_CSS + "</head>", "table css")
    assert heads(t) == heads(full) + [("2", "Glossary"), ("2", "Key Takeaways")], [x for x in heads(t) if x not in heads(full)]
    assert all(h.endswith(":") for h in re.findall(r"<h3>(.*?)</h3>", t))
    assert "<img" not in t and "This is the end" not in t
    # no two calculators with nothing between them
    assert not re.search(r'</div>\s*<div class="hp10bii', t)
    return t


def main(src_dir, out):
    C.verify()
    os.makedirs(out, exist_ok=True)
    full = C.with_table(C.fix(open(os.path.join(src_dir, "REE3043-Fall26-Exam4-Chapter19-FULL.html"), encoding="utf-8").read()))
    for name, fn, f in (("Balanced", balanced, "API-Balanced.html"), ("Concise", concise, "API-Concise.html")):
        html = fn(open(os.path.join(src_dir, f), encoding="utf-8").read(), full)
        p = os.path.join(out, "REE3043-263-Exam4-Chapter19-%s.html" % name)
        open(p, "w", encoding="utf-8").write(html)
        print(os.path.basename(p), len(C.words(html)), "words")


if __name__ == "__main__":
    main(*sys.argv[1:3])
