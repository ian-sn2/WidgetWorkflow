"""MCB4503 primer: the seven replication figures (Baltimore Groups I to VII) as one shared stepper style.

Each figure follows its own course figure: the same molecules, enzymes, arrows and example virus, in the same
places, built one event at a time. Lavender process arrows draw themselves and carry a moving flow while their step
is current; dotted arrows from Viral Proteins mark the viral enzymes, as the figures draw them. Strand colours are
used one way throughout: DNA blue, RNA green, the positive-sense strand darker with its arrow to the right and the
negative-sense strand lighter with its arrow to the left. (The Group II figure colours its two single strands the
other way round from Groups VI and VII; here all seven agree.)
"""
import math
from mcb_common import (arrow, glyph, node, svg, text, virion, INK, LAV_D)

# trim radii (rx, ry) of each kind, for arrows that stop short of what they point at
RAD = {"dsDNA": (40, 18), "gapDNA": (40, 18), "dsRNA": (40, 18), "ssDNA+": (36, 15), "ssDNA-": (36, 15),
       "ssRNA+": (36, 15), "ssRNA-": (36, 15), "mRNA": (52, 34), "proteins": (28, 28), "virus": (44, 44)}


def trim(kind, ux, uy, pad=7):
    rx, ry = RAD[kind]
    return 1 / math.sqrt((ux / rx) ** 2 + (uy / ry) ** 2) + pad


def render(spec, L):
    """L = 'w' (wide) or 't' (tall). The tall layout draws everything at 0.85 and uses the page's own shorthand
    (ds, ss, (+), (-)) in its labels, so a phone keeps 11-12px type."""
    big = L == "w"
    sc = 1.0 if big else .85
    fs = 13 if big else 12
    efs = 11.5 if big else 10.5
    nodes = {}
    boxes = {}   # each node label's box, so no arrow starts or ends across its own label
    out = []
    for nd in spec["nodes"]:
        nid, kind, s = nd["id"], nd["kind"], nd["s"]
        x, y = nd[L]
        nodes[nid] = (kind, x, y, nd)
        rx, ry = RAD[kind]
        if kind == "virus":
            vr = 34 * sc
            inner = f'<circle class="halo" cx="{x}" cy="{y}" r="{vr+12:.1f}" fill="#ffe9a8"/>' + virion(spec["virus"], x, y, vr)
        else:
            hr = {"mRNA": 52, "proteins": 34}.get(kind, 42) * sc
            inner = (f'<ellipse class="halo" cx="{x}" cy="{y}" rx="{hr+4:.1f}" ry="{ry*sc+12:.1f}" fill="#ffe9a8"/>'
                     + glyph(kind, x, y, sc))
        inner = "".join(nd.get("under" + L) or []) + inner
        lab = nd.get("lab" + L, nd.get("lab"))
        if lab:
            ldx, ldy = nd.get("ld" + L, (0, 0))
            if kind == "virus":
                base = y + 58 * sc
            elif kind == "proteins":
                base = y + 40 * sc + (0 if big else 5)
            else:
                base = y + ry * sc + 14
            inner += text(x + ldx, base + ldy, lab, fs)
            lw = max(len(l) for l in lab) * fs * .62
            boxes[nid] = (x + ldx - lw / 2, base + ldy - fs * .82, x + ldx + lw / 2, base + ldy + (len(lab) - 1) * fs * 1.18 + fs * .25)
        for extra in nd.get("extra" + L, []):
            inner += extra
        out.append(node(s, inner, u=nd.get("u")))
    arrows, labels = [], []
    for ed in spec["edges"]:
        a, b, s = ed["a"], ed["b"], ed["s"]
        ka, xa, ya, _ = nodes[a]
        if isinstance(b, str):
            kb, xb, yb, _ = nodes[b]
        else:
            kb, (xb, yb) = None, b[L]
        oa = ed.get("oa" + L, (0, 0)); ob = ed.get("ob" + L, (0, 0))
        xa, ya, xb, yb = xa + oa[0], ya + oa[1], xb + ob[0], yb + ob[1]
        dx, dy = xb - xa, yb - ya
        d = math.hypot(dx, dy); ux, uy = dx / d, dy / d
        def tr(k):
            rx, ry = RAD[k]
            return 1 / math.sqrt((ux / (rx * sc)) ** 2 + (uy / (ry * sc)) ** 2) + 7
        t0 = ed.get("t0" + L, tr(ka) if not ed.get("dot") else 36 * sc)
        t1 = ed.get("t1" + L, tr(kb) if kb else 4)
        def clear(x, y, sx, sy, t, box, pad=5):
            """Push the arrow's end past its node's own label wherever the arrow's line would cross it."""
            if not box:
                return t
            lo, hi = -1e9, 1e9
            for o, s_, b0, b1 in ((x, sx, box[0] - pad, box[2] + pad), (y, sy, box[1] - pad, box[3] + pad)):
                if abs(s_) < 1e-9:
                    if not b0 < o < b1:
                        return t
                    continue
                ta, tb = sorted(((b0 - o) / s_, (b1 - o) / s_))
                lo, hi = max(lo, ta), min(hi, tb)
            if lo < hi and hi > t and lo < d:
                return max(t, hi + 1)
            return t
        t0 = clear(xa, ya, ux, uy, t0, boxes.get(a))
        if kb:
            t1 = clear(xb, yb, -ux, -uy, t1, boxes.get(b))
        if ed.get("dot"):
            arrows.append(arrow((xa, ya), (xb, yb), s, color=LAV_D, trim0=t0, trim1=t1, dotted=True, hs=8))
        else:
            arrows.append(arrow((xa, ya), (xb, yb), s, trim0=t0, trim1=t1, width=6.5 if big else 5.5))
        lab = ed.get("lab" + L, ed.get("lab"))
        if lab:
            lx, ly = ed[L + "l"]
            labels.append(f'<g data-s="{s}">' + text(lx, ly, lab, efs, 800, INK, ed.get("anchor", "middle"),
                                                    italic=ed.get("ital", False)) + "</g>")
    W, Hh = spec["W" if big else "T"]
    body = "".join(arrows) + "".join(out) + "".join(labels)
    return svg(W, Hh, body, "P-w" if big else "P-t", spec["aria"])


