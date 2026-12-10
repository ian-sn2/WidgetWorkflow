"""BSC2010 Spring '27 (271) primer, FULL edition: figures (2026-12-10).

    python scripts/primers271/bsc2010.py SRC_FULL.html OUT_FULL.html

1. Chapter 2, the sucrose hydrolysis image becomes a short film: sucrose, a water molecule moving in, the glycosidic
   bond breaking with the water split across it (H to glucose's oxygen, OH to fructose), the two sugars parting, and
   the same bond re-formed by condensation, which releases the water again. Exergonic/endergonic and
   catabolic/anabolic are the page's own words for the two directions.
2. Chapter 4, the plant/animal cell Venn diagram becomes a sort: the student places each structure the page names in
   Animal only, Both or Plant only, and is told why when a placement is wrong; "Show all" builds the finished Venn.
   Only structures the page itself assigns are used (it never places lysosomes, vacuoles or centrioles, so neither do
   we).
3. Chapter 5 (added from the prose): aerobic respiration as a film through the cell's two compartments, with the
   page's own yields (glycolysis 2 ATP and 2 NADH; citric acid cycle 2 ATP, 2 FADH2 and 6 NADH; 3 ATP per NADH and
   2 per FADH2), ending on fermentation when oxygen is missing. No total is shown, since the page gives none.

The original images are kept untouched in each figure's <noscript>.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bsc_common import Page, film, build_main, check_caption  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def js(name):
    return open(os.path.join(HERE, name), encoding="utf-8").read()


HYD_STEPS = [
    ("suc", "Sucrose", 3.0,
     "Sucrose is a disaccharide: a glucose ring and a fructose ring held together by one glycosidic linkage, a "
     "covalent bond through a shared oxygen atom."),
    ("wat", "Water arrives", 3.2,
     "A water molecule moves in beside the linkage. In hydrolysis the water is a reactant: the reaction uses it up."),
    ("cut", "The bond splits", 3.6,
     "The bond breaks and the water is split across it: one hydrogen joins the oxygen left on glucose, and the "
     "hydroxyl (OH) joins fructose."),
    ("two", "Two sugars", 3.0,
     "Two monosaccharides drift apart, each complete again. Breaking the bond releases energy, so hydrolysis is "
     "exergonic and catabolic."),
    ("con", "Condensation", 4.6,
     "Run backwards, the same bond forms by condensation: an OH and an H leave together as water. That takes energy, so "
     "condensation is endergonic and anabolic."),
]


def hydrolysis(img):
    return film("bh-hyd", "Hydrolysis of Sucrose",
                "Animation: a water molecule splits the glycosidic linkage of sucrose, leaving glucose and fructose, then "
                "the reverse condensation reaction re-forms the bond and releases water.",
                HYD_STEPS, js("bsc2010_hydrolysis.js"), img, wide=(720, 380), narrow=(360, 330))


def build(src):
    p = Page(src)
    p.replace_img("BSC2010-252b-Overview-01-sucrose-hydrolysis-reaction.png", hydrolysis)
    return p


if __name__ == "__main__":
    build_main(build)
