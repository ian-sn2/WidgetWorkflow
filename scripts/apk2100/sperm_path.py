"""APK2100 Chapter 25: the path of sperm, animated over the male overview diagram (2026-12-03).

A "Path of sperm" button beside "Quiz me" on the male overview. Pressed, a small group of sperm swims the route
the chapter describes -- testis, epididymis, vas deferens up in front of the pubic bone and over the bladder,
ejaculatory duct, the three parts of the urethra, out at the meatus -- leaving a glowing trail. Each stop lights the
structure it is passing and the printed label that names it (the boxes are the quiz's own, from label_boxes.json),
and the bar says in a sentence what happens there. Play/Pause, Back and Next; it pauses itself off screen and
starts paused when the reader's device asks for reduced motion.

The route is traced on the image's own ducts (image pixels, 2295 x 1588). Two stretches the picture does not draw
(the duct behind the penis on its way up the spermatic cord) are dashed.
"""
import json, html as H

# (path in image pixels, dashed = not drawn in the picture)
SEGS = [
    ("M700 1310 C680 1280 735 1262 728 1235 S690 1200 712 1175", 0),                                    # 0 testis
    ("M712 1175 C735 1158 785 1158 808 1185 C828 1215 824 1300 812 1350 S800 1392 800 1392", 0),        # 1 epididymis
    ("M800 1392 C815 1402 838 1382 842 1340 C848 1290 845 1230 828 1195 C812 1165 788 1135 778 1100 "
     "C768 1040 765 960 762 880", 0),                                                                    # 2 vas, scrotum
    ("M762 880 C755 800 700 760 688 700", 1),                                                            # 3 cord, hidden
    ("M688 700 C683 600 680 480 680 400 C680 340 700 318 722 320 C742 322 752 345 760 380", 0),         # 4 vas, front of pubis
    ("M760 380 C800 392 1000 398 1150 400 C1190 404 1212 430 1212 470 L1212 600 C1212 640 1195 670 1165 690", 0),  # 5 over/behind bladder
    ("M1165 690 C1130 705 1080 745 1035 800", 0),                                                        # 6 ejaculatory duct
    ("M1035 800 C1022 818 1016 840 1012 855", 0),                                                        # 7 prostatic urethra
    ("M1012 855 C1006 875 994 892 978 898", 0),                                                          # 8 membranous urethra
    ("M978 898 C930 906 870 893 800 860 C760 845 700 855 650 880 C610 902 585 930 565 975 "
     "C545 1020 525 1080 518 1150 C512 1230 510 1300 512 1395", 0),                                      # 9 spongy urethra
    ("M512 1395 L517 1500", 2),                                                                          # 10 out (no trail)
]

# title, text (own wording, from the chapter's prose), segments, labels lit, glows (x, y, r)
STOPS = [
    ("Testis",
     "Sperm are made in the coiled seminiferous tubules. They drain into the rete testis and leave through the "
     "efferent ductules.",
     [0], ["Testicle (Testis)"], [(712, 1290, 125)]),
    ("Epididymis",
     "From head to body to tail. Sperm come in immature and leave the tail ready to function.",
     [1], ["Epididymis"], [(800, 1265, 95)]),
    ("Vas deferens",
     "At the tail the duct turns back up as the vas (ductus) deferens and climbs in the spermatic cord, in front "
     "of the pubic bone.",
     [2, 3, 4], ["Vas deferens"], [(780, 1060, 60), (684, 520, 70)]),
    ("Over the bladder",
     "It arches over the top of the bladder, passes medial to the ureter and turns down behind it, widening into "
     "the ampulla. The sperm carry only about 10% of the final fluid.",
     [5], ["Vas deferens", "Bladder", "Ureter"], [(960, 400, 150), (1205, 560, 70)]),
    ("Ejaculatory duct",
     "The ampulla joins the seminal vesicle to make the ejaculatory duct. The vesicle adds about 60% of the "
     "fluid, and only now is it semen.",
     [6], ["Seminal vesicle", "Ejaculatory duct"], [(1238, 560, 80), (1110, 740, 55)]),
    ("Prostatic urethra",
     "The duct runs through the prostate and empties into the prostatic urethra. The prostate adds about 30% of "
     "the fluid.",
     [7], ["Prostate", "Urethra"], [(1003, 752, 108)]),
    ("Membranous urethra",
     "A short stretch through the pelvic floor. Just below it, the bulbourethral glands add a fluid that "
     "lubricates the urethra and neutralizes leftover acidic urine.",
     [8], ["Urethra", "Bulbourethral gland (Cowper's gland)"], [(1046, 852, 48), (1000, 880, 50)]),
    ("Spongy urethra",
     "The longest part, running through the corpus spongiosum the length of the penis.",
     [9], ["Corpus spongiosum", "Urethra"], [(560, 920, 90), (800, 865, 80)]),
    ("External urethral orifice",
     "Semen leaves the body through the opening at the tip of the glans.",
     [10], ["Urethral opening (Meatus)", "Penis glans"], [(512, 1395, 60)]),
]

