"""GEB3373 Exam 3: put Ian's AI-made infographics into the HTML and the Word file (Ian, 2026-12-02).

    python scripts/geb3373/case_study_images.py cases SRC_DIR OUTDIR    # Case Studies (five images)
    python scripts/geb3373/case_study_images.py part3 SRC_DIR OUTDIR    # CAGE & AAA Part 3 (three)

Each image goes in after (or before) a fixed anchor in the HTML and the matching paragraph in the Word file,
full width. The PNGs are copied to OUTDIR under their S3 names for upload to public/. Nothing else in either
file changes. The restaurant-cases image came with the Case Studies images but illustrates Part 3's
"Restaurant Cases" section, so it goes there. Part 3's AAA image is the right-hand panel of Insert2: the
CAGE panel repeats Insert1 and the four-step strip repeats the figure the page already has.
"""
import sys, os, re, shutil, glob
import docx
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from PIL import Image

S3 = "https://smokinnotes.s3.us-east-1.amazonaws.com/public/"

# key: (source png, S3 name, alt, html anchor, "after"/"before", Word paragraph start, "after"/"before", where)
CASES = {
    "html": ("GEB3373-Exam3-CaseStudies-Full.html", "GEB3373-263-Exam3-CaseStudies-Full.html"),
    "docx": ("GEB3373-Exam3-Case Studies.docx", "GEB3373-263-Exam3-CaseStudies.docx"),
    "images": [
        ("CaseStudies1", "geb3373-263-exam3-casestudies-01-tesco-stated-vs-revealed-preference.png",
         "Tesco: stated preference (what shoppers say) versus revealed preference (what they buy)",
         "<p>Distinguish stated preference (what survey respondents say they want) from revealed preference (what they actually buy). Tesco built its concept on the former.</p>\n</div>\n", "after",
         "Distinguish stated preference (what survey respondents say they want)", "after",
         "full width, after the stated/revealed preference exam tip"),
        ("CaseStudies2", "geb3373-263-exam3-casestudies-02-tesco-summary.png",
         "Tesco in America summary: the problem, what happened, the response, the CAGE diagnosis and the AAA response",
         "<p>Treat cultural distance as a hypothesis to test with evidence, not as an after-the-fact excuse for failure—and ignore sunk costs when judging whether to stay or exit.</p>\n</div>\n", "after",
         "Treat cultural distance as a hypothesis to test with evidence", "after", "full width, closing the case"),
        ("CaseStudies3", "geb3373-263-exam3-casestudies-03-airbnb-japan-summary.png",
         "Airbnb in Japan summary: the problem, the 2018 listings shock, Airbnb's response, the CAGE diagnosis and the AAA response",
         "although Airbnb has not disclosed its Japan revenue or profit.</li>\n</ol>\n", "after",
         "Did the response pay off? Supply recovered by 2019", "after", "full width, closing the case"),
        ("CaseStudies4", "geb3373-263-exam3-casestudies-04-mcdonalds-india-summary.png",
         "McDonald's in India summary: the problem, the move from imported to local fries, McDonald's response, the CAGE diagnosis and the AAA response",
         "and McDonald's still operates in India—evidence that it did.</li>\n</ol>\n", "after",
         "Did the response pay off? Local share went from none to 100%", "after", "full width, closing the case"),
        ("CaseStudies6", "geb3373-263-exam3-casestudies-05-pg-mexico-summary.png",
         "P&amp;G in Mexico summary: the problem, bottle versus sachet, P&amp;G's response, the CAGE diagnosis and the AAA response",
         "<p>Ask whether a series is nominal or real, and whether a chart shows levels or growth rates. Real levels can exceed nominal levels while real growth is lower.</p>\n</div>\n", "after",
         "Ask whether a series is nominal or real", "after", "full width, closing the case"),
    ],
}