def tall(spec, H, nodes, edges):
    """Set a group's phone layout: nodes {id: ((x, y), label or None, extra dict)}, edges {index: {overrides}}."""
    spec["T"] = (300, H)
    by = {n["id"]: n for n in spec["nodes"]}
    for nid, (pos, lab, extra) in nodes.items():
        n = by[nid]; n["t"] = pos
        n.pop("labt", None); n.pop("extrat", None); n.pop("ldt", None)
        if lab is not None:
            n["labt"] = lab
        n.update(extra or {})
    for i, ov in edges.items():
        e = spec["edges"][i]
        for k in [k for k in e if k.endswith("t") and k not in ("a",) and k[:-1] in ("oa", "ob", "t0", "t1", "lab")]:
            del e[k]
        e.update(ov)


# ------------------------------------------------------------------------------------------------- the seven groups
G1 = {
    "key": "group1-dsdna", "virus": "herpes", "title": ["Group I: Double-Stranded DNA Viruses"],
    "aria": "Replication of a double-stranded DNA virus: the DNA is transcribed into mRNA, translated into viral proteins, copied by viral DNA polymerase, and packaged into new herpes virus particles.",
    "W": (760, 330), "T": (300, 488),
    "nodes": [
        {"id": "g0", "kind": "dsDNA", "s": 0, "w": (92, 168), "t": (150, 62), "lab": ["Double-Stranded DNA"]},
        {"id": "m", "kind": "mRNA", "s": 1, "w": (330, 78), "t": (76, 196)},
        {"id": "p", "kind": "proteins", "s": 2, "w": (520, 70), "t": (76, 318), "lab": ["Viral Proteins"]},
        {"id": "g1", "kind": "dsDNA", "s": 3, "w": (330, 268), "t": (224, 262), "lab": ["Double-Stranded DNA"], "labt": ["Double-Stranded", "DNA"]},
        {"id": "v", "kind": "virus", "s": 4, "w": (680, 158), "t": (150, 412), "lab": ["New Virus", "(e.g., Herpes Virus)"]},
    ],
    "edges": [
        {"a": "g0", "b": "m", "s": 1, "lab": ["Host's RNA", "Polymerase II"], "wl": (232, 150), "tl": (36, 122)},
        {"a": "m", "b": "p", "s": 2},
        {"a": "g0", "b": "g1", "s": 3, "lab": ["Viral DNA", "Polymerase"], "wl": (262, 192), "tl": (262, 138),
         "t0t": 34},
        {"a": "p", "b": {"w": (300, 196), "t": (232, 160)}, "s": 3, "dot": True, "t0t": 30},
        {"a": "p", "b": "v", "s": 4}, {"a": "g1", "b": "v", "s": 4, "t0t": 52},
    ],
    "steps": [
        ("Genome", "The genome is double-stranded DNA, the same kind of molecule as the host's own genes, so the host's enzymes can read it as it is."),
        ("mRNA", "The host's RNA polymerase II transcribes the viral DNA into mRNA, exactly as it would transcribe one of the cell's own genes."),
        ("Viral proteins", "Host ribosomes translate that mRNA into viral proteins."),
        ("Genome copies", "One of the new proteins is a viral DNA polymerase (dotted arrow). It copies the genome into new double-stranded DNA."),
        ("New virus", "New genomes and viral proteins assemble into new virus particles, such as herpes virus."),
    ],
}

