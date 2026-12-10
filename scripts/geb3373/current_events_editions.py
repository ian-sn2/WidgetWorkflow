"""GEB3373 Exam 3 Current Events (through 12/2/26): the API's Balanced and Concise fixed to the house rules
(Ian, 2026-12-02).

    python scripts/geb3373/current_events_editions.py SRC_DIR OUTDIR

SRC_DIR holds the delivered Full (GEB3373-263-Exam3-CurrentEvents-Dec02-Full.html) and API-Balanced.html /
API-Concise.html. The Concise goes back on the Full's own h1/h2 headings, each exam tip sits under the text
it sums up, and the portraits stay in the Full and Balanced only.
"""
import sys, os, re

STEM = "GEB3373-263-Exam3-CurrentEvents"
FULL = STEM + "-Dec02-Full.html"


def sub1(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:70])
    return t.replace(a, b)


def heads(h, levels="12"):
    return [(m.group(1), re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip().replace("&mdash;", "—"))
            for m in re.finditer(r"<h([%s])[^>]*>(.*?)</h\1>" % levels, h, re.S)]


def text(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<head.*?</head>", "", h, flags=re.S)))


def base(t):
    if not t.lstrip().lower().startswith("<!doctype"):
        t = "<!DOCTYPE html>\n" + t
    t = re.sub(r"<!-- [A-Z ]+AUDIT:.*?-->\n?", "", t)
    return re.sub(r"\n{3,}", "\n\n", t)


def balanced(src, full):
    t = base(src)
    # the Full: transistors double about every two years; performance roughly every 18 months
    t = sub1(t, "under <strong>Moore's Law</strong>, chip performance roughly doubles every 18 months,",
             "under <strong>Moore's Law</strong>, the number of transistors on a chip doubles about every two years "
             "(chip performance roughly every 18 months),")
    assert heads(t) == heads(full) and heads(t, "4") == heads(full, "4")
    assert t.count("<img") == full.count("<img") == 3
    assert t.count('class="date"') == full.count('class="date"')
    return t


def concise(src, full):
    t = base(src)

    def r(a, b):
        nonlocal t
        t = sub1(t, a, b)

    # ---- the Full's headings
    r("<h2>Key Results</h2>", "<h2>Surprises in the Results</h2>")
    r("<td>Colom (D) vs. Hyde-Smith (R) — decided by dozens of votes, still uncalled</td>",
      "<td>Colom (D) vs. Hyde-Smith (R) — separated by dozens of votes; still uncalled</td>")
    r("<li>Polls again underestimated one side (Democrats this cycle); 2016–2024 cycles underestimated Republicans.</li>",
      "<li>Polls again underestimated one side (Democrats this cycle); in several recent cycles they had understated Republicans.</li>")
    r("""<h2>Uncertainty vs. Volatility (VUCA)</h2>
""", """<h2>Uncertainty Versus Volatility</h2>

<p>Uncertainty is the "U" in <b>VUCA</b> (volatility, uncertainty, complexity, ambiguity). With Congress and the White House in different hands, <b>policy deadlock</b> slows new initiatives.</p>
""")
    # Markets: the readings first, then the tip that sums them up
    r("""<h2>Markets: Yields, Rates, and the Dollar</h2>

<div class="exam-tip">
<h4>EXAM TIP: From Gridlock to the Dollar</h4>
<p>Divided government &rarr; expectations of less spending and smaller deficits &rarr; lower perceived sovereign risk &rarr; lower Treasury yields &rarr; less pressure on the Fed to raise rates &rarr; lower U.S. rates relative to other countries &rarr; downward pressure on the dollar.</p>
</div>

<ul>
<li>10-year Treasury yield slipped to ~4.9% the morning after the vote (had exceeded 5% in fall).</li>
<li>Dollar declined against major currencies.</li>
</ul>
""", """<h2>Markets: Yields, Rates, and the Dollar</h2>
<ul>
<li>10-year Treasury yield slipped to ~4.9% the morning after the vote (had exceeded 5% in fall).</li>
<li>Dollar declined against major currencies.</li>
</ul>

<div class="exam-tip">
<h4>EXAM TIP: From Gridlock to the Dollar</h4>
<p>Divided government &rarr; expectations of less spending and smaller deficits &rarr; lower perceived sovereign risk &rarr; lower Treasury yields &rarr; less pressure on the Fed to raise rates &rarr; lower U.S. rates relative to other countries &rarr; downward pressure on the dollar.</p>
</div>
""")
    r("<h2>Trade and Foreign Policy</h2>\n", "<h2>Trade and Foreign Policy: Limited Congressional Reach</h2>\n\n"
      "<p>Little trade-policy shift is expected: the president can act on trade without Congress, and Democrats kept the first-term Trump tariffs.</p>\n")
    r("<h2>Two Cross-Party Issues</h2>", "<h2>Two Issues That Crossed Party Lines</h2>")
    r("<h2>Global Reactions and Three Scenarios</h2>", "<h2>How the World Is Reading the Outcome</h2>")
    r("<li><b>Historical parallel — 2006:</b> Rumsfeld replaced after midterm rebuke, but U.S. forces stayed in Iraq five more years. Personnel changes ≠ policy change.</li>\n</ul>",
      "</ul>\n\n<h2>A Historical Parallel: 2006</h2>\n<ul>\n"
      "<li>Rumsfeld was replaced the day after the midterm rebuke, but U.S. forces stayed in Iraq five more years: personnel changes ≠ policy change.</li>\n"
      "<li>In 2026 the president says he will not change his cabinet, so even the personnel parallel may not hold.</li>\n</ul>")
    r("<h2>How the Bank Failed</h2>", "<h2>How the Bank Grew&mdash;and Fell</h2>")
    r("<h2>Political Fallout</h2>", "<h2>Conflicts of Interest and the Fall of a President</h2>")
    r("<h2>Depositors, FDI, and Contagion Risk</h2>", "<h2>Depositors, Investors, and the Risk of Contagion</h2>")
    # Nvidia (11/9): the honeypot goes with the story; the h2 is the Full's
    r("""<h2>Honeypot Operations and Why Nvidia Is a Target</h2>
<ul>
<li><b>Honeypot (honey trap):</b> using a romantic/sexual relationship to extract information, influence, or blackmail a target — one of the oldest forms of <b>corporate espionage</b>.</li>
""", """<ul>
<li><b>Honeypot (honey trap):</b> using a romantic/sexual relationship to extract information, influence, or blackmail a target — one of the oldest forms of <b>corporate espionage</b>.</li>
</ul>

<h2>Why Nvidia Is a Target</h2>
<ul>
""")
    r("<h2>Macroeconomic Stakes</h2>", "<h2>The Macroeconomic Stakes</h2>")
    # Spain: the France line belongs above the tip
    france = "<p><b>Next major test:</b> France's presidential election, April 2027 — Marine Le Pen (far-right National Rally) leads early polls.</p>\n\n"
    r(france, "")
    r("<div class=\"exam-tip\">\n<h4>EXAM TIP: Anti-Incumbent Voting</h4>", france + "<div class=\"exam-tip\">\n<h4>EXAM TIP: Anti-Incumbent Voting</h4>")
    # Encryption
    r("<h2>Two Routes to Breaking Encryption</h2>", "<h2>Two Ways to Break It</h2>")
    r("<td>Addresses PQC as well as current encryption</td>", "<td>Could undermine PQC as well as current encryption</td>")
    r("""<div class="exam-tip">
<h4>EXAM TIP: Q-Day and the Two Routes""", """<h2>Implications for Business</h2>
<ul>
<li>First response: upgrade encryption.</li>
<li>Fallback if encryption cannot be trusted: <b>analog</b> recordkeeping — paper copies and offline systems. Before the internet, banks kept account data on internal networks (<b>intranets</b>) and on paper.</li>
<li>Individuals can keep printed bank and brokerage statements; disruption also creates opportunity (e.g., offline-backup services for small businesses).</li>
</ul>

<div class="exam-tip">
<h4>EXAM TIP: Q-Day and the Two Routes""")
    # Debt ceiling
    r("<h2>Why the Ceiling Became a Risk</h2>", "<h2>Why the Ceiling Became a Political Risk</h2>")
    r("<li>Pattern: Republican House resists lifting the ceiling under Democratic presidents (2011, 2013, 2023, 2025).</li>",
      "<li>Pattern: under a Democratic president facing a Republican House (2011, 2013, 2023), lawmakers resisted lifting the ceiling until the last moment; under unified Republican control it has been lifted each time.</li>")
    r("<li>Longest government shutdown on record: 43 days in 2025.</li>",
      "<li>A related funding lapse produced the longest government shutdown on record: 43 days in 2025.</li>")
    r("<h2>December 2026 Deadline</h2>", "<h2>The December Deadline</h2>")
    # Anthropic
    r("<h2>IPO Timeline and Asymmetric Information</h2>", "<h2>The Timeline</h2>")
    r("<h2>Asymmetric Information, Adverse Selection, and Moral Hazard</h2>", "<h2>Asymmetric Information</h2>")
    # Nvidia (12/2)
    r("<tr><td>Dec 1</td><td>Huang testified ~12 hours in closed session before House Foreign Affairs Committee and House Select Committee on China</td></tr>\n", "")
    r("<h2>Chip Smuggling and Three Explanations</h2>", "<h2>Chip Smuggling and the Three Explanations</h2>")
    r("<li>Taiwan criminal indictment: nine people (including Supermicro and one Nvidia employee) accused of moving 74 Nvidia-equipped servers into China via shipping containers.</li>",
      "<li>Taiwan criminal indictment: nine people (including employees of Supermicro's Taiwan offices and one Nvidia employee) accused of moving 74 Nvidia-equipped servers into China via shipping containers.</li>")
    r("<h2>Two Camps on China and AI Chips</h2>", """<h2>Testimony Before Congress</h2>
<ul>
<li>December 1: nearly 12 hours in closed session. Huang said he had not believed Alice Huang worked for Chinese intelligence, did not think he gave her sensitive information, and, as far as he knew, Megaspeed did not buy Nvidia chips to move them into China.</li>
<li>The House Foreign Affairs chairman said the usual answers were "I do not recall" and "I don't know," and accused him of <b>willful blindness</b>.</li>
<li>Democrats reported a White House request for an Nvidia donation toward the president's ballroom and a call in which Vice President Vance offered to help Huang return.</li>
<li>A public Senate hearing was set for December 3; senators want Commerce Secretary Lutnick to testify.</li>
</ul>

<h2>Two Camps on China and AI Chips</h2>""")
    r("""<h2>Concentration Risk</h2>
""", """<h2>Concentration Risk</h2>

<p>When one executive's departure can pull down a company and the wider market, the economy has too much riding on a single firm.</p>
""")
    # Singles' Day: the Full's two sections
    r("""<table>
<thead><tr><th>Attribute</th><th>Detail</th></tr></thead>
<tbody>
<tr><td>Date</td>""", """<h2>Origins and Growth</h2>

<table>
<thead><tr><th>Attribute</th><th>Detail</th></tr></thead>
<tbody>
<tr><td>Date</td>""")
    r("""<tr><td>Scale</td><td>World's largest shopping event; exceeds Black Friday + Cyber Monday online totals combined</td></tr>
""", """<tr><td>Scale</td><td>World's largest shopping event; exceeds Black Friday + Cyber Monday online totals combined</td></tr>
<tr><td>Growth</td><td>~$8 million (2009) → ~$25 billion (2017); ~1.4 billion people, a growing middle class, wide smartphone use</td></tr>
</tbody>
</table>

<h2>How the Festival Has Changed</h2>

<table>
<thead><tr><th>Attribute</th><th>Detail</th></tr></thead>
<tbody>
""")
    r("<li><b>Prime Day:</b> Amazon-created holiday; deals reserved for Prime members to recruit subscribers — follows the Alibaba model of a retailer creating its own shopping event.</li>\n",
      "<li><b>Prime Day:</b> Amazon-created holiday; deals reserved for Prime members to recruit subscribers — follows the Alibaba model of a retailer creating its own shopping event.</li>\n"
      "<li>2026 Black Friday and Cyber Monday set records, but in <b>nominal</b> terms.</li>\n")
    # no portraits in the Concise
    t = re.sub(r'<img [^>]*geb3373-263-exam3-currentevents[^>]*/>\n*', "", t)
    # the three-column tables scroll inside their own box on a phone
    r("</head>", "<style>\n@media (max-width: 600px) {\n  table:not(.financial) { display: block; overflow-x: auto !important; max-width: 100%; }\n}\n</style>\n</head>")
    # glossary terms are vocabulary
    g0, g1 = t.index('<h2 id="glossary">'), t.index('<h2 id="key-takeaways">')
    t = t[:g0] + re.sub(r"<td><b>(.*?)</b></td>", r"<td><strong>\1</strong></td>", t[g0:g1]) + t[g1:]
    t = re.sub(r"\n{3,}", "\n\n", t)

    assert heads(t) == heads(full) + [("2", "Glossary"), ("2", "Key Takeaways")], [h for h in heads(t)]
    assert "<img" not in t
    assert t.count('class="date"') == full.count('class="date"')
    # every exam tip follows text, never a heading
    assert not re.search(r"</h[12]>\s*<div class=\"exam-tip\">", t)
    return t


def main(src, out):
    os.makedirs(out, exist_ok=True)
    full = open(os.path.join(src, FULL), encoding="utf-8").read()
    for name, fn, api in (("Balanced", balanced, "API-Balanced.html"), ("Concise", concise, "API-Concise.html")):
        t = fn(open(os.path.join(src, api), encoding="utf-8").read(), full)
        p = os.path.join(out, "%s-Dec02-%s.html" % (STEM, name))
        open(p, "w", encoding="utf-8").write(t)
        print(p, len(text(t).split()), "words")
    open(os.path.join(out, FULL), "w", encoding="utf-8").write(full)


if __name__ == "__main__":
    main(*sys.argv[1:3])
