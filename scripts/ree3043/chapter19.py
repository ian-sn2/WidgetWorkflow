"""REE3043 Fall '26, Chapter 19 (Investment Decisions: NPV and IRR), 2026-11-30.

Two versions of the Full, per Ian:
  ...-Full.html        the Centre Point pro forma stays the spreadsheet image
  ...-Full-Table.html  the same page with that image rebuilt as an HTML table

Every cell of the table is typed from the image and then checked against the spreadsheet's own arithmetic
(3% rent growth, 10% vacancy, 40% and 5% of EGI, 0.0875 going-out cap rate, 4% selling costs, 10% discount
rate); the build stops if any cell disagrees. Both versions also get the house head, MathJax sized to the
body text and scrolling inside its own box on a phone, and the markup fixes listed in fix().

    python scripts/ree3043/chapter19.py SRC.html OUTDIR
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
from chapter17 import HEAD_OLD_CSS
# the house order: the stylesheet, then the font links
HEAD_NEW_CSS = ('<link rel="stylesheet" href="https://smokinnotes.s3.us-east-1.amazonaws.com/content/sn25-v6.css">\n'
                '    <link rel="preconnect" href="https://fonts.googleapis.com">\n    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '    <link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">')


def sub1(t, old, new, what):
    assert t.count(old) == 1, (what, t.count(old)); return t.replace(old, new)


def words(h):
    b = h[h.index("<body"):]
    b = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", " ", b, flags=re.S)
    return re.sub(r"<[^>]+>", " ", b).split()


# MathJax: the house sheet sizes `.mjx-container`, a class MathJax 3 never sets (it renders an
# <mjx-container> element), so the rule never applies and MathJax scales itself to match the font's
# x-height -- 22.25px against the 18px body text here. matchFontHeight:false sets it at the text's own
# size; \text{} takes the page font, so a formula's words match the sentence around it. On a phone a
# displayed formula scrolls inside its own box instead of pushing the page sideways.
MJ_OLD = """    MathJax = {
        tex: {
            displayMath: [['\\\\[','\\\\]']],
            inlineMath: [['\\\\(','\\\\)']]
        }
    };"""
MJ_NEW = """    MathJax = {
        tex: {
            displayMath: [['\\\\[','\\\\]']],
            inlineMath: [['\\\\(','\\\\)']]
        },
        chtml: { matchFontHeight: false, mtextInheritFont: true }
    };"""
MJ_CSS = """<style>
mjx-container[display="true"] { overflow-x: auto; overflow-y: hidden; max-width: 100%; padding: 2px 0; }
@media (max-width: 600px) {
  mjx-container:not([display="true"]) { display: inline-block; max-width: 100%; overflow-x: auto; overflow-y: hidden; vertical-align: middle; }
  table { display: block; overflow-x: auto !important; max-width: 100%; }
}
</style>
"""


def fix(src):
    t = src
    t = sub1(t, HEAD_OLD_CSS, HEAD_NEW_CSS, "css")
    t = sub1(t, '<script src="https://smokinnotes.s3.us-east-1.amazonaws.com/content/sn25-v5.js"></script>',
             '<script src="https://smokinnotes.s3.us-east-1.amazonaws.com/studyguide/sn25-v2.js"></script>', "js")
    t = sub1(t, MJ_OLD, MJ_NEW, "mathjax config")
    t = sub1(t, "</head>", MJ_CSS + "</head>", "mjx css")
    # three study questions wrapped a <ul> in <strong> (and one opened it inside a <p>); the bold moves onto each item
    t = sub1(t, """<p><strong>Consider the following investment in a retail shopping center:</p>""",
             """<p><strong>Consider the following investment in a retail shopping center:</strong></p>""", "sq4 p")
    for opener in ("""</ul>
</strong>
<p><strong>What is the before-tax equity reversion?""", """</ul>
</strong>
<p><strong>What is the unlevered internal rate""", """</ul>
</strong>
<p><strong>a) What is the required equity"""):
        t = sub1(t, opener, opener.replace("</ul>\n</strong>\n", "</ul>\n"), "strong close")
    t = sub1(t, """<strong>
