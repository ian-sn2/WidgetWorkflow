"""GEB3373 Exam 3, CAGE and AAA Case Studies (Tesco, Airbnb in Japan, McDonald's in India, P&G in Mexico):
the API's Balanced and Concise fixed to the house rules (Ian, 2026-12-02).

    python scripts/geb3373/case_studies_editions.py SRC_DIR OUTDIR

SRC_DIR holds the delivered Full and API-Balanced.html / API-Concise.html.
  Balanced: already on the Full's headings, tips, box, images and numbers; housekeeping only (doctype, the
            stylesheet before the font links, the audit comments and the [IMAGE NEEDED] suggestions out).
  Concise:  put back on the Full's four h1s and their h2s in the Full's order (the API had one title h1 and a
            single h2 per case), using the API's tables, tips, lists and images where they fall, with a few short
            bullets for the sections it had dropped. Class dates and the intro-note are kept; every h3 ends in a
            colon; each image keeps its IMAGE POSITION and KEEP comments.
"""
import sys, os, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cage_part3_editions import sub1, heads, nums, base, PHONE_CSS  # noqa: E402

STEM = "GEB3373-263-Exam3-CaseStudies-"


def clean(src):
    t = base(src)
    t = re.sub(r"<!-- [A-Z ]*AUDIT\b.*?-->\n?", "", t, flags=re.S)    # the API's dated audit notes too
    return re.sub(r"\n{3,}", "\n\n", t)


def balanced(src, full):
    t = clean(src)
    # the figures the API cut, put back in its own sentences (a Balanced keeps every number)
    t = sub1(t, "sized to supply 1,000 stores before the concept had proved itself.",
             "sized to supply 1,000 stores before the concept had proved itself; Tesco planned 200 stores by the end of "
             "2008 and 1,000 eventually.")
    t = sub1(t, "and the chain entered bankruptcy in 2015.</p>",
             "and the chain entered bankruptcy in 2015. Tesco was not the first British grocer to leave: Sainsbury's left "
             "in 2004 and Marks &amp; Spencer in 2006.</p>")
    t = sub1(t, "<p>Airbnb did not invent private lodging in Japan;",
             "<p>Airbnb, launched in the United States in 2007–08, did not invent private lodging in Japan;")
    t = sub1(t, "Japan also drew on private homes when formal lodging fell short. The 1948",
             "Japan also drew on private homes when formal lodging fell short. In 1937, 16 households in the mountain "
             "resort of Hakuba were licensed to host visitors, and homes later added capacity for a 1958 sports festival "
             "and the 1964 Tokyo Olympics, when 229 of them hosted visitors. The 1948")
    t = date_first(t)
    assert "AUDIT" not in t and "IMAGE NEEDED" not in t
    assert heads(t) == heads(full) and heads(t, "4") == heads(full, "4")
    for k in ('<img', 'class="exam-tip"', 'class="other-box"', 'class="date"', 'id="intro-note"', 'IMAGE POSITION', 'KEEP:'):
        assert t.count(k) == full.count(k), k
    assert nums(full) <= nums(t), nums(full) - nums(t)
    return t


DAY_LEADIN = re.compile(r'(<p class="date">[^<]*</p>)\n\n((?:<p>(?:(?!</p>).)*</p>\n\n)+)(<h1>.*?</h1>)\n', re.S)


def date_first(t):
    """A day opening with a new h1 goes date, heading, then lead-in (Ian, 2026-12-02): the floated pill
    otherwise wraps into the lead-in and reads as sitting mid-text."""
    t, n = DAY_LEADIN.subn(lambda m: "%s\n\n%s\n\n%s" % (m.group(1), m.group(3), m.group(2).rstrip("\n") + "\n"), t)
    assert n == 3, n                                               # 11/30, 12/1 and 12/2; 11/9 opens on the intro-note
    return t


def full_fixed(full):
    # the Balanced and Concise already carry this: on a phone a wide table scrolls inside its own box
    # instead of pushing the page sideways (Ian, 2026-12-02: "fix the wide tables in the full too")
    t = date_first(full)
    if PHONE_CSS not in t:
        t = sub1(t, "</head>", PHONE_CSS + "</head>")
    return t


