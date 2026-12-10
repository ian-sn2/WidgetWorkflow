"""MCB3020-A primer (Spring '27, 271), FULL edition: figures added from the prose (2026-12-10).

    python scripts/primers271/mcb3020a.py SRC_FULL.html OUT_FULL.html

The page has no images, so every figure is added after the paragraph or list that describes it:

1  The Gram stain, after the list of differential stains (shared with MCB2000-A and MCB3020B).
2  The bacterial growth curve, after the list of its four phases (shared with MCB2000-A).
3  Crossing the membrane, after the list of transport systems: simple diffusion, facilitated diffusion, active
   transport driven by the proton motive force, and group translocation, one at a time on one bilayer.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcb_common import (apply, arrow, block, growth_block, gram_block, svg, text, INK, LAV_D)   # noqa: E402

RED = "#c0262d"
ORANGE, ORANGE_D = "#f2a33a", "#a8650c"
GREEN, GREEN_D = "#4caf50", "#23692a"
BLUE, BLUE_D = "#5b8fd6", "#2f5f9e"
BROWN = "#c98a3c"


def bilayer(x0, x1, y, h):
    """A phospholipid bilayer from x0 to x1, top at y, h tall: two rows of heads with their tails."""
    o = [f'<rect x="{x0}" y="{y+4}" width="{x1-x0}" height="{h-8}" fill="#fdf3d8"/>']
    n = int((x1 - x0) // 8)
    for i in range(n):
        x = x0 + 4 + i * 8
        o.append(f'<path d="M{x-1.3} {y+5} L{x-1.3} {y+h/2-1} M{x+1.3} {y+5} L{x+1.3} {y+h/2-1} '
                 f'M{x-1.3} {y+h/2+1} L{x-1.3} {y+h-5} M{x+1.3} {y+h/2+1} L{x+1.3} {y+h-5}" stroke="#d6b97a" stroke-width="1"/>')
        o.append(f'<circle cx="{x}" cy="{y+3.4}" r="3.4" fill="#e9a23b"/><circle cx="{x}" cy="{y+h-3.4}" r="3.4" fill="#e9a23b"/>')
    return "".join(o)


def mol(kind, x, y, sc=1.0):
    if kind == "lipo":      # small, lipid-soluble
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4.4*sc:.1f}" fill="{ORANGE}" stroke="{ORANGE_D}" stroke-width="1.2"/>'
    if kind == "polar":
        r = 5 * sc
        return f'<rect x="{x-r:.1f}" y="{y-r:.1f}" width="{2*r:.1f}" height="{2*r:.1f}" rx="2" fill="{GREEN}" stroke="{GREEN_D}" stroke-width="1.2"/>'
    if kind == "nut":
        r = 5.6 * sc
        return (f'<path d="M{x:.1f} {y-r:.1f} L{x+r:.1f} {y:.1f} L{x:.1f} {y+r:.1f} L{x-r:.1f} {y:.1f} Z" fill="#3aa6b9" '
                f'stroke="#1d6e7c" stroke-width="1.2"/>')
    if kind == "h":
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{8.5*sc:.1f}" fill="#fde3e3" stroke="{RED}" stroke-width="1.2"/>'
                + text(x, y + 2.4 * sc, "H⁺", 6.5 * sc, 900, RED))
    if kind in ("glc", "glcp"):
        r = 6 * sc
        import math
        pts = " ".join(f"{x + r*math.cos(math.radians(60*i+30)):.1f},{y + r*math.sin(math.radians(60*i+30)):.1f}" for i in range(6))
        g = f'<polygon points="{pts}" fill="#f7e27a" stroke="#9a7d0a" stroke-width="1.2"/>'
        if kind == "glcp":
            g += (f'<circle cx="{x+r+3:.1f}" cy="{y-r+1:.1f}" r="{6.5*sc:.1f}" fill="{BROWN}" stroke="#7a4f17" stroke-width="1"/>'
                  + text(x + r + 3, y - r + 3.1 * sc, "P", 6 * sc, 900, "#fff"))
        return g
    raise ValueError(kind)


def scatter(kind, cx, y0, y1, half, n, seed, sc=1.0):
    r = random.Random(seed)
    pts = []
    tries = 0
    while len(pts) < n:
        x, y = r.uniform(cx - half, cx + half), r.uniform(y0, y1)
        tries += 1
        if all((x - a) ** 2 + (y - b) ** 2 > (196 if tries < 800 else 120) for a, b in pts):
            pts.append((x, y))
    return "".join(mol(kind, x, y, sc) for x, y in pts)


def protein(cx, y, h, color, stroke, gap=14, w=17):
    return (f'<rect x="{cx-gap/2-w:.1f}" y="{y-9}" width="{w}" height="{h+18}" rx="7" fill="{color}" stroke="{stroke}" stroke-width="1.4"/>'
            f'<rect x="{cx+gap/2:.1f}" y="{y-9}" width="{w}" height="{h+18}" rx="7" fill="{color}" stroke="{stroke}" stroke-width="1.4"/>')


LANES = [("Simple diffusion", "lipo"), ("Facilitated diffusion", "polar"), ("Active transport", "nut"),
         ("Group translocation", "glc")]


def lane(k, cx, my, lw, small):
    """Lane k centred on cx; the bilayer's top is at my. Outside the cell is above it, the cytoplasm below."""
    h = 26
    half = lw / 2 - 12
    o = []
    o.append(bilayer(cx - lw / 2 + 4, cx + lw / 2 - 4, my, h))
    top0, top1 = my - 54, my - 14        # outside band
    in0, in1 = my + h + 14, my + h + 54  # cytoplasm band
    name, kind = LANES[k]
    fs = 11.5 if small else 13
    o.append(text(cx, my - (88 if small else 84), name if not small else name.split(" ", 1), fs, 900, INK, lh=fs * 1.1))
    sm = .9 if small else 1
    side = half - 12   # molecules keep clear of the arrow running down the lane's middle
    def both(kind_, n_out, n_in, seed):
        left_o = scatter(kind_, cx - half / 2 - 6, top0, top1, side / 2 - 2, (n_out + 1) // 2, seed, sm)
        right_o = scatter(kind_, cx + half / 2 + 6, top0, top1, side / 2 - 2, n_out // 2, seed + 1, sm)
        left_i = scatter(kind_, cx - half / 2 - 6, in0, in1, side / 2 - 2, (n_in + 1) // 2, seed + 2, sm) if n_in else ""
        right_i = scatter(kind_, cx + half / 2 + 6, in0, in1, side / 2 - 2, n_in // 2, seed + 3, sm) if n_in else ""
        return left_o + right_o + left_i + right_i
    a0, a1 = (cx, my - 52), (cx, my + h + 54)
    if kind == "lipo":
        o.append(both("lipo", 8, 2, 10 + k))
        o.append(arrow(a0, a1, k, ORANGE_D, 5, flow=True))
        o.append(mol("lipo", cx, my + h / 2, sm))
    elif kind == "polar":
        o.append(both("polar", 8, 2, 20 + k))
        o.append(protein(cx, my, h, "#cfe0f6", BLUE_D))
        o.append(arrow(a0, a1, k, GREEN_D, 5, flow=True))
    elif kind == "nut":
        o.append(scatter("nut", cx - half / 2 - 6, top0, top1, side / 2 - 2, 2, 30 + k, sm)
                 + scatter("nut", cx - half / 2 - 6, in0, in1, side / 2 - 2, 4, 32 + k, sm)
                 + scatter("nut", cx + half / 2 + 6, in0, in1, side / 2 - 2, 4, 33 + k, sm))
        o.append(protein(cx, my, h, "#e6d4f7", LAV_D))
        o.append(arrow(a0, a1, k, "#1d6e7c", 5, flow=True))
        # the protons that pay for it, coming in down their own gradient
        hx = cx + 15.5
        if small:
            o.append(mol("h", hx + 10, my - 50, sm) + mol("h", hx + 26, my - 38, sm) + mol("h", hx + 8, my - 30, sm))
        else:
            o.append(mol("h", hx + 12, my - 50, sm) + mol("h", hx + 30, my - 36, sm) + mol("h", hx + 10, my - 28, sm)
                     + mol("h", hx + 32, my - 57, sm))
        o.append(arrow((hx, my - 26), (hx, my + h + 26), k, RED, dotted=True, flow=False))
    else:
        o.append(both("glc", 7, 0, 40 + k))
        o.append(scatter("glcp", cx - half / 2 - 6, in0, in1, side / 2 - 2, 3, 47, sm)
                 + scatter("glcp", cx + half / 2 + 6, in0, in1, side / 2 - 2, 3, 48, sm))
        o.append(protein(cx, my, h, "#f6dfc2", "#8a5a12"))
        o.append(arrow(a0, a1, k, "#9a7d0a", 5, flow=True))
    # how much there is on each side: the gradient, in words
    lab = {"lipo": ("high", "low"), "polar": ("high", "low"), "nut": ("low", "high"), "glc": ("high", "glucose low")}[kind]
    fs2 = 10.5 if small else 11.5
    o.append(text(cx + lw / 2 - 6, my - (66 if small else 68), lab[0], fs2, 800, "#5a6b80", "end"))
    o.append(text(cx + lw / 2 - 6, in1 + 21, lab[1], fs2, 800, "#5a6b80", "end"))
    return f'<g data-s="{k}" data-hi="{k} 4" class="dim">{"".join(o)}</g>'


def transport_svg(L):
    o = []
    if L == "w":
        W, Hh, lw = 760, 280, 168
        my = 118
        xs = [124, 300, 476, 652]
        o.append(text(32, my - 40, ["Outside", "the cell"], 12, 800, "#5a6b80", "middle"))
        o.append(text(32, my + 74, ["Inside", "the cell"], 12, 800, "#5a6b80", "middle"))
        for k, x in enumerate(xs):
            o.append(lane(k, x, my, lw, False))
        # what pays for active transport
        o.append(f'<g data-s="2" data-hi="2 4" class="dim">' + text(476, my + 128, "driven by the proton motive force", 11.5, 800, RED)
                 + "</g>")
        o.append(f'<g data-s="3" data-hi="3 4" class="dim">' + text(652, my + 128, "glucose enters as glucose-P", 11.5, 800, "#8a5a12")
                 + "</g>")
        o.append(f'<g data-s="0" data-hi="0 1 4" class="dim">' + text(212, my + 128, "no energy needed", 11.5, 800, "#2f7a3c") + "</g>")
        o.append(f'<path data-s="1" d="M{124-60} {my+114} L{300+60} {my+114}" stroke="#2f7a3c" stroke-width="1.4" fill="none"/>')
    else:
        W, Hh, lw = 300, 476, 140
        xs = [(76, 116), (224, 116), (76, 344), (224, 344)]
        for k, (x, my) in enumerate(xs):
            o.append(lane(k, x, my, lw, True))
        o.append(f'<g data-s="2" data-hi="2 4" class="dim">' + text(76, 470, ["proton motive force"], 10.5, 800, RED) + "</g>")
        o.append(f'<g data-s="3" data-hi="3 4" class="dim">' + text(224, 470, "enters as glucose-P", 10.5, 800, "#8a5a12") + "</g>")
        o.append(f'<g data-s="0" data-hi="0 1 4" class="dim">' + text(150, 236, "no energy needed", 10.5, 800, "#2f7a3c") + "</g>")
        o.append(text(150, 14, "outside the cell above each membrane, inside below", 10, 700, "#5a6b80"))
    return svg(W, Hh, "".join(o), "P-" + L,
               "Four ways across the cell membrane: simple diffusion, facilitated diffusion, active transport and group translocation")


TRANSPORT_STEPS = [
    ("Simple diffusion", "Small, lipid-soluble molecules slip straight through the oily middle of the bilayer, from where they are crowded to where they are scarce. No protein and no energy are needed."),
    ("Facilitated diffusion", "A polar molecule cannot cross the bilayer's oily core, so a transport protein gives it a path. It still only runs downhill, from high to low, so it costs nothing."),
    ("Active transport", "Now the cell pulls in a nutrient that is already more plentiful inside. Protons flowing in down their own gradient, the proton motive force, pay for the uphill move."),
    ("Group translocation", "The PTS changes glucose into glucose-phosphate as it brings it in. Free glucose inside stays low, so the gradient pulling more in never evens out."),
    ("Compare", "Only the first two run downhill on their own. Active transport and group translocation both spend energy, which is how a cell stocks up on nutrients that are scarce outside."),
]


def transport_block():
    return block("mcbmem", "Crossing the Cell Membrane",
                 [{"name": "", "wide": transport_svg("w"), "tall": transport_svg("t"), "steps": TRANSPORT_STEPS}], maxw=900)


def build(src, out):
    t = open(src, encoding="utf-8").read()
    edits = [
        ("after", "Examples include capsule, endospore, and flagellar stains.</li>\n</ul>", gram_block("mcbgram", "Alcohol")),
        ("after", "the death rate exceeds the growth rate, and the population declines in number.</li>\n</ul>",
         growth_block("mcbgrow", None, "Log of number of cells")),
        ("after", "which chemically alters glucose as it enters the cell.</li>\n</ul>", transport_block()),
    ]
    res = apply(t, edits)
    open(out, "w", encoding="utf-8").write(res)
    print("wrote", out, len(edits), "figures")


if __name__ == "__main__":
    build(*sys.argv[1:3])