G2 = {
    "key": "group2-ssdna", "virus": "parvo", "title": ["Group II: Single-Stranded DNA Viruses"],
    "aria": "Replication of a single-stranded DNA virus: the host makes the strand double-stranded, transcribes it into mRNA, translates viral proteins, viral enzymes copy new single strands, and new parvovirus particles form.",
    "W": (760, 312), "T": (300, 560),
    "nodes": [
        {"id": "g0", "kind": "ssDNA-", "s": 0, "w": (80, 118), "t": (78, 66), "lab": ["Negative-Sense (–)", "Single-Stranded DNA"],
         "ldw": (0, -64),
         "extraw": [text(80, 155, "-or-", 12, 700, INK, italic=True), glyph("ssDNA+", 80, 182),
                    text(80, 212, ["Positive-Sense (+)", "Single-Stranded DNA"], 12)]},
        {"id": "d", "kind": "dsDNA", "s": 1, "w": (272, 150), "t": (150, 178), "lab": ["Double-Stranded DNA"]},
        {"id": "m", "kind": "mRNA", "s": 2, "w": (444, 70), "t": (76, 290)},
        {"id": "p", "kind": "proteins", "s": 3, "w": (606, 62), "t": (76, 410), "lab": ["Viral Proteins"], "ldw": (0, -80)},
        {"id": "g1", "kind": "ssDNA-", "s": 4, "w": (452, 258), "t": (224, 312), "lab": ["Negative-Sense (–)", "Single-Stranded DNA"],
         "extraw": [text(533, 262, "-or-", 12, 700, INK, italic=True), glyph("ssDNA+", 612, 258),
                    text(612, 287, ["Positive-Sense (+)", "Single-Stranded DNA"], 12)]},
        {"id": "v", "kind": "virus", "s": 5, "w": (690, 160), "t": (150, 486), "lab": ["New Virus", "(e.g., Parvovirus)"]},
    ],
    "edges": [
        {"a": "g0", "b": "d", "s": 1, "lab": ["Host's DNA", "Polymerase"], "wl": (180, 122), "tl": (232, 140),
         "oaw": (0, 32), "t0w": 70},
        {"a": "d", "b": "m", "s": 2, "lab": ["Host's RNA", "Polymerase II"], "wl": (318, 84), "tl": (36, 232)},
        {"a": "m", "b": "p", "s": 3},
        {"a": "d", "b": "g1", "s": 4, "lab": ["Viral DNA", "Replication", "Enzymes"], "wl": (300, 218), "tl": (166, 262),
         "t0w": 44, "t1w": 30},
        {"a": "p", "b": {"w": (440, 196), "t": (166, 300)}, "s": 4, "dot": True},
        {"a": "p", "b": "v", "s": 5}, {"a": "g1", "b": "v", "s": 5},
    ],
    "steps": [
        ("Genome", "The genome is one strand of DNA, negative-sense or positive-sense. A single strand cannot be transcribed until it has a partner."),
        ("Double strand", "The host's DNA polymerase builds the missing strand, which turns the genome into double-stranded DNA."),
        ("mRNA", "Now there is a double-stranded template, so the host's RNA polymerase II can transcribe it into mRNA."),
        ("Viral proteins", "Host ribosomes translate the mRNA into viral proteins."),
        ("Genome copies", "Viral DNA replication enzymes (dotted arrow) copy single strands, negative- or positive-sense, from the double-stranded DNA."),
        ("New virus", "The new single-stranded genomes are packed into capsids made of viral proteins, giving new particles such as parvovirus."),
    ],
}

