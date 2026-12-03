"""The drawings for cycle.py: the ovary and uterine tube, the uterine lining and the cervical mucus (2026-12-03, redrawn).

The ovary panel follows the chapter's own ovary figure: an almond cut open to show the tunica albuginea, a tan cortex
holding follicles at several stages and a medulla of red and blue vessels, with the uterine tube's fimbriae draped
over its end. The tube is drawn cut open (infundibulum, ampulla, isthmus) so the oocyte can be seen inside it. Every
name sits on a leader line. Geometry is computed here, so moving the ovary or the tube moves everything that hangs
off it; cycle.py's script animates only what changes over the cycle.
"""
import math, random

W, HH = 480, 250
CX, CY, RX, RY, ROT = 156, 140, 114, 60, -12


def ell(t, k=1.0):
    """A point on the ovary's outline (k = 1) or on a smaller copy of it (k < 1), t in degrees."""
    th, t = math.radians(ROT), math.radians(t)
    x, y = RX * k * math.cos(t), RY * k * math.sin(t)
    return (CX + x * math.cos(th) - y * math.sin(th), CY + x * math.sin(th) + y * math.cos(th))


def ell_path(k):
    pts = [ell(a, k) for a in range(0, 360, 6)]
    return "M" + " L".join("%.1f %.1f" % p for p in pts) + "Z"


# the uterine tube's centre line: cubic segments from the infundibulum's mouth to the uterus
TUBE = [((286, 94), (304, 60), (344, 40), (386, 42)),
        ((386, 42), (428, 44), (452, 66), (456, 102)),
        ((456, 102), (460, 136), (458, 172), (466, 222))]


def bez(seg, t):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = seg
    m = 1 - t
    return (m**3 * x0 + 3 * m * m * t * x1 + 3 * m * t * t * x2 + t**3 * x3,
            m**3 * y0 + 3 * m * m * t * y1 + 3 * m * t * t * y2 + t**3 * y3)


