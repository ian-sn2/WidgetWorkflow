#!/usr/bin/env python3
"""Motion and collision check for the sd-graph widgets on a primer page.

    python scripts/primers271/eco2013_motion_check.py PAGE.html [--widths 1100,390] [--json OUT.json]

For every widget, every scenario button and every step (Next to the end, then
Back to the start), this does two things, as round 2 of the primer brief asks:

1. **Collisions at any moment.** Through each transition it samples the drawing
   about every 80 ms (and at rest): every visible <text> box (getBoundingClientRect,
   inflated 1px) against points sampled every ~2px along every visible stroked
   SVG element (getTotalLength / getPointAtLength through getScreenCTM; opacity
   above .05, multiplied up the tree). A sample inside a text box is a
   collision unless
     * the line is a dashed guide and the point lies inside one of the engine's
       mask cut-outs (v2.69: guides stop at the text), or
     * the text carries the engine's halo (.knk) and is painted after the line,
       so the halo covers it -- the brief's "opaque background painted over the
       line". These are counted separately as `halo` so they can be read.
   Also exempt: an axis title against its own axis line (CLAUDE.md rule 5
   exempts axis titles), a marker's digit against its own ring, and a line
   sample under an opaque filled shape painted between the line and the text
   (a point's white disc).

2. **Pops.** In a pass of its own (sampling blocks the page's main thread and
   would show up as frame gaps), at the first width, it records a CDP screencast
   (everyNthFrame 1) through each change and measures, inside the plot
   (<figure>) and the caption separately, whether any frame shows an in-between
   state. A pop is a change of at least MIN_CHANGE pixels with no in-between
   frame (see analyse()). The collision pass records the widget's height at
   every rest state.

Writes a summary per widget and exits 1 when there is any hard collision.
"""

import argparse
import io
import json
import os
import pathlib
import sys

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"
MIN_CHANGE = 400       # changed pixels below this are not a visible change
SAMPLE_MS = 80
WINDOW_MS = 1040       # longest engine transition is .6s; sample past it

