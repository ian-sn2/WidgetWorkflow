"""APK2100 Chapter 25: the cycle scrubber, built from what the chapter itself says (2026-12-03).

One slider runs through a single cycle, Start -> Midway -> End, and three drawings move with it:
  * the ovary and uterine tube: a follicle grows in the cortex, releases its oocyte at midway, the fimbriae sweep the
    oocyte into the tube and cilia and muscle move it toward the uterus, and the corpus luteum (on the chapter's ovary
    figure) forms where the follicle was;
  * the uterine lining: the functional layer is shed, the basal layer builds a new one, and with no implantation it
    is shed again;
  * the cervical mucus: thick and sticky, watery about midway (the most likely time to get pregnant).
The chapter gives no hormones, phase names or day numbers, so neither does this (Ian, 2026-12-03: "Chapter 25's
content only"). Stage text is original wording.

chapter25.py inserts widget() just before the "Ligaments of the Internal Genitalia" heading, after the endometrium
and cervix passages it draws on.
"""
import json
from cycle_art import ovary_svg, lining_svg, mucus_svg, CONST

STAGES = [  # (from u, title, text); every text <= 200 characters
    (0.00, "Start of the cycle", "With no fertilized egg to support, the functional layer of the endometrium is shed in menstruation. The basal layer stays in place."),
    (0.10, "Before midway", "A follicle grows in the ovary's cortex while cells of the basal layer build a new functional layer. Thick, sticky mucus still blocks the cervical canal."),
    (0.45, "Midway", "The mature follicle releases its oocyte, and cilia on the fimbriae sweep it into the uterine tube. Cervical mucus turns watery: the most likely time to get pregnant."),
    (0.60, "After midway", "Beating cilia and smooth-muscle contractions carry the oocyte toward the uterus. A corpus luteum forms where the follicle was, and the thick, blood-rich lining is ready."),
    (0.92, "End of the cycle", "No fertilized egg implants, so the functional layer is shed again and the cycle starts over."),
]
for _, _, s in STAGES:
    assert len(s) <= 200, len(s)

CSS = r"""
.oc { --ink:#1c2a44; --muted:#5b6474; --rule:#dfe3ea; max-width:900px; margin:18px auto; padding:12px 16px 14px; background:#fff;
  border:1px solid var(--rule); border-radius:10px; box-sizing:border-box; font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; }
.oc * { box-sizing:border-box; }
.oc .oc-title { font-weight:800; font-size:1.02rem; margin:0 0 8px; }
.oc .oc-grid { display:grid; grid-template-columns:1.65fr 1fr; gap:10px 14px; align-items:start; }
.oc .oc-col { display:flex; flex-direction:column; gap:8px; }
.oc .oc-pane { border:1px solid var(--rule); border-radius:8px; background:#fdfbfb; padding:6px 8px 4px; }
.oc .oc-pane h5 { margin:0 0 2px; font-size:.82rem; font-weight:800; color:var(--muted); letter-spacing:.02em; }
.oc svg { display:block; width:100%; height:auto; }
.oc svg text { font-family:"Red Hat Display", system-ui, sans-serif; font-size:12px; font-weight:800; fill:#1c2a44; }
.oc .oc-ld { fill:none; stroke:#1c2a44; stroke-width:.9; }
.oc .oc-ldd { fill:#1c2a44; }
.oc .oc-dyn { transition:opacity .25s; }
.oc .oc-fim .f1 { stroke:#b25a68; stroke-width:8.5; }
.oc .oc-fim .f2 { stroke:#e29aa4; stroke-width:6; }
.oc .oc-fim .f3 { stroke:#f6cdd2; stroke-width:1.6; opacity:.9; }
.oc .oc-pf { fill:#fbe9d2; stroke:#e2b688; stroke-width:.7; }
.oc .oc-po { fill:#e98c98; }
.oc .oc-ctl { display:flex; align-items:center; gap:12px; margin:12px 0 0; }
.oc .oc-play { flex:none; font:inherit; font-size:.88rem; font-weight:700; min-height:40px; padding:5px 14px; border-radius:8px; cursor:pointer;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; display:inline-flex; align-items:center; gap:6px; }
.oc .oc-play svg { width:12px; height:12px; fill:currentColor; }
.oc .oc-play:focus-visible, .oc input:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.oc .oc-track { flex:1; min-width:0; }
.oc input[type=range] { width:100%; margin:0; height:28px; accent-color:#c4505f; cursor:pointer; }
.oc .oc-ticks { position:relative; height:1.3em; font-size:.8rem; color:var(--muted); margin-top:-2px; }
.oc .oc-ticks span { position:absolute; top:0; }
.oc .oc-ticks span:nth-child(1) { left:0; }
.oc .oc-ticks span:nth-child(2) { left:50%; transform:translateX(-50%); }
.oc .oc-ticks span:nth-child(3) { right:0; }
.oc .oc-say { margin:10px 0 0; padding:8px 12px; border-left:4px solid #c4505f; background:#fbf4f5; border-radius:0 8px 8px 0; font-size:.93rem; line-height:1.4; min-height:3.6em; }
.oc .oc-say b { display:block; font-weight:800; }
@media (max-width:640px) {
  .oc { padding:10px 10px 12px; }
  .oc .oc-grid { grid-template-columns:1fr; }
  .oc .oc-col { flex-direction:row; }
  .oc .oc-col .oc-pane { flex:1; min-width:0; }
  .oc svg text { font-size:15.5px; }
  .oc .oc-col svg text { font-size:13.5px; }
  .oc .oc-play { min-height:44px; }
  .oc input[type=range] { height:44px; }
}
@media (max-width:480px) {
  .oc .oc-col { flex-direction:column; }
  .oc .oc-col svg text { font-size:12.5px; }
  .oc svg text { font-size:17px; }
}
"""

