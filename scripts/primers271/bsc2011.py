"""BSC2011 Spring '27 (271) primer, FULL edition: figures (2026-12-10).

    python scripts/primers271/bsc2011.py SRC_FULL.html OUT_FULL.html

1. Intro to Plants, the plant-characteristics tree (the new figure in BSC2011/images/, its SVG the reference for the
   layout) grows branch by branch: chloroplasts from primary endosymbiosis at the root, then glaucophytes, red algae,
   chlorophyll b and starch with the chlorophytes, branched apical growth with the charophytes, and the protected
   embryo on the land-plant branch. Each trait appears on the branch where it evolved, and the clade it defines is
   tinted while it is the subject. "Branched, apical growth" sits where the new figure puts it (the branch shared by
   charophytes and land plants), which README asks the course to confirm.
2. Intro to Plants, the land-plants tree is rebuilt the same way from the page's own groups and traits (the table under
   Intro to Vascular Plants and the prose around it): embryophytes, bryophytes, vascular tissue and lycophytes,
   megaphylls and monilophytes, seeds (with woody secondary growth) and gymnosperms, flowers and angiosperms.
3. The alternation-of-generations image becomes an animated cycle: haploid half and diploid half, meiosis in the
   sporangium, spores, gametophytes, gametangia (antheridium and archegonium), fertilization, the embryo fed through
   placental transfer cells, the sporophyte, and last the trend toward a dominant sporophyte.
4. The angiosperm seed-formation image becomes a stepped sequence inside the ovule: the megaspore, its nucleus dividing
   by mitosis until the nuclei sit at the two poles, polar nuclei moving to the centre, cell walls forming (egg,
   synergids, central cell, antipodal cells, micropyle: the labels the original figure carries), then the pollen tube,
   double fertilization and the seed with its triploid endosperm and two-integument coat.

The smokinnotes.com originals (images 2-4) could not be fetched from this container (the site answers automated
requests with a challenge), so those three are drawn from their alt text and the page's prose; each original stays in
its figure's <noscript>.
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
def land_tree_data():
    wide = {
        "segs": [
            [20, 105, 120, 105, 0, 0, .4],
            [120, 105, 120, 40, 1, 0, .25], [120, 105, 120, 171, 1, 0, .25], [120, 40, 520, 40, 1, .2, .65], [120, 171, 220, 171, 1, .2, .55],
            [220, 171, 220, 110, 2, .25, .45], [220, 171, 220, 232, 2, .25, .45], [220, 110, 520, 110, 2, .4, .8], [220, 232, 320, 232, 2, .4, .75],
            [320, 232, 320, 180, 3, .25, .45], [320, 232, 320, 285, 3, .25, .45], [320, 180, 520, 180, 3, .4, .8], [320, 285, 420, 285, 3, .4, .75],
            [420, 285, 420, 250, 4, .25, .45], [420, 285, 420, 320, 4, .25, .45], [420, 250, 520, 250, 4, .4, .8], [420, 320, 462, 320, 4, .4, .7],
            [462, 320, 520, 320, 5, 0, .3],
        ],
        "tips": [["Bryophytes", "(liverworts, hornworts,\nmosses)", 532, 40, 1, .6], ["Lycophytes", "(club mosses)", 532, 110, 2, .75],
                 ["Monilophytes", "(ferns and horsetails)", 532, 180, 3, .75], ["Gymnosperms", "(naked seeds)", 532, 250, 4, .75],
                 ["Angiosperms", "(flowering plants)", 532, 320, 5, .55]],
        "marks": [[70, 105, "Protected\nembryo", 70, 131, 0, .35, 1], [170, 171, "Vascular\ntissue", 170, 197, 2, 0, 2],
                  [270, 232, "Megaphylls\n(true leaves)", 270, 258, 3, 0, 3], [370, 285, "Seeds; woody\nsecondary growth", 352, 311, 4, 0, 4],
                  [490, 320, "Flowers, fruits,\ndouble fertilization", 452, 347, 5, .3, 5]],
        "zones": [[40, 16, 714, 366, 0], [150, 92, 714, 366, 2], [250, 162, 714, 366, 3], [332, 232, 714, 366, 4], [450, 302, 714, 366, 5]],
        "labels": [["Embryophytes", 70, 87, 0, .5, 12.5, "#003366", "center", 800], ["Vascular plants", 170, 155, 2, .2, 12.5, "#003366", "center", 800],
                   ["Euphyllophytes", 270, 216, 3, .2, 12.5, "#003366", "center", 800], ["Seed plants", 370, 269, 4, .2, 12.5, "#003366", "center", 800]],
    }
    narrow = {
        "segs": [
            [8, 84, 50, 84, 0, 0, .4],
            [50, 84, 50, 24, 1, 0, .25], [50, 84, 50, 144, 1, 0, .25], [50, 24, 214, 24, 1, .2, .65], [50, 144, 92, 144, 1, .2, .55],
            [92, 144, 92, 88, 2, .25, .45], [92, 144, 92, 200, 2, .25, .45], [92, 88, 214, 88, 2, .4, .8], [92, 200, 134, 200, 2, .4, .75],
            [134, 200, 134, 152, 3, .25, .45], [134, 200, 134, 248, 3, .25, .45], [134, 152, 214, 152, 3, .4, .8], [134, 248, 176, 248, 3, .4, .75],
            [176, 248, 176, 216, 4, .25, .45], [176, 248, 176, 280, 4, .25, .45], [176, 216, 214, 216, 4, .4, .8], [176, 280, 186, 280, 4, .4, .7],
            [186, 280, 214, 280, 5, 0, .3],
        ],
        "tips": [["Bryophytes", "(liverworts, hornworts,\nmosses)", 222, 24, 1, .6], ["Lycophytes", "(club mosses)", 222, 88, 2, .75],
                 ["Monilophytes", "(ferns, horsetails)", 222, 152, 3, .75], ["Gymnosperms", "(naked seeds)", 222, 216, 4, .75],
                 ["Angiosperms", "(flowering plants)", 222, 280, 5, .55]],
        "marks": [[29, 84, "Protected embryo: embryophytes", 0, 0, 0, .35, 1], [71, 144, "Vascular tissue: vascular plants", 0, 0, 2, 0, 2],
                  [113, 200, "Megaphylls: euphyllophytes", 0, 0, 3, 0, 3], [155, 248, "Seeds, woody growth: seed plants", 0, 0, 4, 0, 4],
                  [200, 280, "Flowers, fruits, double fertilization", 0, 0, 5, .3, 5]],
        "zones": [[16, 6, 354, 304, 0], [60, 70, 354, 304, 2], [102, 134, 354, 304, 3], [144, 198, 354, 304, 4], [188, 260, 354, 304, 5]],
        "key": [10, 322, 20],
    }
    return {"wide": wide, "narrow": narrow}


LAND_STEPS = [
    ("emb", "Embryophytes", 2.6,
     "Every land plant shares a protected embryo, the trait behind the name embryophytes. It sits at the base of this "
     "tree, so every branch inherits it."),
    ("bry", "Bryophytes", 2.6,
     "Bryophytes (liverworts, hornworts and mosses) branch off first. They never gained vascular tissue, and their "
     "gametophyte is the dominant stage."),
    ("vas", "Vascular tissue", 3.2,
     "Xylem and phloem evolve on the next branch, defining the vascular plants. Lycophytes split off here, with small "
     "microphylls rather than true leaves."),
    ("meg", "Megaphylls", 3.2,
     "True leaves, megaphylls, define the euphyllophytes. The monilophytes (ferns and horsetails) branch off before "
     "seeds evolve."),
    ("seed", "Seeds", 3.2,
     "Seeds and woody secondary growth define the seed plants. Gymnosperms branch off first, their seeds left naked."),
    ("flo", "Flowers", 3.0,
     "Flowers, fruits and double fertilization, the three Fs, appear only on the angiosperm branch. Each group keeps "
     "every trait to its left, as the table further on shows."),
]


def land_tree(img):
    return film("bt-ltree", "Land Plants: Each Lineage and the Trait That Defines It",
                "Phylogenetic tree of land plants built one branch at a time: bryophytes, lycophytes, monilophytes, "
                "gymnosperms and angiosperms, with a protected embryo, vascular tissue, megaphylls, seeds and flowers "
                "marked where each evolved.",
                LAND_STEPS, tree_scene(land_tree_data()), img, wide=(720, 372), narrow=(360, 424))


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
    ("mega", "Megaspore", 2.4,
     "Inside the ovule, wrapped in two integuments that leave a small opening, the micropyle, a single haploid "
     "megaspore will build the female gametophyte."),
    ("div", "Nuclear divisions", 4.4,
     "The megaspore's nucleus divides by mitosis again and again while the cell itself does not divide, until a "
     "cluster of haploid nuclei sits at each end of the growing cell."),
    ("pol", "Polar nuclei", 2.6,
     "One nucleus from each end moves to the middle. These are the polar nuclei, and they will share the large "
     "central cell."),
    ("wall", "Cell walls", 3.0,
     "Walls form around the other nuclei: the egg and its synergids at the micropyle end, the antipodal cells at "
     "the far end, and the central cell between them."),
    ("fert", "Double fertilization", 4.2,
     "A pollen tube enters through the micropyle with two sperm. One fuses with the egg to make a diploid zygote; "
     "the other joins the polar nuclei, making a triploid nucleus."),
    ("seed", "The seed", 3.4,
     "The zygote grows into the embryo, the triploid nucleus builds the endosperm that will feed it, and the two "
     "integuments harden into the seed coat."),
]


def seed(img):
    return film("bt-seed", "How an Angiosperm Seed Forms",
                "Stepped animation inside an ovule: a megaspore's nucleus divides by mitosis, polar nuclei move to the "
                "centre, walls form around the egg, synergids, central cell and antipodal cells, double fertilization "
                "follows, and the seed forms with embryo, triploid endosperm and seed coat.",
                SEED_STEPS, js("bsc2011_seed.js"), img, wide=(720, 360), narrow=(360, 420))


def build(src):
    p = Page(src)
    p.replace_img("bsc2011-271-primer-01-plantcharacteristicstree.png", plant_tree)
    p.replace_img("BSC2011-252b-Overview-02-LandPlantsPhylogeneticTree.PNG", land_tree)
    p.replace_img("BSC2011-252b-Overview-03-AlternationGenerationsLifeCycle.PNG", cycle)
    p.replace_img("BSC2011-252b-Overview-04-AngiospermSeedFormation.PNG", seed)
    return p


if __name__ == "__main__":
    build_main(build)