G7 = {
    "key": "group7-gapped-dna", "virus": "hbv", "title": ["Group VII: Gapped, Circular DNA"],
    "aria": "Replication of a gapped, circular DNA virus: the host repairs the gap, transcribes mRNA and a positive-sense RNA, the viral polymerase copies the RNA back into DNA, and new hepatitis B virus particles form.",
    "W": (760, 400), "T": (300, 640),
    "nodes": [
        {"id": "g0", "kind": "gapDNA", "s": 0, "w": (78, 212), "t": (78, 64), "lab": ["Gapped, Circular DNA"], "labt": ["Gapped,", "Circular DNA"]},
        {"id": "r", "kind": "dsDNA", "s": 1, "w": (280, 212), "t": (222, 64), "lab": ["Repaired, Circular", "Double-Stranded DNA"],
         "labt": ["Repaired, Circular", "dsDNA"]},
        {"id": "m", "kind": "mRNA", "s": 2, "w": (280, 74), "t": (76, 220)},
        {"id": "p", "kind": "proteins", "s": 3, "w": (500, 66), "t": (76, 340), "lab": ["Viral Proteins"]},
        {"id": "r1", "kind": "ssRNA+", "s": 4, "w": (280, 340), "t": (222, 222), "lab": ["Positive-Sense (+)", "Single-Stranded RNA"],
         "labt": ["Positive-Sense (+)", "ssRNA"]},
        {"id": "d1", "kind": "ssDNA-", "s": 5, "w": (480, 340), "t": (222, 372), "lab": ["Negative-Sense (–)", "Single-Stranded DNA"],
         "labt": ["Negative-Sense (–)", "ssDNA"]},
        {"id": "g1", "kind": "gapDNA", "s": 6, "w": (672, 340), "t": (222, 506), "lab": ["Gapped, Circular DNA"], "labt": ["Gapped,", "Circular DNA"]},
        {"id": "v", "kind": "virus", "s": 7, "w": (680, 150), "t": (76, 540), "lab": ["New Virus", "(e.g., Hepatitis B Virus)"],
         "labt": ["New Virus", "(e.g., Hepatitis B)"]},
    ],
    "edges": [
        {"a": "g0", "b": "r", "s": 1, "lab": ["Host's DNA", "Polymerase"], "wl": (178, 186), "tl": (150, 112)},
        {"a": "r", "b": "m", "s": 2, "lab": ["Host's RNA", "Polymerase"], "wl": (216, 140), "tl": (90, 142), "t0w": 34, "t0t": 52},
        {"a": "m", "b": "p", "s": 3},
        {"a": "r", "b": "r1", "s": 4, "lab": ["Host's RNA", "Polymerase"], "wl": (216, 286), "tl": (270, 142), "t0w": 50, "t0t": 52},
        {"a": "r1", "b": "d1", "s": 5, "lab": ["Viral", "Polymerase"], "wl": (380, 316), "tl": (270, 290), "t0t": 50},
        {"a": "p", "b": {"w": (380, 296), "t": (238, 286)}, "s": 5, "dot": True},
        {"a": "d1", "b": "g1", "s": 6, "lab": ["Viral", "Polymerase"], "wl": (578, 316), "tl": (270, 440), "t0t": 50},
        {"a": "p", "b": {"w": (578, 296), "t": (238, 436)}, "s": 6, "dot": True},
        {"a": "p", "b": "v", "s": 7}, {"a": "g1", "b": "v", "s": 7, "t0w": 30, "t0t": 52},
    ],
    "steps": [
        ("Genome", "The genome is a small circle of DNA that is only partly double-stranded: one strand has a gap in it."),
        ("Repair", "The host's DNA polymerase fills in the gap, leaving a complete, circular, double-stranded DNA."),
        ("mRNA", "The host's RNA polymerase transcribes the repaired DNA into mRNA."),
        ("Viral proteins", "Host ribosomes translate the mRNA into viral proteins, among them the viral polymerase."),
        ("RNA copy", "The host's RNA polymerase also makes full-length positive-sense RNA copies of the circle, which will become new genomes."),
        ("Reverse transcription", "The viral polymerase works as a reverse transcriptase: it copies that RNA back into negative-sense single-stranded DNA."),
        ("Gapped DNA", "It then builds only part of the second strand, which leaves the gapped, circular DNA that goes into new particles."),
        ("New virus", "Gapped genomes and viral proteins assemble into new virus particles, such as hepatitis B virus."),
    ],
}

G3 = {
    "key": "group3-dsrna", "virus": "rota", "title": ["Group III: Double-Stranded RNA Viruses"],
    "aria": "Replication of a double-stranded RNA virus: an RNA-dependent RNA polymerase makes mRNA, the mRNA is translated into viral proteins and copied into new double-stranded RNA, and new rotavirus particles form.",
    "W": (760, 330), "T": (300, 500),
    "nodes": [
        {"id": "g0", "kind": "dsRNA", "s": 0, "w": (92, 168), "t": (150, 62), "lab": ["Double-Stranded RNA"]},
        {"id": "m", "kind": "mRNA", "s": 1, "w": (318, 168), "t": (150, 188)},
        {"id": "p", "kind": "proteins", "s": 2, "w": (478, 70), "t": (70, 304), "lab": ["Viral Proteins"]},
        {"id": "g1", "kind": "dsRNA", "s": 3, "w": (478, 270), "t": (230, 304), "lab": ["Double-Stranded RNA"], "labt": ["Double-Stranded", "RNA"]},
        {"id": "v", "kind": "virus", "s": 4, "w": (680, 160), "t": (150, 420), "lab": ["New Virus", "(e.g., Rotavirus)"]},
    ],
    "edges": [
        {"a": "g0", "b": "m", "s": 1, "lab": ["RNA-Dependent", "RNA Polymerase"], "wl": (198, 142), "tl": (234, 118), "t0t": 34},
        {"a": "m", "b": "p", "s": 2},
        {"a": "m", "b": "g1", "s": 3, "lab": ["RNA-Dependent", "RNA Polymerase"], "wl": (360, 260), "tl": (250, 228)},
        {"a": "p", "b": {"w": (412, 206), "t": (210, 240)}, "s": 3, "dot": True, "t0t": 28},
        {"a": "p", "b": "v", "s": 4}, {"a": "g1", "b": "v", "s": 4, "t0t": 50},
    ],
    "steps": [
        ("Genome", "The genome is double-stranded RNA. Host cells have no enzyme that makes RNA from an RNA template."),
        ("mRNA", "So the virus brings an RNA-dependent RNA polymerase, which transcribes the genome into mRNA."),
        ("Viral proteins", "Host ribosomes translate the mRNA into viral proteins."),
        ("Genome copies", "Newly made RNA-dependent RNA polymerase (dotted arrow) uses the mRNA as a template to build new double-stranded RNA."),
        ("New virus", "New double-stranded RNA genomes and viral proteins assemble into new particles, such as rotavirus."),
    ],
}