def tube_samples(n=160):
    pts = []
    for i, seg in enumerate(TUBE):
        for j in range(n // len(TUBE)):
            pts.append(bez(seg, j / (n // len(TUBE))))
    pts.append(TUBE[-1][3])
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))
    return pts, [l / L[-1] for l in L]


def radius(s):
    """Funnel at the mouth, the wide ampulla for about half the length, then the narrow isthmus."""
    if s < .07:
        return 17 - 6 * (s / .07)
    if s < .5:
        return 11 - 1.4 * (s - .07) / .43
    if s < .64:
        f = (s - .5) / .14
        return 9.6 - 4 * (f * f * (3 - 2 * f))
    return 5.6 - .6 * (s - .64) / .36


def tube_outline(k, pts, ss):
    left, right = [], []
    for i, (p, s) in enumerate(zip(pts, ss)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        r = radius(s) * k
        left.append((p[0] + nx * r, p[1] + ny * r)); right.append((p[0] - nx * r, p[1] - ny * r))
    poly = left + right[::-1]
    return "M" + " L".join("%.1f %.1f" % q for q in poly) + "Z", left, right


def tube_side(off, pts, ss, wig=0.0, per=9.0):
    """A line running along the tube at a fraction of its radius, optionally wavy (the mucosal folds)."""
    out = []
    for i, (p, s) in enumerate(zip(pts, ss)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        r = radius(s) * (off + wig * math.sin(i * 2 * math.pi / per))
        out.append((p[0] + nx * r, p[1] + ny * r))
    return "M" + " L".join("%.1f %.1f" % q for q in out)


def rings(pts, ss):
    """Short strokes across the wall: the smooth muscle that squeezes the oocyte along."""
    o = []
    for i in range(6, len(pts) - 3, 4):
        p, s = pts[i], ss[i]
        a, b = pts[i - 1], pts[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        r = radius(s)
        for sg in (1, -1):
            o.append("M%.1f %.1f L%.1f %.1f" % (p[0] + sg * nx * r * .62, p[1] + sg * ny * r * .62,
                                                p[0] + sg * nx * r * .93, p[1] + sg * ny * r * .93))
    return " ".join(o)


# fingers of the infundibulum: (start on the mouth's rim, control, tip)
FIMB = [((272, 86), (252, 82), (234, 92)),
        ((276, 96), (256, 100), (246, 114)),
        ((282, 102), (268, 116), (262, 134)),
        ((290, 104), (286, 124), (280, 142)),
        ((298, 102), (304, 120), (300, 140)),
        ((302, 96), (318, 108), (322, 124))]

STIGMA = ell(-54, 1.0)                 # where the mature follicle breaks the surface
F_START = ell(-62, .6)                 # where the follicle starts growing, deep in the cortex
F_END = ell(-54, .9)                   # its centre when mature, bulging at the surface
CL_AT = ell(-56, .82)                  # the corpus luteum fills the emptied follicle


def label(x, y, text, to, frm, anchor="middle"):
    """A navy name and a hairline leader from the edge of the words to a dot on the thing it names."""
    return ('<g class="oc-lab"><path class="oc-ld" d="M%.1f %.1f L%.1f %.1f"/><circle class="oc-ldd" cx="%.1f" cy="%.1f" r="1.7"/>'
            '<text x="%.1f" y="%.1f" text-anchor="%s">%s</text></g>' % (frm[0], frm[1], to[0], to[1], to[0], to[1], x, y, anchor, text))


def ovary_svg():
    rnd = random.Random(7)
    pts, ss = tube_samples()
    body, _, _ = tube_outline(1, pts, ss)
    wall, _, _ = tube_outline(.86, pts, ss)
    lumen, _, _ = tube_outline(.56, pts, ss)
    hi = tube_side(.78, pts, ss)
    folds = tube_side(.22, pts, ss, .12, 11) + " " + tube_side(-.22, pts, ss, .12, 13)
    # where the mouth opens: an ellipse across the funnel
    (x0, y0), (x1, y1) = TUBE[0][0], TUBE[0][1]
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))

    # stroma speckle in the cortex
    speck = []
    while len(speck) < 70:
        t, k = rnd.uniform(0, 360), math.sqrt(rnd.uniform(.05, .8))
        x, y = ell(t, k)
        speck.append('<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (x, y, rnd.uniform(.5, 1.1)))
    # primordial follicles round the cortex, clear of the growing one, the vessels and the fimbriae
    prim = []
    for t in list(range(-180, -78, 13)) + list(range(126, 180, 13)) + [40, 58, 74]:
        k = .8 + rnd.uniform(-.04, .03)
        x, y = ell(t, k)
        r = rnd.uniform(2.8, 3.6)
        prim.append('<g transform="translate(%.1f %.1f)"><circle r="%.1f" class="oc-pf"/><circle r="%.1f" class="oc-po"/></g>' % (x, y, r, r * .45))
    # growing follicles: two with a granulosa ring, one with a small antrum
    grow = []
    for t, k, r, antrum in ((-150, .66, 6.5, 0), (150, .66, 7, 0), (-112, .62, 10, 1)):
        x, y = ell(t, k)
        a = ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#oc-antr)" stroke="#c6dcea" stroke-width=".6"/>' % (r * .25, -r * .1, r * .42)) if antrum else ""
        ox = -r * .3 if antrum else 0
        grow.append('<g transform="translate(%.1f %.1f)"><circle r="%.1f" fill="#f0b6bd"/><circle r="%.1f" fill="url(#oc-gran)" class="oc-gc"/>%s'
                    '<circle cx="%.1f" r="%.1f" fill="#fff" stroke="#f1cdd2" stroke-width=".5"/><circle cx="%.1f" r="%.1f" fill="url(#oc-oog)"/></g>'
                    % (x, y, r, r * .84, a, ox, r * .34, ox, r * .26))
    # medulla: an artery and a vein entering at the hilum and branching
    hx, hy = ell(98, 1.02)
    art = ("M%.1f %.1f C %.1f %.1f 150 172 154 150 C 156 138 146 132 128 130 M154 150 C 160 136 172 126 188 124 "
           "M146 131 C 140 124 132 124 122 120 M172 127 C 176 118 184 114 196 112 M154 150 C 166 146 182 146 200 140" % (hx, hy + 6, hx, hy - 10))
    vein = ("M%.1f %.1f C %.1f %.1f 158 174 161 152 C 164 140 156 136 138 138 M161 152 C 168 140 180 132 196 132 "
            "M146 137 C 138 134 128 138 118 136 M180 134 C 186 126 194 124 206 124 M161 152 C 174 152 190 154 204 150" % (hx + 6, hy + 6, hx + 6, hy - 10))
    # the corpus luteum: a folded, wavy body
    star = []
    for i in range(37):
        a = i / 36 * 2 * math.pi
        r = 1 + .16 * math.sin(a * 7) + .05 * math.sin(a * 3)
        star.append("%.3f %.3f" % (r * math.cos(a), .9 * r * math.sin(a)))
    star = "M" + " L".join(star) + "Z"
    rays = " ".join("M0 0 L%.2f %.2f" % (.62 * math.cos(i * 2 * math.pi / 7 + .3), .55 * math.sin(i * 2 * math.pi / 7 + .3)) for i in range(7))
    fimb_d = ["M%d %d Q%d %d %d %d" % (a[0], a[1], c[0], c[1], b[0], b[1]) for a, c, b in FIMB]
    fimb = "".join('<path class="f1" d="%s"/>' % d for d in fimb_d) + "".join('<path class="f2" d="%s"/>' % d for d in fimb_d) + \
           "".join('<path class="f3" d="%s" transform="translate(-.9 -1)"/>' % d for d in fimb_d)
    centre = "M%.1f %.1f " % TUBE[0][0] + " ".join("C%d %d %d %d %d %d" % (s[1][0], s[1][1], s[2][0], s[2][1], s[3][0], s[3][1]) for s in TUBE)
    end = TUBE[-1][3]

    labels = "".join([
        label(32, 64, "Cortex", ell(-158, .8), (34, 69)),
        label(10, 238, "Tunica albuginea", ell(128, .92), (66, 225), "start"),
        label(206, 238, "Medulla", (178, 146), (204, 224)),
        label(262, 38, "Infundibulum", (276, 82), (266, 43)),
        label(384, 16, "Ampulla", (384, 33), (384, 20)),
        label(432, 180, "Isthmus", (453, 176), (436, 176), "end"),
        label(334, 212, "Fimbriae", (321, 128), (344, 198), "start"),
    ])
    lx, ly = 176, 22
    return f'''<svg viewBox="0 0 {W} {HH}" role="img" aria-label="An ovary cut open beside the funnel of a uterine tube. A follicle grows, releases its oocyte and becomes the corpus luteum, and the oocyte travels down the tube toward the uterus.">
<defs>
<radialGradient id="oc-ovs" cx=".42" cy=".35" r=".7"><stop offset="0" stop-color="#f6d3d7"/><stop offset=".7" stop-color="#e6a8b0"/><stop offset="1" stop-color="#cf8590"/></radialGradient>
<radialGradient id="oc-cut" cx=".45" cy=".45" r=".6"><stop offset="0" stop-color="#f7dfc6"/><stop offset=".75" stop-color="#efc9a3"/><stop offset="1" stop-color="#e6b58d"/></radialGradient>
<radialGradient id="oc-med" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ecbfa0" stop-opacity=".85"/><stop offset="1" stop-color="#ecbfa0" stop-opacity="0"/></radialGradient>
<radialGradient id="oc-gran" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#fff4d6"/><stop offset="1" stop-color="#f3d58e"/></radialGradient>
<radialGradient id="oc-antr" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#dcecf8"/></radialGradient>
<radialGradient id="oc-oog" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#ffe3e6"/><stop offset="1" stop-color="#e57f8d"/></radialGradient>
<radialGradient id="oc-clgr" cx=".42" cy=".38" r=".65"><stop offset="0" stop-color="#fff5c2"/><stop offset=".65" stop-color="#f5d469"/><stop offset="1" stop-color="#dcab35"/></radialGradient>
<linearGradient id="oc-tend" gradientUnits="userSpaceOnUse" x1="0" y1="{end[1] - 40}" x2="0" y2="{end[1]}"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fdfbfb"/></linearGradient>
</defs>
<path class="oc-tube" d="{centre}" fill="none" stroke="none"/>
<path d="{body}" fill="#c46c79"/>
<path d="{wall}" fill="#e7a2ac"/>
<path d="{rings(pts, ss)}" stroke="#c97683" stroke-width=".9" stroke-linecap="round" opacity=".55"/>
<path d="{lumen}" fill="#fbe2e5"/>
<path d="{folds}" fill="none" stroke="#efb9c0" stroke-width="1"/>
<path d="{hi}" fill="none" stroke="#f8d3d8" stroke-width="1.6" stroke-linecap="round" opacity=".9"/>
<rect x="{end[0] - 14}" y="{end[1] - 40}" width="28" height="44" fill="url(#oc-tend)"/>
<path d="{ell_path(1.0)}" fill="url(#oc-ovs)" stroke="#b46772" stroke-width="1.4"/>
<path d="{ell_path(.9)}" fill="url(#oc-cut)" stroke="#d9ecf3" stroke-width="2.6"/>
<path d="{ell_path(.9)}" fill="none" stroke="#e4a3ab" stroke-width=".8"/>
<ellipse cx="160" cy="142" rx="58" ry="30" transform="rotate({ROT} 160 142)" fill="url(#oc-med)"/>
<g fill="#dcae86" opacity=".55">{"".join(speck)}</g>
<g class="oc-ves" fill="none" stroke-linecap="round"><path d="{art}" stroke="#c22f3d" stroke-width="2.3"/><path d="{art}" stroke="#f08089" stroke-width=".8" transform="translate(-.5 -.6)"/>
<path d="{vein}" stroke="#2c66b0" stroke-width="2.3"/><path d="{vein}" stroke="#78a8e2" stroke-width=".8" transform="translate(-.5 -.6)"/></g>
<g>{"".join(prim)}</g>
<g>{"".join(grow)}</g>
<g class="oc-clg" opacity="0"><path d="{star}" fill="url(#oc-clgr)" stroke="#c4952b" stroke-width=".06"/><path d="{rays}" stroke="#d9707a" stroke-width=".07" stroke-linecap="round" opacity=".8"/><path class="oc-clp" d="{star}" fill="#f1e8d5" opacity="0"/></g>
<g class="oc-fol"><circle class="oc-th" fill="#efb0b8"/><circle class="oc-gr" fill="url(#oc-gran)" stroke="#e6c06b" stroke-dasharray="1.2 2.3"/><circle class="oc-an" fill="url(#oc-antr)" stroke="#c6dcea" stroke-width=".7"/><circle class="oc-cu" fill="#f6dc9b"/></g>
<g class="oc-fx" fill="#eaf4fc" stroke="#a9c8e4" stroke-width=".5"></g>
<g class="oc-egg"><g class="oc-cor" fill="#fbe7b5" stroke="#dcb766" stroke-width=".4"></g><circle r="4.6" fill="#fff" stroke="#f1cdd2" stroke-width=".7"/><circle r="3.7" fill="url(#oc-oog)"/><circle cx=".8" cy="-.6" r="1.1" fill="#c4505f" opacity=".6"/></g>
<g class="oc-fim" fill="none" stroke-linecap="round">{fimb}</g>
<ellipse cx="{x0 - 1}" cy="{y0 + 2}" rx="15" ry="5.5" transform="rotate({ang + 90:.1f} {x0 - 1} {y0 + 2})" fill="#a9505e" stroke="#e7a2ac" stroke-width="1.6"/>
<g class="oc-cil" stroke="#a9505e" stroke-width=".8" stroke-linecap="round"></g>
<g class="oc-labs">{labels}
<g class="oc-lab oc-dyn"><path class="oc-ld oc-tagl"/><circle class="oc-ldd oc-tagd" r="1.7"/><text class="oc-tag" x="{lx}" y="{ly}" text-anchor="middle"></text></g>
<g class="oc-lab oc-dyn"><path class="oc-ld oc-etl"/><circle class="oc-ldd oc-etd" r="1.7"/><text class="oc-etag" text-anchor="end">Oocyte</text></g>
<text class="oc-to" x="{end[0] + 8}" y="{HH - 6}" text-anchor="end">To uterus &#8595;</text>
</g>
</svg>'''


def lining_svg():
    myo = "".join('<path d="M8 %.1f C 40 %.1f 70 %.1f 100 %.1f S 140 %.1f 158 %.1f"/>' % (y, y - 2, y + 2, y, y - 2, y) for y in (14, 21, 28, 34))
    nuc = "".join('<ellipse cx="%d" cy="%.1f" rx="3.2" ry=".9"/>' % (x, 17.5 + (i % 3) * 7) for i, x in enumerate(range(16, 158, 17)))
    bas = "".join('<circle cx="%d" cy="%d" r=".9"/>' % (x, 42 + (x * 7) % 6) for x in range(11, 158, 6))
    return f'''<svg viewBox="0 0 262 150" role="img" aria-label="Layers of the uterine wall: myometrium, basal layer and a functional layer that thickens and is shed.">
<defs>
<linearGradient id="oc-myo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dfa0a1"/><stop offset="1" stop-color="#cf8487"/></linearGradient>
<linearGradient id="oc-bas" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b6475a"/><stop offset="1" stop-color="#a03a4d"/></linearGradient>
<linearGradient id="oc-fun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ef9eab"/><stop offset="1" stop-color="#f8c6cd"/></linearGradient>
</defs>
<rect x="8" y="8" width="150" height="30" fill="url(#oc-myo)"/>
<g fill="none" stroke="#c27377" stroke-width="1" opacity=".7">{myo}</g>
<g fill="#b8686d" opacity=".55">{nuc}</g>
<rect x="8" y="38" width="150" height="12" fill="url(#oc-bas)"/>
<g fill="#7d2537" opacity=".5">{bas}</g>
<g class="oc-func"><path class="oc-fl" fill="url(#oc-fun)"/>
<g class="oc-art" fill="none" stroke="#c8303f" stroke-width="1.3" stroke-linecap="round"></g>
<g class="oc-gl" fill="none" stroke-linecap="round" stroke-linejoin="round"></g></g>
<g class="oc-drops" fill="#b3263a"></g>
<g class="oc-labs">
<path class="oc-ld" d="M163 23 L150 23"/><circle class="oc-ldd" cx="150" cy="23" r="1.7"/><text x="167" y="27">Myometrium</text>
<path class="oc-ld" d="M163 44 L150 44"/><circle class="oc-ldd" cx="150" cy="44" r="1.7"/><text x="167" y="48">Basal layer</text>
<path class="oc-ld oc-fld"/><circle class="oc-ldd oc-fldd" cx="150" r="1.7"/><text class="oc-fll" x="167">Functional</text><text class="oc-fll2" x="167">layer</text>
</g>
</svg>'''


def mucus_svg():
    rnd = random.Random(4)
    strands = "".join(f'<path d="M{rnd.uniform(12,160):.0f} {rnd.uniform(19,45):.0f} Q{rnd.uniform(12,160):.0f} {rnd.uniform(19,45):.0f} {rnd.uniform(12,160):.0f} {rnd.uniform(19,45):.0f}"/>' for _ in range(30))
    blobs = "".join(f'<circle cx="{rnd.uniform(14,158):.0f}" cy="{rnd.uniform(21,43):.0f}" r="{rnd.uniform(1.2,2.4):.1f}"/>' for _ in range(16))
    return f'''<svg viewBox="0 0 262 66" role="img" aria-label="The cervical canal holding mucus that is thick and sticky most of the cycle and watery about midway.">
<defs><linearGradient id="oc-cw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2a0a9"/><stop offset="1" stop-color="#f1c2c8"/></linearGradient>
<linearGradient id="oc-cw2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e2a0a9"/><stop offset="1" stop-color="#f1c2c8"/></linearGradient></defs>
<rect x="8" y="4" width="156" height="13" rx="3" fill="url(#oc-cw)"/><rect x="8" y="47" width="156" height="13" rx="3" fill="url(#oc-cw2)"/>
<rect x="8" y="17" width="156" height="30" fill="#f6fafe"/>
<g class="oc-thick"><g fill="none" stroke="#8fa6c6" stroke-width="1.5" stroke-linecap="round" opacity=".85">{strands}</g><g fill="#c9d6e8" stroke="#8fa6c6" stroke-width=".6">{blobs}</g></g>
<g class="oc-thin" fill="none" stroke="#9fc0ea" stroke-width="1.6" stroke-linecap="round"></g>
<text class="oc-m1" x="172" y="30"></text><text class="oc-m2" x="172" y="44"></text>
</svg>'''


CONST = {"fs": F_START, "fe": F_END, "st": STIGMA, "cl": CL_AT, "mouth": TUBE[0][0],
         "tips": [list(b) for _, _, b in FIMB], "tag": [176, 22]}