def ul(*items):
    return "<ul>\n" + "".join("  <li>%s</li>\n" % i for i in items) + "</ul>"


def concise(src, full):
    t = clean(src)
    b0 = t.index("<h1>"); g = t.index("<!-- ═")                      # body runs from the title h1 to the glossary
    g = t.index("<h2>Glossary</h2>")
    g = t.rindex("<!-- ═", 0, g)
    api = t[b0:g]

    def block(start, end="</table>"):
        assert api.count(start) == 1, (api.count(start), start)
        i = api.index(start); j = api.index(end, i) + len(end)
        return api[i:j].strip()

    def tip(start):
        return block('<div class="exam-tip">\n  <h4>EXAM TIP</h4>\n  <p>' + start, "</div>")

    def table(first_th):
        return block("<table>\n  <tr><th>" + first_th + ("" if "<" in first_th else "</th>"))

    def img(n, where):
        tag = block('<img src="https://smokinnotes.s3.us-east-1.amazonaws.com/public/geb3373-263-exam3-casestudies-0%d' % n, "/>")
        return "<!-- IMAGE POSITION: %s -->\n<!-- KEEP: an infographic, not a graph -->\n%s" % (where, tag)

    dates = re.findall(r'<p class="date">.*?</p>', full)
    assert len(dates) == 4
    H1 = [h for lvl, h in heads(full) if lvl == "1"]
    h1 = lambda i: "<h1>%s</h1>" % H1[i]             # already escaped, as the Full writes it
    h2 = lambda s: "<h2>%s</h2>" % s
    INTRO = ('<p id="intro-note"><i>Each case takes one CAGE letter: Tesco for cultural distance, Airbnb in Japan for '
             'administrative, McDonald\'s in India for geographic, and P&amp;G in Mexico for economic.</i></p>')

    tesco = [
        dates[0], INTRO, h1(0),
        h2("Why a Familiar Market Still Misfired"),
        block("<p><b>Timeline:</b>", "</p>"), tip("Low CAGE distance"),
        h2("The Research and the Concept It Produced"),
        ul("About 40 executives and anthropologists lived with American households and built a mock store in a Los Angeles warehouse.",
           "The conclusion: Americans wanted food that was fresh, convenient, and good value, which became four pillars."),
        table("Pillar"),
        h2("Where Culture Collided with the Store Format"),
        table("Friction"), tip("Distinguish <b>stated preference</b>"),
        img(1, "full width, after the stated/revealed preference exam tip"),
        h2("From Cultural Friction to the Bottom Line"),
        ul("A poor fit means fewer visitors, a lower <b>conversion rate</b> (share of visitors who buy), and smaller baskets.",
           "Costs made it worse: the Riverside campus was sized for 1,000 stores, and the chain peaked at 208."),
        h2("One Outcome, Several Causes"),
        table("Cause"),
        h2("From Launch to Exit: The Financial Verdict"),
        block("<ul>\n  <li><b>£169 million</b>", "</ul>"), tip("Do <b>not</b> add the £169M"),
        h2("The AAA Response: Be Specific"),
        table("Response</th><th>Role</th><th>Evidence</th></tr>\n  <tr><td><b>Adaptation</b></td><td>Should"),
        "<p>A useful recommendation names the lever and the metric it should move (proposed remedies, not steps Tesco took):</p>",
        table("Lever"),
        h2("Sunk Costs and the Exit Decision"),
        "<p><b>Sunk costs</b> cannot be recovered, so the stay-or-exit choice turns only on whether future revenue justifies future spending. By that test the 2013 exit was defensible.</p>",
        tip("Treat cultural distance"),
        img(2, "full width, closing the case"),
    ]

    airbnb = [
        dates[1], h1(1),
        h2("A Hosting Tradition Older Than the Platform"),
        table("Type"), block("<p><b>Key terms:</b>", "</p>"),
        h2("How Airbnb Scaled an Existing Practice"),
        ul("Japanese-language site 2013; formal launch 2014.",
           "Listings: ~21,000 (Nov 2015) → 62,000+ (Mar 2018)."),
        h2("Why Regulators Stepped In"),
        ul("Residents bore the costs: noise and trash, missing guest records and safety checks, and hosts operating without the permission the law already required.",
           "Local governments moved first (Ota City, 2016, through a National Strategic Special Zone); the national government followed."),
        h2("The 2018 Law: Legalizing and Regulating at Once"),
        ul("<b>Private Lodging Business Act (Minpaku Law)</b>: enacted 2017, effective <b>June 15, 2018</b> — first national home-sharing law in Asia."),
        tip("The Minpaku Law did <b>not</b>"), table("Route"),
        block("<p><b>Key Minpaku Law requirements:</b>", "</p>"),
        h2("When Legalization Shrinks a Market"),
        ul("Listings after enforcement: ~13,800 — a <b>~78% drop</b> almost overnight."),
        tip("More legal ≠ more listings"),
        h2("Airbnb's Response and Recovery"),
        ul("Complied (verified permits, delisted the rest), refunded guests from a $10 million fund, helped hosts register, and added licensed hotels and ryokan.",
           "The \"Wagaya\" campaign courted Japanese consumers; the Good Guest Guide asked visitors to respect local norms."),
        table("Date"),
        h2("The CAGE Diagnosis: A Binding Administrative Constraint"),
        block("<p><b>Administrative distance</b> was", "</p>"), tip("Know which distance"),
        h2("The AAA Response and the Four Questions"),
        table("Response</th><th>Role</th><th>Evidence</th></tr>\n  <tr><td><b>Adaptation</b></td><td>Primary"),
        tip("Adaptation led Airbnb"),
        "<h3>Four Questions:</h3>", block("<ol>\n  <li><b>What is different?</b> Japan", "</ol>"),
        img(3, "full width, closing the case"),
    ]

    mcd = [
        dates[2], h1(2),
        h2("Why Geography Leads This Diagnosis"),
        table("Distance</th><th>What it involved"),
        h2("A Vast Market Without a Supply System"),
        ul("About 1.4 billion people and growth of 6–8% a year, but uneven power, water, roads, and rail.",
           "McDonald's started building its supply chain around 1990 and opened its first restaurants only in 1996.",
           "Geographic distance asks about <b>climate</b>, <b>infrastructure</b>, and <b>reach</b> inside the country."),
        tip("Geographic distance is not only"),
        h2("The Cold Chain: Only as Strong as Its Weakest Link"),
        block("<p><b>Cold chain:</b>", "</ul>"),
        h2("Partners, Not Ownership"),
        block("<ul>\n  <li><b>Radhakrishna Foodland</b>", "</ul>"), tip("McCain and McDonald"),
        h2("The Potato Problem and the Long Road to Local Fries"),
        block("<p><b>Four potato-spec gaps:</b>", "</p>"), table("Year</th><th>Milestone"), tip("Restaurants opened in"),
        h2("Import or Build Locally? Landed Cost and Risk"),
        block("<p><b>Landed cost</b> =", "</p>"), table("Option"),
        h2("What the Investment Created"),
        block("<p><b>Spillover effect:</b>", "</p>"),
        "<h3>Pandemic Stress Test (2021–22):</h3>", table("Market"),
        h2("Stress Test: Concentration Risk in Gujarat"),
        block("<p><b>Concentration risk:</b>", "</p>"),
        h2("The AAA Response and the Four Questions"),
        table("Response</th><th>Role</th><th>Evidence</th></tr>\n  <tr><td><b>Adaptation</b></td><td>Leading (reverse"),
        tip("Adaptation led and ran in <b>reverse</b>"),
        "<h3>Four Questions:</h3>",
        "<ol>\n  <li><b>What is different?</b> Climate, refrigeration, roads, and distance inside India.</li>\n"
        "  <li><b>Why does it matter?</b> Without a cold chain, quality, cost, and reliability suffer.</li>\n"
        "  <li><b>How did the firm respond?</b> Built the local supply base through partners, importing until it was ready.</li>\n"
        "  <li><b>Did it pay off?</b> Yes: local share went from none to 100%, and supply held through 2021–22.</li>\n</ol>",
        img(4, "full width, closing the case"),
    ]

    pg = [
        dates[3], h1(3),
        h2("Economic Distance Means Liquidity, Not a Poor Country"),
        block("<ul>\n  <li><b>Liquidity</b>", "</ul>"), tip("Economic distance attaches"),
        h2("The Neighborhood-Store Channel"),
        block("<ul>\n  <li><b>70%</b>", "</ul>"), block("<p><b>Tienditas (abarrotes):</b>", "</p>"),
        h2("Affordable Upfront Versus Cheapest per Unit"),
        table("Package"), block("<p>A sachet is simultaneously", "</p>"), tip("A sachet is at once"),
        h2("Getting onto Tiny Shelves"),
        ul("<b>Replenishment</b> – small stocks sell out fast, so deliveries must be frequent and dependable.",
           "<b>Space</b> – little shelf room in the shop, and little storage at home.",
           "<b>Visibility</b> – short visits, so a small pack must catch the eye."),
        h2("Price First: Reverse Engineering the Offer"),
        block("<ol>\n  <li><b>Choose the price</b>", "</ol>"), block("<p>Internal rule reportedly used:", "</p>"),
        tip("Reverse engineering starts"),
        h2("Adapted Products and the Margin Question"),
        table("Product"), block("<p><b>Cannibalization:</b>", "</p>"),
        h2("The CAGE Diagnosis: Economic Distance Leads"),
        table("Distance</th><th>Role</th></tr>"),
        h2("The AAA Response and Its Extensions"),
        table("Response</th><th>Role</th><th>Evidence</th></tr>\n  <tr><td><b>Adaptation</b></td><td>Leading</td>"),
        tip("Adaptation led in Mexico"),
        h2("The Four Questions and the Revenue Test"),
        "<p>Whether the response paid off is judged on the available evidence, revenue, read in both nominal and real (2025) pesos:</p>",
        table("Year</th><th>Nominal"), block("<p>Nominal growth 2001–2025:", "</p>"),
        tip("Always ask: is a series"),
        img(5, "full width, closing the case"),
    ]

    page = "\n\n".join(tesco + airbnb + mcd + pg) + "\n\n"
    t = t[:b0] + page + t[g:]
    t = re.sub(r"<!-- ═+\n\s+(GLOSSARY|KEY TAKEAWAYS)\n\s+═+ -->\n\n", "", t)

    assert heads(t) == heads(full) + [("2", "Glossary"), ("2", "Key Takeaways")], heads(t)
    assert all(h.endswith(":") for _, h in heads(t, "3"))
    assert t.count("<img") == 5 and t.count("KEEP:") == 5 and t.count('class="date"') == 4
    assert t.count('class="exam-tip"') == api.count('class="exam-tip"')       # every API tip placed
    assert t.count("<table>") == t[:t.index("<h2>Glossary</h2>")].count("<table>") + 1
    assert api.count("<table>") == t[:t.index("<h2>Glossary</h2>")].count("<table>")  # every API table placed
    assert "═" not in t
    # "~1/5" is the Full's "one-fifth"; 60.0 and 37.0 are its 60 and 37
    assert nums(t) <= nums(full) | {"1", "2", "3", "4", "5", "60.0", "37.0"}, nums(t) - nums(full)
    return t


def main(src, out):
    os.makedirs(out, exist_ok=True)
    full = open(os.path.join(src, STEM + "Full.html"), encoding="utf-8").read()
    open(os.path.join(out, STEM + "Full.html"), "w", encoding="utf-8").write(full_fixed(full))
    print(STEM + "Full.html")
    for name, fn in (("Balanced", balanced), ("Concise", concise)):
        t = fn(open(os.path.join(src, "API-%s.html" % name), encoding="utf-8").read(), full)
        open(os.path.join(out, STEM + name + ".html"), "w", encoding="utf-8").write(t)
        print(STEM + name + ".html")


if __name__ == "__main__":
    main(*sys.argv[1:3])