CSS = r"""<style id="sp-css">
.tf .sp-svg { position:absolute; inset:0; width:100%; height:100%; pointer-events:none; opacity:0; transition:opacity .35s; overflow:visible; }
.tf.sperm .sp-svg { opacity:1; }
.tf .tf-stage img { transition:filter .35s; }
.tf.sperm .tf-stage img { filter:saturate(.72) brightness(1.03); }
.sp-svg .sp-route { fill:none; stroke:#fff; stroke-opacity:.55; stroke-width:2; stroke-dasharray:3 5; vector-effect:non-scaling-stroke; }
.sp-svg .sp-halo { fill:none; stroke:#bfe4ff; stroke-opacity:.75; stroke-width:9; stroke-linecap:round; vector-effect:non-scaling-stroke; filter:url(#sp-blur); }
.sp-svg .sp-core { fill:none; stroke:#1a7fe0; stroke-width:3.2; stroke-linecap:round; vector-effect:non-scaling-stroke; }
.sp-svg .sp-core.hid { stroke-dasharray:6 5; stroke-opacity:.85; }
.sp-svg .sp-halo.hid { stroke-opacity:.35; }
.sp-svg .sp-glow { opacity:0; transition:opacity .6s; }
.sp-svg .sp-glow.on { opacity:1; animation:sp-pulse 2.4s ease-in-out infinite; }
.sp-svg .sp-glow2 { fill:none; stroke:#fff; stroke-width:2.5; vector-effect:non-scaling-stroke; filter:url(#sp-blur1); }
.sp-svg .sp-glow2.on { opacity:.95; }
@keyframes sp-pulse { 50% { opacity:.6; } }
@media (prefers-reduced-motion: reduce) { .sp-svg .sp-glow.on { animation:none; } }
.sp-svg .sp-lab { fill:#1a7fe0; fill-opacity:.12; stroke:#1a7fe0; stroke-width:2; vector-effect:non-scaling-stroke; opacity:0; transition:opacity .4s; }
.sp-svg .sp-lab.on { opacity:1; }
.sp-svg .sp-cell .hd { fill:url(#sp-head); stroke:#0d4f96; stroke-width:1.1; vector-effect:non-scaling-stroke; }
.sp-svg .sp-cell .mp { fill:#9fc9f2; }
.sp-svg .sp-cell .tl { fill:none; stroke:#0d4f96; stroke-width:1.4; stroke-linecap:round; vector-effect:non-scaling-stroke; }
.sp-svg .sp-cell .tlw { fill:none; stroke:#fff; stroke-opacity:.85; stroke-width:3.6; stroke-linecap:round; vector-effect:non-scaling-stroke; }
@media (max-width:600px) { .sp-svg .sp-halo { stroke-width:6; } .sp-svg .sp-core { stroke-width:2.2; } }
.tf .tf-msg .sp-t { display:block; color:#33415c; margin-top:2px; }
</style>"""