G4 = {
    "key": "group4-ss-positive-rna", "virus": "noro", "title": ["Group IV: Single-Stranded, Positive-Sense RNA Viruses"],
    "aria": "Replication of a positive-sense RNA virus: the genome is translated directly into viral proteins, an RNA-dependent RNA polymerase makes a negative-sense copy and then new positive-sense genomes, and new norovirus particles form.",
    "W": (760, 340), "T": (300, 520),
    "nodes": [
        {"id": "g0", "kind": "ssRNA+", "s": 0, "w": (100, 176), "t": (150, 64), "lab": ["Single-Stranded", "Positive-Sense RNA"],
         "underw": ['<rect x="34" y="138" width="132" height="92" rx="3" fill="#fdfccc" stroke="#222" stroke-width="1.4" stroke-dasharray="2 2.4"/>'],
         },
        {"id": "p", "kind": "proteins", "s": 1, "w": (300, 64), "t": (70, 214), "lab": ["Viral Proteins"]},
        {"id": "n", "kind": "ssRNA-", "s": 2, "w": (300, 276), "t": (220, 224), "lab": ["Single-Stranded", "Negative-Sense RNA"]},
        {"id": "g1", "kind": "ssRNA+", "s": 3, "w": (520, 276), "t": (220, 352), "lab": ["Single-Stranded", "Positive-Sense RNA"]},
        {"id": "v", "kind": "virus", "s": 4, "w": (680, 168), "t": (90, 410), "lab": ["New Virus", "(e.g., Norovirus)"]},
    ],
    "edges": [
        {"a": "g0", "b": "p", "s": 1, "t0w": 70, "t0t": 64},
        {"a": "g0", "b": "n", "s": 2, "lab": ["RNA-Dependent", "RNA Polymerase"], "wl": (232, 196), "tl": (262, 140), "t0w": 74, "t0t": 64},
        {"a": "p", "b": {"w": (226, 166), "t": (204, 150)}, "s": 2, "dot": True},
        {"a": "n", "b": "g1", "s": 3, "lab": ["RNA-Dependent", "RNA Polymerase"], "wl": (410, 238), "tl": (262, 296), "t0t": 50},
        {"a": "p", "b": {"w": (402, 214), "t": (204, 282)}, "s": 3, "dot": True},
        {"a": "p", "b": "v", "s": 4}, {"a": "g1", "b": "v", "s": 4, "t0t": 52},
    ],
    "steps": [
        ("Genome", "The genome is positive-sense RNA, the same sense as mRNA (boxed, as each mRNA is). Ribosomes can translate it as soon as it is released."),
        ("Viral proteins", "Translation makes the viral proteins, first as one long polyprotein that viral enzymes then cut into its separate proteins."),
        ("Negative strand", "One of them, an RNA-dependent RNA polymerase (dotted arrow), copies the genome into a negative-sense strand."),
        ("Genome copies", "That negative-sense strand is the template for many new positive-sense genomes."),
        ("New virus", "New positive-sense genomes are packaged with viral proteins into new particles, such as norovirus."),
    ],
}

G5 = {
    "key": "group5-ss-negative-rna", "virus": "rabies", "title": ["Group V: Single-Stranded, Negative-Sense RNA Viruses"],
    "aria": "Replication of a negative-sense RNA virus: an RNA-dependent RNA polymerase makes mRNA, which is translated into viral proteins; the genome is copied into positive-sense RNA and back into new negative-sense genomes, and new rabies virus particles form.",
    "W": (760, 350), "T": (300, 590),
    "nodes": [
        {"id": "g0", "kind": "ssRNA-", "s": 0, "w": (90, 180), "t": (150, 62), "lab": ["Single-Stranded", "Negative-Sense RNA"]},
        {"id": "m", "kind": "mRNA", "s": 1, "w": (270, 74), "t": (70, 200)},
        {"id": "p", "kind": "proteins", "s": 2, "w": (470, 68), "t": (70, 330), "lab": ["Viral Proteins"]},
        {"id": "r", "kind": "ssRNA+", "s": 3, "w": (270, 290), "t": (226, 220), "lab": ["Single-Stranded", "Positive-Sense RNA"]},
        {"id": "g1", "kind": "ssRNA-", "s": 4, "w": (490, 290), "t": (226, 372), "lab": ["Single-Stranded", "Negative-Sense RNA"]},
        {"id": "v", "kind": "virus", "s": 5, "w": (680, 166), "t": (100, 478), "lab": ["New Virus", "(e.g., Rabies Virus)"]},
    ],
    "edges": [
        {"a": "g0", "b": "m", "s": 1, "lab": ["RNA-Dependent", "RNA Polymerase"], "wl": (140, 98), "tl": (40, 120), "t0t": 34},
        {"a": "m", "b": "p", "s": 2},
        {"a": "g0", "b": "r", "s": 3, "lab": ["RNA-Dependent", "RNA Polymerase"], "wl": (238, 216), "tl": (262, 136), "t0w": 50, "t0t": 34},
        {"a": "p", "b": {"w": (290, 206), "t": (210, 150)}, "s": 3, "dot": True},
        {"a": "r", "b": "g1", "s": 4, "lab": ["RNA-Dependent", "RNA Polymerase"], "wl": (380, 254), "tl": (262, 290), "t0t": 50},
        {"a": "p", "b": {"w": (380, 232), "t": (210, 300)}, "s": 4, "dot": True},
        {"a": "p", "b": "v", "s": 5}, {"a": "g1", "b": "v", "s": 5, "t0t": 52},
    ],
    "steps": [
        ("Genome", "The genome is negative-sense RNA, the complement of mRNA, so ribosomes cannot read it."),
        ("mRNA", "An RNA-dependent RNA polymerase that enters the cell with the genome transcribes it into mRNA."),
        ("Viral proteins", "Host ribosomes translate the mRNA into viral proteins."),
        ("Positive strand", "Newly made RNA-dependent RNA polymerase (dotted arrow) copies the whole genome into a positive-sense strand."),
        ("Genome copies", "That positive-sense strand is the template for new negative-sense genomes."),
        ("New virus", "Negative-sense genomes and viral proteins assemble into new particles, such as rabies virus."),
    ],
}

