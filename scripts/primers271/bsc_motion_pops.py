"""Score the screencasts bsc_motion_check.js recorded for pops (2026-12-10).

    python scripts/primers271/bsc_motion_pops.py OUTDIR

For every click it takes the frames from just before the click to 1.6 s after, and the mean absolute pixel
difference between consecutive frames inside the figure box. A pop is one frame carrying more than half of the
click's whole change; a gap is more than 50 ms between two frames whose difference is over 15% of the change
(something moved and no frame showed it on the way). Prints, per figure, the clicks that pop.
"""
import json
import os
import sys

import numpy as np
from PIL import Image


def score(d):
    m = json.load(open(os.path.join(d, "meta.json")))
    ts, clicks, box = m["frames"], m["clicks"], m["box"]
    k = m.get("scale", 1)                      # frames recorded at a fraction of the viewport's size
    x0, y0 = int(box["x"] * k), int(max(0, box["y"]) * k)
    x1, y1 = int((box["x"] + box["width"]) * k), int((box["y"] + box["height"]) * k)
    cache = {}

    def img(i):
        if i not in cache:
            a = np.asarray(Image.open(os.path.join(d, "frames", "%05d.jpg" % (i + 1))).convert("L"), dtype=np.int16)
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
            v = np.abs(img(b_) - img(a))
            # JPEG noise under 6 levels ignored; the time since the click, not since the last frame before it
            diffs.append((float(np.where(v > 6, v, 0).mean()), ts[b_] - max(ts[a], t)))
        tot = sum(v for v, _ in diffs)
        if tot < .05:
            continue
        mx = max(v for v, _ in diffs)
        # the first frame after a click waits on the click itself (~50-70 ms here), so gaps count from the second
        g = [dt for v, dt in diffs[1:] if dt > .05 and v > .15 * tot]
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
            print(f"{d}: {p} pop(s), {g} gappy change(s) in {n} clicks")
            for l in lines:
                print(l)
