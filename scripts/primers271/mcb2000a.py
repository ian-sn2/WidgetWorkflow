"""MCB2000-A primer (Spring '27, 271), FULL edition: figures (2026-12-10).

    python scripts/primers271/mcb2000a.py SRC_FULL.html OUT_FULL.html

1  The bacterial growth curve (replaces the page's one image): the four phases drawn one at a time beside a flask of
   the culture, with a step that marks generation time on the log phase.
2  The Gram stain (added from the prose, after the list of differential stains): the four reagents on a
   Gram-positive and a Gram-negative cell, ending at the colours the page's table gives (blue/purple, pink/red).
3  Where the ATP comes from (added from the prose, after the paragraph comparing the three stages): glycolysis's 4
   made and 2 spent, the Krebs cycle's 2, and oxidative phosphorylation's 34, drawn as ATP counters so the size of
   the last share is seen rather than read. Every count is one the page states.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcb_common import apply, block, growth_block, gram_block, svg, text, INK   # noqa: E402

GOLD, GOLD_D = "#f2b62e", "#8a5a12"


def coin(x, y, s, delay=0.0, spent=False, r=10):
    st = f' style="transition-delay:{delay:.2f}s"' if delay else ""
    fill = "#e3e6eb" if spent else GOLD
    stroke = "#9aa2ae" if spent else GOLD_D
    g = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
         + text(x, y + 2.3, "ATP", 6.3, 900, "#6b7383" if spent else "#5a3a06"))
    return f'<g data-s="{s}" class="pop"{st}>{g}</g>'


def atp_svg(L):
    o = []
    if L == "w":
        W, Hh = 760, 300
        cols = [(120, "Glycolysis"), (330, "Krebs cycle"), (590, ["Oxidative", "phosphorylation"])]
        base = 250
        # glycolysis: 2 spent, 4 made
        o.append(text(120, 34, "Glycolysis", 15, 900, INK))
        o.append(f'<g data-s="0">' + text(120, 72, "spent", 11.5, 800, "#c0262d") + text(120, 128, "made", 11.5, 800, "#2f7a3c") + "</g>")
        for i in range(2):
            o.append(coin(108 + 24 * i, 90, 0, .1 * i, spent=True))
        for i in range(4):
            o.append(coin(84 + 24 * i, 146, 0, .4 + .1 * i))
        o.append(f'<g data-s="0" class="pop" style="transition-delay:.9s">' + text(120, 196, "net: 2 ATP", 15, 900, INK) + "</g>")
        o.append(f'<g data-s="0">' + text(120, 220, "+ 2 NADH", 12.5, 800, "#2a6fb0") + "</g>")
        o.append(text(330, 34, "Krebs cycle", 15, 900, INK))
        for i in range(2):
            o.append(coin(318 + 24 * i, 146, 1, .2 + .15 * i))
        o.append(f'<g data-s="1" class="pop" style="transition-delay:.6s">' + text(330, 196, "about 2 ATP", 15, 900, INK) + "</g>")
        o.append(f'<g data-s="1">' + text(330, 220, "+ NADH and FADH₂", 12.5, 800, "#2a6fb0") + "</g>")
        o.append(text(590, 26, ["Oxidative phosphorylation"], 15, 900, INK))
        for i in range(34):
            r_, c_ = divmod(i, 7)
            o.append(coin(518 + 24 * c_, 66 + 24 * r_, 2, .5 + .035 * i))
        o.append(f'<g data-s="2" class="pop" style="transition-delay:1.8s">' + text(590, 216, "about 34 ATP", 15, 900, INK) + "</g>")
        # the electron carriers handed on to oxidative phosphorylation
        o.append(f'<g data-s="2" class="ar"><path class="dr" pathLength="1" d="M150 252 C 300 282, 420 282, 560 238" fill="none" '
                 f'stroke="#2a6fb0" stroke-width="3" stroke-dasharray="1 1"/><g class="hd"><path d="M566 233 L552 236 L560 246 Z" fill="#2a6fb0"/></g></g>')
        o.append(f'<g data-s="2">' + text(330, 292, "electrons carried by NADH and FADH₂", 12, 800, "#2a6fb0") + "</g>")
        return svg(W, Hh, "".join(o), "P-w", "ATP made per glucose in aerobic respiration: about 2 in glycolysis, about 2 in the Krebs cycle and about 34 in oxidative phosphorylation")
    W, Hh = 300, 344
    o.append(text(12, 24, "Glycolysis", 13.5, 900, INK, "start"))
    o.append(f'<g data-s="0">' + text(12, 50, "spent", 11, 800, "#c0262d", "start") + text(12, 80, "made", 11, 800, "#2f7a3c", "start") + "</g>")
    for i in range(2):
        o.append(coin(66 + 22 * i, 46, 0, .1 * i, spent=True))
    for i in range(4):
        o.append(coin(66 + 22 * i, 76, 0, .4 + .1 * i))
    o.append(f'<g data-s="0" class="pop" style="transition-delay:.9s">' + text(288, 52, "net: 2 ATP", 13, 900, INK, "end")
             + text(288, 78, "+ 2 NADH", 11.5, 800, "#2a6fb0", "end") + "</g>")
    o.append(text(12, 124, "Krebs cycle", 13.5, 900, INK, "start"))
    for i in range(2):
        o.append(coin(66 + 22 * i, 150, 1, .2 + .15 * i))
    o.append(f'<g data-s="1" class="pop" style="transition-delay:.6s">' + text(288, 148, "about 2 ATP", 13, 900, INK, "end")
             + text(288, 170, "+ NADH, FADH₂", 11.5, 800, "#2a6fb0", "end") + "</g>")
    o.append(text(12, 206, "Oxidative phosphorylation", 13.5, 900, INK, "start"))
    for i in range(34):
        r_, c_ = divmod(i, 9)
        o.append(coin(26 + 22 * c_, 232 + 22 * r_, 2, .5 + .035 * i))
    o.append(f'<g data-s="2" class="pop" style="transition-delay:1.8s">' + text(288, 332, "about 34 ATP", 13, 900, INK, "end") + "</g>")
    o.append(f'<g data-s="2">' + text(222, 232, ["from NADH", "and FADH₂"], 11, 800, "#2a6fb0", "start") + "</g>")
    return svg(W, Hh, "".join(o), "P-t", "ATP made per glucose in aerobic respiration: about 2 in glycolysis, about 2 in the Krebs cycle and about 34 in oxidative phosphorylation")


ATP_STEPS = [
    ("Glycolysis", "Glycolysis has to spend 2 ATP to get going, and it makes 4, so each glucose nets 2 ATP, plus 2 NADH."),
    ("Krebs cycle", "The Krebs cycle adds about 2 more ATP per glucose. Most of what it yields is stored instead as NADH and FADH<sub>2</sub>."),
    ("Oxidative phosphorylation", "Oxidative phosphorylation cashes in the electrons on NADH and FADH<sub>2</sub> for about 34 ATP, which dwarfs the other two stages."),
]


def atp_block():
    return block("mcbatp", "Where the ATP Comes From",
                 [{"name": "", "wide": atp_svg("w"), "tall": atp_svg("t"), "steps": ATP_STEPS}], maxw=880)


FIXES = [
    ("<strong>Bacterial growth</strong> is as an increase in the number", "<strong>Bacterial growth</strong> is an increase in the number", 1),
    ("to double in size—is best calculated</li>", "to double in size—is best calculated.</li>", 1),
]


def build(src, out):
    t = open(src, encoding="utf-8").read()
    edits = [
        ("img", "MCB2000-252b-Overview-01-BacterialGrowthCurve.PNG",
         lambda img: growth_block("mcbgrow", img, "Log of number of cells")),
        ("after", "Structural stains</strong> are used to identify and highlight the structures of a bacterial cell. Examples include capsule, endospore, and flagellar stains.</li>\n</ul>",
         gram_block("mcbgram", "Alcohol")),
        ("after", "Therefore, the majority of ATP production during aerobic metabolism occurs in oxidative phosphorylation.</p>",
         atp_block()),
    ]
    res = apply(t, edits, FIXES)
    open(out, "w", encoding="utf-8").write(res)
    print("wrote", out, len(edits), "figures")


if __name__ == "__main__":
    build(*sys.argv[1:3])
