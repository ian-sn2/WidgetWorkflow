"""Score the screencasts mcb_motion_check.js recorded for pops (2026-12-10).

    python scripts/primers271/mcb_motion_pops.py OUTDIR

For every click (a step, a Back, a scene) it takes the frames from just before the click to 1.6 s after, and the
mean absolute pixel difference between consecutive frames inside the figure box. A pop is one frame carrying more
than half of a step's whole change; a gap is more than 50 ms between two frames whose difference is over 15% of
the step's change (something moved and no frame showed it on the way). Prints, per figure, the steps that pop.
Gaps are the recorder's when mcb_motion_check.js's own frame-clock pass shows the page never missed a frame.
"""
import json
import os
import sys

import numpy as np
from PIL import Image


def score(d):
    m = json.load(open(os.path.join(d, "meta.json")))
    clicks, box = m["clicks"], m["box"]
    # frames can arrive out of order: number them by their own timestamps
    order = sorted(range(len(m["frames"])), key=lambda i: m["frames"][i])
    ts = [m["frames"][i] for i in order]
    x0, y0 = int(box["x"]), int(max(0, box["y"]))
    x1, y1 = int(box["x"] + box["width"]), int(box["y"] + box["height"])
    cache = {}

    def img(i):
        if i not in cache:
            a = np.asarray(Image.open(os.path.join(d, "frames", "%05d.png" % (order[i] + 1))).convert("L"), dtype=np.int16)
            cache[i] = a[y0:y1, x0:x1]
        return cache[i]

    pops, gaps, out = 0, 0, []
    for t, label in clicks:
        idx = [i for i, ft in enumerate(ts) if t - .02 <= ft <= t + 1.6]
        before = [i for i, ft in enumerate(ts) if ft < t - .02]
        if before:
            idx = [before[-1]] + idx
        if len(idx) < 2:
            continue
        diffs = []
        for a, b_ in zip(idx, idx[1:]):
            # the first frame after a click is timed from the click, not from the idle frame before it
            dt = ts[b_] - (max(ts[a], t) if a == idx[0] and before else ts[a])
            diffs.append((float(np.abs(img(b_) - img(a)).mean()), dt))
        tot = sum(v for v, _ in diffs)
        if tot < .05:
            continue
        mx = max(v for v, _ in diffs)
        g = [dt for v, dt in diffs if dt > .05 and v > .15 * tot]
        p = mx > .5 * tot
        pops += p
        gaps += bool(g)
        if p or g:
            out.append(f"   {label}: largest frame {mx / tot:.0%} of the change over {len(diffs)} frames"
                       + (f"; {len(g)} gap(s) up to {max(g)*1000:.0f} ms" if g else ""))
    return pops, gaps, len(clicks), out


if __name__ == "__main__":
    root = sys.argv[1]
    for d in sorted(os.listdir(root)):
        if os.path.exists(os.path.join(root, d, "meta.json")):
            p, g, n, lines = score(os.path.join(root, d))
            print(f"{d}: {p} pop(s), {g} gappy step(s) in {n} changes")
            for l in lines:
                print(l)