COLLIDE = r"""
(root) => {
  const out = [];
  const effOp = (el) => { let o = 1; for (let n = el; n && n.nodeType === 1; n = n.parentNode) {
      const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden') return 0;
      o *= parseFloat(cs.opacity); } return o; };
  root.querySelectorAll('svg').forEach((svg) => {
    const all = [...svg.querySelectorAll('*')];
    const order = new Map(all.map((e, i) => [e, i]));
    const texts = [...svg.querySelectorAll('text')].filter(t => !t.closest('mask,defs') && effOp(t) > 0.05 && t.textContent.trim());
    const boxes = texts.map(t => { const r = t.getBoundingClientRect();
      return {t, x0: r.left - 1, y0: r.top - 1, x1: r.right + 1, y1: r.bottom + 1, txt: t.textContent.trim(), knk: t.classList.contains('knk')}; })
      .filter(b => b.x1 - b.x0 > 2);
    // mask cut-outs in screen space
    const cuts = [];
    svg.querySelectorAll('mask rect').forEach((r, i) => { if (i === 0 || r.getAttribute('opacity') === '0') return;
      const m = svg.getScreenCTM(); const x = +r.getAttribute('x'), y = +r.getAttribute('y'), w = +r.getAttribute('width'), h = +r.getAttribute('height');
      const p0 = new DOMPoint(x, y).matrixTransform(m), p1 = new DOMPoint(x + w, y + h).matrixTransform(m);
      cuts.push([Math.min(p0.x, p1.x), Math.min(p0.y, p1.y), Math.max(p0.x, p1.x), Math.max(p0.y, p1.y)]); });
    const strokes = all.filter(e => e instanceof SVGGeometryElement && !(e instanceof SVGTextElement) && !e.closest('mask,defs'));
    // opaque filled shapes (a point's white disc, a label box): a line sample
    // under one painted after the line and before the text is hidden from view
    const covers = strokes.filter(e => { const cs = getComputedStyle(e);
      return cs.fill !== 'none' && !/rgba\(.*, 0\)/.test(cs.fill) && parseFloat(cs.fillOpacity) * effOp(e) > 0.9; });
    const covered = (p, line, text) => covers.some(c => {
      const oc = order.get(c); if (oc <= order.get(line) || oc >= order.get(text) || c === line) return false;
      const m = c.getScreenCTM(); if (!m) return false;
      const q = new DOMPoint(p.x, p.y).matrixTransform(m.inverse());
      try { return c.isPointInFill(q); } catch (err) { return false; } });
    for (const e of strokes) {
      const cs = getComputedStyle(e);
      if (cs.stroke === 'none' || parseFloat(cs.strokeWidth) <= 0 || cs.strokeOpacity === '0') continue;
      const op = effOp(e); if (op <= 0.05) continue;
      let L; try { L = e.getTotalLength(); } catch (err) { continue; } if (!L) continue;
      const m = e.getScreenCTM(); if (!m) continue;
      const masked = !!e.closest('[mask]');
      const n = Math.max(2, Math.ceil(L / 1.5));
      const hit = new Map();
      for (let k = 0; k <= n; k++) {
        const p = e.getPointAtLength(L * k / n).matrixTransform(m);
        for (const b of boxes) {
          if (p.x < b.x0 || p.x > b.x1 || p.y < b.y0 || p.y > b.y1) continue;
          // an axis title sits on its own axis by design (CLAUDE.md rule 5)
          if (b.t.classList.contains('axlbl') && e.classList.contains('ax')) continue;
          // a marker's digit inside its own ring
          if (b.t.classList.contains('mktxt') && b.t.parentNode === e.parentNode) continue;
          // ... and a line under the marker's own disc, which fades in with the digit
          if (b.t.classList.contains('mktxt') && [...b.t.parentNode.querySelectorAll('circle')].some(c => {
                const m = c.getScreenCTM(); if (!m || order.get(c) < order.get(e)) return false;
                const q = new DOMPoint(p.x, p.y).matrixTransform(m.inverse());
                return getComputedStyle(c).fill !== 'none' && c.isPointInFill(q); })) continue;
          if (covered(p, e, b.t)) continue;
          if (masked && cuts.some(c => p.x >= c[0] && p.x <= c[2] && p.y >= c[1] && p.y <= c[3])) continue;
          hit.set(b, (hit.get(b) || 0) + 1);
        }
      }
      for (const [b, c] of hit) {
        const halo = b.knk && order.get(b.t) > order.get(e);
        out.push({text: b.txt, line: (e.getAttribute('class') || e.tagName) + (e.closest('[class]') ? '' : ''),
                  tag: e.tagName, cls: e.getAttribute('class') || (e.parentNode.getAttribute && e.parentNode.getAttribute('class')) || '',
                  n: c, halo, op: +op.toFixed(2)});
      }
    }
  });
  return out;
}
"""


def diff_count(a, b):
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 24 else 0)
    return d.histogram()[255]


def diff_mass(a, b):
    """Summed absolute difference: a pale area half way through its fade is
    within diff_count's threshold of both ends, but half the mass from each."""
    h = ImageChops.difference(a, b).convert("L").histogram()
    return sum(i * n for i, n in enumerate(h))


class Recorder:
    def __init__(self, ctx, pg):
        self.cdp = ctx.new_cdp_session(pg)
        self.frames = []
        self.cdp.on("Page.screencastFrame", self._f)

    def _f(self, f):
        self.frames.append((f["metadata"]["timestamp"], f["data"]))
        try:
            self.cdp.send("Page.screencastFrameAck", {"sessionId": f["sessionId"]})
        except Exception:
            pass

    def start(self):
        self.frames = []
        self.cdp.send("Page.startScreencast", {"format": "png", "everyNthFrame": 1})

    def stop(self):
        self.cdp.send("Page.stopScreencast")
        return self.frames


