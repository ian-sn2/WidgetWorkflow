"""GEB3373 Exam 3, Intro to the CAGE and AAA Frameworks (Part 3): the API's Balanced and Concise fixed to the
house rules (Ian, 2026-12-02).

    python scripts/geb3373/cage_part3_editions.py SRC_DIR OUTDIR

SRC_DIR holds the delivered Full and API-Balanced.html / API-Concise.html.
  Balanced: already on the Full's headings, boxes, figures and numbers; housekeeping only (doctype, the
            stylesheet before the font links, the API's audit comments and the [IMAGE NEEDED] suggestions out).
  Concise:  put back on the Full's own h1/h2 headings in the Full's order (the API had merged them into four
            of its own), using the API's tables, tips, lists and images where they fall, with a few short
            bullets for the sections it had dropped; each image keeps its IMAGE POSITION and KEEP comments.
"""
import sys, os, re

STEM = "GEB3373-263-Exam3-CAGEandAAAFrameworks-Part3-"


def sub1(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:70])
    return t.replace(a, b)


def heads(h, levels="12"):
    return [(m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip())
            for m in re.finditer(r"<h([%s])[^>]*>(.*?)</h\1>" % levels, h, re.S)]


def nums(h):
    h = re.sub(r"<(script|style|head)\b.*?</\1>|<!--.*?-->", "", h, flags=re.S)
    return set(n.rstrip(".,") for n in re.findall(r"\d[\d,.]*", re.sub(r"<[^>]+>", " ", h)))


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">\n')
SHEET = '<link rel="stylesheet" href="https://smokinnotes.s3.us-east-1.amazonaws.com/content/sn25-v6.css">\n'


PHONE_CSS = """<style>
@media (max-width: 600px) { table:not(.financial) { display: block; overflow-x: auto; max-width: 100%; } }
</style>
"""


def base(t):
    if not t.lstrip().lower().startswith("<!doctype"):
        t = "<!DOCTYPE html>\n" + t
    t = sub1(t, FONTS + SHEET, SHEET + FONTS)                     # the house order: stylesheet, then fonts
    # on a phone a wide table scrolls inside its own box instead of pushing the page sideways
    t = sub1(t, "</head>", PHONE_CSS + "</head>")
    t = re.sub(r"<!-- [A-Z ]+AUDIT:.*?-->\n?", "", t)
    t = re.sub(r"<!-- IMAGE NEEDED:.*?-->\n?", "", t, flags=re.S)  # suggestions, not part of the page
    return re.sub(r"\n{3,}", "\n\n", t)


def balanced(src, full):
    t = base(src)
    assert heads(t) == heads(full) and heads(t, "4") == heads(full, "4")
    for k in ('<img', 'class="exam-tip"', 'class="other-box"', 'sf-fig"', 'id="cg-root"', 'class="date"', 'IMAGE POSITION'):
        assert t.count(k) == full.count(k), k
    assert nums(full) <= nums(t)
    return t


