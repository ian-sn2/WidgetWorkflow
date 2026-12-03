"""Locate each printed label on the APK2100 Chapter 25 anatomy diagrams (2026-12-03).

Reads the OCR words (pytesseract image_to_data) and, for every label we know the diagram prints, unions the
boxes of the words that spell it. Writes label_boxes.json: {image file: {"size": [W, H], "labels": [[name,
x, y, w, h], ...]}} in image pixels, which chapter25.py turns into percentages.

    python scripts/apk2100/labels_ocr.py IMAGEDIR      (IMAGEDIR holds the six PNGs and ocr.json)

Where OCR mangled a word ("Bulb" for "Bulbourethral", "lans" for "Glans") the fuzzy match still finds it; where it
missed a line outright, FIX gives the box by hand, and the overlay render (--draw) is how each one was checked.
"""
import json, sys, os, difflib

LABELS = {
    "01-male": ["Sacrum bone", "Ureter", "Seminal vesicle", "Coccyx bone", "Ejaculatory duct", "Rectum",
                "Pelvic floor muscle", "Abdominal muscle", "Bladder", "Pubic symphysis", "Prostate",
                "Corpus cavernosum", "Corpus spongiosum", "Urethra", "Vas deferens", "Epididymis",
                "Testicle (Testis)", "Scrotum", "Anus", "Bulbourethral gland (Cowper's gland)", "Foreskin",
                "Penis glans", "Navicular fossa", "Urethral opening (Meatus)"],
    "02-testes": ["Vas (ductus) deferens", "Ligamentous remnant of processus vaginalis", "Head of epididymis",
                  "Efferent ductules", "Rete testis", "Body of epididymis", "Tail of epididymis",
                  "Straight tubule (tubuli recti)", "Seminiferous tubule", "Visceral layer", "Cavity",
                  "Parietal layer", "Tunica albuginea@1", "Tunica albuginea@2"],
    "03-penis": ["Glans Penis", "Shaft (body)", "Root", "Crura", "Bulb", "Corpora Cavernosa", "Corpus Spongiosum",
                 "Spongy Urethra"],
    "04-female": ["Fallopian tube", "Fundus of uterus", "Lumen (cavity) of uterus", "Broad ligament", "Fimbriae",
                  "Ovary", "Developing Follicles", "Cervix", "Cervical canal", "Vagina", "Uterus",
                  "(Wall of uterus)", "Endometrium", "Myometrium", "Perimetrium"],
    "05-ovarian": ["Cortex", "Medulla", "Mature Follicle", "Tunica Albuginea", "Corpus Luteum", "Ovulated Oocyte"],
    "vulva": ["Mons pubis", "Urethral opening", "Labia minora", "Labia majora", "Hood of clitoris", "Clitoris",
              "Fourchette", "Perineum", "Anus"],
}
# boxes OCR could not assemble, in image pixels, set from the overlay render
FIX = {
    ("01-male", "Bulbourethral gland (Cowper's gland)"): [1354, 1258, 345, 92],
    ("01-male", "Epididymis"): [954, 1196, 202, 54],
    ("03-penis", "Glans Penis"): [2, 0, 156, 24],
    ("03-penis", "Shaft (body)"): [626, 210, 124, 98],
}

def key(f):
    for k in LABELS:
        if k.split("-")[0] in f.split("part1-")[-1][:2] or (k == "vulva" and "vulva" in f):
            if k == "vulva" or f.split("part1-")[-1].startswith(k.split("-")[0]):
                return k

def sim(a, b):
    a, b = a.lower().strip("()'"), b.lower().strip("()'")
    return difflib.SequenceMatcher(None, a, b).ratio()

def locate(words, name, used):
    toks = name.split("@")[0].split()
    nth = 1  # a repeated name: the used set skips the copy already claimed
    starts = sorted([w for w in words if id(w) not in used and sim(w[0], toks[0]) > .7], key=lambda w: (-difflib.SequenceMatcher(None, w[0], toks[0]).ratio(), w[2], w[1]))
    best = None
    for s in starts:
        got, last = [s], s
        for t in toks[1:]:
            h = last[4]
            cand = [w for w in words if w is not last and w not in got and id(w) not in used and sim(w[0], t) > .7
                    and -h < w[2] - last[2] < 2.6 * h and -12 * h < w[1] - last[1] < 14 * h]
            if not cand: break
            nxt = min(cand, key=lambda w: abs(w[2] - last[2]) * 3 + abs(w[1] - (last[1] + last[3])))
            got.append(nxt); last = nxt
        if len(got) == len(toks):
            nth -= 1
            if nth == 0: best = got; break
    if not best: return None
    for w in best: used.add(id(w))
    x0 = min(w[1] for w in best); y0 = min(w[2] for w in best)
    x1 = max(w[1] + w[3] for w in best); y1 = max(w[2] + w[4] for w in best)
    return [x0, y0, x1 - x0, y1 - y0]

def main(d, draw=False):
    ocr = json.load(open(os.path.join(d, "ocr.json"))); out = {}
    for f, v in ocr.items():
        k = key(f); used = set(); labs = []
        for name in LABELS[k]:
            box = FIX.get((k, name)) or locate(v["words"], name, used)
            assert box, (k, name)
            labs.append([name.split("@")[0], *box])
        out[f] = {"key": k, "size": v["size"], "labels": labs}
        print(k, len(labs), "labels")
        if draw:
            from PIL import Image, ImageDraw
            im = Image.open(os.path.join(d, f)).convert("RGB"); dr = ImageDraw.Draw(im)
            for n, x, y, w, h in labs: dr.rectangle([x - 4, y - 4, x + w + 4, y + h + 4], outline=(255, 0, 0), width=4)
            im.thumbnail((1400, 1400)); im.save(os.path.join(d, "chk-" + k + ".png"))
    json.dump(out, open(os.path.join(d, "label_boxes.json"), "w"), indent=1)

if __name__ == "__main__":
    main(sys.argv[1], "--draw" in sys.argv)