JS = r"""<script id="sp-js">
(function () {
  function init(root) {
    var svg = root.querySelector('.sp-svg'); if (!svg) return;
    var cfg = JSON.parse(root.querySelector('.sp-data').textContent);
    var msg = root.querySelector('.tf-msg'), btns = root.querySelector('.tf-btns'), stage = root.querySelector('.tf-stage');
    var halos = svg.querySelectorAll('.sp-halo'), cores = svg.querySelectorAll('.sp-core'), guide = svg.querySelectorAll('.sp-seg');
    var cells = svg.querySelectorAll('.sp-cell'), glows = svg.querySelectorAll('.sp-glow'), labs = svg.querySelectorAll('.sp-lab');
    var lens = [], start = [], L = 0;
    for (var i = 0; i < guide.length; i++) { lens.push(guide[i].getTotalLength()); start.push(L); L += lens[i]; }
    cores.forEach(function (c, i) { c.style.strokeDasharray = c.classList.contains('hid') ? '' : lens[i] + ' ' + lens[i]; });
    // each stop gets a fixed share of time, so a short stop is not over before its sentence is read
    var stops = cfg.stops, T = [], tsum = 0;
    stops.forEach(function (s) { var l = 0; s.segs.forEach(function (k) { l += lens[k]; }); s.a = start[s.segs[0]]; s.b = s.a + l; s.d = 4.2 + l / 260; T.push(tsum); tsum += s.d; });
    var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var on = false, playing = false, t = 0, last = 0, raf = 0, cur = -1, seen = true, pb = null, phase = 0;
    function posAt(d) {                        // distance along the whole route -> point and heading
      d = Math.max(0, Math.min(L - .01, d));
      var k = 0; while (k < lens.length - 1 && d > start[k] + lens[k]) k++;
      var u = d - start[k], p = guide[k].getPointAtLength(u), q = guide[k].getPointAtLength(Math.min(lens[k], u + 4)), r = guide[k].getPointAtLength(Math.max(0, u - 4));
      return { x: p.x, y: p.y, a: Math.atan2(q.y - r.y, q.x - r.x) };
    }
    function distAt(tt) {                      // time -> distance, linear within each stop
      for (var i = stops.length - 1; i >= 0; i--) if (tt >= T[i]) { var s = stops[i], f = Math.min(1, (tt - T[i]) / s.d); return { d: s.a + (s.b - s.a) * ease(f), i: i, f: f }; }
      return { d: 0, i: 0, f: 0 };
    }
    function ease(f) { var a = .12, v = 1 / (1 - a); return f < a ? v * f * f / (2 * a) : f > 1 - a ? 1 - v * (1 - f) * (1 - f) / (2 * a) : v * (a / 2 + f - a); }
    function scale() { return 2295 / Math.max(200, stage.getBoundingClientRect().width); }
    function draw() {
      var small = stage.getBoundingClientRect().width < 560, r = distAt(t), d = r.d, sc = scale(), gap = (small ? 21 : 30) * sc;
      if (r.i === stops.length - 1) d += 5 * gap * ease(r.f);   // the last stop carries the whole group out
      for (var k = 0; k < cores.length; k++) {
        var f = Math.max(0, Math.min(lens[k], d - start[k]));
        if (cores[k].classList.contains('hid')) { var v = f > 0 ? 1 : 0; cores[k].style.opacity = v; halos[k].style.opacity = v; }
        else { cores[k].style.strokeDashoffset = lens[k] - f; halos[k].style.strokeDasharray = f + ' ' + (lens[k] + 1); }
      }
      var sz = sc * (small ? .62 : .8), lastSeg = start[start.length - 1];
      cells.forEach(function (c, j) {
        var dj = d - j * gap * (1 + .18 * Math.sin(j * 1.7)), op = dj < 0 ? 0 : 1;
        if (dj > lastSeg) op = Math.max(0, 1 - (dj - lastSeg) / (lens[lens.length - 1] * .9));
        var p = posAt(dj), side = (j % 2 ? 1 : -1) * Math.min(j, 2) * 4 * sc;
        var x = p.x - Math.sin(p.a) * side, y = p.y + Math.cos(p.a) * side;
        c.setAttribute('transform', 'translate(' + x.toFixed(1) + ' ' + y.toFixed(1) + ') rotate(' + (p.a * 57.2958).toFixed(1) + ') scale(' + sz.toFixed(3) + ')');
        c.style.opacity = op;
        var w = phase * 9 + j * 1.3, tl = 'M-7 0';
        for (var s = 1; s <= 8; s++) { var xx = -7 - s * 4.4, yy = Math.sin(w - s * .9) * (0.5 + s * .38); tl += ' L' + xx.toFixed(1) + ' ' + yy.toFixed(2); }
        c.querySelector('.tl').setAttribute('d', tl); c.querySelector('.tlw').setAttribute('d', tl);
      });
      if (r.i !== cur) show(r.i);
    }
    function show(i) {
      cur = i; var s = stops[i];
      glows.forEach(function (g) { g.classList.toggle('on', +g.dataset.s === i); });
      labs.forEach(function (l) { l.classList.toggle('on', s.labels.indexOf(l.dataset.n) >= 0); });
      msg.innerHTML = '<b>' + s.title + '</b> <span class="tf-n">' + (i + 1) + ' of ' + stops.length + '</span><span class="sp-t">' + s.text + '</span>';
    }
    function frame(now) {
      raf = 0; if (!on) return;
      var dt = Math.min(.05, (now - last) / 1000); last = now;
      if (playing && seen) { t += dt; phase += dt; if (t >= tsum) { t = tsum; setPlay(false); } }
      else if (seen && !reduce) phase += dt * .35;    // tails keep a slow beat while paused
      draw(); if (playing || !reduce) raf = requestAnimationFrame(frame);
    }
    function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
    function setPlay(v) { playing = v; if (pb) pb.textContent = v ? 'Pause' : (t >= tsum ? 'Replay' : 'Play'); kick(); }
    function btn(label, fn, pri) { var b = document.createElement('button'); b.type = 'button'; b.className = 'tf-b' + (pri ? ' pri' : ''); b.textContent = label; b.addEventListener('click', fn); btns.appendChild(b); return b; }
    function jump(i) { i = Math.max(0, Math.min(stops.length - 1, i)); t = T[i] + (playing ? 0 : stops[i].d * .999); cur = -1; draw(); kick(); }
    root.spStart = function () {
      on = true; root.classList.add('sperm'); btns.innerHTML = '';
      pb = btn('Pause', function () { if (t >= tsum) { t = 0; cur = -1; } setPlay(!playing); }, true);
      btn('Back', function () { var i = distAt(t).i; jump(playing && t - T[i] > 1.5 ? i : i - 1); });
      btn('Next', function () { var i = distAt(t).i; if (i < stops.length - 1) jump(i + 1); else { t = tsum; draw(); setPlay(false); } });
      btn('End', function () { root.spStop(); root.tfIdle(); });
      t = 0; cur = -1; phase = 0; draw();
      if (reduce) { jump(0); setPlay(false); } else setPlay(true);
    };
    root.spStop = function () { on = false; playing = false; root.classList.remove('sperm'); if (raf) cancelAnimationFrame(raf); raf = 0; };
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; if (seen && on) kick(); }).observe(root);
    window.addEventListener('resize', function () { if (on) draw(); });
  }
  function go() { document.querySelectorAll('.tf').forEach(init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
</script>"""


