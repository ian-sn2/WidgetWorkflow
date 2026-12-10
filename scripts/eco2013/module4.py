"""ECO2013 Exam 3 Module 4 (exchange rates, balance of payments): formatting only (Ian, 2026-12-02).

    python scripts/eco2013/module4.py SOURCE.html OUTDIR

House head, the Part 1 fixes, and the balance-of-payments table rebuilt as one table in the page: the
source pasted a whole HTML document (doctype, head, body) into the body, with a fixed 680px layout and
the two braces placed absolutely, which a phone cannot show and which restyled the whole page.
"""
import sys, os, re


def sub1(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:70])
    return t.replace(a, b)


MOVER = ""
MJ_CSS = """<style>
@media (max-width: 600px) {
mjx-container { overflow-x: auto; overflow-y: hidden; max-width: 100%; }
mjx-container:not([display="true"]) { display: inline-block; vertical-align: middle; }
}
/* the balance-of-payments table: fits its column at any width */
table.financial.bop { width: 100%; max-width: 620px; margin: 18px auto 22px; border-collapse: collapse; font-variant-numeric: tabular-nums; }
table.financial.bop td { padding: 4px 10px; text-align: right; white-space: nowrap; border: none; background: none; }
table.financial.bop td.lbl { text-align: left; white-space: normal; }
table.financial.bop td.indent { padding-left: 1.6em; }
table.financial.bop tr.section td { font-weight: 700; text-transform: uppercase; padding-top: 12px; text-align: left; white-space: normal; }
table.financial.bop tr.bal td { font-weight: 700; border-top: 1px solid #333; }
table.financial.bop tr.bal td.blank { border-top: none; }
table.financial.bop td.note, table.financial.bop td.blank { width: 6.5em; }
table.financial.bop td.note { position: relative; vertical-align: middle; font-size: 0.85em; line-height: 1.3; white-space: normal; padding-right: 16px; }
/* a bracket grouping the two rows the note sums */
table.financial.bop td.note::after { content: ""; position: absolute; right: 2px; top: 5px; bottom: 5px; width: 8px;
  border: 2px solid #333; border-right: none; border-radius: 10px 0 0 10px; }
@media (max-width: 600px) {
table.financial.bop { font-size: 0.78em; }
table.financial.bop td { padding: 3px 3px; }
table.financial.bop td.indent { padding-left: 0.8em; }
table.financial.bop td.note, table.financial.bop td.blank { width: 4.6em; }
table.financial.bop td.note { padding-right: 12px; }
table.financial.bop td.note::after { width: 6px; }
}
</style>
"""

ROWS = [  # (label, amount, kind) kind: section / item / bal
    ("Current Account", None, "section"),
    ("Exports of Goods and Services", "$2,134 billion", "item"),
    ("Imports of Goods and Services", "-$2,811 billion", "item"),
    ("Net Interest Income", "+$197 billion", "item"),
    ("Net Transfers", "-$136 billion", "item"),
    ("Current Account Balance", "-$616 billion", "bal"),
    ("Capital and Financial Account", None, "section"),
    ("Foreign Investment in the United States", "+$1,457 billion", "item"),
    ("U.S. Investment Abroad", "-$800 billion", "item"),
    ("Statistical Discrepancy", "-$32 billion", "item"),
    ("Capital and Financial Account Balance", "+$625 billion", "bal"),
    ("Official Settlements Account", None, "section"),
    ("Official Settlements Account Balance", "-$9 billion", "bal"),
]
NOTES = {1: "<b>NX</b> = -$677B", 7: "<b>Net Investment</b> = +$657B"}  # each spans two rows


def num(s):
    return int(re.sub(r"[^\d-]", "", s.replace("billion", "")))


