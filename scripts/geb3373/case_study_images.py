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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import intro_note
import docx
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from PIL import Image

S3 = "https://smokinnotes.s3.us-east-1.amazonaws.com/public/"

# key: (source png, S3 name, alt, html anchor, "after"/"before", Word paragraph start, "after"/"before", where)
CASES = {
    "html": ("GEB3373-Exam3-CaseStudies-Full.html", "GEB3373-263-Exam3-CaseStudies-Full.html"),
    "docx": ("GEB3373-Exam3-Case Studies.docx", "GEB3373-263-Exam3-CaseStudies-Full.docx"),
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
    # the highlighted "[IMAGE NEEDED: ...]" paragraphs were suggestions; they come out (Ian's boss, 2026-12-02)
    drop = [p for p in d.paragraphs if p.text.strip().startswith("[IMAGE NEEDED")]
    assert drop and all(r.font.highlight_color is not None for p in drop for r in p.runs if r.text.strip())
    for p in drop:
        p._p.getparent().remove(p._p)
    assert not any(r.font.highlight_color is not None for p in d.paragraphs for r in p.runs)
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
    # the card is a plain rounded rectangle: clip to one, inset past the smudged shadow (Ian, 2026-12-02)
    import numpy as np
    from scipy import ndimage
    from PIL import ImageDraw, ImageFilter
    arr = np.array(a)
    solid = (arr[..., 3] > 200) & (arr[..., :3].max(axis=2) > 60)
    lab, n = ndimage.label(solid)
    big = lab == (1 + int(np.argmax(ndimage.sum(solid, lab, range(1, n + 1)))))
    rows, cols = np.where(ndimage.binary_fill_holes(big))
    # the card's edges: the rows and columns that are solid across most of the card
    full = ndimage.binary_fill_holes(big)
    ys = np.where(full.sum(axis=1) > 0.6 * full.sum(axis=1).max())[0]
    xs = np.where(full.sum(axis=0) > 0.6 * full.sum(axis=0).max())[0]
    x0, x1, y0, y1 = xs.min() + 2, xs.max() - 2, ys.min() + 2, ys.max() - 2
    mask = Image.new("L", a.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((x0, y0, x1, y1), radius=18, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.8))
    a.putalpha(Image.fromarray(np.minimum(np.array(a.split()[3]), np.array(mask))))
    a = a.crop((x0 - 2, y0 - 2, x1 + 3, y1 + 3))
    assert a.width > 0.85 * size[0][0] and a.height > 0.85 * size[1][0], a.size
    a.save(out)
    return out


# a full rectangle on white, the way the P&G image comes (Ian, 2026-12-02: "use that as the template"); the
# restaurant and Airbnb sources carry the corrected art inside the first versions' own clean edges
FLAT = {"CaseStudies2", "CaseStudies3", "CaseStudies4", "CaseStudies5", "CaseStudies6"}
# white added above an image whose title runs into its top edge (Ian, 2026-12-02: the Tesco summary's
# header "feels cut off a bit at the top")
PAD_TOP = {"CaseStudies2": 28}


def on_white(src, out, pad=0):
    im = Image.open(src).convert("RGBA")
    bg = Image.new("RGBA", (im.width, im.height + pad), (255, 255, 255, 255))
    bg.alpha_composite(im, (0, pad))
    bg.convert("RGB").save(out)
    return out


def clean_edges(src, out):
    """A clean, soft edge round the card (Ian, 2026-12-02: "the images have weird cropping"). The AI
    images come with specks, dotted rows and a dark halo outside the card; on a white page they read as a
    ragged crop. Keep the card itself (the large shapes, holes filled), drop everything else, pull the
    edge in 2px past the halo and feather it 1px. An image with no transparency is left as it is."""
    import numpy as np
    from scipy import ndimage
    im = Image.open(src).convert("RGBA")
    a = np.array(im)
    if a[..., 3].min() > 250:
        im.save(out)
        return out
    solid = (a[..., 3] > 128) & (a[..., :3].max(axis=2) > 45)
    # fill the card, then open it with a 6px disk: dotted rows and slivers stuck to the card's edge are
    # thinner than that and go, while the card's own outline (corners included) survives
    yy, xx = np.mgrid[-8:9, -8:9]
    solid = ndimage.binary_opening(ndimage.binary_fill_holes(solid), structure=(xx ** 2 + yy ** 2) <= 64)
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 0.02 * solid.sum()])
    keep = ndimage.binary_fill_holes(keep)
    keep = ndimage.binary_erosion(keep, iterations=5)
    # specks drawn on the pale shadow just inside that edge: small inked blobs lying wholly in the
    # outer 12px of the card are not part of it (the card's own border is a long line, never a blob)
    band = keep & ~ndimage.binary_erosion(keep, iterations=12)
    ink = keep & (a[..., :3].min(axis=2) < 215)
    lab, n = ndimage.label(ink)
    if n:
        sizes = ndimage.sum(ink, lab, range(1, n + 1))
        inband = ndimage.minimum(band, lab, range(1, n + 1))
        specks = [i + 1 for i in range(n) if sizes[i] < 150 and inband[i]]
        a[np.isin(lab, specks), :3] = 255
    alpha = np.minimum(a[..., 3], (ndimage.gaussian_filter(keep.astype(float), 0.8) * 255).round()).astype(np.uint8)
    a[..., 3] = alpha
    # peel off outer rows and columns that are nearly all white: the pale band past a card's border,
    # where stray dashes and blobs sit, is invisible on the page anyway
    def pale(line):
        vis = line[:, 3] > 40
        return vis.sum() == 0 or (line[vis, :3].min(axis=1) > 232).mean() > 0.85
    for _ in range(4):
        for side in range(4):
            rot = np.rot90(a, side)
            k = 0
            while k < rot.shape[0] // 8 and pale(rot[k]):
                rot[k, :, 3] = 0
                k += 1
            a = np.rot90(rot, -side).copy()
    assert 0.7 < (alpha > 128).sum() / max(1, (im.split()[3].point(lambda v: 255 if v > 128 else 0).getbbox() and
                                               (np.array(im)[..., 3] > 128).sum())) <= 1.0
    img = Image.fromarray(a, "RGBA")
    img.crop(img.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()).save(out)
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
    temps = [os.path.join(out, "_clean_%s.png" % s) for s, *_ in imgs]
    for s, *_ in imgs:
        tmp = os.path.join(out, "_clean_%s.png" % s)
        pngs[s] = on_white(pngs[s], tmp, PAD_TOP.get(s, 0)) if s in FLAT else clean_edges(pngs[s], tmp)
    t = place_html(open(os.path.join(src, cfg["html"][0]), encoding="utf-8").read(), imgs)
    if job == "cases":   # the plain intro above the first <h1> becomes the intro-note (Ian, 2026-12-02)
        t = intro_note.fix(t)
        assert t.count('<p id="intro-note"><i>') == 1 and t.count("getElementById('intro-note')") == 1
    open(os.path.join(out, cfg["html"][1]), "w", encoding="utf-8").write(t)
    place_word(os.path.join(src, cfg["docx"][0]), imgs, pngs, os.path.join(out, cfg["docx"][1]))
    for s, name, *_ in imgs:
        shutil.copy(pngs[s], os.path.join(out, name))
    for f in temps + [os.path.join(out, "_aaa.png")]:
        if os.path.exists(f):
            os.remove(f)
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
