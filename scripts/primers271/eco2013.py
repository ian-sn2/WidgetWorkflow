#!/usr/bin/env python3
"""ECO2013 Spring '27 (271) primer, Full edition: every graph becomes an sd-graph widget.

    python scripts/primers271/eco2013.py SRC_FULL.html OUT_FULL.html

The page carries the course's sixteen original PNGs. Thirteen are diagrams and
become thirteen widgets (the cases one image prints side by side become
scenario buttons or steps); the three photographs (08 the street scene, 12 the
beer and cigarettes, 13 the SUV) stay exactly as they are. Each widget keeps
its original <img> tag inside a <noscript>. The engine is embedded once in the
head (the one head addition allowed).

Round 2 (Ian's review): every widget redrawn against its original image. Numbers come from the page or from
that artwork only (CLAUDE.md rule 3): the opportunity-cost frontier (15/30/45
tacos, 280/250/150 wings), the surplus figures ($30, $20, $15, $10; 300, 450)
and the minimum wage ($30, $20, $15, $10; 200, 300, 400 hours) print theirs,
with the artwork's own working as `calcs`; everything else stays symbolic.

The build applies FIXES (mechanical prose fixes, each asserted to match exactly
as often as stated) and then asserts that deleting the engine and each widget
block (restoring the <img> tags kept in its <noscript>) gives back the source
with FIXES applied, byte for byte.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import embed_engine  # noqa: E402
from curve_shapes import cross  # noqa: E402

IMG = "https://smokinnotes.s3.us-east-1.amazonaws.com/public/eco2013-261-exam1-primer-%s-"

# Mechanical prose fixes (round 2): (old, new, expected count).
FIXES = [
    # A stray connective: "Rather," contrasts with nothing before it.
    ("<strong>rational and self-interested</strong>. Rather, an economic actor makes rational decisions",
     "<strong>rational and self-interested</strong>. An economic actor makes rational decisions", 1),
]

# ---------------------------------------------------------------- shared shapes
AX = {"xmax": 110, "ymax": 110}
D1 = [[4, 96], [92, 8]]          # p = 100 - q
S1 = [[8, 8], [100, 100]]        # p = q
E1 = cross(D1, S1)
assert E1 == [50.0, 50.0], E1


def d_line(shift):
    """Demand p = 100 - (q - shift), clipped to the plot (q 4..106, p 8..104)."""
    lo_q = max(4, shift - 4)
    hi_q = min(106, 92 + shift)
    return [[lo_q, round(100 + shift - lo_q, 2)], [hi_q, round(100 + shift - hi_q, 2)]]


def s_line(shift):
    """Supply p = q + shift (shift < 0 moves it right), clipped to the plot."""
    lo_q = max(4, 8 - shift)
    hi_q = min(106, 104 - shift)
    return [[lo_q, round(lo_q + shift, 2)], [hi_q, round(hi_q + shift, 2)]]


def on_line(pts, q):
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    return y1 + (y2 - y1) * (q - x1) / (x2 - x1)


def curve(cid, label, pts, **kw):
    c = {"id": cid, "label": label, "pts": pts}
    c.update(kw)
    return c


def pt(q, p, **kw):
    d = {"q": q, "p": p}
    d.update(kw)
    return d


NOAX = {"guides": False, "showP": False, "showQ": False}

# ---------------------------------------------------------------- W1 PPF points (original 01)
# Good 1 across, Good 2 up; A at 400 of Good 2, B at 200 of Good 1 (the
# artwork's own ticks). D on the line, C inside, E beyond, where the artwork
# puts them (read off its pixels: D ~ (93, 214), C ~ (48, 102), E ~ (200, 390)).
PPF_A = [[0, 400], [200, 0]]
assert on_line(PPF_A, 93) == 214
w1 = {
    "title": "Points On, Inside and Beyond the Frontier",
    "lede": "Step through the five kinds of point a frontier separates.",
    "axes": {"x": "Good 1", "y": "Good 2", "xmax": 232, "ymax": 464},
    "curves": [curve("PPF", "", PPF_A)],
    "points": [
        pt(0, 400, label="A", dx=10, dy=-6, guides=False, showQ=False),
        pt(200, 0, label="B", dx=9, dy=-9, guides=False, showP=False, dot=False),   # a dot here would sit on its own "200"
        pt(93, 214, label="D", at=1, dx=12, dy=4, **NOAX),
        pt(48, 102, label="C", at=2, dx=12, dy=4, **NOAX),
        pt(200, 390, label="E", at=3, dx=12, dy=4, **NOAX),
    ],
    "steps": [
        "Point A is specializing in Good 2 and Point B is specializing in Good 1: all of the nation's resources go into one good.",
        "Point D lies on the frontier, so it is feasible and production-efficient: no resource is left idle.",
        "Point C lies inside the frontier. It is feasible, but production-inefficient, because some resources are idle or misused.",
        "Point E lies beyond the frontier. It is unattainable with the nation's current resources and technology.",
    ],
}

# ---------------------------------------------------------------- W2 concave PPF (original 02)
# The artwork's readings: A (15, 280), B (30, 250), C (45, 150); the curve
# meets the wing axis a little above 280 and the taco axis a little past 45
# (both unlabelled). Spline through those, concave.
WINGS = [[0, 288], [15, 280], [30, 250], [45, 150], [53, 0]]
slopes = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(WINGS, WINGS[1:])]
assert all(s1 > s2 for s1, s2 in zip(slopes, slopes[1:])), slopes   # bowed out
assert 280 - 250 == 30 and 250 - 150 == 100
w2 = {
    "title": "Increasing Opportunity Costs",
    "lede": "Two equal 15-taco steps along a bowed-out frontier.",
    "axes": {"x": "Tacos", "y": "Chicken Wings", "xmax": 62, "ymax": 300},
    "curves": [curve("PPF", "", WINGS, curved=True)],
    "points": [
        pt(15, 280, label="A", dx=8, dy=-8),
        pt(53, 0, **NOAX),
        pt(30, 250, label="B", at=1, dx=8, dy=-8),
        pt(45, 150, label="C", at=2, dx=10, dy=-6),
    ],
    # the artwork's staircase: red across, blue down; each arrow starts clear of
    # the dot it leaves and stops ~4px short of the dot it reaches
    "moves": [
        {"from": [17, 287], "to": [30.6, 287], "at": 1, "offset": 0},
        {"from": [30.6, 287], "to": [30.6, 257.5], "at": 1, "offset": 0, "color": "navy"},
        {"from": [31.5, 253.5], "to": [45.6, 253.5], "at": 2, "offset": 0},
        {"from": [45.6, 253.5], "to": [45.6, 157], "at": 2, "offset": 0, "color": "navy"},
    ],
    "steps": [
        "At Point A the economy makes 15 tacos and 280 chicken wings.",
        "Making 15 more tacos, 30 in all, costs 30 wings: production falls from 280 to 250 at Point B.",
        "The next 15 tacos cost 100 wings, from 250 down to 150 at Point C. The same gain in tacos now costs over three times as much.",
    ],
}

# ---------------------------------------------------------------- W3 PPF growth (original 03)
PPF1 = [[0, 50], [50, 0]]


def growth(label, ppf2, arrow, step1):
    cs = [curve("PPF1", "", PPF1),
          curve("PPF2", "", ppf2, color="red", at=1, shiftArrow=False, **{"from": "PPF1"})]
    dots = [pt(0, 50, **NOAX), pt(50, 0, **NOAX),
            pt(ppf2[0][0], ppf2[0][1], color="red", at=1, **NOAX),
            pt(ppf2[1][0], ppf2[1][1], color="red", at=1, **NOAX)]
    return {"label": label, "curves": cs, "points": dots, "moves": [arrow],
            "steps": ["The nation starts on its current frontier, drawn in black.", step1]}


w3 = {
    "title": "Economic Growth Shifts the Frontier",
    "lede": "Pick where the growth happens, then step through it.",
    "axes": {"x": "Burritos", "y": "Pizza", "xmax": 120, "ymax": 110},
    "scenarios": {
        "both": growth("Increased Resources or Productivity for Both Pizza and Burritos",
                       [[0, 95], [95, 0]], {"from": [28, 28], "to": [42, 42], "at": 1, "offset": 0},
                       "Growth in both industries pushes the whole frontier outward. Its slope is unchanged, so the trade-off between the goods stays the same."),
        "burr": growth("Increased Resources or Productivity for Burritos but not Pizza",
                       [[0, 50], [100, 0]], {"from": [44, 12], "to": [68, 12], "at": 1, "offset": 0},
                       "Only the burrito intercept moves out. The new frontier is flatter, so a burrito now costs less pizza than it did."),
        "pizza": growth("Increased Resources or Productivity for Pizza but not Burritos",
                        [[0, 100], [50, 0]], {"from": [12, 45], "to": [12, 69], "at": 1, "offset": 0},
                        "Only the pizza intercept moves up. The new frontier is steeper, so a pizza now costs fewer burritos than it did."),
    },
}
# every arrow stands clear of both lines (by at least 5 units)
assert 28 + 28 > 50 + 5 and 42 + 42 < 95 - 5            # both: q + p on PPF1 = 50, on PPF2 = 95
assert 44 > (50 - 12) + 5 and 68 < 2 * (50 - 12) - 5    # burritos: at p = 12 the lines sit at q = 38 and 76
assert 45 > (50 - 12) + 5 and 69 < 100 - 2 * 12 - 5     # pizza: at q = 12 the lines sit at p = 38 and 76

# ---------------------------------------------------------------- W4 equilibrium (original 04)
w4 = {
    "title": "Where Supply Meets Demand",
    "lede": "Build the market one curve at a time.",
    "axes": AX,
    "curves": [curve("D", "D", D1, ldx=6, ldy=-8),
               curve("S", "S", S1, at=1, ldx=-20, ldy=-10)],
    "points": [pt(E1[0], E1[1], pl="P*", ql="Q*", label="Equilibrium", at=2, dx=12, dy=4)],
    "steps": [
        "Demand slopes down: the lower the price, the more buyers want.",
        "Supply slopes up: the higher the price, the more sellers offer.",
        "Only at P* do the two plans match. Buyers take exactly the Q* units sellers bring, so nothing is left over and no one is turned away.",
    ],
}

# ---------------------------------------------------------------- W5 four shifts (original 05)
P1 = pt(E1[0], E1[1], pl="P₁", ql="Q₁")


def single(label, which, shift, arrowP, text):
    if which == "D":
        new = d_line(shift)
        cs = [curve("S1", "S₁", S1), curve("D1", "D₁", D1),
              curve("D2", "D₂", new, color="red", at=1, arrowP=arrowP, **{"from": "D1"})]
        e2 = cross(new, S1)
        start = "The market starts where D₁ crosses S₁, at price P₁ and quantity Q₁."
    else:
        new = s_line(shift)
        cs = [curve("D1", "D₁", D1), curve("S1", "S₁", S1),
              curve("S2", "S₂", new, color="red", at=1, arrowP=arrowP, **{"from": "S1"})]
        e2 = cross(D1, new)
        start = "The market starts where D₁ crosses S₁, at price P₁ and quantity Q₁."
    lo, hi = sorted([new[0][1], new[1][1]])
    assert lo <= arrowP <= hi, (label, arrowP, new)
    return {"label": label, "curves": cs,
            "points": [dict(P1), pt(e2[0], e2[1], pl="P₂", ql="Q₂", color="red", at=2)],
            "steps": [start] + text}


w5 = {
    "title": "The Four Single Shifts",
    "lede": "Pick a shift, then step through what it does to price and quantity.",
    "axes": AX,
    "scenarios": {
        "dR": single("Demand Shifts Right", "D", 24, 80, [
            "Demand rises, so the curve moves right to D₂. There is a shortage at the original price P₁.",
            "The shortage pushes the price up until the market settles again. Price increases to P₂ and quantity increases to Q₂."]),
        "dL": single("Demand Shifts Left", "D", -24, 65, [
            "Demand falls, so the curve moves left to D₂. There is a surplus at the original price P₁.",
            "The surplus pushes the price down until the market settles again. Price decreases to P₂ and quantity decreases to Q₂."]),
        "sR": single("Supply Shifts Right", "S", -24, 20, [
            "Supply rises, so the curve moves right to S₂. There is a surplus at the original price P₁.",
            "The surplus pushes the price down until the market settles again. Price decreases to P₂ while quantity increases to Q₂."]),
        "sL": single("Supply Shifts Left", "S", 24, 80, [
            "Supply falls, so the curve moves left to S₂. There is a shortage at the original price P₁.",
            "The shortage pushes the price up until the market settles again. Price increases to P₂ while quantity decreases to Q₂."]),
    },
}

# ---------------------------------------------------------------- W6 double shifts (original 06)
P1M = pt(E1[0], E1[1], pl="P₁", ql="Q₁", marker="1")


def double(label, dshift, sshift, aD, aS, last):
    dn, sn = d_line(dshift), s_line(sshift)
    e2 = cross(dn, sn)
    for c, a in ((dn, aD), (sn, aS)):
        lo, hi = sorted([c[0][1], c[1][1]])
        assert lo <= a <= hi, (label, a, c)
    return {"label": label,
            "curves": [curve("D1", "D₁", D1, ldx=0, ldy=0), curve("S1", "S₁", S1, ldx=12, ldy=0),
                       curve("D2", "D₂", dn, color="red", at=1, arrowP=aD, **{"from": "D1"}),
                       curve("S2", "S₂", sn, color="red", at=2, arrowP=aS, **{"from": "S1"})],
            "points": [dict(P1M), pt(e2[0], e2[1], pl="P₂", ql="Q₂", marker="2", color="red", at=3)],
            "steps": ["Both versions start at Point 1, where D₁ crosses S₁.",
                      "Demand shifts right to D₂." + (" Here the move is small." if dshift < sshift else " Here the move is large."),
                      "Supply shifts left to S₂." + (" Here the move is large." if dshift < sshift else " Here the move is small."),
                      last]}


w6 = {
    "title": "Demand Rises While Supply Falls",
    "lede": "The same two shifts, drawn with each one as the larger.",
    "axes": AX,
    "scenarios": {
        "bigS": double("Large Supply Shift", 16, 40, 88, 88,
                       "At Point 2 the price is higher and the quantity is lower. The big supply cut outweighs the small rise in demand."),
        "bigD": double("Large Demand Shift", 40, 16, 88, 88,
                       "At Point 2 the price is higher again, but this time the quantity is higher too. The big rise in demand wins."),
    },
}

# ---------------------------------------------------------------- W7 surplus at, above, below (original 07)
# Demand from $30 to 900 units, supply from the origin: they cross at $15 and
# 450; at $20 buyers take 300 (sellers' cost there is $10), and at $10 sellers
# offer 300 (buyers' value there is $20). All from the artwork.
SD = [[0, 30], [900, 0]]
SS = [[0, 0], [870, 29]]
assert cross(SD, SS) == [450.0, 15.0]
assert on_line(SD, 300) == 20 and abs(on_line(SS, 300) - 10) < 1e-9
SDS = [curve("D", "Demand", SD, ldx=0, ldy=-8), curve("S", "Supply", SS, ldx=-30, ldy=-12)]
SAX = {"x": "Q", "y": "P", "xmax": 960, "ymax": 33, "money": True}
TOP = pt(0, 30, dot=False, guides=False, showQ=False)
DWL7 = [[300, 20], [300, 10], [450, 15]]

w7 = {
    "title": "Total Surplus at, above and below Equilibrium",
    "lede": "Pick a price and watch what happens to the surplus.",
    "axes": SAX,
    "scenarios": {
        "eq": {"label": "Equilibrium (P = $15)", "curves": SDS,
               "points": [pt(450, 15), dict(TOP, at=1)],
               "areas": [{"pts": [[0, 15], [0, 30], [450, 15]], "label": "CS", "color": "teal", "at": 1},
                         {"pts": [[0, 15], [0, 0], [450, 15]], "label": "PS", "color": "orange", "at": 2}],
               "calcs": [{"text": "CS = ½ (450) ($30 – $15) = $3,375", "at": 1},
                         {"text": "PS = ½ (450) ($15 – $0) = $3,375", "at": 2},
                         {"text": "TS = CS + PS = $3,375 + $3,375 = $6,750", "at": 2}],
               "steps": ["The market clears at $15, with 450 units bought and sold.",
                         "Consumer surplus is the triangle between demand and the $15 price, from $30 down to $15 across 450 units.",
                         "Producer surplus fills the triangle below $15. No other price gives a larger total than these two together."]},
        "above": {"label": "Price Greater Than Equilibrium (P = $20)", "curves": SDS,
                  "points": [pt(450, 15, guides="q", showP=False), pt(300, 20, at=1),
                             pt(300, 10, guides="p", showQ=False, at=1, hiAt=3), dict(TOP, at=2)],
                  "areas": [{"pts": [[0, 20], [0, 30], [300, 20]], "label": "CS", "color": "teal", "at": 2},
                            {"pts": [[0, 0], [0, 20], [300, 20], [300, 10]], "label": "PS", "color": "orange", "at": 2},
                            {"pts": DWL7, "label": "DWL", "color": "red", "at": 3}],
                  "calcs": [{"text": "CS = ½ (300) ($30 – $20) = $1,500", "at": 2},
                            {"text": "PS = ½ (300) ($10) + (300) ($20 – $10) = $4,500", "at": 2},
                            {"text": "TS = CS + PS = $1,500 + $4,500 = $6,000", "at": 2},
                            {"text": "DWL = ½ (450 – 300) ($20 – $10) = $750", "at": 3}],
                  "steps": ["Left alone, this market would clear at $15 and 450 units. Now the price is held at $20 instead.",
                            "At $20 buyers take only 300 units, so only 300 are sold, though sellers would make the 300th for as little as $10.",
                            "Buyers keep a smaller triangle; sellers gain on price but sell fewer units. Total surplus falls from $6,750 to $6,000.",
                            "The $750 lost is the deadweight loss: units between 300 and 450 worth more to buyers than they cost to make, never traded."]},
        "below": {"label": "Price Less Than Equilibrium (P = $10)", "curves": SDS,
                  "points": [pt(450, 15, guides="q", showP=False), pt(300, 10, at=1),
                             pt(300, 20, guides="p", showQ=False, at=1, hiAt=3), dict(TOP, at=2)],
                  "areas": [{"pts": [[0, 10], [0, 30], [300, 20], [300, 10]], "label": "CS", "color": "teal", "at": 2},
                            {"pts": [[0, 0], [0, 10], [300, 10]], "label": "PS", "color": "orange", "at": 2},
                            {"pts": DWL7, "label": "DWL", "color": "red", "at": 3}],
                  "calcs": [{"text": "CS = ½ (300) ($30 – $20) + (300) ($20 – $10) = $4,500", "at": 2},
                            {"text": "PS = ½ (300) ($10) = $1,500", "at": 2},
                            {"text": "TS = CS + PS = $4,500 + $1,500 = $6,000", "at": 2},
                            {"text": "DWL = ½ (450 – 300) ($20 – $10) = $750", "at": 3}],
                  "steps": ["Left alone, this market would clear at $15 and 450 units. Now the price is held at $10 instead.",
                            "At $10 sellers offer only 300 units, so only 300 are sold, though buyers value the 300th at $20.",
                            "Buyers gain on price but fewer of them are served; sellers keep a small triangle. Total surplus falls to $6,000.",
                            "The same $750 wedge is lost. A price pushed either way from equilibrium shrinks total surplus."]},
    },
}

# ---------------------------------------------------------------- W8 textbook price ceiling (original 09)
TD = [[350, 160], [750, 0]]     # p = 160 - 0.4(q - 350): 100 at 500, 75 at 562.5
TS = [[0, 0], [800, 160]]       # p = 0.2q: 100 at 500, 75 at 375
assert cross(TD, TS) == [500.0, 100.0]
assert abs(on_line(TD, 562.5) - 75) < 1e-9 and abs(on_line(TS, 375) - 75) < 1e-9
assert 562.5 - 375 == 187.5
w8 = {
    "title": "A Price Ceiling in the Textbook Market",
    "lede": "The market clears at $100 and 500 copies. Then the ceiling arrives.",
    "axes": {"x": "Q", "y": "P", "xmax": 820, "ymax": 160, "money": True, "xticks": [], "yticks": []},
    "curves": [curve("D", "D", TD, ldx=6, ldy=-8), curve("S", "S", TS, ldx=-20, ldy=-10)],
    "hlines": [{"p": 75, "tag": "PRICE CEILING", "at": 1, "control": True}],
    "points": [pt(500, 100, until=1),
               pt(500, 100, at=1, **NOAX),     # 500 hands the axis to 375 and 562.5
               pt(375, 75, guides="q", at=1),
               pt(562.5, 75, guides="q", at=1)],
    "braces": [{"p": 75, "q1": 375, "q2": 562.5, "label": "Shortage\n(187.5\nunits)", "below": "in", "at": 2}],
    "steps": ["Left alone, the curves cross at $100, where buyers and sellers both want 500 copies.",
              "At the $75 ceiling the two plans split apart: buyers reach for 562.5 copies while sellers cut back to 375.",
              "Only 375 copies change hands, the smaller of the two amounts. The 187.5 copies buyers want and cannot get are the shortage."],
}

# ---------------------------------------------------------------- W9 review (original 11)
# the artwork runs both lines out of the axes, so the shaded areas close on them
D0, S0 = [[0, 100], [100, 0]], [[0, 0], [100, 100]]
FLD = [curve("D", "Demand", D0, ldx=0, ldy=-8), curve("S", "Supply", S0, ldx=-34, ldy=-10)]
WEDGE = [[25, 75], [25, 25], [50, 50]]
w9 = {
    "title": "Comparing Surpluses",
    "lede": "Switch between the three markets to compare their areas.",
    "axes": AX,
    "scenarios": {
        "free": {"label": "Competitive Market (P = P*)", "curves": FLD,
                 "areas": [{"pts": [[0, 50], [0, 100], [50, 50]], "label": "CS", "color": "teal"},
                           {"pts": [[0, 50], [0, 0], [50, 50]], "label": "PS", "color": "orange"}],
                 "points": [pt(50, 50, pl="P*", guides="p", showQ=False)],
                 "caption": "With no control, every unit that someone values above its cost gets made, so there is no wedge of lost surplus to shade."},
        "flr": {"label": "Price Floor (P > P*)", "curves": FLD,

                "areas": [{"pts": [[0, 75], [0, 100], [25, 75]], "label": "CS", "color": "teal"},
                          {"pts": [[0, 0], [0, 75], [25, 75], [25, 25]], "label": "PS", "color": "orange"},
                          {"pts": WEDGE, "label": "DWL", "color": "red"}],
                "points": [pt(25, 75, pl="P_{Floor}", guides=False, showQ=False)],
                "caption": "Consumer surplus is cut to a sliver at the top, while producers gain the strip that used to belong to buyers but lose the wedge."},
        "cap": {"label": "Price Ceiling (P < P*)", "curves": FLD,

                "areas": [{"pts": [[0, 25], [0, 100], [25, 75], [25, 25]], "label": "CS", "color": "teal"},
                          {"pts": [[0, 25], [0, 0], [25, 25]], "label": "PS", "color": "orange"},
                          {"pts": WEDGE, "label": "DWL", "color": "red"}],
                "points": [pt(25, 25, pl="P_{Ceiling}", guides=False, showQ=False)],
                "caption": "Now the picture flips: producers keep only the bottom sliver, buyers pick up the strip below P*, and the same wedge is lost."},
    },
}

# ---------------------------------------------------------------- W10 minimum wage (original 10)
LDm = [[0, 30], [560, 2]]        # p = 30 - q/20: 15 at 300, 20 at 200; stops short of the axis, as drawn
LSm = [[0, 0], [520, 26]]        # p = q/20: 15 at 300, 10 at 200, 20 at 400
assert cross(LDm, LSm) == [300.0, 15.0]
assert on_line(LDm, 200) == 20 and on_line(LSm, 200) == 10 and on_line(LSm, 400) == 20
w10 = {
    "title": "The Labor Market Before and After a Minimum Wage",
    "lede": "Employers buy labor and workers sell it.",
    "axes": {"x": "Labor (Hours)", "y": "Wage ($/hour)", "xmax": 640, "ymax": 33, "money": True},
    "curves": [curve("D", "Labor\nDemand", LDm, ldx=0, ldy=-12), curve("S", "Labor\nSupply", LSm, ldx=-44, ldy=-18)],
    "hlines": [{"p": 20, "label": "$20", "tag": "Min. Wage", "tagdy": 14, "at": 2, "control": True}],
    "points": [pt(300, 15, until=2),
               pt(300, 15, guides="q", showP=False, at=2),
               dict(TOP, at=1),
               pt(200, 20, guides="q", showP=False, at=2),
               pt(400, 20, guides="q", showP=False, at=2),
               pt(200, 10, guides="p", showQ=False, at=3, hiAt=3)],
    "areas": [{"pts": [[0, 15], [0, 30], [300, 15]], "label": "CS", "color": "teal", "at": 1, "until": 2},
              {"pts": [[0, 15], [0, 0], [300, 15]], "label": "PS", "color": "orange", "at": 1, "until": 2},
              {"pts": [[0, 20], [0, 30], [200, 20]], "label": "CS", "color": "teal", "at": 3},
              {"pts": [[0, 0], [0, 20], [200, 20], [200, 10]], "label": "PS", "color": "orange", "at": 3},
              {"pts": [[200, 20], [200, 10], [300, 15]], "label": "DWL", "color": "red", "at": 3}],
    "braces": [{"p": 20, "q1": 200, "q2": 400, "label": "Unemployment", "at": 2}],
    "calcs": [{"text": "CS = ½ x (300) x ($30 – $15) = $2,250", "at": 1, "until": 2},
              {"text": "PS = ½ x (300) x ($15 – $0) = $2,250", "at": 1, "until": 2},
              {"text": "TS = CS + PS = $2,250 + $2,250 = $4,500", "at": 1, "until": 2},
              {"text": "DWL = $0", "at": 1, "until": 2},
              {"text": "CS = ½ x (200) x ($30 – $20) = $1,000", "at": 3},
              {"text": "PS = ½ x (200)($10) + (200)($20 – $10) = $3,000", "at": 3},
              {"text": "TS = CS + PS = $1,000 + $3,000 = $4,000", "at": 3},
              {"text": "DWL = ½ x (300 – 200) x ($20 – $10) = $500", "at": 3}],
    "steps": ["With no minimum wage, the wage settles at $15 an hour and 300 hours are worked.",
              "Employers' surplus (CS) and employees' surplus (PS) are each $2,250, for a total of $4,500 and no deadweight loss.",
              "At a $20 minimum, firms want only 200 hours while workers offer 400. The 200-hour gap is unemployment.",
              "Employers' surplus falls to $1,000 and employees' rises to $3,000. Total surplus drops to $4,000; the $500 wedge is lost."],
}

# ---------------------------------------------------------------- W11 exporter / importer (original 14)
DS = [curve("D", "D", D0, ldx=6, ldy=-8), curve("S", "S", S0, ldx=-20, ldy=-10)]   # out of the axes, so the areas close on them
QD_ = {"guides": "q", "showP": False}

w11 = {
    "title": "Exporting and Importing Nations",
    "lede": "Pick where the world price sits against the home price.",
    "axes": AX,
    "scenarios": {
        "exp": {"label": "World Price Above P* (Exporter)", "curves": DS,
                "hlines": [{"p": 75, "label": "P_{W}", "tag": "World Price", "tagdy": 14, "color": "ink", "at": 1}],  # black in the artwork
                "points": [pt(50, 50, pl="P*", guides="p", showQ=False),
                           dict(QD_, q=25, p=75, ql="Q_{D}", at=1), dict(QD_, q=75, p=75, ql="Q_{S}", at=1)],
                "braces": [{"p": 75, "q1": 25, "q2": 75, "label": "Exports", "at": 1}],
                "steps": ["Closed to trade, the market clears at the home price P*.",
                          "The world price is above P*, so home sellers supply more than home buyers want. The extra is exported."]},
        "imp": {"label": "World Price Below P* (Importer)", "curves": DS,
                "hlines": [{"p": 25, "label": "P_{W}", "tag": "World Price", "at": 1}],
                "points": [pt(50, 50, pl="P*", guides="p", showQ=False),
                           dict(QD_, q=25, p=25, ql="Q_{S}", at=1), dict(QD_, q=75, p=25, ql="Q_{D}", at=1)],
                "braces": [{"p": 25, "q1": 25, "q2": 75, "label": "Imports", "below": "in", "at": 1}],
                "steps": ["Closed to trade, the market clears at the home price P*.",
                          "The world price is below P*, so buyers want more while home sellers make less. Imports fill the gap."]},
    },
}

# ---------------------------------------------------------------- W12 exporter's surplus (original 15)
w12 = {
    "title": "No Trade and With Trade",
    "lede": "Open the border of a nation whose home price is below the world price.",
    "axes": AX,
    "curves": DS,
    "hlines": [{"p": 75, "label": "P_{W}", "tag": "World Price", "tagdy": 14, "at": 1}],
    "points": [pt(50, 50, pl="P*", guides="p", showQ=False),
               pt(50, 50, ql="Q_{D} = Q_{S}", guides="q", showP=False, dot=False, until=1),
               dict(QD_, q=25, p=75, ql="Q_{D}", at=1), dict(QD_, q=75, p=75, ql="Q_{S}", at=1)],
    "areas": [{"pts": [[0, 50], [0, 100], [50, 50]], "label": "CS", "color": "teal", "until": 1},
              {"pts": [[0, 50], [0, 0], [50, 50]], "label": "PS", "color": "orange", "until": 1},
              {"pts": [[0, 75], [0, 100], [25, 75]], "label": "CS", "color": "teal", "at": 2},
              {"pts": [[0, 75], [0, 0], [75, 75]], "label": "PS", "color": "orange", "lp": [48, 64], "at": 2}],
    "braces": [{"p": 75, "q1": 25, "q2": 75, "label": "Exports", "at": 1}],
    "steps": ["With no trade, the market clears at P*, and the surplus splits between buyers and sellers.",
              "Open to trade, the price rises to the world price: home sellers supply more while home buyers cut back. The difference is sold abroad.",
              "Buyers' surplus shrinks to the small triangle and sellers' surplus grows by more, so total surplus rises."],
}

# ---------------------------------------------------------------- W13 tariff (original 16)
PW, PT = 25, 35
w13 = {
    "title": "A Tariff on an Imported Good",
    "lede": "Start from free trade, then add the tariff.",
    "axes": AX,
    "curves": [curve("D", "D", D0, ldx=0, ldy=16), DS[1]],     # D's name clear of the World Price tag
    "hlines": [{"p": PW, "label": "P_{W}", "tag": "World Price", "tagdy": 14, "color": "ink"},
               {"p": PT, "tag": "World Price + Tariff", "tagdy": -8, "showP": False, "at": 1}],
    "points": [pt(50, 50, pl="P*", guides="p", showQ=False),
               dict(QD_, q=PW, p=PW, ql="Q_{S}", until=1), dict(QD_, q=100 - PW, p=PW, ql="Q_{D}", until=1),
               dict(QD_, q=PT, p=PT, ql="Q_{S}", at=1), dict(QD_, q=100 - PT, p=PT, ql="Q_{D}", at=1)],
    "areas": [{"pts": [[0, PW], [0, 100], [100 - PW, PW]], "label": "CS", "color": "teal", "until": 1},
              {"pts": [[0, PW], [0, 0], [PW, PW]], "label": "PS", "color": "orange", "until": 1},
              {"pts": [[0, PT], [0, 100], [100 - PT, PT]], "label": "CS", "color": "teal", "at": 2},
              {"pts": [[0, PT], [0, 0], [PT, PT]], "label": "PS", "color": "orange", "lp": [12.12, 18.85], "at": 2},
              {"pts": [[PT, PW], [100 - PT, PW], [100 - PT, PT], [PT, PT]], "label": "", "color": "navy", "opacity": 0.4, "at": 3},
              {"pts": [[PW, PW], [PT, PT], [PT, PW]], "label": "", "color": "red", "opacity": 0.4, "at": 3},
              {"pts": [[100 - PT, PT], [100 - PW, PW], [100 - PT, PW]], "label": "", "color": "red", "opacity": 0.4, "at": 3}],
    "braces": [{"p": PW, "q1": PW, "q2": 100 - PW, "label": "Imports", "below": "axis", "until": 1},
               {"p": PT, "q1": PT, "q2": 100 - PT, "label": "Imports", "below": "axis", "at": 2}],
    "steps": ["Under free trade the price is the world price, and imports fill the gap between what buyers want and what home firms make.",
              "The tariff lifts the price buyers pay. Home firms make more and buyers take less.",
              "Imports shrink to the gap between the new quantities. Consumer surplus falls by a large strip, and producer surplus grows by a thinner one.",
              "The navy rectangle is tariff revenue. The two red triangles are the deadweight loss: surplus that no one receives."],
}

# ---------------------------------------------------------------- the page map
MAP = [("01", w1), ("02", w2), ("03", w3), ("04", w4), ("05", w5), ("06", w6), ("07", w7),
       ("09", w8), ("10", w10), ("11", w9), ("14", w11), ("15", w12), ("16", w13)]
PHOTOS = ("08", "12", "13")

KEEP = "<!-- KEEP: no-script fallback for this widget -->"


def widget(cfg, original):
    """The widget, with the original tag(s) in a <noscript>. Each tag carries a
    KEEP comment so check_file does not count the fallback as an unconverted
    graph; the proof in build() strips the comments again."""
    body = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
    kept = original.replace("<img ", KEEP + "<img ")
    return ('<div class="sdg"><script type="application/json">' + body + "</script>"
            "<noscript>" + kept + "</noscript></div>")


def apply_fixes(text):
    for old, new, n in FIXES:
        assert text.count(old) == n, "FIX matched %d times, expected %d: %r" % (text.count(old), n, old[:60])
        text = text.replace(old, new)
    return text


def build(src):
    out, cuts = src, []
    for num, cfg in MAP:
        assert out.count('<img src="' + IMG % num) == 1, num
        a = out.index('<img src="' + IMG % num)
        b = out.index("/>", a) + 2
        span = out[a:b]
        assert span.count("<") == 1, num
        block = widget(cfg, span)
        out = out[:a] + block + out[b:]
        cuts.append((block, span))
    for ph in PHOTOS:
        assert out.count(IMG % ph) == 1, ph
    assert out.count('<img src="' + IMG[:-3]) == len(PHOTOS) + len(MAP)  # 16, all accounted for
    out = apply_fixes(out)
    engine = embed_engine.blocks()
    assert out.count("</head>") == 1
    out = out.replace("</head>", engine + "</head>", 1)

    # proof: undo the figures and get the source with FIXES applied, byte for byte
    back = out.replace(engine + "</head>", "</head>", 1)
    for block, span in cuts:
        assert back.count(block) == 1
        back = back.replace(block, span, 1)
    assert KEEP not in back
    assert back == apply_fixes(src), "the build changed something besides the figures and FIXES"
    assert out.replace(engine, "", 1).count('<div class="sdg">') == len(MAP)
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    out = build(src)
    pathlib.Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(sys.argv[2]).write_text(out, encoding="utf-8")
    print("wrote %s: %d widgets, source (with %d fix) restored byte for byte" % (sys.argv[2], len(MAP), len(FIXES)))


if __name__ == "__main__":
    main()
