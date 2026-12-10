#!/usr/bin/env python3
"""ECO2013 Spring '27 (271) primer, Full edition: every graph becomes an sd-graph widget.

    python scripts/primers271/eco2013.py SRC_FULL.html OUT_FULL.html

Twenty-seven diagrams become twelve widgets (cases of one lesson that sit back to
back share a widget, with scenario buttons or steps); the three photographs (the
skyline, the beer and cigarettes, the car) stay exactly as they are. Each widget
keeps its original <img> tag(s) inside a <noscript>. The engine is embedded once
in the head (the one head addition allowed).

The page states no numbers for any figure except the textbook price ceiling
($100, 500, $75, 562.5, 375, 187.5), so every other figure is drawn symbolically
(P1/Q1, P*, Q*) on the engine's 110 x 110 convention.

The build asserts that deleting the engine and each widget block (restoring the
<img> tags kept in its <noscript>) gives back the source byte for byte.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import embed_engine  # noqa: E402
from curve_shapes import cross  # noqa: E402

IMG = "https://www.smokinnotes.com/images/ECO2013-253-CourseOverview-%s"

# ---------------------------------------------------------------- shared shapes
AX = {"xmax": 110, "ymax": 110}
D1 = [[4, 96], [92, 8]]          # p = 100 - q
S1 = [[8, 8], [100, 100]]        # p = q
E1 = cross(D1, S1)
assert E1 == [50.0, 50.0], E1


def d_line(shift):
    """Demand p = 100 - (q - shift), clipped to the plot (q 4..106, p 8..104)."""
    lo_q = max(4, shift - 4)          # p = 104 at q = shift - 4
    hi_q = min(106, 92 + shift)
    return [[lo_q, round(100 + shift - lo_q, 2)], [hi_q, round(100 + shift - hi_q, 2)]]


def s_line(shift):
    """Supply p = q + shift (shift < 0 moves it right), clipped to the plot."""
    lo_q = max(4, 8 - shift)
    hi_q = min(106, 104 - shift)
    return [[lo_q, round(lo_q + shift, 2)], [hi_q, round(hi_q + shift, 2)]]


def on_line(pts, q):
    (x1, y1), (x2, y2) = pts
    return y1 + (y2 - y1) * (q - x1) / (x2 - x1)


def curve(cid, label, pts, **kw):
    c = {"id": cid, "label": label, "pts": pts}
    c.update(kw)
    return c


# ---------------------------------------------------------------- W1 PPF points
w1 = {
    "title": "Points On, Inside and Beyond the Frontier",
    "lede": "Step through the kinds of point a frontier separates.",
    "axes": {"x": "Good X", "y": "Good Y", "xmax": 110, "ymax": 110},
    "curves": [curve("PPF", "", [[0, 90], [90, 0]])],
    "points": [
        {"q": 0, "p": 90, "label": "A", "dx": 9, "dy": -4, "guides": False, "showP": False, "showQ": False},
        {"q": 90, "p": 0, "label": "B", "dx": 7, "dy": -10, "guides": False, "showP": False, "showQ": False},
        {"q": 45, "p": 45, "label": "D", "at": 1, "dx": 12, "dy": 4, "guides": False, "showP": False, "showQ": False},
        {"q": 25, "p": 30, "label": "C", "at": 2, "dx": 12, "dy": 4, "guides": False, "showP": False, "showQ": False},
        {"q": 78, "p": 78, "label": "E", "at": 3, "dx": 12, "dy": 4, "guides": False, "showP": False, "showQ": False},
    ],
    "steps": [
        "Points A and B are the two ends of the frontier, where every resource goes into one good and none into the other.",
        "Point D lies on the frontier, so every resource is in use. It is attainable and productively efficient.",
        "Point C lies inside the frontier. It can be reached, but some resources are idle or poorly used.",
        "Point E lies beyond the frontier. The nation would like more of both goods, but its resources and technology cannot reach it.",
    ],
}

# ---------------------------------------------------------------- W2 concave PPF
QS = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 94, 97, 99, 100]
CONC = [[q, round((100 ** 2 - q ** 2) ** 0.5, 2)] for q in QS]
cp = {q: p for q, p in CONC}
drops = [cp[0] - cp[30], cp[30] - cp[60], cp[60] - cp[90]]
assert drops[0] < drops[1] < drops[2], drops       # increasing opportunity cost


def stair(a, b, at):
    """A dashed slope triangle from (a, p(a)) across to b and down to (b, p(b))."""
    return [curve("h%d" % a, "", [[a, cp[a]], [b, cp[a]]], thin=True, dashed=True, at=at),
            curve("v%d" % a, "", [[b, cp[a]], [b, cp[b]]], thin=True, dashed=True, color="red", at=at)]


w2 = {
    "title": "Increasing Opportunity Costs",
    "lede": "Equal steps in tacos cost more and more chicken wings.",
    "axes": {"x": "Tacos", "y": "Chicken Wings", "xmax": 112, "ymax": 112},
    "curves": [curve("PPF", "", CONC)] + stair(0, 30, 1) + stair(30, 60, 2) + stair(60, 90, 3),
    "points": [
        {"q": 0, "p": cp[0], "label": "A", "dx": 9, "dy": 14, "guides": False, "showP": False, "showQ": False},
        {"q": 30, "p": cp[30], "label": "B", "at": 1, "dx": 8, "dy": 16, "guides": False, "showP": False, "showQ": False},
        {"q": 60, "p": cp[60], "label": "C", "at": 2, "dx": -18, "dy": 16, "guides": False, "showP": False, "showQ": False},
        {"q": 90, "p": cp[90], "label": "D", "at": 3, "dx": -18, "dy": 16, "guides": False, "showP": False, "showQ": False},
    ],
    "steps": [
        "At Point A the economy makes only chicken wings. Its first taco workers are the ones who are best at tacos and worst at wings.",
        "The first batch of tacos costs only a few wings, because the workers moved over were poor at making wings anyway.",
        "The same number of extra tacos now costs more wings, since the workers left to move are better at wings.",
        "The last batch costs the most wings of all. The drop gets longer with every step, which is why the frontier steepens.",
    ],
}

# ---------------------------------------------------------------- W3 PPF growth
PPF1 = [[0, 70], [70, 0]]


def growth(label, ppf2, arrow, step1):
    cs = [curve("PPF1", "PPF₁", PPF1, ldx=4, ldy=-6),
          curve("PPF2", "PPF₂", ppf2, color="red", from_="PPF1", at=1)]
    cs[1]["from"] = cs[1].pop("from_")
    cs[1].update(arrow)
    out = {"label": label, "curves": cs,
           "steps": ["The nation starts on its current frontier, PPF₁.", step1]}
    return out


w3 = {
    "title": "Economic Growth Shifts the Frontier",
    "lede": "Pick where the growth happens, then step through it.",
    "axes": {"x": "Burritos", "y": "Pizza", "xmax": 110, "ymax": 110},
    "scenarios": {
        "both": growth("Increased Resources or Productivity for Both Pizza and Burritos",
                       [[0, 100], [100, 0]], {"arrowP": 35, "ldx": 8, "ldy": -6},
                       "Growth in both industries pushes the whole frontier out to PPF₂. Its slope is unchanged, so the trade-off between the goods stays the same."),
        "burr": growth("Increased Resources or Productivity for Burritos but not Pizza",
                       [[0, 70], [100, 0]], {"arrowP": 18, "ldx": 8, "ldy": -6},
                       "Only the burrito intercept moves out. PPF₂ is flatter, so a burrito now costs less pizza than it did."),
        "pizza": growth("Increased Resources or Productivity for Pizza but not Burritos",
                        [[0, 100], [70, 0]], {"shiftArrow": False, "lstart": True, "ldx": 10, "ldy": -2},
                        "Only the pizza intercept moves up. PPF₂ is steeper, so a pizza now costs fewer burritos than it did."),
    },
}
# The pizza-only shift is vertical, so it takes a `moves` arrow between the two
# lines (the engine's shift arrow is horizontal), standing 7 units clear of each.
_q = 5
_lo, _hi = on_line(PPF1, _q), on_line([[0, 100], [70, 0]], _q)
assert _hi - _lo > 14 + 10
w3["scenarios"]["pizza"]["moves"] = [{"from": [_q, _lo + 7], "to": [_q, _hi - 7], "at": 1, "offset": 0}]

# ---------------------------------------------------------------- W4 equilibrium
w4 = {
    "title": "Where Supply Meets Demand",
    "lede": "Build the market one curve at a time.",
    "axes": AX,
    "curves": [curve("D", "D", D1, ldx=6, ldy=-8),
               curve("S", "S", S1, at=1, ldx=-20, ldy=-10)],
    "points": [{"q": E1[0], "p": E1[1], "pl": "P*", "ql": "Q*", "label": "Equilibrium", "at": 2, "dx": 12, "dy": 4}],
    "steps": [
        "Demand slopes down: the lower the price, the more buyers want.",
        "Supply slopes up: the higher the price, the more sellers offer.",
        "Only at P* do the two plans match. Buyers take exactly the Q* units sellers bring, so nothing is left over and no one is turned away.",
    ],
}

# ---------------------------------------------------------------- W5 four shifts
P1 = {"q": E1[0], "p": E1[1], "pl": "P₁", "ql": "Q₁", "marker": "1"}


def single(label, which, shift, arrowP, text):
    if which == "D":
        new = d_line(shift)
        c1, c2 = curve("D1", "D₁", D1), curve("D2", "D₂", new, color="red", **{"from": "D1"}, at=1, arrowP=arrowP)
        other = curve("S1", "S₁", S1)
        e2 = cross(new, S1)
        cs = [other, c1, c2]
    else:
        new = s_line(shift)
        c1, c2 = curve("S1", "S₁", S1), curve("S2", "S₂", new, color="red", **{"from": "S1"}, at=1, arrowP=arrowP)
        other = curve("D1", "D₁", D1)
        e2 = cross(D1, new)
        cs = [other, c1, c2]
    lo, hi = sorted([new[0][1], new[1][1]])
    assert lo <= arrowP <= hi, (label, arrowP, new)
    pts = [dict(P1), {"q": e2[0], "p": e2[1], "pl": "P₂", "ql": "Q₂", "marker": "2", "color": "red", "at": 2}]
    return {"label": label, "curves": cs, "points": pts,
            "steps": ["The market starts at Point 1, where D₁ crosses S₁ at price P₁ and quantity Q₁."] + text}


w5 = {
    "title": "The Four Single Shifts",
    "lede": "Pick a shift, then step through what it does to price and quantity.",
    "axes": AX,
    "scenarios": {
        "dR": single("Demand Shifts Right", "D", 24, 80, [
            "Demand rises, so the curve moves right to D₂. At the old price P₁ buyers now want more than sellers offer.",
            "That shortage pushes the price up until the market settles at Point 2. Price rises to P₂ and quantity rises to Q₂."]),
        "dL": single("Demand Shifts Left", "D", -24, 65, [
            "Demand falls, so the curve moves left to D₂. At the old price P₁ sellers now offer more than buyers want.",
            "That surplus pushes the price down until the market settles at Point 2. Price falls to P₂ and quantity falls to Q₂."]),
        "sR": single("Supply Shifts Right", "S", -24, 20, [
            "Supply rises, so the curve moves right to S₂. At the old price P₁ sellers now offer more than buyers want.",
            "That surplus pushes the price down until the market settles at Point 2. Price falls to P₂ while quantity rises to Q₂."]),
        "sL": single("Supply Shifts Left", "S", 24, 80, [
            "Supply falls, so the curve moves left to S₂. At the old price P₁ buyers now want more than sellers offer.",
            "That shortage pushes the price up until the market settles at Point 2. Price rises to P₂ while quantity falls to Q₂."]),
    },
}

# ---------------------------------------------------------------- W6 double shifts


def double(label, dshift, sshift, aD, aS, last):
    dn, sn = d_line(dshift), s_line(sshift)
    e2 = cross(dn, sn)
    for c, a in ((dn, aD), (sn, aS)):
        lo, hi = sorted([c[0][1], c[1][1]])
        assert lo <= a <= hi, (label, a, c)
    return {"label": label,
            "curves": [curve("D1", "D₁", D1, ldx=0, ldy=0), curve("S1", "S₁", S1, ldx=12, ldy=0),
                       curve("D2", "D₂", dn, color="red", **{"from": "D1"}, at=1, arrowP=aD),
                       curve("S2", "S₂", sn, color="red", **{"from": "S1"}, at=2, arrowP=aS)],
            "points": [dict(P1), {"q": e2[0], "p": e2[1], "pl": "P₂", "ql": "Q₂", "marker": "2", "color": "red", "at": 3}],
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

# ---------------------------------------------------------------- W7 surplus at, above, below
CS_EQ = [[0, 50], [0, 100], [50, 50]]
PS_EQ = [[0, 50], [0, 0], [50, 50]]
WEDGE = [[25, 75], [25, 25], [50, 50]]
EQPT = {"q": E1[0], "p": E1[1], "pl": "P*", "ql": "Q*"}
EQDOT = {"q": E1[0], "p": E1[1], "pl": "P*", "ql": "Q*", "guides": False, "showP": False, "showQ": False}
DS = [curve("D", "D", D1, ldx=6, ldy=-8), curve("S", "S", S1, ldx=-20, ldy=-10)]

w7 = {
    "title": "Total Surplus at, above and below Equilibrium",
    "lede": "Pick a price and watch what happens to the surplus.",
    "axes": AX,
    "scenarios": {
        "eq": {"label": "At Equilibrium", "curves": DS,
               "points": [dict(EQPT)],
               "areas": [{"pts": CS_EQ, "label": "CS", "color": "teal", "at": 1},
                         {"pts": PS_EQ, "label": "PS", "color": "orange", "at": 2}],
               "steps": ["The market clears at P* and Q*.",
                         "Consumer surplus is the teal triangle between demand and P*: what buyers would have paid above what they did pay.",
                         "Producer surplus is the orange triangle between P* and supply. Together the two are as large as total surplus can get."]},
        "above": {"label": "Price Above Equilibrium", "curves": DS,
                  "hlines": [{"p": 75, "label": "P_{H}"}],
                  "points": [dict(EQDOT), {"q": 25, "p": 75, "ql": "Q_{D}", "guides": "q", "showP": False, "at": 1},
                             {"q": 25, "p": 25, "guides": False, "showP": False, "showQ": False, "at": 3, "hiAt": 3}],
                  "areas": [{"pts": [[0, 75], [0, 100], [25, 75]], "label": "CS", "color": "teal", "at": 2},
                            {"pts": [[0, 0], [0, 75], [25, 75], [25, 25]], "label": "PS", "color": "orange", "at": 2},
                            {"pts": WEDGE, "label": "DWL", "color": "red", "at": 3}],
                  "steps": ["The price is held at a high price, above P*.",
                            "At that price buyers want only the quantity demanded, so that is all that is sold.",
                            "Buyers keep a smaller triangle of surplus. Sellers earn more on each unit they sell, but sell fewer.",
                            "The red wedge is the surplus on units worth making that no longer trade. That is the deadweight loss."]},
        "below": {"label": "Price Below Equilibrium", "curves": DS,
                  "hlines": [{"p": 25, "label": "P_{L}"}],
                  "points": [dict(EQDOT), {"q": 25, "p": 25, "ql": "Q_{S}", "guides": "q", "showP": False, "at": 1},
                             {"q": 25, "p": 75, "guides": False, "showP": False, "showQ": False, "at": 3, "hiAt": 3}],
                  "areas": [{"pts": [[0, 25], [0, 100], [25, 75], [25, 25]], "label": "CS", "color": "teal", "at": 2},
                            {"pts": [[0, 0], [0, 25], [25, 25]], "label": "PS", "color": "orange", "at": 2},
                            {"pts": WEDGE, "label": "DWL", "color": "red", "at": 3}],
                  "steps": ["The price is held at a low price, below P*.",
                            "At that price sellers offer only the quantity supplied, so that is all that is sold.",
                            "Sellers keep a small triangle of surplus. Buyers pay less on each unit, but fewer of them get one.",
                            "The same red wedge is lost again. Pushing the price either way from P* shrinks total surplus."]},
    },
}

# ---------------------------------------------------------------- W8 textbook price ceiling (numbers from the page)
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
    "hlines": [{"p": 75, "tag": "Price ceiling", "at": 1, "control": True}],
    "points": [{"q": 500, "p": 100, "until": 1},
               {"q": 500, "p": 100, "guides": False, "showP": False, "showQ": False},
               {"q": 375, "p": 75, "guides": "q", "at": 1},
               {"q": 562.5, "p": 75, "guides": "q", "at": 1}],
    "braces": [{"p": 75, "q1": 375, "q2": 562.5, "label": "Shortage\n187.5 units", "below": "in", "at": 2}],
    "steps": ["Left alone, the curves cross at $100, where buyers and sellers both want 500 copies.",
              "At the $75 ceiling the two plans split apart: buyers reach for 562.5 copies while sellers cut back to 375.",
              "Only 375 copies change hands, the smaller of the two amounts. The 187.5 copies buyers want and cannot get are the shortage."],
}

# ---------------------------------------------------------------- W9 review: competitive, floor, ceiling
w9 = {
    "title": "Comparing Surpluses",
    "lede": "Switch between the three markets to compare their areas.",
    "axes": AX,
    "scenarios": {
        "free": {"label": "Competitive Market",
                 "curves": [curve("D", "Demand", D1, ldx=6, ldy=-8), curve("S", "Supply", S1, ldx=-34, ldy=-10)],
                 "areas": [{"pts": CS_EQ, "label": "CS", "color": "teal"}, {"pts": PS_EQ, "label": "PS", "color": "orange"}],
                 "points": [{"q": 50, "p": 50, "pl": "P*", "ql": "Q*"}],
                 "caption": "With no control, every unit that someone values above its cost gets made, so there is no wedge of lost surplus to shade."},
        "flr": {"label": "Price Floor",
                "curves": [curve("D", "Demand", D1, ldx=6, ldy=-8), curve("S", "Supply", S1, ldx=-34, ldy=-10)],
                "hlines": [{"p": 75, "label": "Pᶠ", "tag": "Price floor", "tagdy": 14, "control": True}],
                "areas": [{"pts": [[0, 75], [0, 100], [25, 75]], "label": "CS", "color": "teal"},
                          {"pts": [[0, 0], [0, 75], [25, 75], [25, 25]], "label": "PS", "color": "orange"},
                          {"pts": WEDGE, "label": "DWL", "color": "red"}],
                "points": [EQDOT, {"q": 25, "p": 75, "guides": False, "showP": False, "showQ": False}],
                "caption": "Consumer surplus is cut to a sliver at the top, while producers gain the strip that used to belong to buyers but lose the wedge."},
        "cap": {"label": "Price Ceiling",
                "curves": [curve("D", "Demand", D1, ldx=6, ldy=-8), curve("S", "Supply", S1, ldx=-34, ldy=-10)],
                "hlines": [{"p": 25, "label": "Pᶜ", "tag": "Price ceiling", "control": True}],
                "areas": [{"pts": [[0, 25], [0, 100], [25, 75], [25, 25]], "label": "CS", "color": "teal"},
                          {"pts": [[0, 25], [0, 0], [25, 25]], "label": "PS", "color": "orange"},
                          {"pts": WEDGE, "label": "DWL", "color": "red"}],
                "points": [EQDOT, {"q": 25, "p": 25, "guides": False, "showP": False, "showQ": False}],
                "caption": "Now the picture flips: producers keep only the bottom sliver, buyers pick up the strip below P*, and the same wedge is lost."},
    },
}

# ---------------------------------------------------------------- W10 minimum wage
LD = curve("D", "Labor\nDemand", D1, ldx=-44, ldy=-50)
LS = curve("S", "Labor\nSupply", S1, ldx=-44, ldy=-18)
w10 = {
    "title": "The Labor Market Before and After a Minimum Wage",
    "lede": "Employers buy labor and workers sell it.",
    "axes": {"x": "Labor", "y": "Wage", "xmax": 110, "ymax": 110},
    "curves": [LD, LS],
    "hlines": [{"p": 75, "label": "W_{M}", "tag": "Minimum wage", "tagdy": 14, "at": 2, "control": True}],
    "points": [{"q": 50, "p": 50, "pl": "W*", "ql": "L*"},
               {"q": 25, "p": 75, "ql": "L_{D}", "guides": "q", "showP": False, "at": 2},
               {"q": 75, "p": 75, "ql": "L_{S}", "guides": "q", "showP": False, "at": 2},
               {"q": 25, "p": 25, "guides": False, "showP": False, "showQ": False, "at": 3, "hiAt": 3}],
    "areas": [{"pts": CS_EQ, "label": "CS", "color": "teal", "at": 1, "until": 2},
              {"pts": PS_EQ, "label": "PS", "color": "orange", "at": 1, "until": 2},
              {"pts": [[0, 75], [0, 100], [25, 75]], "label": "CS", "color": "teal", "at": 3},
              {"pts": [[0, 0], [0, 75], [25, 75], [25, 25]], "label": "PS", "color": "orange", "at": 3},
              {"pts": WEDGE, "label": "DWL", "color": "red", "at": 3}],
    "braces": [{"p": 75, "q1": 25, "q2": 75, "label": "Unemployment", "at": 2}],
    "steps": ["With no minimum wage, the wage settles at W* and L* workers are hired.",
              "Employers' surplus (CS) lies above W* under labor demand; employees' surplus (PS) lies below W* above labor supply.",
              "A minimum wage above W* means firms hire fewer workers while more people look for jobs. The gap between the two is unemployment.",
              "Firms lose surplus, workers who keep their jobs gain, and the red wedge is the surplus from jobs that no longer exist."],
}

# ---------------------------------------------------------------- W11 trade: exporter and importer
QD_ = {"guides": False, "showP": False}


def trade(label, pw, exporter):
    if exporter:
        qd, qs = 100 - pw, pw
        cs_new = [[0, pw], [0, 100], [qd, pw]]
        ps_new = [[0, pw], [0, 0], [qs, pw]]
        brace = {"p": pw, "q1": qd, "q2": qs, "label": "Exports", "at": 1}
        hl = {"p": pw, "label": "P_{W}", "tag": "World price", "tagdy": 14, "at": 1}
        steps = ["Closed to trade, the market clears at P*, and the surplus splits between buyers and sellers.",
                 "The world price is above P*, so home sellers supply more while home buyers cut back. The difference is sold abroad.",
                 "Buyers' surplus shrinks to the small teal triangle and sellers' surplus grows by more, so total surplus rises."]
    else:
        qs, qd = pw, 100 - pw
        cs_new = [[0, pw], [0, 100], [qd, pw]]
        ps_new = [[0, pw], [0, 0], [qs, pw]]
        brace = {"p": pw, "q1": qs, "q2": qd, "label": "Imports", "below": "in", "at": 1}
        hl = {"p": pw, "label": "P_{W}", "tag": "World price", "at": 1}
        steps = ["Closed to trade, the market clears at P*, and the surplus splits between buyers and sellers.",
                 "The world price is below P*, so buyers want more while home sellers make less. Imports fill the gap.",
                 "Sellers' surplus shrinks to the small orange triangle and buyers' surplus grows by more, so total surplus rises."]
    return {"label": label, "curves": DS, "hlines": [hl],
            "points": [{"q": 50, "p": 50, "pl": "P*", "guides": "p", "showQ": False},
                       {"q": 50, "p": 50, "ql": "Q*", "guides": "q", "showP": False, "dot": False, "until": 1},
                       dict(QD_, q=qd, p=pw, ql="Q_{D}", at=1), dict(QD_, q=qs, p=pw, ql="Q_{S}", at=1)],
            "areas": [{"pts": CS_EQ, "label": "CS", "color": "teal", "until": 1},
                      {"pts": PS_EQ, "label": "PS", "color": "orange", "until": 1},
                      {"pts": cs_new, "label": "CS", "color": "teal", "at": 2},
                      {"pts": ps_new, "label": "PS", "color": "orange", "at": 2}],
            "braces": [brace], "steps": steps}


w11 = {
    "title": "Opening a Market to Trade",
    "lede": "Pick a world price, then open the border.",
    "axes": AX,
    "scenarios": {"exp": trade("World Price Above P* (Exporter)", 75, True),
                  "imp": trade("World Price Below P* (Importer)", 25, False)},
}

# ---------------------------------------------------------------- W12 tariff
PW, PT = 25, 40
w12 = {
    "title": "A Tariff on an Imported Good",
    "lede": "Start from free trade, then add the tariff.",
    "axes": AX,
    "curves": DS,
    "hlines": [{"p": PW, "label": "P_{W}", "tag": "World price", "until": 1},
               {"p": PW, "label": "P_{W}", "tag": "World price", "color": "grey", "at": 1},
               {"p": PT, "label": "P_{W} + t", "tag": "World price + tariff", "tagdy": -8, "at": 1}],
    "points": [dict(QD_, q=PW, p=PW, ql="Q_{S}", until=1), dict(QD_, q=100 - PW, p=PW, ql="Q_{D}", until=1),
               dict(QD_, q=PT, p=PT, ql="Q_{S}", at=1), dict(QD_, q=100 - PT, p=PT, ql="Q_{D}", at=1)],
    "areas": [{"pts": [[0, PW], [0, 100], [100 - PW, PW]], "label": "CS", "color": "teal", "until": 1},
              {"pts": [[0, PW], [0, 0], [PW, PW]], "label": "PS", "color": "orange", "until": 1},
              {"pts": [[0, PT], [0, 100], [100 - PT, PT]], "label": "CS", "color": "teal", "at": 2},
              {"pts": [[0, PT], [0, 0], [PT, PT]], "label": "PS", "color": "orange", "at": 2, "lp": [13.85, 30.77]},
              {"pts": [[PT, PW], [100 - PT, PW], [100 - PT, PT], [PT, PT]], "label": "", "color": "navy", "opacity": 0.4, "at": 3},
              {"pts": [[PW, PW], [PT, PT], [PT, PW]], "label": "", "color": "red", "opacity": 0.4, "at": 3},
              {"pts": [[100 - PT, PT], [100 - PW, PW], [100 - PT, PW]], "label": "", "color": "red", "opacity": 0.4, "at": 3}],
    "braces": [{"p": PW, "q1": PW, "q2": 100 - PW, "label": "Imports", "below": True, "until": 1},
               {"p": PT, "q1": PT, "q2": 100 - PT, "label": "Imports", "below": True, "at": 1}],
    "steps": ["Under free trade the price is the world price, and imports fill the gap between what buyers want and what home firms make.",
              "The tariff lifts the price buyers pay. Home firms make more, buyers take less, and imports shrink.",
              "Consumer surplus falls by a large strip, and producer surplus grows by a thinner one.",
              "The navy rectangle is tariff revenue. The two red triangles are the deadweight loss: surplus that no one receives."],
}

# ---------------------------------------------------------------- the page map
# (first image, last image, config). Every image from first to last, and the
# blank lines between them, move into the widget's <noscript> unchanged.
MAP = [
    ("01-PPF-Efficiency-Points", "01-PPF-Efficiency-Points", w1),
    ("02-PPF-Concave-Opportunity-Costs", "02-PPF-Concave-Opportunity-Costs", w2),
    ("03-PPF-Growth-Both-Goods", "05-PPF-Growth-Pizza-Only", w3),
    ("06-Supply-Demand-Equilibrium", "06-Supply-Demand-Equilibrium", w4),
    ("07-Demand-Shift-Right", "10-Supply-Shift-Left", w5),
    ("11-Large-Supply-Shift", "12-Large-Demand-Shift", w6),
    ("13-Equilibrium-Surplus", "15-Price-Below-Equilibrium", w7),
    ("17-Price-Ceiling-Shortage", "17-Price-Ceiling-Shortage", w8),
    ("18-Labor-Before-MinWage", "19-Labor-After-MinWage", w10),
    ("20-Competitive-Market", "22-Price-Ceiling-Effects", w9),
    ("25-No-Trade-Export", "28-With-Trade-Import", w11),
    ("29-Before-Tariff", "30-After-Tariff", w12),
]
PHOTOS = ("16-Urban-Rent-Control", "23-Sin-Taxes", "24-International-Trade")


KEEP = "<!-- KEEP: no-script fallback for this widget -->"


def widget(cfg, original):
    """The widget, with the original tag(s) in a <noscript>. Each tag carries a
    KEEP comment so check_file does not count the fallback as an unconverted
    graph; the proof in build() strips the comments again."""
    body = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
    kept = original.replace("<img ", KEEP + "<img ")
    return ('<div class="sdg"><script type="application/json">' + body + "</script>"
            "<noscript>" + kept + "</noscript></div>")


def build(src):
    out, cuts = src, []
    for first, last, cfg in MAP:
        a = out.index('<img src="' + IMG % first)
        b = out.index("/>", out.index('<img src="' + IMG % last)) + 2
        span = out[a:b]
        assert "<p" not in span and "<h" not in span and "<div" not in span, first
        block = widget(cfg, span)
        out = out[:a] + block + out[b:]
        cuts.append((block, span))
    for ph in PHOTOS:
        assert out.count(IMG % ph) == 1, ph
    engine = embed_engine.blocks()
    assert out.count("</head>") == 1
    out = out.replace("</head>", engine + "</head>", 1)

    # proof: undo everything and get the source back, byte for byte
    back = out.replace(engine + "</head>", "</head>", 1)
    for block, span in cuts:
        assert back.count(block) == 1
        back = back.replace(block, span, 1)
    assert KEEP not in back
    assert back == src, "the build changed something besides the figures"
    assert out.replace(engine, "", 1).count('<div class="sdg">') == len(MAP)
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    out = build(src)
    pathlib.Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(sys.argv[2]).write_text(out, encoding="utf-8")
    print("wrote %s: %d widgets, source restored byte for byte" % (sys.argv[2], len(MAP)))


if __name__ == "__main__":
    main()
