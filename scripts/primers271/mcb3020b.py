"""MCB3020B primer (Spring '27, 271), FULL edition: figures added from the prose (2026-12-10).

    python scripts/primers271/mcb3020b.py SRC_FULL.html OUT_FULL.html

The page has no images, so every figure is added after the paragraph or list that describes it:

1  The Gram stain, after the list of stains (shared with MCB2000-A and MCB3020-A), with this page's
   "alcohol or acetone" as the decolorizer.
2  The cell envelope, after the list of its layers: a Gram-positive and a Gram-negative envelope built from the
   membrane outward, with the ~25 and ~5 peptidoglycan layers the page's table gives.
3  Virus, nucleocapsid, virion and viroid, after the paragraph on viroids: genome, capsid and envelope added one at
   a time, then a viroid's bare ring of RNA beside it for scale.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcb_common import apply, block, gram_block, svg, text, INK, RNA_D   # noqa: E402

HEAD, TAIL, CORE = "#e9a23b", "#d6b97a", "#fdf3d8"
PG, PG_D = "#e3ecc6", "#7f9a37"
GREY = "#5a6b80"


def bilayer(x0, x1, y, h=26, s=None):
    o = [f'<rect x="{x0}" y="{y+4}" width="{x1-x0}" height="{h-8}" fill="{CORE}"/>']
    n = int((x1 - x0) // 8)
    for i in range(n):
        x = x0 + 4 + i * 8
        o.append(f'<path d="M{x-1.3} {y+5} L{x-1.3} {y+h/2-1} M{x+1.3} {y+5} L{x+1.3} {y+h/2-1} M{x-1.3} {y+h/2+1} '
                 f'L{x-1.3} {y+h-5} M{x+1.3} {y+h/2+1} L{x+1.3} {y+h-5}" stroke="{TAIL}" stroke-width="1"/>'
                 f'<circle cx="{x}" cy="{y+3.4}" r="3.4" fill="{HEAD}"/><circle cx="{x}" cy="{y+h-3.4}" r="3.4" fill="{HEAD}"/>')
    return "".join(o)


def wall(x0, x1, y0, y1, n):
    """Peptidoglycan: n stacked strands with short cross-links."""
    o = [f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{PG}"/>']
    step = (y1 - y0) / n
    for i in range(n):
        y = y0 + step * (i + .5)
        o.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{PG_D}" stroke-width="1.3"/>')
        if i < n - 1:
            off = 9 if i % 2 else 3
            for x in range(int(x0 + off), int(x1), 14):
                o.append(f'<line x1="{x}" y1="{y:.1f}" x2="{x}" y2="{y+step:.1f}" stroke="{PG_D}" stroke-width=".9" stroke-opacity=".7"/>')
    return "".join(o)


def env_svg(L):
    o = []
    if L == "w":
        W, pl, pr, ql, qr, cx, fs = 760, (36, 262), None, (498, 724), None, 380, 13
    else:
        W, pl, pr, ql, qr, cx, fs = 300, (6, 98), None, (202, 294), None, 150, 10.5
    Hh = 338
    P, Q = pl, ql
    # titles
    o.append(text((P[0] + P[1]) / 2, 22, "Gram-positive", fs + 2, 900, INK))
    o.append(text((Q[0] + Q[1]) / 2, 22, "Gram-negative", fs + 2, 900, INK))
    # step 0: cytoplasm and the plasma membrane
    s0 = []
    for a, b in (P, Q):
        s0.append(f'<rect x="{a}" y="296" width="{b-a}" height="34" rx="4" fill="#e6f2ff"/>')
        s0.append(bilayer(a, b, 266))
        w = b - a
        s0.append(f'<rect x="{a+w*.28:.1f}" y="260" width="16" height="38" rx="7" fill="#9cc0ea" stroke="#2f5f9e" stroke-width="1.3"/>')
        s0.append(f'<ellipse cx="{a+w*.72:.1f}" cy="296" rx="11" ry="6" fill="#9cc0ea" stroke="#2f5f9e" stroke-width="1.3"/>')
    o.append(f'<g data-s="0">{"".join(s0)}</g>')
    # step 1: peptidoglycan, ~25 layers against ~5
    cf = fs if L == "w" else 9.5
    pw = len("~25 layers") * cf * .6 + 12
    o.append(f'<g data-s="1">{wall(P[0], P[1], 148, 262, 25)}'
             f'<rect x="{(P[0]+P[1])/2-pw/2:.1f}" y="194" width="{pw:.1f}" height="24" rx="12" fill="#fff" fill-opacity=".9"/>'
             + text((P[0] + P[1]) / 2, 210, "~25 layers", cf, 900, "#4d6119") + "</g>")
    pw5 = len("~5 layers") * cf * .6 + 10
    o.append(f'<g data-s="1">{wall(Q[0], Q[1], 238, 262, 5)}'
             f'<rect x="{(Q[0]+Q[1])/2-pw5/2:.1f}" y="240" width="{pw5:.1f}" height="20" rx="10" fill="#fff" fill-opacity=".92"/>'
             + text((Q[0] + Q[1]) / 2, 254.5, "~5 layers", cf, 900, "#4d6119") + "</g>")
    # step 2: teichoic acids (Gram-positive); outer membrane with LPS (Gram-negative)
    ta = []
    w = P[1] - P[0]
    for f in ([.1, .29, .71, .9] if L == "w" else [.06, .94]):
        x = P[0] + w * f
        pts = [(x + (3 if j % 2 else -3), 252 - j * 15.7) for j in range(8)]
        ta.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="#7d3c98" stroke-width="2.4"/>'
                  f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.6" fill="#7d3c98"/>')
    o.append(f'<g data-s="2">{"".join(ta)}</g>')
    lps = []
    w = Q[1] - Q[0]
    for i in range(int(w // 14)):
        x = Q[0] + 7 + i * 14
        lps.append(f'<line x1="{x}" y1="204" x2="{x}" y2="182" stroke="#3a7d44" stroke-width="2"/>'
                   f'<circle cx="{x}" cy="180" r="3" fill="#3a7d44"/><circle cx="{x}" cy="174" r="2.6" fill="#3a7d44"/>')
    o.append(f'<g data-s="2">{bilayer(Q[0], Q[1], 204)}{"".join(lps)}</g>')
    # step 3: S-layer tiles
    def tiles(a, b, y):
        g = f'<rect x="{a}" y="{y}" width="{b-a}" height="18" fill="#dfe7f2"/>'
        for x in range(int(a) + 2, int(b) - 10, 13):
            g += f'<rect x="{x}" y="{y+3}" width="10" height="12" rx="2" fill="#8fa6c8" stroke="#4a6690" stroke-width="1"/>'
        return g
    o.append(f'<g data-s="3">{tiles(P[0], P[1], 120)}{tiles(Q[0], Q[1], 150)}</g>')
    # step 4: glycocalyx, a loose coat of polysaccharide strands
    def coat(a, b, y0, y1, seed):
        r = random.Random(seed)
        g = f'<rect x="{a}" y="{y0}" width="{b-a}" height="{y1-y0}" rx="10" fill="#eef7e4" stroke="#9cc27a" stroke-dasharray="5 4"/>'
        for _ in range(int((b - a) / 9)):
            x = r.uniform(a + 6, b - 6); y = r.uniform(y0 + 8, y1 - 8)
            g += (f'<path d="M{x-7:.1f} {y:.1f} q 3.5 -5 7 0 t 7 0" fill="none" stroke="#6f9e4a" stroke-width="1.5"/>')
        return g
    o.append(f'<g data-s="4">{coat(P[0], P[1], 54, 116, 3)}{coat(Q[0], Q[1], 88, 146, 4)}</g>')
    # the label column, with leaders to each side
    lab = [  # (step, label lines (wide), label lines (tall), y, left target y, right target y)
        (0, ["Cytoplasm"], ["Cytoplasm"], 318, 313, 313),
        (0, ["Plasma membrane"], ["Plasma", "membrane"], 283, 279, 279),
        (1, ["Peptidoglycan wall"], ["Peptido-", "glycan"], 246, 242, 250),
        (2, ["Outer membrane"], ["Outer", "membrane"], 213, None, 217),
        (2, ["LPS"], ["LPS"], 182, None, 178),
        (2, ["Teichoic acids"], ["Teichoic", "acids"], 142, 140, None),
        (3, ["S-layer"], ["S-layer"], 112, 129, 159),
        (4, ["Glycocalyx"], ["Glycocalyx"], 72, 85, 117),
    ]
    for s, lw_, lt_, y, tl, tr in lab:
        lines = lw_ if L == "w" else lt_
        tw = max(len(l) for l in lines) * fs * .56
        nl = len(lines)
        mid = y - 4 + (nl - 1) * fs * .59
        g = text(cx, y, lines, fs, 800, INK)
        for side, tgt in ((-1, tl), (1, tr)):
            if tgt is None:
                continue
            x0 = cx + side * (tw / 2 + 5)
            x1 = P[1] + 2 if side < 0 else Q[0] - 2
            g += f'<line x1="{x0:.1f}" y1="{mid:.1f}" x2="{x1}" y2="{tgt}" stroke="{GREY}" stroke-width="1.1"/>'
            g += f'<circle cx="{x1}" cy="{tgt}" r="2.2" fill="{GREY}"/>'
        o.append(f'<g data-s="{s}">{g}</g>')
    return svg(W, Hh, "".join(o), "P-" + L,
               "Gram-positive and Gram-negative cell envelopes built layer by layer from the plasma membrane outward")


ENV_STEPS = [
    ("Plasma membrane", "Both kinds start from the same plasma membrane: a phospholipid bilayer with proteins set in it or resting on it, stiffened by hopanoids rather than cholesterol."),
    ("Cell wall", "Peptidoglycan wraps the membrane in both, but a Gram-positive wall stacks about 25 layers of it against about 5 in a Gram-negative wall."),
    ("Teichoic acids and outer membrane", "Only Gram-positive walls carry teichoic acids. Only Gram-negative cells add a second, outer membrane, studded with lipopolysaccharide (LPS), outside their thin wall."),
    ("S-layer", "Many bacteria and archaea add an S-layer on top: a regular, self-assembling lattice of protein or glycoprotein tiles."),
    ("Glycocalyx", "Outermost of all, some bacteria coat themselves in a glycocalyx of polysaccharide, held tight as a capsule or loose as a slime layer."),
]


def env_block():
    return block("mcbenv", "Building the Bacterial Cell Envelope",
                 [{"name": "", "wide": env_svg("w"), "tall": env_svg("t"), "steps": ENV_STEPS}], maxw=880)


# ------------------------------------------------------------------------------------------------ virus and viroid
GEN = "#2a6fb0"


def genome(cx, cy, r, n=7):
    pts = []
    for i in range(241):
        t = 2 * math.pi * i / 240
        rr = r * (.55 + .4 * math.sin(n * t + .6))
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    return f'<path d="{d}" fill="none" stroke="{GEN}" stroke-width="2.6" stroke-linejoin="round"/>'


def capsid(cx, cy, R):
    o = []
    corners = [(cx + R * math.cos(math.radians(60 * i - 90)), cy + R * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    o.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in corners)}" fill="#fff6e8" stroke="#c98a3c" stroke-width="2"/>')
    for i in range(6):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 6]
        for j in range(5):
            t = j / 5
            o.append(f'<circle cx="{x0+(x1-x0)*t:.1f}" cy="{y0+(y1-y0)*t:.1f}" r="{R*.1:.1f}" fill="#f2c28a" stroke="#a8650c" stroke-width="1.1"/>')
    return "".join(o)


def envelope(cx, cy, R):
    o = [f'<circle cx="{cx}" cy="{cy}" r="{R-4}" fill="none" stroke="{CORE}" stroke-width="9"/>']
    # the two rows of lipid heads as round-capped dashes: two elements instead of a hundred and seventy circles,
    # so the envelope's fade stays smooth
    for rr in (R + 1, R - 9):
        n = round(2 * math.pi * rr / 7.5)
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{HEAD}" stroke-width="5.8" stroke-linecap="round" '
                 f'pathLength="{n}" stroke-dasharray="0 1"/>')
    return "".join(o)


def viroid(cx, cy, r):
    pts = []
    for i in range(121):
        t = 2 * math.pi * i / 120
        rr = r * (1 + .12 * math.sin(9 * t))
        pts.append((cx + rr * 1.5 * math.cos(t), cy + rr * .62 * math.sin(t)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    return f'<path d="{d}" fill="none" stroke="{RNA_D}" stroke-width="2.6" stroke-linejoin="round"/>'


def virus_svg(L):
    o = []
    if L == "w":
        W, Hh, vx, vy, R, fs = 760, 270, 210, 140, 100, 13
        lx = 340
        labs = [(0, "Genome: DNA or RNA", 160, (vx + 26, vy + 16)),
                (1, "Capsid (protein coat)", 98, (vx + 54, vy - 40)),
                (2, "Envelope (lipid membrane)", 52, (vx + 64, vy - 74))]
        rx, ry = 640, 150
    else:
        W, Hh, vx, vy, R, fs = 300, 372, 190, 112, 92, 11
        lx = None
        labs = [(0, ["Genome:", "DNA or RNA"], 156, (vx - 18, vy + 20)),
                (1, ["Capsid"], 96, (vx - 50, vy - 22)),
                (2, ["Envelope"], 30, (vx - 52, vy - 72))]
        rx, ry = 150, 310
    o.append(f'<g data-s="0" class="pop">{genome(vx, vy, R * .42)}</g>')
    o.append(f'<g data-s="1" class="pop">{capsid(vx, vy, R * .7)}{genome(vx, vy, R * .42)}</g>')
    o.append(f'<g data-s="2" class="pop">{envelope(vx, vy, R)}</g>')
    for s, lab, y, (tx, ty) in labs:
        if L == "w":
            g = text(lx, y, lab, fs, 800, INK, "start")
            x0 = lx - 6
        else:
            g = text(8, y, lab, fs, 800, INK, "start")
            x0 = 8 + max(len(l) for l in lab) * fs * .6 + 6
        yy = y - 4 if (L == "w" or len(lab) == 1) else y + 3
        g += f'<line x1="{x0:.1f}" y1="{yy}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{GREY}" stroke-width="1.1"/><circle cx="{tx:.1f}" cy="{ty:.1f}" r="2.4" fill="{GREY}"/>'
        o.append(f'<g data-s="{s}" class="pop">{g}</g>')
    # what the particle is called at each stage
    if L == "w":
        o.append(f'<g data-s="1" data-u="2" class="pop">' + text(vx, vy + R + 24, "Nucleocapsid", 15, 900, "#a8650c") + "</g>")
        o.append(f'<g data-s="2" class="pop">' + text(vx, vy + R + 24, "Enveloped virion", 15, 900, "#a8650c") + "</g>")
        o.append(f'<g data-s="3"><line x1="520" y1="40" x2="520" y2="240" stroke="#c6d6e6" stroke-width="1.5"/></g>')
        o.append(f'<g data-s="3" class="pop">{viroid(rx, ry, 16)}' + text(rx, 104, "Viroid", 15, 900, RNA_D)
                 + text(rx, 196, ["RNA only: closed, circular,", "single-stranded"], 12.5, 800, INK) + "</g>")
    else:
        o.append(f'<g data-s="1" data-u="2" class="pop">' + text(vx, vy + R + 22, "Nucleocapsid", 13.5, 900, "#a8650c") + "</g>")
        o.append(f'<g data-s="2" class="pop">' + text(vx, vy + R + 22, "Enveloped virion", 13.5, 900, "#a8650c") + "</g>")
        o.append(f'<g data-s="3"><line x1="20" y1="244" x2="280" y2="244" stroke="#c6d6e6" stroke-width="1.5"/></g>')
        o.append(f'<g data-s="3" class="pop">{viroid(rx, ry, 14)}' + text(rx, 276, "Viroid", 13.5, 900, RNA_D)
                 + text(rx, 344, ["RNA only: closed, circular,", "single-stranded"], 11.5, 800, INK) + "</g>")
    return svg(W, Hh, "".join(o), "P-" + L, "A virus particle built from genome, capsid and envelope, beside a viroid's small ring of RNA")


VIRUS_STEPS = [
    ("Genome", "At the core is the genome: one or more molecules of DNA or RNA, carrying the instructions a host cell will be made to copy."),
    ("Capsid", "A protein coat, the capsid, closes around the genome. Genome plus capsid is a nucleocapsid, and for the simplest viruses that is the whole particle."),
    ("Envelope", "Some viruses wrap the nucleocapsid in a lipid envelope too. Either way the finished particle is a virion: it lasts outside a cell but cannot reproduce there."),
    ("Viroid", "A viroid is only a small closed ring of single-stranded RNA, with no capsid, no envelope and no genes for any protein, and far less RNA than a virus carries."),
]


def virus_block():
    return block("mcbvir", "Virion, Nucleocapsid and Viroid",
                 [{"name": "", "wide": virus_svg("w"), "tall": virus_svg("t"), "steps": VIRUS_STEPS}], maxw=880)


FIXES = [
    ("<li>Unique cytosketal elements, which", "<li>Unique cytoskeletal elements, which", 1),
    ("The Golgi apparatus is a membraneous organelle", "The Golgi apparatus is a membranous organelle", 1),
]


def build(src, out):
    t = open(src, encoding="utf-8").read()
    edits = [
        ("after", "Examples include endospore, capsule, and flagellar stains.</li>\n            </ul>\n        </li>\n    </ul>",
         gram_block("mcbgram", "Alcohol or acetone")),
        ("after", "Examples of glycocalyx structures include capsules and slime layers.</li>\n    </ul>", env_block()),
        ("after", "viroid RNA is much smaller than the DNA or RNA molecules found in viruses.</p>", virus_block()),
    ]
    res = apply(t, edits, FIXES)
    open(out, "w", encoding="utf-8").write(res)
    print("wrote", out, len(edits), "figures")


if __name__ == "__main__":
    build(*sys.argv[1:3])