G6 = {
    "key": "group6-retroviruses", "virus": "hiv", "title": ["Group VI: Retroviruses"],
    "aria": "Replication of a retrovirus: reverse transcriptase copies the positive-sense RNA into negative-sense DNA and then double-stranded DNA, which integrates as a provirus; it is transcribed into mRNA and new RNA genomes, and new HIV particles form.",
    "W": (760, 350), "T": (300, 660),
    "nodes": [
        {"id": "g0", "kind": "ssRNA+", "s": 0, "w": (70, 178), "t": (76, 66), "lab": ["Single-Stranded", "Positive-Sense RNA"]},
        {"id": "d1", "kind": "ssDNA-", "s": 1, "w": (216, 178), "t": (224, 66), "lab": ["Negative-Sense (–)", "Single-Stranded DNA"],
         "labt": ["Negative-Sense (–)", "ssDNA"]},
        {"id": "d2", "kind": "dsDNA", "s": 2, "w": (364, 178), "t": (150, 186), "lab": ["Double-Stranded DNA"]},
        {"id": "m", "kind": "mRNA", "s": 4, "w": (520, 70), "t": (76, 334)},
        {"id": "p", "kind": "proteins", "s": 5, "w": (650, 64), "t": (76, 456), "lab": ["Viral Proteins"]},
        {"id": "g1", "kind": "ssRNA+", "s": 6, "w": (520, 286), "t": (224, 360), "lab": ["Single-Stranded", "Positive-Sense RNA"]},
        {"id": "v", "kind": "virus", "s": 7, "w": (696, 200), "t": (224, 520), "lab": ["New Virus", "(e.g., HIV)"]},
    ],
    "edges": [
        {"a": "g0", "b": "d1", "s": 1, "lab": ["Reverse", "Transcriptase"], "wl": (143, 136), "tl": (150, 112)},
        {"a": "d1", "b": "d2", "s": 2, "lab": ["Reverse", "Transcriptase"], "wl": (290, 136), "tl": (258, 140), "t0t": 50, "t1w": 84},
        {"a": "d2", "b": "m", "s": 4, "t0w": 36, "t0t": 56},
        {"a": "m", "b": "p", "s": 5},
        {"a": "d2", "b": "g1", "s": 6, "t0w": 50, "t0t": 48},
        {"a": "p", "b": "v", "s": 7, "t0t": 40}, {"a": "g1", "b": "v", "s": 7, "t0t": 50},
    ],
    "steps": [
        ("Genome", "The genome is positive-sense RNA, but it is not translated on arrival. It is copied into DNA first."),
        ("Negative-sense DNA", "Reverse transcriptase, packaged in the virus, builds a negative-sense DNA strand on the RNA template."),
        ("Double-stranded DNA", "Reverse transcriptase then builds the second strand, giving double-stranded DNA."),
        ("Provirus", "That DNA is inserted into a host chromosome as a provirus. Once integrated it stays for good, copied along with the cell's own DNA."),
        ("mRNA", "The host transcribes the provirus into mRNA, as it would any of its own genes."),
        ("Viral proteins", "Host ribosomes translate the mRNA into viral proteins, made as several polyproteins."),
        ("Genome copies", "Full-length transcripts of the provirus become new positive-sense RNA genomes."),
        ("New virus", "Genomes and viral proteins assemble and bud from the cell as new particles, such as HIV."),
    ],
}


# ------------------------------------------------------------------------------------------------- phone layouts
def _box(x0, y0, w, h):
    return (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="3" fill="#fdfccc" fill-opacity=".9" stroke="#222" '
            f'stroke-width="1.4" stroke-dasharray="2 2.4"/>')