def bop_table():
    v = {lab: num(a) for lab, a, k in ROWS if a}
    assert v["Exports of Goods and Services"] + v["Imports of Goods and Services"] == -677
    assert v["Foreign Investment in the United States"] + v["U.S. Investment Abroad"] == 657
    assert sum(v[x] for x in ("Exports of Goods and Services", "Imports of Goods and Services", "Net Interest Income", "Net Transfers")) == v["Current Account Balance"]
    assert sum(v[x] for x in ("Foreign Investment in the United States", "U.S. Investment Abroad", "Statistical Discrepancy")) == v["Capital and Financial Account Balance"]
    assert v["Current Account Balance"] + v["Capital and Financial Account Balance"] + v["Official Settlements Account Balance"] == 0
    out = ['<table class="financial bop" aria-label="U.S. balance of payments, 2020">', "<tbody>"]
    covered = set()
    for i, (lab, amt, kind) in enumerate(ROWS):
        if i in NOTES:
            first = '<td class="note" rowspan="2">%s</td>' % NOTES[i]
            covered.add(i + 1)
        elif i in covered:
            first = ""
        else:
            first = '<td class="blank"></td>'
        if kind == "section":
            out.append('<tr class="section">%s<td colspan="2">%s</td></tr>' % (first, lab))
        elif kind == "bal":
            out.append('<tr class="bal">%s<td class="lbl">%s</td><td>%s</td></tr>' % (first, lab, amt))
        else:
            out.append('<tr>%s<td class="lbl indent">%s</td><td>%s</td></tr>' % (first, lab, amt))
    out += ["</tbody>", "</table>"]
    return "\n".join(out)


def fix(t):
    t = "<!DOCTYPE html>\n" + t if not t.lstrip().lower().startswith("<!doctype") else t
    css = '    <link rel="stylesheet" href="https://smokinnotes.s3.us-east-1.amazonaws.com/content/sn25-v6.css">\n'
    t = sub1(t, css, "")
    t = sub1(t, '    <link rel="preconnect" href="https://fonts.googleapis.com">', css + '    <link rel="preconnect" href="https://fonts.googleapis.com">')
    t = sub1(t, '<script src="https://smokinnotes.s3.us-east-1.amazonaws.com/content/sn25-v5.js"></script>\n',
             '<script src="https://smokinnotes.s3.us-east-1.amazonaws.com/studyguide/sn25-v2.js"></script>\n' + MJ_CSS)
    t = re.sub(r"<!-- [A-Z ]+AUDIT:.*?-->\n?", "", t)
    # an image comment with no image under it
    t = sub1(t, "<!-- IMAGE POSITION: right-aligned with text -->\n\n\n", "")
    t = sub1(t, "black market transactions (which are illegal but still occurs frequently)", "black market transactions (which are illegal but still occur frequently)")
    # the pasted document becomes one table
    i = t.index("<!DOCTYPE html>", 20)
    j = t.index("</html>", i) + len("</html>")
    pasted = t[i:j]
    for lab, amt, k in ROWS:
        assert lab in pasted and (amt is None or amt in pasted), lab
    assert "-$677B" in pasted and "+$657B" in pasted
    t = t[:i] + bop_table() + t[j:]
    # the editor's note: tags closed in the wrong order; <u> is not house style
    t = sub1(t, "so that all three add to zero.</p></em>", "so that all three add to zero.</em></p>")
    t = t.replace("<u>", "<b>").replace("</u>", "</b>")
    t = re.sub(r"\n{3,}", "\n\n", t)
    assert t.count("<html") == 1 and t.count("<body") == 1 and t.count("<head") == 1
    return t


def words(h):
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    b = re.sub(r"<(script|style|head)[^>]*>.*?</\1>", "", h, flags=re.S)
    return re.sub(r"<[^>]+>", " ", b).split()


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    s = open(src, encoding="utf-8").read()
    t = fix(s)
    # wording unchanged outside the table, apart from the one grammar fix
    i = s.index("<!DOCTYPE html>", 20); j = s.index("</html>", i) + len("</html>")
    a = words(s[:i] + s[j:])
    k = t.index('<table class="financial bop"'); m = t.index("</table>", k) + len("</table>")
    b = words(t[:k] + t[m:])
    assert a.count("occurs") - b.count("occurs") == 1 and len(a) == len(b), (len(a), len(b))
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "ECO2013-263-Exam3-Module4-Full.html")
    open(p, "w", encoding="utf-8").write(t)
    print(p, len(words(t)), "words")
