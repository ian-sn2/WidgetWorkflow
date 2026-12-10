"""BSC2011 Spring '27 (271) primer, FULL edition: figures (2026-12-10).

    python scripts/primers271/bsc2011.py SRC_FULL.html OUT_FULL.html

1. Intro to Plants, the plant-characteristics tree (the new figure in BSC2011/images/, its SVG the reference for the
   layout) grows branch by branch: chloroplasts from primary endosymbiosis at the root, then glaucophytes, red algae,
   chlorophyll b and starch with the chlorophytes, branched apical growth with the charophytes, and the protected
   embryo on the land-plant branch. Each trait appears on the branch where it evolved, and the clade it defines is
   tinted while it is the subject. "Branched, apical growth" sits where the new figure puts it (the branch shared by
   charophytes and land plants), which README asks the course to confirm.
2. Intro to Plants, the land-plants tree keeps the original figure's eleven tips, topology, clade pills (land plants,
   vascular plants, euphyllophytes, gymnosperms, angiosperms) and side braces (bryophytes, monilophytes, seed plants),
   and grows clade by clade with the trait that defines each marked where the page says it evolved: protected embryo,
   vascular tissue, megaphylls, seeds with woody secondary growth, and flowers.
3. The alternation-of-generations image becomes an animated cycle laid out as the original (haploid half on top in
   blue, diploid half below in orange, meiosis on the left, fertilization on the right, mitosis on three arcs): meiosis
   in the sporangium, spores, gametophytes, gametangia (antheridium and archegonium), fertilization, the embryo fed through
   placental transfer cells, the sporophyte, and last the trend toward a dominant sporophyte.
4. The angiosperm seed-formation image becomes a stepped sequence inside one upright ovule, following the original's
   five panels and their own numbers (megaspore mother cell; meiosis, 4 nuclei, 3 degenerate; three rounds of mitosis
   to 8 nuclei; the nuclei align: egg, synergids, central cell with 2 nuclei, antipodal cells, micropyle,
   integuments), then two steps the page's next list leads into: double fertilization and the seed with its triploid
   endosperm and a coat from the two integuments.

Each figure follows its original image (labels, order, layout); each original stays in its figure's <noscript>.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bsc_common import Page, film, build_main  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def js(name):
    return open(os.path.join(HERE, name), encoding="utf-8").read()


def tree_scene(data):
    return "  var TREE = " + json.dumps(data) + ";\n" + js("bsc2011_tree.js")


# ---------------------------------------------------------------------------------------------------------------
# 1. The plant-characteristics tree, in the new figure's own coordinates (its PNG is 2100 x 980)
# ---------------------------------------------------------------------------------------------------------------
P_SEGS = [  # x1, y1, x2, y2, step, from, to (fractions of that step)
    (20, 214, 462, 214, 0, 0, .45),
    (462, 214, 462, 33, 1, 0, .25), (462, 214, 462, 396, 1, 0, .25), (462, 33, 1705, 33, 1, .2, .7), (462, 396, 782, 396, 1, .2, .6),
    (782, 396, 782, 233, 2, 0, .25), (782, 396, 782, 563, 2, 0, .25), (782, 233, 1705, 233, 2, .2, .7), (782, 563, 1102, 563, 2, .2, .6),
    (1102, 563, 1102, 433, 3, .25, .45), (1102, 563, 1102, 692, 3, .25, .45), (1102, 433, 1705, 433, 3, .4, .8), (1102, 692, 1422, 692, 3, .4, .75),
    (1422, 692, 1422, 632, 4, .25, .45), (1422, 692, 1422, 832, 4, .25, .45), (1422, 632, 1705, 632, 4, .4, .8), (1422, 832, 1540, 832, 4, .4, .7),
    (1540, 832, 1705, 832, 5, 0, .3),
]
P_TIPS = [("Glaucophytes", "", 1705, 33, 1, .6), ("Red algae", "", 1705, 233, 2, .6),
          ("Chlorophytes", "(green algae)", 1705, 433, 3, .7), ("Charophytes", "(green algae)", 1705, 632, 4, .7),
          ("Land plants", "(embryophytes)", 1705, 832, 5, .6)]
P_MARKS = [  # x, y, label, label x, label y (figure units), step, from, number
    (242, 214, "Chloroplasts\n(primary\nendosymbiosis)", 242, 331, 0, .3, 1),
    (942, 563, "Chlorophyll b;\nstarch stored\nin chloroplasts", 942, 679, 3, 0, 2),
    (1262, 692, "Branched,\napical growth", 1262, 787, 4, 0, 3),
    (1562, 832, "Protected\nembryo", 1562, 927, 5, .3, 4),
]
P_ZONES = [(230, 8, 2092, 975, 0), (925, 405, 2092, 975, 3), (1245, 600, 2092, 975, 4), (1545, 800, 2092, 975, 5)]
NX = {20: 8, 462: 60, 782: 102, 1102: 144, 1422: 186, 1705: 224, 1540: 200, 242: 34, 942: 123, 1262: 165, 1562: 205}
NY = {214: 80, 33: 24, 396: 136, 233: 84, 563: 189, 433: 144, 692: 234, 632: 204, 832: 264}


def plant_tree_data():
    s, ox, oy = .335, 6, 12
    X = lambda x: round(ox + x * s, 1)
    Y = lambda y: round(oy + y * s, 1)
    tip_gap = 10
    wide = {
        "segs": [[X(a), Y(b), X(c), Y(d), st, f, t] for a, b, c, d, st, f, t in P_SEGS],
        "tips": [[n, sub, X(x) + tip_gap, Y(y), st, a] for n, sub, x, y, st, a in P_TIPS],
        "marks": [[X(x), Y(y), lab, X(lx), Y(ly), st, a, n] for x, y, lab, lx, ly, st, a, n in P_MARKS],
        "zones": [[X(a), Y(b), X(c), Y(d), st] for a, b, c, d, st in P_ZONES],
        "labels": [["Common ancestor", X(23), Y(142), 0, 0, 13, "#5b6474", "left", 700]],
    }
    narrow = {
        "segs": [[NX[a], NY[b], NX[c], NY[d], st, f, t] for a, b, c, d, st, f, t in P_SEGS],
        "tips": [[n, sub, 232, NY[y], st, a] for n, sub, x, y, st, a in P_TIPS],
        "marks": [[NX[x], NY[y], lab, 0, 0, st, a, n] for x, y, lab, lx, ly, st, a, n in P_MARKS],
        "zones": [[26, 8, 354, 298, 0], [116, 128, 354, 298, 3], [158, 186, 354, 298, 4], [196, 246, 354, 298, 5]],
        "key": [10, 318, 20],
    }
    return {"wide": wide, "narrow": narrow}


PLANT_STEPS = [
    ("endo", "Primary endosymbiosis", 2.8,
     "The tree starts with the trait that defines every plant: chloroplasts gained by primary endosymbiosis. All the "
     "lineages that branch from here inherit them."),
    ("glau", "Glaucophytes", 2.6,
     "Glaucophytes split off first. They keep the ancestral chloroplasts but none of the traits marked further along "
     "the tree."),
    ("red", "Red algae", 2.6,
     "Red algae branch off next. Like glaucophytes, they sit before the chlorophyll b mark, so they never gained it."),
    ("chlb", "Chlorophyll b", 3.2,
     "Chlorophyll b and starch stored inside chloroplasts evolve on the branch leading to the green plants. The "
     "chlorophytes, one group of green algae, split off here."),
    ("apic", "Branched, apical growth", 3.2,
     "Branched, apical growth is shared by charophytes and land plants, which makes charophytes the land plants' "
     "closest relatives among the algae."),
    ("emb", "Protected embryo", 3.0,
     "Only land plants protect the embryo, hence the name embryophytes. Read left to right: each lineage keeps every "
     "trait marked before it branched off."),
]


def plant_tree(img):
    return film("bt-ptree", "Plant Characteristics: Where Each Trait Evolved",
                "Phylogenetic tree built one branch at a time: glaucophytes, red algae, chlorophytes, charophytes and land "
                "plants, with chloroplasts from primary endosymbiosis, chlorophyll b and stored starch, branched apical "
                "growth, and a protected embryo marked where each evolved.",
                PLANT_STEPS, tree_scene(plant_tree_data()), img, wide=(720, 342), narrow=(360, 400))


# ---------------------------------------------------------------------------------------------------------------
# 2. The land-plants tree
# ---------------------------------------------------------------------------------------------------------------
# The original figure's own topology, tip order, clade names and side braces. Each node: (name, x, children) or a tip
# (name, step, from, to). Edges carry the step (and fraction window) they grow in.
LAND_TIPS = ["Liverworts", "Mosses", "Hornworts", "Lycophytes", "Horsetails", "Ferns", "Cycads", "Ginkgos",
             "Gnetophytes", "Conifers", "Flowering plants"]
LAND_TREE = ("R", [("Liverworts", 1, 0, .3),
                   ("A", (1, 0, .2), [("Mosses", 1, .3, .55),
                                      ("B", (1, .3, .5), [("Hornworts", 1, .55, .8),
                                                          ("C", (2, 0, .25), [("Lycophytes", 2, .35, .65),
                                                                              ("D", (3, 0, .25), [
                                                                                  ("E", (3, .3, .45), [("Horsetails", 3, .45, .7), ("Ferns", 3, .5, .75)]),
                                                                                  ("F", (4, 0, .25), [
                                                                                      ("G", (4, .3, .42), [("Cycads", 4, .38, .58),
                                                                                                           ("H", (4, .45, .57), [("Ginkgos", 4, .52, .7),
                                                                                                                                 ("I", (4, .6, .7), [("Gnetophytes", 4, .68, .85), ("Conifers", 4, .7, .88)])])]),
                                                                                      ("Flowering plants", 5, 0, .4)])])])])])])
LAND_NODE_X = {"wide": dict(R=80, A=115, B=150, C=185, D=220, F=260, E=330, G=320, H=370, I=425, tip=480, root=10),
               "narrow": dict(R=28, A=46, B=64, C=82, D=100, F=118, E=160, G=150, H=172, I=196, tip=214, root=6)}


def land_layout(kind, y0, dy):
    X = LAND_NODE_X[kind]
    ys = {n: y0 + i * dy for i, n in enumerate(LAND_TIPS)}
    segs, pos = [], {}

    def walk(node):
        if len(node) == 4:                                    # a tip
            pos[node[0]] = (X["tip"], ys[node[0]]); return ys[node[0]]
        name, kids = node[0], node[-1]
        y = sum(walk(k) for k in kids) / len(kids); pos[name] = (X[name], y); return y
    walk(LAND_TREE)

    def edges(node):
        if len(node) == 4: return
        px, py = pos[node[0]]
        for k in node[-1]:
            st, a, b = (k[1], k[2], k[3]) if len(k) == 4 else k[1]
            kx, ky = pos[k[0]]
            m = a + (b - a) * .35
            segs.append([px, py, px, ky, st, a, m])           # the parent's vertical grows toward the new child
            segs.append([px, ky, kx, ky, st, m, b])
            edges(k)
    edges(LAND_TREE)
    rx, ry = pos["R"]
    segs.insert(0, [X["root"], ry, rx, ry, 0, 0, .4])
    return segs, pos, ys


def land_tree_data():
    # --- wide ---
    segs, P, Y = land_layout("wide", 26, 34)
    mid = lambda a, b: round((P[a][0] + P[b][0]) / 2, 1)
    red = "#c62828"
    wide = {
        "segs": segs,
        "tips": [[n, "", 482, Y[n], st, a] for n, st, a in [
            ("Liverworts", 1, .15), ("Mosses", 1, .45), ("Hornworts", 1, .7), ("Lycophytes", 2, .55), ("Horsetails", 3, .6),
            ("Ferns", 3, .65), ("Cycads", 4, .5), ("Ginkgos", 4, .62), ("Gnetophytes", 4, .78), ("Conifers", 4, .8),
            ("Flowering plants", 5, .3)]],
        # x, y, label, label x, label y, step, from, number, leader
        "marks": [[45, P["R"][1], "Protected\nembryo", 45, P["R"][1] + 32, 0, .35, 1, 0],
                  [mid("B", "C"), P["C"][1], "Vascular\ntissue", 106, 218, 2, .1, 2, 1],
                  [mid("C", "D"), P["D"][1], "Megaphylls\n(true leaves)", 136, 280, 3, .1, 3, 1],
                  [mid("D", "F"), P["F"][1], "Seeds; woody\nsecondary growth", 158, 340, 4, .1, 4, 1],
                  [330, Y["Flowering plants"], "Flowers, fruits, double fertilization", 300, 388, 5, .3, 5, 2]],
        "zones": [[2, 6, 714, 396, 0], [2, 6, 714, 112, 1], [P["C"][0] - 12, 112, 714, 396, 2], [P["D"][0] - 12, 146, 714, 396, 3],
                  [P["F"][0] - 12, 214, 714, 396, 4], [272, 350, 714, 396, 5]],
        "tipSize": 15,
        "pills": [["LAND PLANTS", 8, 10, 0, .3, "#1a9a55"], ["VASCULAR PLANTS", P["C"][0] - 10, 111, 2, .05, "#d32f2f"],
                  ["EUPHYLLOPHYTES", P["D"][0] - 10, 145, 3, .05, "#6a1bd2"], ["GYMNOSPERMS", P["G"][0] - 10, 213, 4, .3, "#0d47a1"],
                  ["ANGIOSPERMS", 350, 350, 5, .3, "#d64545"]],
        "braces": [[620, Y["Liverworts"] - 12, Y["Hornworts"] + 12, "Bryophytes", 1, .8, "#d81b8c"],
                   [620, Y["Horsetails"] - 12, Y["Ferns"] + 12, "Monilophytes", 3, .75, "#0d1b5e"],
                   [620, Y["Cycads"] - 12, Y["Flowering plants"] + 12, "Seed plants", 5, .45, "#0288d1"]],
    }
    # --- narrow ---
    segs, P, Y = land_layout("narrow", 34, 26)
    nmid = lambda a, b: round((P[a][0] + P[b][0]) / 2, 1)
    narrow = {
        "segs": segs,
        "tips": [[n, "", 222, Y[n], st, a] for n, st, a in [
            ("Liverworts", 1, .15), ("Mosses", 1, .45), ("Hornworts", 1, .7), ("Lycophytes", 2, .55), ("Horsetails", 3, .6),
            ("Ferns", 3, .65), ("Cycads", 4, .5), ("Ginkgos", 4, .62), ("Gnetophytes", 4, .78), ("Conifers", 4, .8),
            ("Flowering plants", 5, .3)]],
        "marks": [[17, P["R"][1], "Protected embryo", 0, 0, 0, .35, 1, 0], [nmid("B", "C"), P["C"][1], "Vascular tissue", 0, 0, 2, .1, 2, 0],
                  [nmid("C", "D"), P["D"][1], "Megaphylls (true leaves)", 0, 0, 3, .1, 3, 0],
                  [nmid("D", "F"), P["F"][1], "Seeds; woody secondary growth", 0, 0, 4, .1, 4, 0],
                  [150, Y["Flowering plants"], "Flowers, fruits, double fertilization", 0, 0, 5, .3, 5, 0]],
        "zones": [[2, 4, 356, 312, 0], [2, 4, 356, 98, 1], [P["C"][0] - 6, 98, 356, 312, 2], [P["D"][0] - 6, 124, 356, 312, 3],
                  [P["F"][0] - 6, 176, 356, 312, 4], [124, 284, 356, 312, 5]],
        "pills": [["LAND PLANTS", 4, 10, 0, .3, "#1a9a55"], ["VASCULAR PLANTS", P["C"][0] - 4, 99, 2, .05, "#d32f2f"],
                  ["EUPHYLLOPHYTES", P["D"][0] - 4, 125, 3, .05, "#6a1bd2"], ["GYMNOSPERMS", P["D"][0] + 5, 177, 4, .3, "#0d47a1"],
                  ["ANGIOSPERMS", 124, 309, 5, .3, "#d64545"]],
        "tipSize": 14,
        "key": [10, 330, 20],
    }
    return {"wide": wide, "narrow": narrow}


LAND_STEPS = [
    ("emb", "Embryophytes", 2.6,
     "Every land plant shares a protected embryo, the trait behind the name embryophytes. It sits at the base of this "
     "tree, so every branch inherits it."),
    ("bry", "Bryophytes", 3.4,
     "Liverworts, mosses and hornworts branch off one after another. Together they are the bryophytes: no vascular "
     "tissue, and the gametophyte is the dominant stage."),
    ("vas", "Vascular tissue", 3.0,
     "Xylem and phloem evolve on the next branch, defining the vascular plants. Lycophytes split off here, with small "
     "microphylls rather than true leaves."),
    ("meg", "Megaphylls", 3.2,
     "True leaves, megaphylls, define the euphyllophytes. Horsetails and ferns, the monilophytes, branch off before "
     "seeds evolve."),
    ("seed", "Seeds", 3.8,
     "Seeds and woody secondary growth define the seed plants. Cycads, ginkgos, gnetophytes and conifers make up the "
     "gymnosperms, whose seeds are left naked."),
    ("flo", "Flowers", 3.0,
     "Flowers, fruits and double fertilization, the three Fs, appear only on the branch to the flowering plants, the "
     "angiosperms. Every lineage keeps each trait marked before it."),
]


def land_tree(img):
    return film("bt-ltree", "Land Plants: Each Lineage and the Trait That Defines It",
                "Phylogenetic tree of land plants built one branch at a time: liverworts, mosses, hornworts, "
                "lycophytes, horsetails, ferns, cycads, ginkgos, gnetophytes, conifers and flowering plants, with a "
                "protected embryo, vascular tissue, megaphylls, seeds and flowers marked where each evolved.",
                LAND_STEPS, tree_scene(land_tree_data()), img, wide=(720, 400), narrow=(360, 424))


# ---------------------------------------------------------------------------------------------------------------
# 3. Alternation of generations
# ---------------------------------------------------------------------------------------------------------------
CYCLE_STEPS = [
    ("two", "Two generations", 2.6,
     "The cycle has two multicellular forms: a diploid sporophyte in the lower half and haploid gametophytes in the "
     "upper half. Only meiosis and fertilization cross the line between them."),
    ("mei", "Meiosis", 3.0,
     "Cells in the sporangium undergo meiosis. The spores released are haploid, so the cycle crosses into the "
     "gametophyte half here."),
    ("gam", "Gametophytes", 2.4,
     "Each spore germinates and divides by mitosis into a multicellular gametophyte. No fertilization is needed to "
     "start this generation."),
    ("gmt", "Gametes", 2.8,
     "Gametophytes make gametes by mitosis, not meiosis, inside gametangia: sperm in the antheridium and an egg in "
     "the archegonium."),
    ("fer", "Fertilization", 3.4,
     "A sperm swims to the egg and fuses with it. The zygote is diploid, so fertilization carries the cycle back "
     "across into the sporophyte half."),
    ("emb", "Embryo and sporophyte", 3.0,
     "The zygote divides by mitosis into an embryo that stays in the gametophyte's tissue, fed through placental "
     "transfer cells, and grows into a new sporophyte."),
    ("dom", "Which generation dominates", 4.4,
     "Bryophytes keep a large gametophyte with a small, dependent sporophyte. In later lineages the balance flips "
     "and the sporophyte is the plant you see."),
]


def cycle(img):
    return film("bt-cyc", "Alternation of Generations",
                "Animated life cycle: a diploid sporophyte makes haploid spores by meiosis in its sporangium; spores "
                "grow into gametophytes that make sperm and egg by mitosis; fertilization gives a diploid zygote that "
                "grows into the next sporophyte.",
                CYCLE_STEPS, js("bsc2011_cycle.js"), img, wide=(720, 410), narrow=(360, 420))


# ---------------------------------------------------------------------------------------------------------------
# 4. Angiosperm seed formation
# ---------------------------------------------------------------------------------------------------------------
SEED_STEPS = [
    ("mmc", "Megaspore mother cell", 2.4,
     "Inside the ovule, wrapped in two integuments that leave a small opening, the micropyle, a single megaspore "
     "mother cell is ready to divide."),
    ("mei", "Meiosis", 3.6,
     "Meiosis produces 4 nuclei, and 3 of them degenerate. The one survivor is the haploid megaspore that builds the "
     "female gametophyte."),
    ("mit", "Three rounds of mitosis", 4.6,
     "Three rounds of mitosis without cytokinesis turn one nucleus into 8, all sharing a single cell that grows to "
     "fill the ovule."),
    ("align", "The nuclei align", 3.4,
     "The nuclei align in set positions: the egg and synergids at the micropyle end, antipodal cells at the far end, "
     "and a central cell holding 2 nuclei."),
    ("fert", "Double fertilization", 4.2,
     "A pollen tube enters through the micropyle with two sperm. One fuses with the egg to make a diploid zygote; the "
     "other joins the central cell's nuclei, making a triploid one."),
    ("seed", "The seed", 3.4,
     "The zygote grows into the embryo, the triploid nucleus builds the endosperm that will feed it, and the two "
     "integuments harden into the seed coat."),
]


def seed(img):
    return film("bt-seed", "How an Angiosperm Seed Forms",
                "Stepped animation inside an ovule: a megaspore mother cell undergoes meiosis and three of its four "
                "nuclei degenerate; three rounds of mitosis give eight nuclei, which align as the egg, synergids, "
                "central cell and antipodal cells; double fertilization follows, and the seed forms.",
                SEED_STEPS, js("bsc2011_seed.js"), img, wide=(720, 382), narrow=(360, 420))


# Ian, round 2 (2026-12-10): grammar and spelling only, never content. Each must match exactly once.
FIXES = [
    ("These include a curticle, stomata", "These include a cuticle, stomata", 1),
    ("An <strong>meristem</strong> is the growing area", "A <strong>meristem</strong> is the growing area", 1),
    ("the production of secondary metabolutes.", "the production of secondary metabolites.", 1),
]


def build(src):
    p = Page(src)
    p.replace_img("bsc2011-271-primer-01-plantcharacteristicstree.png", plant_tree)
    p.replace_img("BSC2011-252b-Overview-02-LandPlantsPhylogeneticTree.PNG", land_tree)
    p.replace_img("BSC2011-252b-Overview-03-AlternationGenerationsLifeCycle.PNG", cycle)
    p.replace_img("BSC2011-252b-Overview-04-AngiospermSeedFormation.PNG", seed)
    p.fix(FIXES)
    return p


if __name__ == "__main__":
    build_main(build)