<ul>
    <li>The purchase price is $720,000.""", """<ul>
    <li>The purchase price is $720,000.""", "sq7 strong")
    t = sub1(t, """<strong>
<ul>
    <li>The purchase price is $775,000.""", """<ul>
    <li>The purchase price is $775,000.""", "sq9 strong")
    for start in ("The purchase price is $2.1 million.", "The purchase price is $720,000.", "The purchase price is $775,000."):
        i = t.index("<li>" + start); j = t.index("</ul>", i)
        block = re.sub(r"<li>(.*?)</li>", r"<li><strong>\1</strong></li>", t[i:j])
        t = t[:i] + block + t[j:]
    # the house format never underlines
    t = sub1(t, "<strong><u>$359,637</u></strong>", "<strong>$359,637</strong>", "u")
    # student-facing text does not cite its source (house rule 4)
    t = sub1(t, "(shown as 1.23 in the lecture slides)", "(shown as 1.23 in class)", "slides 1")
    t = sub1(t, "Dr. Ling included three study questions with solutions in the lecture slides and told students",
             "Dr. Ling included three study questions with solutions and told students", "slides 2")
    # TeX reads a comma as punctuation and sets a space after it, so $1,180,469 showed as $1, 180, 469;
    # a thousands comma inside math is written {,}
    def tidy(m):
        return re.sub(r"(?<=\d),(?=\d{3})", "{,}", m.group(0))
    t, n1 = re.subn(r"\\\[.*?\\\]|\\\(.*?\\\)", tidy, t, flags=re.S)
    # wording unchanged apart from the two source citations ("the lecture slides" twice -> "class" once)
    assert len(words(src)) - len(words(t)) == 6, (len(words(src)), len(words(t)))
    t = plain_math(t)
    assert "<u>" not in t and "sn25-v5" not in t
    assert not re.search(r"(\\\[|\\\()[^\]\)]*\d,\d{3}", t), "a thousands comma left in math"
    return t


# Arithmetic and word formulas set in MathJax mixed two fonts in one line (Ian, 2026-11-30: "remove the odd
# mathjax"): the words in the page font, every number in TeX's serif. They become plain centred text; a line
# that defines a term is bold, a worked line under it is not (house rule 7). True formulas stay MathJax:
# the V5 fraction and E(R_j) = R_f + RP_j, with their inline symbols.
def tex_to_html(s):
    s = " ".join(s.split())
    s = re.sub(r"\\text\{([^{}]*)\}_\{\\text\{([^{}]*)\}\}", r"\1<sub>\2</sub>", s)
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\(([\d.]+)\)\^(\d)", r"(\1)<sup>\2</sup>", s)
    s = re.sub(r"\b([A-Z])_(\d)", r"\1<sub>\2</sub>", s)
    s = s.replace("\\$", "$").replace("{,}", ",").replace("\\%", "%").replace("\\times", "×").replace(" - ", " − ")
    s = re.sub(r"  +", " ", s)
    assert "\\" not in s and "{" not in s and "^" not in s and "_" not in s, s
    return s


def plain_math(t, expect=19, inline=True):
    head, body = t[:t.index("<body")], t[t.index("<body"):]
    n = 0
    def disp(m):
        nonlocal n
        tex = m.group(1)
        if "\\frac" in tex or "R_j" in tex:
            return m.group(0)
        n += 1
        line = tex_to_html(tex)
        defines = not re.search(r"\d", line.split("=", 1)[1])   # nothing but words on the right
        return '<p style="text-align: center;">%s</p>' % ("<strong>%s</strong>" % line if defines else line)
    body = re.sub(r"[ \t]*\\\[(.*?)\\\]", disp, body, flags=re.S)
    if inline:
        body = sub1(body, "\\(12 \\times \\$5{,}005.98 = \\$60{,}072\\)", "12 × $5,005.98 = $60,072", "inline")
    assert expect is None or n == expect, n   # the Full: 21 displayed blocks; the V5 fraction and E(R_j) stay MathJax
    return head + body


# ---------------------------------------------------------------- the pro forma, verified
# Typed from the spreadsheet image, cell by cell.
SEEN = {
    "PGI":  [180000, 185400, 190962, 196691, 202592, 208669],
    "VC":   [18000, 18540, 19096, 19669, 20259, 20867],
    "EGI":  [162000, 166860, 171866, 177022, 182332, 187802],
    "OE":   [64800, 66744, 68746, 70809, 72933, 75121],
    "CAPX": [8100, 8343, 8593, 8851, 9117, 9390],
    "NOI":  [89100, 91773, 94526, 97362, 100283, 103291],
    "NCF":  [89100, 91773, 94526, 97362, 1233533],
    "DF":   ["0.91", "0.83", "0.75", "0.68", "0.62"],
    "DCF":  [81000, 75845, 71019, 66500, 765927],
    "NPV": 1060291, "RESID": 1133250,
    "SALE": {"noi6": 103291, "cap": "0.0875", "price": 1180469, "exp": 47219, "net": 1133250},
}


def verify():
    pgi = [180000 * 1.03 ** k for k in range(6)]
    vc = [0.10 * x for x in pgi]
    egi = [a - b for a, b in zip(pgi, vc)]
    oe = [0.40 * x for x in egi]
    capx = [0.05 * x for x in egi]
    noi = [e - o - c for e, o, c in zip(egi, oe, capx)]
    r = lambda xs: [round(x) for x in xs]
    for k, v in (("PGI", pgi), ("VC", vc), ("EGI", egi), ("OE", oe), ("CAPX", capx), ("NOI", noi)):
        assert r(v) == SEEN[k], (k, r(v), SEEN[k])
    s = SEEN["SALE"]
    price = s["noi6"] / 0.0875                      # the sheet capitalises the rounded Year 6 NOI
    assert round(price) == s["price"] and round(0.04 * price) == s["exp"]
    assert round(price) - round(0.04 * price) == s["net"] == SEEN["RESID"]
    ncf = SEEN["NOI"][:4] + [SEEN["NOI"][4] + SEEN["RESID"]]
    assert ncf == SEEN["NCF"]
    df = [1 / 1.10 ** k for k in range(1, 6)]
    assert ["%.2f" % d for d in df] == SEEN["DF"]
    dcf = [c * d for c, d in zip(ncf, df)]
    assert r(dcf) == SEEN["DCF"], r(dcf)
    assert round(sum(dcf)) == SEEN["NPV"]
    # each column adds down the sheet as printed, not only at full precision
    # (the sheet rounds each cell from full precision, so a printed column can be $1 off its own sum)
    off = []
    for y in range(6):
        for name, d in (("EGI", SEEN["PGI"][y] - SEEN["VC"][y] - SEEN["EGI"][y]),
                        ("NOI", SEEN["EGI"][y] - SEEN["OE"][y] - SEEN["CAPX"][y] - SEEN["NOI"][y])):
            assert abs(d) <= 1, (name, y)
            if d: off.append("%s Year %d" % (name, y + 1))
    print("printed sums $1 off by rounding:", ", ".join(off) or "none")


TABLE_CSS = """<style>
/* sized to fit its column at any width: no sideways scroll (Ian, 2026-11-30) */
.pf-wrap { max-width: 100%; margin: 18px 0 22px; }
table.financial.proforma { width: 100%; margin: 0; font-family: inherit; font-size: min(0.9em, 1.95vw); font-variant-numeric: tabular-nums; table-layout: auto; }
table.financial.proforma th { text-align: right; padding: 3px 0.5em; border-bottom: none; white-space: nowrap; }
table.financial.proforma th:first-child { text-align: left; }
table.financial.proforma thead tr:first-child th { border-bottom: 1px solid #333; text-align: center; }
table.financial.proforma thead tr:last-child th { border-bottom: 1px solid #333; }
table.financial.proforma td { padding: 2px 0.5em; white-space: nowrap; }
table.financial.proforma td:first-child { white-space: normal; width: 30%; }
table.financial.proforma .indent { padding-left: 1.6em; }
table.financial.proforma .rate { color: #444; }
table.financial.proforma tr.total { border-top: none; }
table.financial.proforma tr.total td.v { border-top: 1px solid #333; }
table.financial.proforma tr.total td:first-child, table.financial.proforma tr.total td { font-weight: 600; }
table.financial.proforma tr.gap td { height: 0.6em; padding: 0; border: none; }
table.financial.proforma tr:last-child td { border-top: none; }
table.financial.proforma tr.npv td { font-weight: 700; }
table.financial.proforma tr.npv td.v { border-top: 1px solid #333; border-bottom: 3px double #333; }
@media (max-width: 720px) {
  /* a phone: each row's label on its own line, the rate and six years in a fixed grid under it */
  .pf-wrap table.financial.proforma, .pf-wrap table.financial.proforma thead, .pf-wrap table.financial.proforma tbody { display: block; overflow: visible !important; }
  table.financial.proforma { font-size: min(2.75vw, 0.85em); }
  table.financial.proforma tr { display: grid; grid-template-columns: 2.4em repeat(4, 1fr) 1.2fr 1fr; column-gap: 0.15em; }
  table.financial.proforma tr.gap { display: block; height: 0.5em; }
  table.financial.proforma td, table.financial.proforma th { padding: 1px 0.1em; }
  table.financial.proforma td:first-child { grid-column: 1 / -1; width: auto; padding-top: 5px; font-size: 1.15em; }
  table.financial.proforma .indent { padding-left: 0.1em; }
  table.financial.proforma th:first-child { display: none; }
  table.financial.proforma th[colspan] { grid-column: 2 / -1; }
  table.financial.proforma thead tr:first-child th:nth-child(2) { display: block; border-bottom: none; }
  table.financial.proforma tr.total td:first-child { border-top: none; }
}
.pf-side { display: flex; gap: 20px; align-items: flex-start; flex-wrap: wrap; margin: 0 0 22px; }
.pf-side > div { flex: 1 1 280px; border: 1px solid #333; padding: 8px 12px; }
.pf-side h4 { margin: 0 0 6px; font-size: 1em; }
.pf-side ul { margin: 0; padding-left: 18px; }
.pf-side table.financial { width: 100%; margin: 0; font-family: inherit; font-variant-numeric: tabular-nums; }
.pf-side table.financial td { padding: 2px 4px; }
.pf-side table.financial tr:last-child td { border-top: 1px solid #333; }
</style>
"""


def money(x):
    return "${:,}".format(x)


def table_html():
    S = SEEN
    yrs = "".join("<th>%d</th>" % y for y in range(1, 7))
    def row(label, rate, vals, cls="", ind=False):
        cells = "".join('<td class="v">%s</td>' % v if v else "<td></td>" for v in vals)
        cells += "<td></td>" * (6 - len(vals))
        lab = '<td class="indent">%s</td>' % label if ind else "<td>%s</td>" % label
        return '    <tr%s>%s<td class="rate">%s</td>%s</tr>\n' % (' class="%s"' % cls if cls else "", lab, rate, cells)
    blank5 = ["", "", "", ""]
    out = ['<div class="pf-wrap">\n<table class="financial proforma" aria-label="Centre Point pro forma: projected cash flows for Years 1 to 6">\n',
           '  <thead>\n    <tr><th></th><th></th><th colspan="6">Year</th></tr>\n',
           '    <tr><th></th><th>Rate</th>%s</tr>\n  </thead>\n  <tbody>\n' % yrs]
    out.append(row("Potential Gross Income, PGI", "3%", [money(v) for v in S["PGI"]]))
    out.append(row("Minus Vacancy &amp; Collections Costs, VC", "10%", [money(v) for v in S["VC"]], ind=True))
    out.append(row("Equals Effective Gross Income, EGI", "", [money(v) for v in S["EGI"]], "total"))
    out.append(row("Minus Operating Expenses, OE", "40%", [money(v) for v in S["OE"]], ind=True))
    out.append(row("Minus Capital Expenses/Reserves, CAPX", "5%", [money(v) for v in S["CAPX"]], ind=True))
    out.append(row("Equals Net Operating Income, NOI", "", [money(v) for v in S["NOI"]], "total"))
    out.append('    <tr class="gap"><td colspan="8"></td></tr>\n')
    out.append(row("Residual Value/Net Proceeds from Sale of Property", "", blank5 + [money(S["RESID"])]))
    out.append('    <tr class="gap"><td colspan="8"></td></tr>\n')
    out.append(row("Net Cash Flow", "", [money(v) for v in S["NCF"]], ind=True))
    out.append(row("Discount Factor", "10%", S["DF"], ind=True))
    out.append(row("Discounted Cash Flow", "", [money(v) for v in S["DCF"]], ind=True))
    out.append(row("<b>Net Present Value/Cumul DCF</b>", "", blank5 + [money(S["NPV"])], "npv"))
    out.append("  </tbody>\n</table>\n</div>\n")
    s = S["SALE"]
    out.append('<div class="pf-side">\n<div>\n<h4>Notes</h4>\n<ul>\n'
               '  <li>PGI Rate is %% Rental Revenue Increase per year</li>\n'
               '  <li>VC Rate is Vacancy and Collection Rates as %% of PGI</li>\n'
               '  <li>OE Rate is Expenses as %% of EGI</li>\n'
               '  <li>CAPX Rate is Cap Expenses/Reserves as %% of EGI</li>\n'
               "  <li>Discount Factor Rate is investors cost of capital</li>\n</ul>\n</div>\n"
               '<div>\n<h4>Yr 5 Sale Price Calculation</h4>\n<table class="financial">\n'
               '  <tr><td>Yr 6 NOI</td><td>%s</td></tr>\n'
               '  <tr><td>Divided by Cap Rate</td><td>%s</td></tr>\n'
               '  <tr><td>Equals Selling Price</td><td>%s</td></tr>\n'
               '  <tr><td>Minus Selling Expenses</td><td>%s</td></tr>\n'
               '  <tr><td>Net Selling Proceeds</td><td>%s</td></tr>\n</table>\n</div>\n</div>\n'
               % (money(s["noi6"]), s["cap"], money(s["price"]), money(s["exp"]), money(s["net"])))
    return "".join(out)


IMG = ('<img src="https://smokinnotes.s3.us-east-1.amazonaws.com/public/ree3043-253-exam3-chapter19-01-centrepoint-proforma-spreadsheet.png"')


def with_table(t):
    i = t.index(IMG); j = t.index("/>", i) + 2
    t = t[:i] + table_html() + t[j:]
    return sub1(t, "</head>", TABLE_CSS + "</head>", "table css")


def main(src, out):
    verify()
    os.makedirs(out, exist_ok=True)
    s = open(src, encoding="utf-8").read()
    full = fix(s)
    # the prose's own figures agree with the sheet
    plain = full.replace("{,}", ",").replace("\\$", "$")
    for n in ("$103,291", "$1,180,469", "$47,219", "$1,133,250", "$89,100", "$91,773", "$94,526", "$97,362", "$100,283"):
        assert n in plain, n
    tab = with_table(full)
    base = "REE3043-263-Exam4-Chapter19-"
    for name, html in (("Full", full), ("Full-Table", tab)):
        open(os.path.join(out, base + name + ".html"), "w", encoding="utf-8").write(html)
        print(base + name + ".html", len(words(html)), "words")


if __name__ == "__main__":
    main(*sys.argv[1:3])