tall(G1, 444, {
    "g0": ((150, 40), ["dsDNA"], None), "m": ((66, 150), None, None), "g1": ((236, 232), ["dsDNA"], None),
    "p": ((66, 268), ["Viral proteins"], None), "v": ((150, 372), ["New virus", "(e.g., herpes virus)"], None)}, {
    0: {"labt": ["Host's RNA", "polymerase II"], "tl": (40, 92)},
    2: {"labt": ["Viral DNA", "polymerase"], "tl": (156, 150), "oat": (16, 18), "t0t": 6},
    3: {"b": {"w": G1["edges"][3]["b"]["w"], "t": (150, 170)}},
    4: {"oat": (16, 40), "t0t": 4}, 5: {"oat": (-10, 44), "t0t": 4}})

tall(G2, 482, {
    "g0": ((66, 44), ["(–) ssDNA"], {"extrat": [text(150, 49, "-or-", 12, 700, INK, italic=True), glyph("ssDNA+", 234, 44, .85),
                                                 text(234, 71, "(+) ssDNA", 12)]}),
    "d": ((150, 150), ["dsDNA"], None), "m": ((64, 262), None, None), "p": ((64, 384), ["Viral proteins"], None),
    "g1": ((236, 236), ["(–) ssDNA"], {"extrat": [text(236, 286, "-or-", 12, 700, INK, italic=True), glyph("ssDNA+", 236, 306, .85),
                                                  text(236, 333, "(+) ssDNA", 12)]}),
    "v": ((236, 414), ["New virus", "(e.g., parvovirus)"], {"ldt": (-6, 0)})}, {
    0: {"oat": (84, 14), "t0t": 4, "labt": ["Host's DNA", "polymerase"], "tl": (208, 100)},
    1: {"oat": (-18, 34), "t0t": 2, "labt": ["Host's RNA", "polymerase II"], "tl": (40, 202)},
    3: {"oat": (18, 34), "t0t": 2, "labt": ["Viral DNA", "replication", "enzymes"], "tl": (164, 230)},
    4: {"b": {"w": G2["edges"][4]["b"]["w"], "t": (164, 262)}, "t0t": 34},
    5: {"oat": (0, 0)}, 6: {"oat": (0, 102), "t0t": 2}})

tall(G7, 482, {
    "g0": ((60, 52), ["Gapped,", "circular DNA"], None), "r": ((204, 52), ["Repaired, circular", "dsDNA"], None),
    "m": ((64, 186), None, None), "p": ((64, 296), ["Viral proteins"], None),
    "r1": ((236, 186), ["(+) ssRNA"], None), "d1": ((236, 296), ["(–) ssDNA"], None),
    "g1": ((236, 402), ["Gapped,", "circular DNA"], None), "v": ((84, 412), ["New virus", "(e.g., hepatitis B)"], None)}, {
    0: {"labt": ["Host's DNA", "polymerase"], "tl": (130, 22)},
    1: {"oat": (-34, 52), "t0t": 2, "labt": ["Host's RNA", "polymerase"], "tl": (66, 116)},
    3: {"oat": (22, 52), "t0t": 2, "labt": ["Host's RNA", "polymerase"], "tl": (268, 132)},
    4: {"oat": (0, 30), "t0t": 4, "labt": ["Viral", "polymerase"], "tl": (196, 244)},
    5: {"b": {"w": G7["edges"][5]["b"]["w"], "t": (164, 248)}, "t0t": 34},
    6: {"oat": (0, 30), "t0t": 4, "labt": ["Viral", "polymerase"], "tl": (196, 352)},
    7: {"b": {"w": G7["edges"][7]["b"]["w"], "t": (164, 356)}, "t0t": 40},
    8: {"oat": (0, 40), "t0t": 4}, 9: {"t0t": 40}})

tall(G3, 446, {
    "g0": ((150, 42), ["dsRNA"], None), "m": ((150, 152), None, None), "p": ((64, 266), ["Viral proteins"], None),
    "g1": ((236, 266), ["dsRNA"], None), "v": ((150, 374), ["New virus", "(e.g., rotavirus)"], None)}, {
    0: {"oat": (0, 34), "t0t": 2, "labt": ["RNA-dependent", "RNA polymerase"], "tl": (232, 96)},
    2: {"labt": ["RNA-dependent", "RNA polymerase"], "tl": (250, 196)},
    3: {"b": {"w": G3["edges"][3]["b"]["w"], "t": (212, 210)}},
    4: {"oat": (16, 40), "t0t": 4}, 5: {"oat": (-16, 30), "t0t": 4}})

