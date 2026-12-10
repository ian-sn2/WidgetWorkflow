"""MCB4503 primer (Spring '27, 271), FULL edition: the ten figures as animations (2026-12-10).

    python scripts/primers271/mcb4503.py SRC_FULL.html OUT_FULL.html

1  History of virology: the timeline, lit one event at a time (the figure's eleven events, years and order).
2  Viral growth curves: one figure, a button each for the one-step and multi-step cycle. The curve draws itself
   beside a monolayer of cells, so the reader sees why many viruses give one burst and few viruses give two.
3  Baltimore scheme: the seven groups, each route to mRNA drawn in turn; tap a group to jump to it.
4-10 Replication of each group: one shared stepper style (scripts/primers271/mcb_replication.py).

Nothing else in the page changes: `apply` asserts that taking the figures out again gives the source back.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcb_common import apply, block, node, svg, text, INK, NAVY   # noqa: E402
import mcb_replication as R                                     # noqa: E402

MAROON = "#8e2b55"

# ------------------------------------------------------------------------------------------- 1. history timeline
# (year as the figure writes it, short name for the drawing, the figure's statement in original wording)
EVENTS = [
    ("1676", ["Leeuwenhoek"], "Leeuwenhoek uses a microscope to see single-celled microscopic organisms for the first time."),
    ("1854", ["Pasteur"], "Pasteur disproves spontaneous generation and shows that bacteria are present in the environment."),
    ("1876", ["Koch"], "Koch proposes that specific bacteria are associated with specific diseases."),
    ("1890s", ["Ivanovsky &", "Beijerinck"], "Studying tobacco mosaic disease, Ivanovsky and Beijerinck find that something smaller than a bacterium can cause disease."),
    ("1898", ["Loeffler &", "Frosch"], "Loeffler and Frosch discover the first virus known to cause disease in animals."),
    ("1901", ["First human", "virus"], "The first human virus, yellow fever virus, is discovered."),
    ("1908", ["First oncogenic", "virus"], "The first oncogenic virus (a virus that causes cancer) is discovered, in chickens."),
    ("1915", ["Bacteriophages"], "Bacteriophages, viruses that infect bacteria, are discovered."),
    ("1931", ["Electron", "microscope"], "The electron microscope is invented, and with it scientists can see viruses for the first time."),
    ("1933", ["Influenza", "virus"], "The influenza virus is identified as the cause of the flu."),
    ("1952", ["Hershey &", "Chase"], "Hershey and Chase show that DNA is the heritable genetic material."),
]


def timeline_svg(L):
    o = []
    n = len(EVENTS)
    if L == "w":
        W, Hh, ay = 760, 250, 126
        xs = [54 + i * (706 - 54) / (n - 1) for i in range(n)]
        o.append(f'<line x1="30" y1="{ay}" x2="736" y2="{ay}" stroke="#c9ced8" stroke-width="7" stroke-linecap="round"/>')
        # a break in the line: the figure spaces its events evenly, and 1676 to 1854 is 178 years
        bx = (xs[0] + xs[1]) / 2
        o.append(f'<path d="M{bx-7} {ay+11} l6 -22 M{bx+1} {ay+11} l6 -22" stroke="#fff" stroke-width="5"/>'
                 f'<path d="M{bx-7} {ay+11} l6 -22 M{bx+1} {ay+11} l6 -22" stroke="#9aa2ae" stroke-width="1.6"/>')
        for i, (yr, name, _) in enumerate(EVENTS):
            x = xs[i]
            if i:
                o.append(f'<g data-s="{i}" class="ar"><path class="dr" pathLength="1" d="M{xs[i-1]:.1f} {ay} L{x:.1f} {ay}" '
                         f'stroke="{NAVY}" stroke-width="7" stroke-linecap="round" fill="none"/></g>')
        for i, (yr, name, _) in enumerate(EVENTS):
            x = xs[i]; up = i % 2 == 0
            ny = ay - 50 - 14 * (len(name) - 1) if up else ay + 60
            ty = ay + 18 if up else ay - 40
            tag = (f'<rect x="{x-24:.1f}" y="{ty}" width="48" height="22" rx="3" fill="{MAROON}"/>'
                   + text(x, ty + 16, yr, 13, 800, "#fff"))
            stem = f'<line x1="{x:.1f}" y1="{ay + (-12 if up else 12)}" x2="{x:.1f}" y2="{(ay - 44) if up else ay + 46}" stroke="#14213d" stroke-width="1.6"/>'
            base = (f'<g data-go="{i}">' + text(x, ny, name, 12.5, 800, "#b8bfca")
                    + f'<circle cx="{x:.1f}" cy="{ay}" r="9" fill="#fff" stroke="#9aa2ae" stroke-width="2.4"/></g>')
            o.append(base)
            lit = (f'<g data-s="{i}" data-go="{i}"><circle class="halo" cx="{x:.1f}" cy="{ay}" r="17" fill="#ffd2e2"/>{stem}'
                   f'<circle cx="{x:.1f}" cy="{ay}" r="10" fill="{MAROON}" stroke="#fff" stroke-width="2.6"/>'
                   f'{tag}' + text(x, ny, name, 12.5, 800, INK) + "</g>")
            o.append(lit)
        body = "".join(o)
        return svg(W, Hh, body, "P-w", "Timeline of major events in the history of virology, from 1676 to 1952")
    W, Hh, ax = 300, 452, 76
    ys = [26 + i * (432 - 26) / (n - 1) for i in range(n)]
    o.append(f'<line x1="{ax}" y1="12" x2="{ax}" y2="444" stroke="#c9ced8" stroke-width="7" stroke-linecap="round"/>')
    by = (ys[0] + ys[1]) / 2
    o.append(f'<path d="M{ax-11} {by+4} l22 -6 M{ax-11} {by+10} l22 -6" stroke="#fff" stroke-width="5"/>'
             f'<path d="M{ax-11} {by+4} l22 -6 M{ax-11} {by+10} l22 -6" stroke="#9aa2ae" stroke-width="1.6"/>')
    for i in range(1, n):
        o.append(f'<g data-s="{i}" class="ar"><path class="dr" pathLength="1" d="M{ax} {ys[i-1]:.1f} L{ax} {ys[i]:.1f}" '
                 f'stroke="{NAVY}" stroke-width="7" stroke-linecap="round" fill="none"/></g>')
    for i, (yr, name, _) in enumerate(EVENTS):
        y = ys[i]
        nm = " ".join(name).replace("& ", "& ")
        tag = (f'<rect x="8" y="{y-11:.1f}" width="48" height="22" rx="3" fill="{MAROON}"/>' + text(32, y + 5, yr, 13, 800, "#fff"))
        o.append(f'<g data-go="{i}"><rect x="0" y="{y-18:.1f}" width="300" height="36" fill="transparent"/>'
                 f'<rect x="8" y="{y-11:.1f}" width="48" height="22" rx="3" fill="#d9c2cd"/>' + text(32, y + 5, yr, 13, 800, "#fff")
                 + f'<circle cx="{ax}" cy="{y:.1f}" r="8" fill="#fff" stroke="#9aa2ae" stroke-width="2.4"/>'
                 + text(ax + 20, y + 5, nm, 13.5, 800, "#b8bfca", "start") + "</g>")
        o.append(f'<g data-s="{i}" data-go="{i}"><circle class="halo" cx="{ax}" cy="{y:.1f}" r="15" fill="#ffd2e2"/>{tag}'
                 f'<circle cx="{ax}" cy="{y:.1f}" r="9" fill="{MAROON}" stroke="#fff" stroke-width="2.4"/>'
                 + text(ax + 20, y + 5, nm, 13.5, 800, INK, "start") + "</g>")
    return svg(W, Hh, "".join(o), "P-t", "Timeline of major events in the history of virology, from 1676 to 1952")


def timeline_block(img):
    steps = [(yr, cap) for yr, _, cap in EVENTS]
    return block("mcbtl", "Major Events in the History of Virology",
                 [{"name": "", "wide": timeline_svg("w"), "tall": timeline_svg("t"), "steps": steps}],
                 img=img, maxw=980, hold=2200)


# ------------------------------------------------------------------------------------------- 2. viral growth curves
PLOT = {"w": (78, 470, 46, 252), "t": (50, 286, 34, 232)}     # x0, x1, y_top, y_bottom


def P(L, u, v):
    x0, x1, yt, yb = PLOT[L]
    return (x0 + (x1 - x0) * u, yb - (yb - yt) * v)


def seg(L, pts, s, width=5.5, color="#111"):
    d = "M" + " L".join("%.1f %.1f" % P(L, u, v) for u, v in pts)
    return (f'<g data-s="{s}" class="ar"><path class="dr" pathLength="1" d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/></g>')


def smooth(pts, n=10):
    """Catmull-Rom through pts, sampled, for the curved parts of the multi-step curve."""
    out = [pts[0]]
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(len(pts) - 1, i + 2)]
        for j in range(1, n + 1):
            t = j / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                  + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in range(2)))
    return out


CELLS = {"w": [(540 + 62 * (i % 4), 122 + 78 * (i // 4)) for i in range(8)],
         "t": [(46 + 69 * (i % 4), 300 + 64 * (i // 4)) for i in range(8)]}


def cell(x, y, burst=False):
    if burst:
        return (f'<ellipse cx="{x}" cy="{y}" rx="25" ry="20" fill="#f6e3da" fill-opacity=".55" stroke="#d38f74" stroke-width="2" '
                f'stroke-dasharray="7 6"/>')
    return (f'<ellipse cx="{x}" cy="{y}" rx="25" ry="20" fill="#f8d9cb" stroke="#d07a5c" stroke-width="2.2"/>'
            f'<circle cx="{x+4}" cy="{y+2}" r="7" fill="#d9a3bf" stroke="#b56f93" stroke-width="1.2"/>')


def vdot(x, y, r=3.6):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#7b2d8e" stroke="#fff" stroke-width=".8"/>'


def spray(x, y, k, seed):
    import random
    rnd = random.Random(seed)
    o = ""
    for j in range(k):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(26, 36)
        o += vdot(x + r * 1.05 * __import__("math").cos(a), y + r * .8 * __import__("math").sin(a), 3)
    return o


def monolayer(L, first, second, s_inf, s_burst1, s_burst2):
    """first: cells infected at the start; second: cells infected by the first burst (empty for one-step)."""
    o = []
    cs = CELLS[L]
    if L == "w":
        o.append(f'<rect x="502" y="64" width="250" height="186" rx="10" fill="#fff6f1" stroke="#ecd2c5"/>')
        o.append(text(627, 56, "Monolayer of cells", 12.5, 800, INK))
    else:
        o.append(f'<rect x="10" y="268" width="280" height="128" rx="10" fill="#fff6f1" stroke="#ecd2c5"/>')
        o.append(text(150, 262, "Monolayer of cells", 12.5, 800, INK))
    for i, (x, y) in enumerate(cs):
        when = s_burst1 if i in first else s_burst2 if i in second else None
        o.append(f'<g data-s="0"{f" data-u={chr(34)}{when}{chr(34)}" if when is not None else ""}>{cell(x, y)}</g>')
        if when is not None:
            o.append(f'<g data-s="{when}">{cell(x, y, True)}</g>')
            o.append(f'<g data-s="{when}" data-u="{when + 1}" class="pop">{spray(x, y, 9, i * 7 + when)}</g>')
            o.append(f'<g data-s="{when + 1}">{spray(x, y, 5, i * 3 + 1)}</g>' if when + 1 <= 4 else "")
        if i in first:
            o.append(f'<g data-s="0" data-u="{s_inf}">{vdot(x - 9, y - 22)}{vdot(x + 8, y - 21)}</g>')
            o.append(f'<g data-s="{s_inf}" data-u="{s_burst1}">{vdot(x - 9, y - 4, 2.6)}{vdot(x - 2, y + 9, 2.6)}{vdot(x + 12, y - 8, 2.6)}</g>')
        if i in second:
            o.append(f'<g data-s="{s_burst1}" data-u="{s_burst2}">{vdot(x - 8, y - 22)}{vdot(x + 9, y - 21)}</g>')
    return "".join(o)


def plot_frame(L, title):
    x0, x1, yt, yb = PLOT[L]
    o = [f'<rect x="{x0}" y="{yt}" width="{x1-x0}" height="{yb-yt}" fill="#d9fbfb"/>',
         f'<path d="M{x0} {yt} L{x0} {yb} L{x1} {yb}" fill="none" stroke="#111" stroke-width="2"/>',
         text(x0 - 14, (yt + yb) / 2, "# of Viral Particles", 12.5, 800, INK).replace("<text ", f'<text transform="rotate(-90 {x0-14} {(yt+yb)/2})" '),
         text(x1 - 4, yb + 20, "Time", 13, 800, INK, "end"),
         text((x0 + x1) / 2, yt - 8, title, 12.5, 900, INK)]
    return "".join(o)


def growth_scene(kind):
    one = kind == "one"
    out = {}
    for L in "wt":
        o = [plot_frame(L, "ONE-STEP GROWTH CYCLE" if one else "MULTI-STEP GROWTH CYCLE")]
        fs = 12.5
        if one:
            o.append(seg(L, [(.06, .18), (.5, .18)], 1))
            o.append(seg(L, [(.5, .18), (.62, .78)], 2))
            o.append(seg(L, [(.62, .78), (.95, .78)], 3))
            ex, ey = P(L, .08, .1)
            o.append(f'<g data-s="1">{text(ex, ey, "Eclipse Period", fs, 800, INK, "start")}</g>')
            bx, by0 = P(L, .66, .76); _, by1 = P(L, .66, .2)
            mid = (by0 + by1) / 2
            o.append(f'<g data-s="3" class="ar"><path class="dr" pathLength="1" d="M{bx} {by0} q8 0 8 10 L{bx+8} {mid-8} q0 8 8 8 q-8 0 -8 8 '
                     f'L{bx+8} {by1-10} q0 10 -8 10" fill="none" stroke="#c0262d" stroke-width="2.2"/></g>')
            o.append(f'<g data-s="3">{text(bx + 22, mid - 2, ["Burst or", "Yield"], fs, 800, "#c0262d", "start")}</g>')
            o.append(monolayer(L, set(range(8)), set(), 1, 2, None))
        else:
            o.append(seg(L, [(.06, .12), (.5, .12)], 1))
            o.append(seg(L, [(.5, .12), (.58, .45)], 2))
            o.append(seg(L, smooth([(.58, .45), (.68, .52), (.76, .6), (.81, .74), (.86, .79)], 8), 3))
            o.append(seg(L, smooth([(.86, .79), (.9, .8), (.96, .8)], 6), 4))
            ex, ey = P(L, .08, .04)
            o.append(f'<g data-s="1">{text(ex, ey, "Eclipse Period", fs, 800, INK, "start")}</g>')
            fx, fy = P(L, .6, .3)
            o.append(f'<g data-s="2">{text(fx, fy, "First Burst", fs, 800, "#c0262d", "start")}</g>')
            sx, sy = P(L, .78, .55)
            o.append(f'<g data-s="3">{text(sx, sy, ["Second", "Burst"], fs, 800, "#c0262d", "start")}</g>')
            o.append(monolayer(L, {1, 6}, {0, 2, 3, 4, 5, 7}, 1, 2, 3))
        W, Hh = (760, 290) if L == "w" else (300, 404)
        out[L] = svg(W, Hh, "".join(o), "P-" + L, ("One-step" if one else "Multi-step") + " viral growth curve: number of viral particles over time")
    return out


GROWTH_STEPS = {
    "one": [
        ("Infection", "Enough virus is added to infect every cell in the monolayer at once. The particles attach and enter together."),
        ("Eclipse period", "Inside the cells the particles are taken apart so their genomes can be copied, so for a while no infectious particles can be recovered."),
        ("Burst", "Every cell finishes the cycle at about the same time and releases its new particles, so the count climbs steeply."),
        ("Burst or yield", "No uninfected cells are left, so the count levels off. The height of the climb is the burst, or yield."),
    ],
    "multi": [
        ("Infection", "Only a few viruses are added, so only a few cells in the monolayer are infected at first: a low multiplicity of infection."),
        ("Eclipse period", "While those first cells copy the virus, no new infectious particles appear yet."),
        ("First burst", "The first infected cells burst and the count jumps. The particles they release go on to infect neighboring cells."),
        ("Second burst", "The neighbors finish their own cycle and burst in turn, so the count climbs a second time."),
        ("Plateau", "With every cell in the monolayer now infected, no new rounds can start and the count levels off."),
    ],
}


def growth_block(img):
    sc = []
    for kind, name in (("one", "One-Step"), ("multi", "Multi-Step")):
        g = growth_scene(kind)
        sc.append({"name": name, "wide": g["w"], "tall": g["t"], "steps": GROWTH_STEPS[kind]})
    return block("mcbgc", "One-Step and Multi-Step Viral Growth", sc, img=img, maxw=920)


# ------------------------------------------------------------------------------------------- 3. Baltimore scheme
# (numeral, genome, path items) where a path item is ("box", text) for an intermediate or ("lab", lines) for an enzyme
BALT = [
    ("I", "dsDNA", []),
    ("II", "ssDNA", [("box", "dsDNA")]),
    ("III", "dsRNA", [("lab", ["RNA-dependent", "RNA polymerase"])]),
    ("IV", "(+) ssRNA", []),
    ("V", "(–) ssRNA", [("lab", ["RNA-dependent", "RNA polymerase"])]),
    ("VI", "(+) ssRNA-RT", [("box", "ssDNA"), ("box", "dsDNA"), ("lab", ["Integration", "of Provirus"], True)]),
    ("VII", "dsDNA-RT", [("lab", ["DNA Repair"]), ("lab", ["RNA", "Polymerase II"])]),
]
DKGREEN, LTGREEN, GREY = "#245e52", "#8aaf79", "#6e6e6e"
PEGS = ["#e6a532", "#a68bc0", "#d45f2e", "#d2506e"]
SEQ = [0, 1, 2, 3, 1, 3, 0, 1, 3, 2, 0, 2, 3, 3, 2, 0, 1, 2, 3, 2, 1, 0, 1, 0, 3, 2, 1, 3]


def mrna_line(L):
    """The mRNA every route ends at: a black strand with coloured bases, as the figure draws it."""
    import math
    o = []
    if L == "w":
        pts = [(64 + i * 6.8, 356 + 14 * math.sin(i / 100 * 2 * math.pi * 1.1 + .4)) for i in range(101)]
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        for i in range(2, 100, 4):
            x, y = pts[i]
            c = PEGS[SEQ[(i // 4) % len(SEQ)]]
            o.append(f'<path d="M{x-6:.1f} {y-3:.1f} l0 -18 l6 -5 l6 5 l0 18 Z" fill="{c}"/>')
        o.append(f'<path d="{d}" fill="none" stroke="#111" stroke-width="6" stroke-linecap="round"/>')
        o.append(text(6, 334, "mRNA", 21, 900, INK, "start"))
        o.append(f'<g data-s="0" class="ar"><path class="dr" pathLength="1" d="M380 372 L380 404" stroke="#7d7d7d" stroke-width="10" fill="none"/>'
                 f'<g class="hd"><path d="M366 402 L394 402 L380 420 Z" fill="#7d7d7d"/></g></g>')
        o.append(text(380, 444, "Viral Proteins", 20, 900, INK))
    else:
        pts = [(272 + 7 * math.sin(i / 60 * 2 * math.pi * 1.2), 46 + i * 5.2) for i in range(61)]
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        for i in range(2, 60, 3):
            x, y = pts[i]
            c = PEGS[SEQ[(i // 3) % len(SEQ)]]
            o.append(f'<path d="M{x-3:.1f} {y-5:.1f} l-14 0 l-4 5 l4 5 l14 0 Z" fill="{c}"/>')
        o.append(f'<path d="{d}" fill="none" stroke="#111" stroke-width="5" stroke-linecap="round"/>')
        o.append(text(272, 34, "mRNA", 14, 900, INK))
        o.append(f'<g data-s="0" class="ar"><path class="dr" pathLength="1" d="M272 368 L272 384" stroke="#7d7d7d" stroke-width="8" fill="none"/>'
                 f'<g class="hd"><path d="M261 382 L283 382 L272 396 Z" fill="#7d7d7d"/></g></g>')
        o.append(text(240, 416, "Viral Proteins", 15, 900, INK))
    return "".join(o)


def balt_svg(L):
    o = []
    if L == "w":
        W, Hh = 760, 456
        for g, (num, gen, path) in enumerate(BALT):
            x = 114 + g * 99
            s = g + 1
            o.append(f'<g data-go="{s}" data-cur="{s}">' + text(x, 32, "Group " + num, 17.5, 900, INK)
                     + f'<rect class="halo" x="{x-52}" y="44" width="104" height="48" rx="10" fill="#ffe9a8"/>'
                     + f'<rect x="{x-47}" y="50" width="94" height="34" rx="6" fill="{DKGREEN}"/>'
                     + text(x, 73, gen, 14 if len(gen) > 9 else 15, 800, "#fff") + "</g>")
            # the route down to the mRNA: broken round its boxes and labels
            items, y, segs = [], 92, []
            for it in path:
                if it[0] == "box":
                    segs.append((y, y + 18 if not items else y + 14)); y = segs[-1][1]
                    items.append(f'<rect x="{x-44}" y="{y}" width="88" height="32" rx="6" fill="{LTGREEN}"/>' + text(x, y + 22, it[1], 15, 800, "#fff"))
                    y += 32
                else:
                    segs.append((y, y + 30)); y += 30
                    lines = it[1]
                    items.append(text(x, y + 16, lines, 12, 800, INK, italic=len(it) > 2))
                    y += 16 + 14 * len(lines) - 2
            segs.append((y, 296))
            arrow = "".join(f'<path class="dr" pathLength="1" d="M{x} {a} L{x} {b}" stroke="{GREY}" stroke-width="12" fill="none"/>'
                            for a, b in segs)
            arrow += f'<g class="hd"><path d="M{x-23} {292} L{x+23} {292} L{x} {324} Z" fill="{GREY}"/></g>'
            o.append(f'<g data-s="{s}" data-go="{s}"><g class="dim" data-hi="{s} 8"><g class="ar" data-s="{s}">{arrow}</g>{"".join(items)}</g></g>')
        o.append(mrna_line("w"))
        return svg(W, Hh, "".join(o), "P-w", "Baltimore scheme: the seven groups of viruses and how each converts its genome into mRNA and then viral proteins")
    W, Hh = 300, 428
    for g, (num, gen, path) in enumerate(BALT):
        y = 62 + g * 46
        s = g + 1
        bw = 86
        o.append(f'<g data-go="{s}" data-cur="{s}"><rect x="0" y="{y-22}" width="252" height="44" fill="transparent"/>'
                 + text(16, y + 5, num, 13, 900, INK)
                 + f'<rect class="halo" x="31" y="{y-17}" width="{bw+8}" height="34" rx="9" fill="#ffe9a8"/>'
                 + f'<rect x="35" y="{y-13}" width="{bw}" height="26" rx="5" fill="{DKGREEN}"/>'
                 + text(35 + bw / 2, y + 4.5, gen, 12 if len(gen) > 9 else 13, 800, "#fff") + "</g>")
        x = 35 + bw
        segs, items = [], []
        labs = [it for it in path if it[0] == "lab"]
        boxes = [it for it in path if it[0] == "box"]
        for it in boxes:
            segs.append((x, x + 10)); x += 10
            items.append(f'<rect x="{x}" y="{y-11}" width="44" height="22" rx="5" fill="{LTGREEN}"/>' + text(x + 22, y + 4, it[1], 11, 800, "#fff"))
            x += 44
        segs.append((x, 248))
        for j, it in enumerate(labs):
            lines = it[1]
            if len(labs) == 1:
                lx = (x + 248) / 2
            else:
                lx = x + (248 - x) * (j + .5) / len(labs)
            one = " ".join(lines)
            items.append(text(lx, y - 7, one if len(one) < 18 else lines, 9.5, 800, INK, italic=len(it) > 2, lh=10)
                         .replace(f'y="{y-7:.1f}"', f'y="{(y - 7 if len(one) < 18 else y - 16):.1f}"'))
        arrow = "".join(f'<path class="dr" pathLength="1" d="M{a} {y} L{b} {y}" stroke="{GREY}" stroke-width="7" fill="none"/>'
                        for a, b in segs)
        arrow += f'<g class="hd"><path d="M246 {y-10} L246 {y+10} L262 {y} Z" fill="{GREY}"/></g>'
        o.append(f'<g data-s="{s}" data-go="{s}"><g class="dim" data-hi="{s} 8"><g class="ar" data-s="{s}">{arrow}</g>{"".join(items)}</g></g>')
    o.append(text(16, 26, "Group", 10.5, 800, "#6b7383"))
    o.append(text(78, 26, "Genome", 10.5, 800, "#6b7383"))
    o.append(mrna_line("t"))
    return svg(W, Hh, "".join(o), "P-t", "Baltimore scheme: the seven groups of viruses and how each converts its genome into mRNA and then viral proteins")


BALT_STEPS = [
    ("Start", "Whatever its genome, every virus has to present mRNA to the host's ribosomes to get its proteins made. The seven groups differ only in the route."),
    ("I", "Group I, double-stranded DNA: the genome is transcribed straight into mRNA, just like a host gene."),
    ("II", "Group II, single-stranded DNA: the strand is first made double-stranded, and that dsDNA is transcribed."),
    ("III", "Group III, double-stranded RNA: an RNA-dependent RNA polymerase makes mRNA from the RNA genome."),
    ("IV", "Group IV, positive-sense RNA: the genome already has the sense of mRNA, so it is translated as it is."),
    ("V", "Group V, negative-sense RNA: an RNA-dependent RNA polymerase copies the genome into its complement, and that copy is the mRNA."),
    ("VI", "Group VI, RNA with reverse transcriptase: the RNA is copied into ssDNA, then dsDNA, which integrates as a provirus and is transcribed."),
    ("VII", "Group VII, gapped DNA with reverse transcriptase: the gap is repaired, then the host's RNA polymerase II transcribes the DNA."),
    ("All", "Side by side: seven starting points, one meeting point. Every route ends at mRNA, and from there at viral proteins."),
]


def baltimore_block(img):
    return block("mcbbs", "The Baltimore Scheme",
                 [{"name": "", "wide": balt_svg("w"), "tall": balt_svg("t"), "steps": BALT_STEPS}],
                 img=img, maxw=920, hold=2300)


# ------------------------------------------------------------------------------------------- 4-10 replication
def rep_block(spec):
    def mk(img):
        sc = R.scene(spec)
        return block("mcbr" + spec["key"].split("-")[0][-1], spec["title"][0], [sc],
                     img=img, maxw=920)
    return mk


FIXES = [
    ("Two kinds of viral evolution are as antigenic drift and antigenic shift.", "Two kinds of viral evolution are antigenic drift and antigenic shift.", 1),
]


def build(src, out):
    t = open(src, encoding="utf-8").read()
    edits = [("img", "mcb4503-271-primer-01-history-of-virology.png", timeline_block),
             ("img", "mcb4503-271-primer-02-viral-growth-curves.png", growth_block),
             ("img", "mcb4503-271-primer-03-baltimore-scheme.png", baltimore_block)]
    for i, spec in enumerate(R.GROUPS):
        edits.append(("img", f"-{spec['key']}.png", rep_block(spec)))
    res = apply(t, edits, FIXES)
    open(out, "w", encoding="utf-8").write(res)
    print("wrote", out, len(edits), "figures")


if __name__ == "__main__":
    build(*sys.argv[1:3])