def overlay(entry):
    """The SVG laid over the male overview, plus its data block."""
    W, Hh = entry["size"]
    boxes = {}
    for name, x, y, w, h in entry["labels"]:
        boxes.setdefault(name, (x, y, w, h))
    for s in STOPS:
        for n in s[3]:
            assert n in boxes, n
    p = .006 * W
    o = ['<svg class="sp-svg" viewBox="0 0 %d %d" aria-hidden="true" focusable="false">' % (W, Hh),
         '<defs><filter id="sp-blur" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="3"/></filter>'
         '<filter id="sp-blur1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.5"/></filter>'
         '<radialGradient id="sp-glow"><stop offset="0" stop-color="#fffdf5" stop-opacity=".62"/>'
         '<stop offset=".6" stop-color="#fff4d6" stop-opacity=".38"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="sp-head" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#fff"/>'
         '<stop offset=".6" stop-color="#e4f1ff"/><stop offset="1" stop-color="#8ebde9"/></radialGradient></defs>']
    for i, s in enumerate(STOPS):
        for x, y, r in s[4]:
            o.append('<circle class="sp-glow" data-s="%d" cx="%d" cy="%d" r="%d" fill="url(#sp-glow)"/>' % (i, x, y, r))
            o.append('<circle class="sp-glow sp-glow2" data-s="%d" cx="%d" cy="%d" r="%d"/>' % (i, x, y, r * .9))
    for n in sorted({n for s in STOPS for n in s[3]}):
        x, y, w, h = boxes[n]
        # kept inside the picture: a label printed flush to an edge would otherwise lose that side of its box
        m = 9
        l, tp = max(m, x - p), max(m, y - p)
        r, bt = min(W - m, x + w + p), min(Hh - m, y + h + p)
        o.append('<rect class="sp-lab" data-n="%s" x="%.0f" y="%.0f" width="%.0f" height="%.0f" rx="10"/>'
                 % (H.escape(n), l, tp, r - l, bt - tp))
    o.append('<g>' + "".join('<path class="sp-seg sp-route" d="%s"%s/>' % (d, ' style="visibility:hidden"' if k == 2 else '')
                             for d, k in SEGS) + '</g>')
    # the trail: a halo and a core per drawn segment (the exit segment draws none)
    o.append('<g>' + "".join('<path class="sp-halo%s" d="%s"/>' % (" hid" if k == 1 else "", d) for d, k in SEGS[:-1]) + '</g>')
    o.append('<g>' + "".join('<path class="sp-core%s" d="%s"/>' % (" hid" if k == 1 else "", d) for d, k in SEGS[:-1]) + '</g>')
    cell = ('<g class="sp-cell" style="opacity:0"><path class="tlw"/><path class="tl"/>'
            '<rect class="mp" x="-9" y="-1.6" width="4" height="3.2" rx="1.4"/>'
            '<ellipse class="hd" cx="0" cy="0" rx="6.2" ry="4"/></g>')
    o.append('<g>' + cell * 5 + '</g></svg>')
    data = {"stops": [{"title": t, "text": x, "segs": sg, "labels": lb} for t, x, sg, lb, _ in STOPS]}
    for s in data["stops"]:
        assert len(s["title"]) + len(s["text"]) <= 200, s["title"]
    o.append('<script type="application/json" class="sp-data">%s</script>' % json.dumps(data))
    return "\n".join(o)