G4["nodes"][0]["extrat"] = None
tall(G4, 466, {
    "g0": ((150, 46), ["(+) ssRNA"], {"undert": [_box(98, 18, 104, 66)]}),
    "p": ((60, 172), ["Viral proteins"], None), "n": ((236, 172), ["(–) ssRNA"], None),
    "g1": ((236, 296), ["(+) ssRNA"], None), "v": ((100, 392), ["New virus", "(e.g., norovirus)"], None)}, {
    0: {"oat": (-40, 40), "t0t": 2},
    1: {"oat": (40, 40), "t0t": 2, "labt": ["RNA-", "dependent", "RNA", "polymerase"], "tl": (266, 104)},
    2: {"b": {"w": G4["edges"][2]["b"]["w"], "t": (214, 130)}, "t0t": 36},
    3: {"oat": (0, 30), "t0t": 4, "labt": ["RNA-dependent", "RNA polymerase"], "tl": (172, 236)},
    4: {"b": {"w": G4["edges"][4]["b"]["w"], "t": (128, 240)}, "t0t": 50},
    5: {"oat": (0, 44), "t0t": 4}, 6: {"oat": (0, 40), "t0t": 4}})

tall(G5, 472, {
    "g0": ((150, 42), ["(–) ssRNA"], None), "m": ((60, 152), None, None), "r": ((236, 180), ["(+) ssRNA"], None),
    "p": ((60, 276), ["Viral proteins"], None), "g1": ((236, 300), ["(–) ssRNA"], None),
    "v": ((120, 400), ["New virus", "(e.g., rabies virus)"], None)}, {
    0: {"oat": (-30, 28), "t0t": 2, "labt": ["RNA-dependent", "RNA polymerase"], "tl": (44, 98)},
    2: {"oat": (30, 28), "t0t": 2, "labt": ["RNA-dependent", "RNA polymerase"], "tl": (254, 110)},
    3: {"b": {"w": G5["edges"][3]["b"]["w"], "t": (208, 124)}, "t0t": 36},
    4: {"oat": (0, 36), "t0t": 4, "labt": ["RNA-dependent", "RNA polymerase"], "tl": (168, 248)},
    5: {"b": {"w": G5["edges"][5]["b"]["w"], "t": (124, 252)}, "t0t": 36},
    6: {"oat": (0, 44), "t0t": 4}, 7: {"oat": (0, 40), "t0t": 4}})

tall(G6, 470, {
    "g0": ((60, 52), ["(+) ssRNA"], None), "d1": ((240, 52), ["(–) ssDNA"], None), "d2": ((150, 156), ["dsDNA"], None),
    "m": ((60, 268), None, None), "p": ((60, 384), ["Viral proteins"], None), "g1": ((240, 268), ["(+) ssRNA"], None),
    "v": ((240, 394), ["New virus", "(e.g., HIV)"], None)}, {
    0: {"labt": ["Reverse", "transcriptase"], "tl": (150, 24)},
    1: {"oat": (0, 34), "t0t": 4, "labt": ["Reverse", "transcriptase"], "tl": (254, 118)},
    2: {"oat": (-20, 40), "t0t": 2}, 4: {"oat": (20, 40), "t0t": 2},
    5: {}, 6: {"oat": (0, 40), "t0t": 4}})


def provirus(L):
    """Group VI's step 3: grey host DNA on either side of the viral DNA, and the figure's 'Provirus' tag."""
    if L == "w":
        x, y = 364, 178
        tag = (x + 26, 118)
    else:
        x, y = 150, 156
        tag = (150, 216)
    host = (f'<line x1="{x-74}" y1="{y}" x2="{x-44}" y2="{y}" stroke="#9aa2ae" stroke-width="7" stroke-linecap="round"/>'
            f'<line x1="{x+44}" y1="{y}" x2="{x+74}" y2="{y}" stroke="#9aa2ae" stroke-width="7" stroke-linecap="round"/>')
    if L == "t":
        host = (f'<line x1="{x-110}" y1="{y}" x2="{x-44}" y2="{y}" stroke="#9aa2ae" stroke-width="7" stroke-linecap="round"/>'
                f'<line x1="{x+44}" y1="{y}" x2="{x+110}" y2="{y}" stroke="#9aa2ae" stroke-width="7" stroke-linecap="round"/>')
    lab = (text(x + 80, y + 4, "Host DNA", 10.5, 700, "#6b7383", "start") if L == "w"
           else text(62, y - 12, "Host DNA", 10.5, 700, "#6b7383"))
    box = (f'<rect x="{tag[0]-36}" y="{tag[1]-14}" width="72" height="22" fill="#fdfccc" stroke="#111" stroke-width="1.4"/>'
           + text(tag[0], tag[1] + 2, "Provirus", 12.5))
    return f'<g data-s="3" class="pop">{host}{lab}{box}</g>'


G6["post"] = provirus

GROUPS = [G1, G2, G7, G3, G4, G5, G6]


def scene(spec):
    w = render(spec, "w")
    t = render(spec, "t")
    if spec.get("post"):
        w = w.replace("</svg>", spec["post"]("w") + "</svg>")
        t = t.replace("</svg>", spec["post"]("t") + "</svg>")
    return {"name": "", "wide": w, "tall": t, "steps": spec["steps"]}
