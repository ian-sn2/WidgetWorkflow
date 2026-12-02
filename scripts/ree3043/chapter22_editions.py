"""REE3043 Chapter 22 (Leases and Property Types): the API's Balanced and Concise fixed to the house rules
(Ian, 2026-12-02).

    python scripts/ree3043/chapter22_editions.py SRC_DIR FULL OUTDIR

SRC_DIR holds API-Balanced.html / API-Concise.html; FULL is the delivered Full (built by chapter22.py).
  Balanced: already on the Full's headings, table, calculators and numbers; housekeeping only (doctype, the
            API's audit comments out, phone-width tables scroll in their own box).
  Concise:  put back on the Full's own h1/h2 headings in the Full's order (the API had a chapter-title h1 and
            five h2s of its own), using the API's lists, tables, calculators and tip where they fall. Every h3
            ends in a colon, the two calculators of each example are split by the line that leads into the
            second, and the intro-note and the closing banner the Full carries are added.
"""
import sys, os, re

STEM = "REE3043-263-Exam3-Chapter22-"


def sub1(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:70])
    return t.replace(a, b)


def heads(h, levels="12"):
    return [(m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip())
            for m in re.finditer(r"<h([%s])[^>]*>(.*?)</h\1>" % levels, h, re.S)]


def body(h):
    h = re.sub(r"<(script|style|head|noscript)\b.*?</\1>|<!--.*?-->", "", h, flags=re.S)
    return re.sub(r"<[^>]+>", " ", h)


def nums(h):
    return set(n.rstrip(".,") for n in re.findall(r"\d[\d,.]*", body(h)))


PHONE_CSS = """<style>
@media (max-width: 600px) { table:not(.financial) { display: block; overflow-x: auto; max-width: 100%; } }
</style>
"""


def base(t):
    if not t.lstrip().lower().startswith("<!doctype"):
        t = "<!DOCTYPE html>\n" + t
    t = sub1(t, "</head>", PHONE_CSS + "</head>")
    t = re.sub(r"<!-- [A-Z ]+AUDIT:.*?-->\n?", "", t)
    return re.sub(r"\n{3,}", "\n\n", t)


def balanced(src, full):
    t = base(src)
    # the four figures the API cut, put back in its own sentences (a Balanced keeps every number)
    t = sub1(t, "Apartment leases typically end after one year,", "Apartment leases typically end after 1 year,")
    t = sub1(t, "keeps rent at the same rate for the entire term.",
             "keeps rent at the same rate for the entire term (for example, a flat $30 per square foot).")
    t = sub1(t, "Reimbursable expenses are allocated by pro rata share of space.",
             "Reimbursable expenses are allocated by pro rata share of space: an office tenant occupying 6,000 square "
             "feet of a 60,000 square foot building pays 10% of them.")
    t = sub1(t, "and paying $20/sq ft/year with 18 months of free rent.",
             "and getting 18 months of free rent, then paying $20/sq ft/year for the remaining 42 months.")
    assert "AUDIT" not in t
    assert heads(t) == heads(full) and heads(t, "4") == heads(full, "4")
    for k in ('class="hp10bii"', 'pf-simple"', 'class="exam-tip"', 'class="date"', 'id="intro-note"', 'end of the material'):
        assert t.count(k) == full.count(k), k
    assert nums(full) <= nums(t), nums(full) - nums(t)
    return t