def analyse(frames, boxes, t_click):
    """Per region: total change, biggest single-frame share, longest gap while moving,
    and whether any frame shows an in-between state.

    A pop is a change of at least MIN_CHANGE pixels with no in-between frame: every
    frame is (within 10% of the summed pixel difference) either the start or the end. The share and
    the gap are reported, not judged: headless Chromium's screencast delivers a
    frame only every ~200 ms however smooth the page is, so a .6 s tween shows as
    three or four frames and a large share, and the gap measures the screencast."""
    import base64
    imgs = [(t, Image.open(io.BytesIO(base64.b64decode(d))).convert("RGB")) for t, d in frames]
    res = {}
    for name, (x0, y0, x1, y1) in boxes.items():
        crops = [(t, im.crop((int(x0), int(y0), int(x1), int(y1)))) for t, im in imgs]
        if len(crops) < 2:
            res[name] = {"total": 0, "share": 0, "gap": 0, "frames": len(crops)}
            continue
        total = diff_count(crops[0][1], crops[-1][1])
        steps = [diff_count(crops[i][1], crops[i + 1][1]) for i in range(len(crops) - 1)]
        moving = [i for i, s in enumerate(steps) if s > 30]
        gap = 0
        if moving:
            first, last = moving[0], moving[-1]
            ts = [t for t, _ in crops[first:last + 2]]
            gap = max((b - a) for a, b in zip(ts, ts[1:])) * 1000 if len(ts) > 1 else 0
        s = sum(steps) or 1
        between = 0
        mass = diff_mass(crops[0][1], crops[-1][1])
        if total:
            for _, im in crops[1:-1]:
                a0, a1 = diff_mass(crops[0][1], im), diff_mass(im, crops[-1][1])
                if a0 > 0.1 * mass and a1 > 0.1 * mass:
                    between += 1
        res[name] = {"total": total, "share": round(max(steps) / s, 2), "gap": round(gap),
                     "frames": len(crops), "between": between,
                     "pop": total >= MIN_CHANGE and between == 0}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--widths", default="1100,390")
    ap.add_argument("--json")
    ap.add_argument("--no-pops", action="store_true")
    ap.add_argument("--only", help="comma-separated widget numbers (1-based) to drive")
    a = ap.parse_args()
    widths = [int(w) for w in a.widths.split(",")]
    mj = os.environ.get("MATHJAX_DIR")
    report = {}
    hard = 0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--ignore-certificate-errors"],
                              proxy={"server": os.environ["HTTPS_PROXY"]} if os.environ.get("HTTPS_PROXY") else None)
        passes = ([("pops", widths[0])] if not a.no_pops else []) + [("collide", w) for w in widths]
        for mode, width in passes:
            wi = 0 if mode == "pops" else 1
            ctx = b.new_context(viewport={"width": width, "height": 1100 if width > 600 else 844})
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            if mj:
                def route(r):
                    fp = pathlib.Path(mj) / r.request.url.split("/es5/", 1)[1].split("?")[0]
                    r.fulfill(path=str(fp), content_type="application/javascript") if fp.is_file() else r.abort()
                pg.route("**/mathjax@3/es5/**", route)
            pg.goto("file://" + os.path.abspath(a.file))
            pg.wait_for_timeout(2500)
            pg.add_style_tag(content="#sticky-header{display:none!important}")
            rec = Recorder(ctx, pg) if (wi == 0 and not a.no_pops) else None
            n = pg.locator(".sdg").count()
            only = {int(x) - 1 for x in a.only.split(",")} if a.only else None
            for i in range(n):
                if only is not None and i not in only:
                    continue
                key = "w%02d" % (i + 1)
                R = report.setdefault(key, {"collisions": {}, "pops": [], "heights": {}})
                w = pg.locator(".sdg").nth(i)
                nsc = w.locator(".sdg-scen button").count()
                for sc in range(max(1, nsc)):
                    w = pg.locator(".sdg").nth(i)
                    w.scroll_into_view_if_needed()
                    pg.evaluate("(y)=>window.scrollBy(0,y)", 0)

                    def act(label, click):
                        ww = pg.locator(".sdg").nth(i)
                        bb = ww.bounding_box()
                        pg.evaluate("(y)=>window.scrollTo(0, window.scrollY + y)", bb["y"] - 20)
                        bb = ww.bounding_box()
                        fig = ww.locator("figure").first.bounding_box()
                        capl = ww.locator(".sdg-cap")
                        cap = capl.first.bounding_box() if capl.count() else None
                        if rec:
                            rec.start(); pg.wait_for_timeout(120)
                        click()
                        t0 = 0
                        found = []
                        for k in range(WINDOW_MS // SAMPLE_MS + 1):
                            if not rec:          # sampling blocks the page: never while recording
                                found += pg.locator(".sdg").nth(i).evaluate(COLLIDE)
                            pg.wait_for_timeout(SAMPLE_MS)
                        pg.wait_for_timeout(200)
                        if not rec:
                            found += pg.locator(".sdg").nth(i).evaluate(COLLIDE)
                        for c in found:
                            k2 = "%s | %s %s | %s" % (c["text"], c["tag"], c["cls"], "halo" if c["halo"] else "HARD")
                            R["collisions"].setdefault("%dpx" % width, {}).setdefault(k2, 0)
                            R["collisions"]["%dpx" % width][k2] += 1
                        if not rec:
                            R["heights"].setdefault("%dpx" % width, set()).add(round(pg.locator(".sdg").nth(i).bounding_box()["height"]))
                        if rec:
                            frames = rec.stop()
                            boxes = {"figure": (fig["x"], fig["y"], fig["x"] + fig["width"], fig["y"] + fig["height"])}
                            if cap:
                                boxes["caption"] = (cap["x"], cap["y"], cap["x"] + cap["width"], cap["y"] + cap["height"])
                            r = analyse(frames, boxes, t0)
                            R["pops"].append({"change": label, **{k: v for k, v in r.items()}})

                    if sc > 0:
                        act("scenario %d" % (sc + 1), lambda: pg.locator(".sdg").nth(i).locator(".sdg-scen button").nth(sc).click())
                    else:
                        act("scenario 1 (rest)", lambda: None)
                    nxt = lambda: pg.locator(".sdg").nth(i).get_by_role("button", name="Next step")
                    back = lambda: pg.locator(".sdg").nth(i).get_by_role("button", name="Back")
                    s = 0
                    while nxt().count() and nxt().is_enabled():
                        s += 1
                        act("s%d next->%d" % (sc + 1, s + 1), lambda: nxt().click())
                    while back().count() and back().is_enabled():
                        act("s%d back->%d" % (sc + 1, s), lambda: back().click())
                        s -= 1
            if errs:
                print("PAGE ERRORS at %d:" % width, errs)
            ctx.close()
        b.close()
    for key, R in report.items():
        for wd in R["heights"]:
            R["heights"][wd] = sorted(R["heights"][wd])
        hardn = sum(v for wd in R["collisions"].values() for k, v in wd.items() if k.endswith("HARD"))
        halon = sum(v for wd in R["collisions"].values() for k, v in wd.items() if k.endswith("halo"))
        hard += hardn
        pops = [x for x in R["pops"] if any(isinstance(v, dict) and v.get("pop") for v in x.values())]
        print("%s  hard collisions %d  (halo-covered %d)  pops %d/%d  heights %s" % (
            key, hardn, halon, len(pops), len(R["pops"]), R["heights"]))
        for wd, d in R["collisions"].items():
            for k, v in sorted(d.items()):
                if k.endswith("HARD"):
                    print("    %s  %s  x%d" % (wd, k, v))
        for x in pops:
            print("    pop  %s  %s" % (x["change"], {k: v for k, v in x.items() if k != "change"}))
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(report, indent=1, default=list))
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main()
