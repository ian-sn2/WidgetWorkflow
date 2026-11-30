"""REE3043 Exam 4 Industry Interviews: the API's Balanced and Concise fixed to the house rules (Ian, 2026-11-30).

    python scripts/ree3043/industry_editions.py SRC_DIR OUTDIR

SRC_DIR holds the delivered Full and API-Balanced.html / API-Concise.html. The Full is the
source as reformatted (head, outro banner); its h1s are the two people interviewed.
"""
import sys, os, re

STEM = "REE3043-263-Exam4-Industry-Interviews"


def sub1(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:60])
    return t.replace(a, b)


def heads(h, levels="12"):
    return [(m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip())
            for m in re.finditer(r"<h([%s])[^>]*>(.*?)</h\1>" % levels, h, re.S)]


def base(t):
    if not t.lstrip().lower().startswith("<!doctype"):
        t = "<!DOCTYPE html>\n" + t
    t = re.sub(r"<!-- [A-Z ]+AUDIT:.*?-->\n?", "", t)
    return re.sub(r"\n{3,}", "\n\n", t)


def text(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<head.*?</head>", "", h, flags=re.S)))


def balanced(src, full):
    t = base(src)
    t = sub1(t, "any of his graduate level-classes", "any of his graduate-level classes")
    t = sub1(t, "Marshalls, Home Goods, HomeSense", "Marshalls, HomeGoods, HomeSense")
    assert heads(t) == heads(full)
    assert t.count("<img") == full.count("<img") == 2
    return t


KEITH_BACKGROUND = """<h3 id="schantz-background">Career Path:</h3>
<ul>
  <li>UF graduate (1986), B.A. in Film and Anthropology; spent time in the music business before real estate.</li>
  <li>Started at a <b>tenant representation brokerage</b>, finding locations and negotiating deals.</li>
  <li>A Starbucks deal led to a job there: about 300 Florida store deals over nine years, then TJX.</li>
</ul>

"""

TAKEAWAYS = """<h2 id="key-takeaways">Key Takeaways</h2>
<ul>
  <li>Office was at only <b>60–65% occupancy Mon–Thu</b> before COVID; the pandemic sped up a shift already under way.</li>
  <li>Brady: <b>office is having a retail moment</b>, and the winning model in both is <b>hybrid</b>, not either extreme.</li>
  <li>In the new collar economy, judge work by <b>effectiveness (impact)</b>, not volume.</li>
  <li>The Walgreens portfolio on Excel hid <b>$50M in uncollected TIA</b>; better data and proptech pay for themselves.</li>
  <li>AI and LLMs are a "steam shovel" for CRE documents; the skill that matters is <b>asking good questions</b>.</li>
  <li>"Work" and "shop" have gone from <b>places to activities</b>, the thesis of <em>Work Shop</em>.</li>
  <li>TJX is an apparel company that <b>leases all 5,000+ stores</b>, with a ~60/40 mix of existing space and new builds.</li>
  <li>Corporate real estate is cross-functional; <b>asset management</b> is a strong entry point to the whole deal.</li>
  <li>Both speakers stress <b>being present</b>: mentorship, networking (ICSC, Next Gen) and site visits.</li>
  <li>Start early: a <b>real estate license</b>, internships or shadowing, and thinking like a professional about sites.</li>
</ul>

"""


def concise(src, full):
    t = base(src)
    t = sub1(t, "<h1>REE3043 Exam 4: Industry Interviews</h1>\n\n", "")
    t = sub1(t, '<h2 id="joe-brady">Joe Brady</h2>', '<h1 id="joe-brady">Joe Brady</h1>')
    t = sub1(t, '<h2 id="keith-schantz">Keith Schantz</h2>', '<h1 id="keith-schantz">Keith Schantz</h1>')
    t = sub1(t, '<h3 id="tjx-overview">', KEITH_BACKGROUND + '<h3 id="tjx-overview">')
    t = sub1(t, "  <li>High-growth states (FL, TN): more new builds. Slower states (LA): more existing space.</li>\n",
             "  <li>High-growth states (FL, TN): more new builds. Slower states (LA): more existing space.</li>\n"
             "  <li>Gainesville deals include Starbucks locations and a Marshalls at Butler Plaza.</li>\n")
    # every h3 ends in a colon
    t = re.sub(r"(<h3[^>]*>)(.*?)(?<!:)</h3>", r"\1\2:</h3>", t)
    # glossary terms are vocabulary: <strong>
    g0, g1 = t.index('<h2 id="glossary">'), t.index('<h2 id="key-takeaways">')
    t = t[:g0] + re.sub(r"<td><b>(.*?)</b></td>", r"<td><strong>\1</strong></td>", t[g0:g1]) + t[g1:]
    # shorter takeaways, no outro
    k0 = t.index('<h2 id="key-takeaways">')
    k1 = t.index("</ul>", k0) + len("</ul>\n\n")
    t = t[:k0] + TAKEAWAYS + t[k1:]
    t = re.sub(r'<div style="text-align:center;">.*?</div>\n*', "", t, flags=re.S)
    t = re.sub(r"\n{3,}", "\n\n", t)

    assert heads(t) == heads(full) + [("2", "Glossary"), ("2", "Key Takeaways")], heads(t)
    h3 = [h for _, h in heads(t, "3")]
    assert h3 and all(h.endswith(":") for h in h3), h3
    assert "<img" not in t and "Good luck" not in t
    share = len(text(t).split()) / len(text(full).split())
    assert 0.25 <= share <= 0.45, share
    return t


def main(src, out):
    os.makedirs(out, exist_ok=True)
    full = open(os.path.join(src, STEM + "-Full.html")).read()
    for name, fn, api in (("Balanced", balanced, "API-Balanced.html"), ("Concise", concise, "API-Concise.html")):
        t = fn(open(os.path.join(src, api)).read(), full)
        p = os.path.join(out, "%s-%s.html" % (STEM, name))
        open(p, "w").write(t)
        print(p, len(text(t).split()), "words")
    open(os.path.join(out, STEM + "-Full.html"), "w").write(full)


if __name__ == "__main__":
    main(*sys.argv[1:3])
