"""ECO2013 Exam 3 Module 4: the API's Balanced and Concise fixed to the house rules (Ian, 2026-12-02).

    python scripts/eco2013/module4_editions.py SRC_DIR OUTDIR

SRC_DIR holds the Full source and API-Balanced.html / API-Concise.html. The Concise goes back on the
Full's own h1/h2 headings (its own subheads become h3s ending in a colon) and carries no images: its
tables cover every figure, as in the Part 1 Concise.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import module4 as M

STEM = "ECO2013-263-Exam3-Module4"


def heads(h, lv="12"):
    return [(m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()) for m in re.finditer(r"<h([%s])[^>]*>(.*?)</h\1>" % lv, h, re.S)]


def base(t):
    if not t.lstrip().lower().startswith("<!doctype"):
        t = "<!DOCTYPE html>\n" + t
    t = re.sub(r"<!-- [A-Z ]+AUDIT:.*?-->\n?", "", t)
    return re.sub(r"\n{3,}", "\n\n", t)


def balanced(src, full):
    t = base(src)
    assert heads(t) == heads(full)
    assert t.count("<img") == full.count("<img") == 8
    return t


def concise(src, full):
    t = base(src)

    def r(a, b):
        nonlocal t
        t = M.sub1(t, a, b)

    r("""  <li>Reciprocal: \\( e(\\text{€}) = \\dfrac{1}{e(\\$)} \\) — if dollar appreciates, euro depreciates (always opposite).</li>
</ul>""", """</ul>

<h2>The Reciprocal Nature of Exchange Rates</h2>

<p>Reciprocal: \\( e(\\text{€}) = \\dfrac{1}{e(\\$)} \\) — if dollar appreciates, euro depreciates (always opposite).</p>""")
    r("<h2>Demand &amp; Supply: Slopes</h2>", "<h2>What Determines Exchange Rates in the Short Run?</h2>\n\n"
      "<p>The exchange rate is the price of a currency, set by demand and supply in the foreign exchange market.</p>\n\n"
      "<h3>Demand &amp; Supply Slopes:</h3>")
    r("<h2>Demand &amp; Supply Shifters</h2>", "<h2>Demand and Supply Shifters</h2>")
    r("<h2>Exchange Rate Policy</h2>", "<h1>Exchange Rate Policy</h1>")
    r("<h2>How Central Banks Adjust the Exchange Rate</h2>", "<h2>How Countries Adjust the Currency Exchange Rate</h2>")
    r("<h2>BOP Components</h2>", "<h3>BOP Components:</h3>")
    r("<h2>Current Account Sub-items</h2>", "<h3>Current Account Sub-items:</h3>")
    r("<h2>Why the BOP Sums to Zero</h2>", "<h2>The Balance of Payments Must Balance</h2>")
    # no images: the tables carry every figure, and two pairs sat back to back
    n = t.count("<img")
    t = re.sub(r"<img\s[^>]*?/>\n*", "", t, flags=re.S)
    assert n == 5 and "<img" not in t
    # glossary terms are vocabulary
    g = t.index("<h2>Glossary</h2>"); k = t.index("<h2>Key Takeaways</h2>")
    t = t[:g] + re.sub(r"<td><b>(.*?)</b></td>", r"<td><strong>\1</strong></td>", t[g:k]) + t[k:]
    # a wide table scrolls inside its own box on a phone rather than pushing the page sideways
    r("</style>\n</head>", "@media (max-width: 600px) { table:not(.bop) { display: block; overflow-x: auto !important; max-width: 100%; } }\n</style>\n</head>")
    t = re.sub(r"\n{3,}", "\n\n", t)
    assert heads(t) == heads(full) + [("2", "Glossary"), ("2", "Key Takeaways")], heads(t)
    h3 = [h for _, h in heads(t, "3")]
    assert h3 and all(h.endswith(":") for h in h3)
    assert "Good luck" not in t
    return t


def main(src, out):
    full = M.fix(open(os.path.join(src, STEM + "-Full.html"), encoding="utf-8").read())
    os.makedirs(out, exist_ok=True)
    for name, fn in (("Balanced", balanced), ("Concise", concise)):
        h = fn(open(os.path.join(src, "API-%s.html" % name), encoding="utf-8").read(), full)
        p = os.path.join(out, "%s-%s.html" % (STEM, name))
        open(p, "w", encoding="utf-8").write(h)
        print(os.path.basename(p), len(M.words(h)), "words")


if __name__ == "__main__":
    main(*sys.argv[1:3])