JS = r"""
(function () {
  var root = document.getElementById('oc-cycle'); if (!root) return;
__BODY__
  function step(now) {
    if (!playing) { last = null; return; }
    if (last === null) last = now;
    var dt = Math.min(50, now - last); last = now; clock += dt;
    u = (u + dt / 18000) % 1; render(); requestAnimationFrame(step);
  }
  function setPlay(on) {
    playing = on;
    btn.innerHTML = on ? '<svg viewBox="0 0 12 12"><rect x="2" y="1" width="3" height="10"/><rect x="7" y="1" width="3" height="10"/></svg>Pause'
                       : '<svg viewBox="0 0 12 12"><path d="M2 1 L11 6 L2 11 Z"/></svg>Play';
    btn.setAttribute('aria-label', on ? 'Pause the cycle' : 'Play the cycle');
    if (on) requestAnimationFrame(step);
  }
  btn.addEventListener('click', function () { setPlay(!playing); });
  range.addEventListener('input', function () { if (playing) setPlay(false); u = range.value / 1000; render(); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { es.forEach(function (e) { if (!e.isIntersecting && playing) setPlay(false); }); }).observe(root);
  render(); setPlay(false);
})();
"""

def widget():
    import os
    def rnd(x): return [rnd(v) for v in x] if isinstance(x, (list, tuple)) else round(x, 1)
    body = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cycle_body.js"), encoding="utf-8").read()
    js = (JS.replace("__BODY__", body).replace("__STAGES__", json.dumps([[a, b, c] for a, b, c in STAGES]))
            .replace("__CONST__", json.dumps({k: rnd(v) for k, v in CONST.items()})))
    return (f'<div class="oc" id="oc-cycle">\n<style>{CSS}</style>\n<p class="oc-title">One Cycle in the Ovary, Uterine Tube and Uterus</p>\n'
            f'<div class="oc-grid"><div class="oc-pane"><h5>Ovary and Uterine Tube</h5>{ovary_svg()}</div>\n'
            f'<div class="oc-col"><div class="oc-pane"><h5>Uterine Lining</h5>{lining_svg()}</div>'
            f'<div class="oc-pane"><h5>Cervical Mucus</h5>{mucus_svg()}</div></div></div>\n'
            f'<div class="oc-ctl"><button type="button" class="oc-play"></button><div class="oc-track">'
            f'<input type="range" min="0" max="1000" value="0" step="1" aria-label="Point in the cycle">'
            f'<div class="oc-ticks"><span>Start</span><span>Midway</span><span>End</span></div></div></div>\n'
            f'<p class="oc-say" aria-live="polite"></p>\n<script>{js}</script>\n</div>')