def concise(src, full):
    t = base(src)
    body0 = t.index('<p class="date">'); g = t.index("<h2>Glossary</h2>")
    api = t[body0:g]

    def block(start, end):
        i = api.index(start); j = api.index(end, i) + len(end)
        assert api.count(start) == 1, start
        return api[i:j].strip()

    T_CAGE = block("<table>\n  <tr>\n    <th>Letter</th>", "</table>")
    TIP_CUR = block('<div class="exam-tip">\n  <h4>EXAM TIP</h4>\n  <p>The <em>choice</em>', "</div>")
    BOX = block('<div class="other-box">', "</div>")
    T_IND = block("<table>\n  <tr>\n    <th>Distance</th>", "</table>")
    TIP_IND = block('<div class="exam-tip">\n  <h4>EXAM TIP</h4>\n  <p>The closer a product', "</div>")
    SEQ = block("<p><b>Four-step sequence:</b>", "</p>")
    T_AAA = block("<table>\n  <tr>\n    <th>Response</th>", "</table>")
    TIP_AAA = block('<div class="exam-tip">\n  <h4>EXAM TIP</h4>\n  <p>Adaptation and aggregation', "</div>")
    AGG = block("<ul>\n  <li><b>Economies of scale:</b>", "</ul>")
    ARB = block("<ul>\n  <li><b>Access to inputs:</b>", "</ul>")
    Q4 = block("<ol>\n  <li><b>What is different?</b>", "</ol>")
    T_CASES = block("<table>\n  <tr>\n    <th>Case</th>", "</table>")
    TIP_ODDS = block('<div class="exam-tip">\n  <h4>EXAM TIP</h4>\n  <p>A correct CAGE diagnosis', "</div>")
    TIP_ROLES = block('<div class="exam-tip">\n  <h4>EXAM TIP</h4>\n  <p>Keep the division of labor', "</div>")
    INTRO = block("<p>CAGE sorts differences", "</p>")
    imgs = {k: block('<img src="https://smokinnotes.s3.us-east-1.amazonaws.com/public/geb3373-263-exam3-cage-aaa-0%s' % k, "/>")
            for k in "123"}
    keep = "<!-- KEEP: an infographic, not a graph -->\n"
    IMG = {"1": "<!-- IMAGE POSITION: summing up the four distances -->\n" + keep + imgs["1"],
           "2": "<!-- IMAGE POSITION: after the three-As exam tip -->\n" + keep + imgs["2"],
           "3": "<!-- IMAGE POSITION: the three restaurant cases -->\n" + keep + imgs["3"]}
    date = block('<p class="date">', "</p>")

    new = "\n\n".join([
        date,
        "<h1>Diagnosing Distance: The CAGE Framework</h1>",
        "<h2>Why Attractive Markets Can Still Be Hard to Serve</h2>",
        INTRO, T_CAGE,
        "<h2>Cultural Distance</h2>",
        "<ul>\n  <li>What the product means to local buyers: religious food rules, language, holidays, routines, and the service people expect in a store.</li>\n"
        "  <li>Walmart in Germany: staff told to greet every shopper unsettled customers who do not expect strangers to address them.</li>\n</ul>",
        "<h2>Administrative Distance and the Currency Question</h2>",
        "<ul>\n  <li>The rules a firm operates under: sanctions, tariffs, licensing and ownership rules, labor law, taxes, and political stability. They can change after the firm has invested.</li>\n</ul>",
        BOX, TIP_CUR,
        "<h2>Geographic Distance</h2>",
        "<ul>\n  <li>Terrain, climate, and infrastructure inside the host country, plus shipping cost, time, and reliability.</li>\n"
        "  <li>Reaching inland China from Shanghai can be as hard as crossing a border; a cold chain for perishables is a recurring problem for restaurants.</li>\n"
        "  <li>Connected refrigeration (Carrefour): one central system sets standards and dispatches repairs across thousands of stores, but gives hackers a single target.</li>\n</ul>",
        "<h2>Economic Distance</h2>",
        "<ul>\n  <li>Income, price sensitivity, labor cost and skills, and input costs; the easiest distance to measure.</li>\n"
        "  <li>A large market does not mean buyers can pay the home-market price.</li>\n"
        "  <li>How the exchange rate behaves belongs here, not under administrative distance.</li>\n</ul>",
        IMG["1"],
        "<h2>How Distance Varies by Industry</h2>",
        T_IND, TIP_IND,
        "<h1>Designing the Response: The AAA Framework</h1>",
        "<h2>The Three As</h2>",
        SEQ, T_AAA, TIP_AAA, IMG["2"],
        "<h2>Adaptation</h2>",
        "<ul>\n  <li>Change the menu, product, format, advertising, language, store layout, partners, or payment methods to suit the market.</li>\n"
        "  <li>Gains fit and willingness to pay; costs complexity, more variations, and less standardization.</li>\n</ul>",
        "<h2>Aggregation</h2>", AGG,
        "<h2>Arbitrage</h2>", ARB,
        "<h2>Choosing a Lead Strategy</h2>",
        "<ul>\n  <li>Few firms use a single A; the question is which one leads. More local fit means less shared scale, and arbitrage pulls a third way.</li>\n"
        "  <li>Coca-Cola leads with aggregation of its brand and core product and adapts advertising and distribution to each market.</li>\n</ul>",
        "<h3>Four Questions for Any Case:</h3>", Q4,
        "<h1>Revisiting Earlier Cases Through Both Frameworks</h1>",
        "<h2>Restaurant Cases: McDonald's in India, Starbucks in Australia, KFC in China</h2>",
        "<p>The pattern that works in restaurants: <b>aggregate</b> the brand and operating system, and <b>adapt</b> the menu and the local experience.</p>",
        IMG["3"],
        "<h2>When Diagnosis and Response Are Not Enough</h2>",
        "<ul>\n  <li><b>Danone and Wahaha (China, dispute 2007–09):</b> the joint-venture partner sold Danone's products under its own label, and the contract was too weak to hold the venture together.</li>\n"
        "  <li><b>Carlsberg and Baltika (Russia):</b> the state seized the assets; Carlsberg lost Baltika in 2023 and finished leaving Russia in December 2024.</li>\n</ul>",
        TIP_ODDS,
        "<h2>The Cases Side by Side</h2>",
        T_CASES, TIP_ROLES,
    ]) + "\n\n"
    t = t[:body0] + new + t[g:]
    # every heading of the Full, in order, then Glossary and Key Takeaways; every <h3> ends in a colon
    assert heads(t) == heads(full) + [("2", "Glossary"), ("2", "Key Takeaways")], heads(t)
    assert all(h.endswith(":") for _, h in heads(t, "3"))
    assert t.count("<img") == 3 and t.count("KEEP:") == 3 and t.count('class="exam-tip"') == 5
    assert nums(t) <= nums(full) | {"1", "2", "3", "4"}, nums(t) - nums(full)
    assert not re.search(r"</(div|table)>\s*<(div|table)\b[^>]*>\s*</", t)
    return t


def main(src, out):
    os.makedirs(out, exist_ok=True)
    full = open(os.path.join(src, STEM + "Full.html"), encoding="utf-8").read()
    for name, fn in (("Balanced", balanced), ("Concise", concise)):
        t = fn(open(os.path.join(src, "API-%s.html" % name), encoding="utf-8").read(), full)
        open(os.path.join(out, STEM + name + ".html"), "w", encoding="utf-8").write(t)
        print(STEM + name + ".html")


if __name__ == "__main__":
    main(*sys.argv[1:3])