PART3 = {
    "html": ("GEB3373-Exam3-CAGEandAAAFrameworks--Part3-FULL (1).html", "GEB3373-263-Exam3-CAGEandAAAFrameworks-Part3-Full.html"),
    "docx": ("GEB3373-Exam3-CAGEandAAAFrameworks-Part3-FULL (1).docx", "GEB3373-263-Exam3-CAGEandAAAFrameworks-Part3-Full.docx"),
    "images": [
        ("Insert1", "geb3373-263-exam3-cage-aaa-01-cage-distances.png",
         "The CAGE framework: cultural, administrative, geographic and economic distance, each with an example",
         "<h2>How Distance Varies by Industry</h2>", "before",
         "How Distance Varies by Industry", "before", "full width, summing up the four distances"),
        ("Insert2-AAA", "geb3373-263-exam3-cage-aaa-02-aaa-responses.png",
         "The AAA framework: adaptation, aggregation and arbitrage as responses to distance",
         "<p>Adaptation and aggregation try to overcome distance; arbitrage profits from it. Arbitrage does not make countries more alike.</p>\n</div>\n", "after",
         "Adaptation and aggregation try to overcome distance", "after", "after the three-As exam tip"),
        ("CaseStudies5", "geb3373-263-exam3-cage-aaa-03-restaurant-cases.png",
         "Restaurant cases compared: McDonald's in India, Starbucks in Australia and KFC in China, by localization, cultural adaptation and market outcome",
         "<h2>When Diagnosis and Response Are Not Enough</h2>", "before",
         "When Diagnosis and Response Are Not Enough", "before", "full width, closing the restaurant cases"),
    ],
}


def tag(name, alt, where, width):
    return (f"<!-- IMAGE POSITION: {where} -->\n<!-- KEEP: an infographic, not a graph -->\n"
            f'<img src="{S3}{name}" alt="{alt}" class="{width} content-image" loading="lazy" width="auto" height="auto" />\n\n')


def place_html(t, images):
    for src, name, alt, anchor, how, _, _, where in images:
        assert t.count(anchor) == 1, (src, t.count(anchor))
        width = "image-wide-60" if src == "Insert2-AAA" else "image-wide-80"
        img = tag(name, alt, where, width)
        t = t.replace(anchor, anchor + "\n" + img if how == "after" else img + anchor)
    assert all(t.count(i[1]) == 1 for i in images)
    return re.sub(r"\n{3,}", "\n\n", t)


def place_word(path, images, pngs, out):
    d = docx.Document(path)
    before = len(d.inline_shapes)
    items = list(d.element.body.iterchildren())

    def text(el):
        return "".join(x.text or "" for x in el.iter(qn("w:t")))

    for src, _, _, _, _, wtext, how, _ in images:
        hits = [el for el in items if el.tag == qn("w:p") and text(el).strip().startswith(wtext)]
        assert len(hits) == 1, (src, len(hits))
        p = d.add_paragraph()             # appended at the end, then moved into place
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(pngs[src], width=Inches(4.5 if src == "Insert2-AAA" else 6.5))
        (hits[0].addnext if how == "after" else hits[0].addprevious)(p._p)
    d.save(out)
    assert len(docx.Document(out).inline_shapes) == before + len(images)


def aaa_panel(insert2, out):
    """The right-hand panel of Insert2, trimmed to its own edge. Two layouts: the first draft (1752 wide)
    and the corrected one (1920 wide, 2026-12-02), whose AAA panel sits top right above the four-step strip."""
    im = Image.open(insert2).convert("RGBA")
    box, size = {1752: ((1000, 0, im.width, 556), ((700, 760), (500, 560))),
                 1920: ((1040, 0, im.width, 545), ((780, 860), (480, 545)))}[im.width]
    a = im.crop(box)
    a = a.crop(a.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox())
    assert size[0][0] < a.width < size[0][1] and size[1][0] < a.height < size[1][1], a.size
    a.save(out)
    return out


def main(job, src, out):
    os.makedirs(out, exist_ok=True)
    pngs = {}
    for f in glob.glob(os.path.join(src, "**", "*.png"), recursive=True):
        k = os.path.basename(f)[:-4]
        if re.fullmatch(r"(?i)casestudies\d", k):
            pngs["CaseStudies" + k[-1]] = f
        elif re.fullmatch(r"Insert\d", k):
            pngs[k] = f
    if "Insert2" in pngs:
        pngs["Insert2-AAA"] = aaa_panel(pngs["Insert2"], os.path.join(out, "_aaa.png"))
    cfg = {"cases": CASES, "part3": PART3}[job]
    imgs = cfg["images"]
    assert all(i[0] in pngs for i in imgs), sorted(pngs)
    t = place_html(open(os.path.join(src, cfg["html"][0]), encoding="utf-8").read(), imgs)
    open(os.path.join(out, cfg["html"][1]), "w", encoding="utf-8").write(t)
    place_word(os.path.join(src, cfg["docx"][0]), imgs, pngs, os.path.join(out, cfg["docx"][1]))
    for s, name, *_ in imgs:
        shutil.copy(pngs[s], os.path.join(out, name))
    if os.path.exists(os.path.join(out, "_aaa.png")):
        os.remove(os.path.join(out, "_aaa.png"))
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