def concise(src, full):
    t = base(src)
    b0 = t.index('<p class="date">'); g = t.index("<h2>Glossary</h2>")
    api = t[b0:g]

    def block(start, end):
        assert api.count(start) == 1, start
        i = api.index(start); j = api.index(end, i) + len(end)
        return api[i:j].strip()

    def calc(attrs):
        return block('<div class="hp10bii" ' + attrs, "</div>")

    DATE = block('<p class="date">', "</p>")
    L_FUND = block("<ul>\n  <li><b>Lease:</b>", "</ul>")
    PF = block('<table class="financial pf-simple"', "</table>")
    REAL = block("<p>Realistic pro formas", "</ul>")
    L_ELEM = block("<ul>\n  <li>Names of tenant", "</ul>")
    P_NEG = block("<p>Process typically begins", "</p>")
    T_NEG = block("<table>\n  <thead><tr><th>Provision</th>", "</table>")
    L_PASS = block("<ul>\n  <li>In multi-tenant properties", "</ul>")
    P_EFF = block("<p><b>Effective rent</b>:", "</p>")
    STEPS = block("<ol>", "</ol>")
    C1 = calc('data-n="60" data-iyr="10/12" data-pmt="-20/12"')
    C2 = calc('data-n="60" data-iyr="10/12" data-pv="51.12"')
    C3 = calc('data-n="48" data-iyr="8/12" data-pmt="-1.50"')
    C4 = calc('data-n="48" data-iyr="8/12" data-pv="81.85"')
    TIP = block('<div class="exam-tip">', "</div>")
    T_LIM = block("<table>\n  <thead><tr><th>Factor Ignored</th>", "</table>")
    P_LIM = block("<p>Non-monetary terms", "</p>")
    for blk in (C1, C2, C3, C4):
        assert blk.count("<noscript>") == 1

    # each example's bullets, split so text leads into each calculator rather than two sitting back to back
    EX1A = """<ul>
  <li>5-year gross lease at $20/sq ft/yr ($1.667/mo); 18 months free rent; discount rate 10%; BEGIN mode.</li>
  <li>PV of 60-month annuity at $1.667/mo: <strong>$79.10</strong></li>
</ul>"""
    EX1B = """<ul>
  <li>PV of 18-month concession: <strong>$27.98</strong></li>
  <li>Adjusted PV: $79.10 − $27.98 = <strong>$51.12</strong></li>
  <li>Solve PMT (N=60, I/YR=10/12, PV=51.12, BEG): <strong>$1.077/mo</strong></li>
</ul>"""
    EX1C = "<p>Effective rent: $1.077 × 12 = <strong>$12.92/sq ft/yr</strong></p>"
    EX2A = """<ul>
  <li>4-year gross lease, 2,000 sq ft, $18/sq ft/yr ($1.50/mo/sq ft); tenant pays $40,000 upfront TI; discount rate 8%; BEGIN mode.</li>
  <li>PV of 48-month annuity at $1.50/mo: <strong>$61.85/sq ft</strong></li>
</ul>"""
    EX2B = """<ul>
  <li>PV of upfront TI: $40,000 ÷ 2,000 = <strong>$20.00/sq ft</strong> (paid at start → PV = face value)</li>
  <li>Adjusted PV: $61.85 + $20.00 = <strong>$81.85/sq ft</strong></li>
  <li>Solve PMT (N=48, I/YR=8/12, PV=81.85, BEG): <strong>$1.9850/mo</strong></li>
</ul>"""
    EX2C = "<p>Effective rent: $1.9850 × 12 = <strong>$23.82/sq ft/yr</strong></p>"
    # the bullets above are the API's own, re-split; prove no wording changed
    old = re.sub(r"\s+", " ", body(block("<h3>Example 1", "</ul>") + block("<h3>Example 2", "</ul>")))
    old = old.replace("1.0772", "1.077")   # $1.0772 × 12 is $12.93, not $12.92: the Full's $1.077 is the one that multiplies out
    new = re.sub(r"\s+", " ", body(EX1A + EX1B + EX1C + EX2A + EX2B + EX2C))
    strip = lambda s: re.sub(r"Example \d — [A-Za-z -]+|[ ]", "", s)
    assert strip(old) == strip(new), (strip(old), strip(new))

    INTRO = ('<p id="intro-note"><i>The textbook\'s sections on residential rental, office, retail, industrial, '
             'hospitality, and specialty properties and their leases are not covered.</i></p>')
    BANNER = full[full.index('<div style="text-align:center;">\n<p style="font-size: 120%;">'):]
    BANNER = BANNER[:BANNER.index("</div>") + 6]

    page = "\n\n".join([
        DATE, INTRO,
        "<h1>Introduction</h1>", L_FUND,
        "<h1>A More Detailed Pro Forma</h1>", PF, REAL,
        "<h1>Essential Elements of a Lease</h1>", L_ELEM,
        "<h1>Negotiated Lease Provisions</h1>", P_NEG, T_NEG,
        "<h3>Expense Reimbursements (Pass-Throughs):</h3>", L_PASS,
        "<h1>Effective Rent</h1>", P_EFF,
        "<h3>Steps to Calculate Effective Rent:</h3>", STEPS,
        "<h3>Example 1 — Free Rent Concession:</h3>", EX1A, C1, EX1B, C2, EX1C,
        "<h3>Example 2 — Tenant-Paid Improvements:</h3>", EX2A, C3, EX2B, C4, EX2C, TIP,
        "<h2>Problems with Equivalent Level Rent Calculations</h2>", T_LIM, P_LIM,
    ]) + "\n\n"
    t = t[:b0] + page + t[g:]
    t = sub1(t, "\n<script>\n(function () {", "\n" + BANNER + "\n\n<script>\n(function () {")

    assert heads(t) == heads(full) + [("2", "Glossary"), ("2", "Key Takeaways")], heads(t)
    assert all(h.endswith(":") for _, h in heads(t, "3"))
    assert t.count('class="hp10bii"') == 4 and t.count("pf-simple\"") == 1 and t.count('class="exam-tip"') == 1
    assert not re.search(r"</div>\s*<div class=\"hp10bii\"", t)            # never two calculators back to back
    assert "AUDIT" not in t and t.count('id="intro-note"') == 1
    extra = nums(t) - nums(full)
    assert extra <= {"60", "48", "20.00", "0"}, extra            # N in months, $40,000 ÷ 2,000, FV = 0
    return t


def main(src, full_path, out):
    os.makedirs(out, exist_ok=True)
    full = open(full_path, encoding="utf-8").read()
    for name, fn in (("Balanced", balanced), ("Concise", concise)):
        t = fn(open(os.path.join(src, "API-%s.html" % name), encoding="utf-8").read(), full)
        open(os.path.join(out, STEM + name + ".html"), "w", encoding="utf-8").write(t)
        print(STEM + name + ".html")


if __name__ == "__main__":
    main(*sys.argv[1:4])
