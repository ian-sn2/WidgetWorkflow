"""REE3043 Fall '26, Chapter 22 (Leases and Property Types), 2026-12-02.

Per the readme Ian sent with the chapter ("Convert the image table to text (financial tables)" / "Also change
the header"):
  - the simplified pro forma picture becomes an HTML financial table, line for line;
  - the head becomes the house head (Red Hat Display, sn25-v6.css, studyguide/sn25-v2.js, which builds the
    table of contents), and the italic e-mail note above the first heading becomes the intro-note.
Also: the three bits of inline MathJax (plain arithmetic) become text, so the numbers are in the page font,
and MathJax goes since nothing else uses it; the two underlined answers keep their <strong> without <u>.
The calculator widgets are the file's own and are left exactly as they are. No other wording changes.

    python scripts/ree3043/chapter22.py SRC.html OUTDIR
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import intro_note
from chapter17 import HEAD_OLD_CSS
from chapter19 import HEAD_NEW_CSS   # the house order: the stylesheet, then the font links


def sub1(t, old, new, what):
    assert t.count(old) == 1, (what, t.count(old)); return t.replace(old, new)


def words(h):
    b = h[h.index("<body"):]
    b = re.sub(r"<(script|style|table)\b.*?</\1>|<!--.*?-->|<img[^>]*>", " ", b, flags=re.S)
    return re.sub(r"<[^>]+>", " ", b).split()


MATHJAX = re.compile(r"    <script>\n    MathJax = \{.*?</script>\n    <script async src=\"https://cdn\.jsdelivr\.net/npm/mathjax@3/es5/tex-chtml\.js\"></script>\n", re.S)

IMG = '<img src="https://smokinnotes.s3.us-east-1.amazonaws.com/public/ree3043-253-exam3-chapter22-01-simplified-pro-forma-diagram.png"'

# the picture, line for line: sign, item; the three totals bold with a rule above EGI and NOI
LINES = [("", "Potential Gross Income (PGI)", True, False),
         ("−", "Vacancy &amp; Collection Losses", False, False),
         ("+", "Miscellaneous Income", False, False),
         ("", "Effective Gross Income (EGI)", True, True),
         ("−", "Operating Expenses", False, False),
         ("−", "Capital Expenditures", False, False),
         ("", "Net Operating Income (NOI)", True, True)]

TABLE_CSS = """<style>
/* the simplified pro forma, set as the picture was: a sign column, the items, a rule above each total */
table.financial.pf-simple { width: auto; margin: 18px auto 22px; border-collapse: collapse; font-family: inherit; font-size: 1.05em; }
table.financial.pf-simple, table.financial.pf-simple tr { border: none; background: none; }
table.financial.pf-simple td { padding: 3px 0.6em; border: none; background: none; text-align: left; white-space: nowrap; }
table.financial.pf-simple td.sign { width: 1.6em; text-align: center; font-weight: 700; }
table.financial.pf-simple td.item { padding-left: 1.4em; }
table.financial.pf-simple tr.total td { font-weight: 700; padding-left: 0.6em; }
table.financial.pf-simple tr.rule td { border-top: 1.5px solid #222; }
@media (max-width: 420px) { table.financial.pf-simple td { white-space: normal; } }
</style>
"""


def table_html():
    rows = []
    for sign, label, total, rule in LINES:
        cls = " ".join(c for c, on in (("total", total), ("rule", rule)) if on)
        item = label if total else label
        rows.append('  <tr%s><td class="sign">%s</td><td%s>%s</td></tr>' % (
            ' class="%s"' % cls if cls else "", sign, "" if total else ' class="item"', item))
    return ('<table class="financial pf-simple" aria-label="Simplified pro forma: potential gross income to net operating income">\n'
            + "\n".join(rows) + "\n</table>")


def fix(src):
    t = src
    t = sub1(t, HEAD_OLD_CSS, HEAD_NEW_CSS, "css")
    t = sub1(t, '<script src="https://smokinnotes.s3.us-east-1.amazonaws.com/content/sn25-v5.js"></script>',
             '<script src="https://smokinnotes.s3.us-east-1.amazonaws.com/studyguide/sn25-v2.js"></script>', "js")
    t, n = MATHJAX.subn("", t); assert n == 1, "mathjax"
    t = sub1(t, "</head>", TABLE_CSS + "</head>", "table css")
    # the pro forma picture becomes the table
    i = t.index(IMG); j = t.index("/>", i) + 2
    alt = re.search(r'alt="([^"]*)"', t[i:j]).group(1)
    assert all(w.replace("&amp;", "and").split(" (")[0].split()[0] in alt for _, w, _, _ in LINES)
    t = t[:i] + table_html() + t[j:]
    # inline arithmetic in the page font rather than TeX's
    for old, new in (("\\($20/12 = \\$1.667\\)", "$20/12 = $1.667"),
                     ("\\($1.077 \\times 12 = \\$12.92\\)", "$1.077 × 12 = $12.92"),
                     ("\\($1.9850 \\times 12 = \\$23.82\\)", "$1.9850 × 12 = $23.82")):
        t = sub1(t, old, new, old)
    assert "\\(" not in t and "\\[" not in t
    # the house format never underlines
    for v in ("$51.12", "$81.85"):
        t = sub1(t, "<u><strong>%s</strong></u>" % v, "<strong>%s</strong>" % v, v)
    # the date pill carried a stray <br>; the italic note under it becomes the intro-note
    t = sub1(t, '<p class="date">Wednesday, 12/2/26</p><br>', '<p class="date">Wednesday, 12/2/26</p>', "br")
    t = sub1(t, "<p><em>Dr. Ling e-mailed the class", "<p>Dr. Ling e-mailed the class", "intro em")
    t = sub1(t, "not covered in these notes.</em></p>", "not covered in these notes.</p>", "intro /em")
    t = intro_note.fix(t)
    assert t.count('<p id="intro-note"><i>Dr. Ling e-mailed') == 1 and t.count("getElementById('intro-note')") == 1
    assert "<u>" not in t and "sn25-v5" not in t and "mathjax" not in t.lower()
    # wording unchanged: the picture's words were never text, and "\\times" became "×"
    a, b = words(src), words(t)
    a = ["×" if w == "\\times" else w for w in a]
    strip = lambda ws: [re.sub(r"\\\(|\\\)|\\", "", w) for w in ws]
    assert strip(a) == strip(b), [x for x in zip(strip(a), strip(b)) if x[0] != x[1]][:5]
    return t


def main(src, out):
    os.makedirs(out, exist_ok=True)
    full = fix(open(src, encoding="utf-8").read())
    name = "REE3043-263-Exam3-Chapter22-Full.html"
    open(os.path.join(out, name), "w", encoding="utf-8").write(full)
    print(name, len(words(full)), "words")


if __name__ == "__main__":
    main(*sys.argv[1:3])
