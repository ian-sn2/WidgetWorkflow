"""APK2100 Chapter 25 (the reproductive system): tap-to-find quizzes on the labeled anatomy diagrams, 2026-12-03.

Every labeled diagram keeps its image exactly as printed. Above it sits one button, "Quiz me"; pressed, every printed
label is covered by a blank chip and the bar asks for one structure at a time ("Find: Epididymis"). Tapping the right
chip uncovers it, a wrong tap says which structure that was, and the bar counts what is left. Where the same name is
printed twice (the tunica albuginea, on the testis), it is asked once and either copy counts.

The label boxes come from labels_ocr.py (label_boxes.json, image pixels), so the chips sit on the printed text
rather than where someone guessed it was. On a phone the printed labels are about five pixels tall, so during a
quiz the diagram is widened to where a label is readable and scrolls sideways inside its own box; the page never does.

    python scripts/apk2100/chapter25.py SRC.html OUT.html
"""
import sys, os, re, json, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cycle, sperm_path

HERE = os.path.dirname(os.path.abspath(__file__))
BOXES = json.load(open(os.path.join(HERE, "label_boxes.json")))
SHOW = {"(Wall of uterus)": "Wall of uterus"}   # the name asked for, where the printed one is a parenthetical

CSS = r"""<style id="tf-css">
.tf { position:relative; }
.tf .tf-bar { display:flex; flex-wrap:wrap; align-items:center; gap:6px 10px; margin:0 0 8px; padding:6px 8px 6px 12px;
  border:1px solid #d7e0ec; border-radius:10px; background:#f6f9fd; font-size:.95rem; line-height:1.3; min-height:44px; box-sizing:border-box; }
.tf .tf-msg { flex:1 1 12em; min-width:0; color:#33415c; }
.tf .tf-msg b { color:#0f2a52; }
.tf .tf-msg .tf-n { color:#5b6b85; font-variant-numeric:tabular-nums; white-space:nowrap; }
.tf .tf-msg .tf-no { color:#b3261e; }
.tf .tf-msg .tf-yes { color:#1d7a3e; }
.tf .tf-btns { display:flex; gap:6px; flex-wrap:wrap; }
.tf button.tf-b { font:inherit; font-size:.9rem; font-weight:700; min-height:36px; padding:6px 14px; border-radius:8px; cursor:pointer;
  border:1px solid #c5d2e4; background:#fff; color:#1f4e8c; }
.tf button.tf-b.pri { background:#1f4e8c; border-color:#1f4e8c; color:#fff; }
.tf button.tf-b:hover { filter:brightness(.96); }
.tf button.tf-b:focus-visible, .tf .tf-chip:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.tf .tf-scroll { overflow-x:auto; -webkit-overflow-scrolling:touch; border-radius:6px; }
.tf .tf-stage { position:relative; width:100%; }
.tf .tf-stage img { width:100% !important; max-width:none !important; margin:0 !important; display:block; }
.tf.quiz .tf-stage { min-width:var(--tf-min, 0px); }
.tf .tf-chip { position:absolute; box-sizing:border-box; padding:0; margin:0; border:1.5px dashed #7f9cc4; border-radius:5px;
  background:#e9f0fa; cursor:pointer; opacity:0; pointer-events:none; transition:opacity .2s, background-color .2s, border-color .2s; }
.tf.quiz .tf-chip { opacity:1; pointer-events:auto; }
.tf.quiz .tf-chip.done { opacity:0; pointer-events:none; }
.tf .tf-chip.ok { opacity:1 !important; background:transparent; border:2px solid #1d9a4a; transition:none; }
.tf .tf-chip.gave { opacity:1 !important; background:transparent; border:2px solid #d98b00; transition:none; }
.tf .tf-chip.no { background:#fbe3e1; border-color:#c4473d; border-style:solid; animation:tf-shake .32s; }
@keyframes tf-shake { 25% { transform:translateX(-3px); } 75% { transform:translateX(3px); } }
@media (prefers-reduced-motion: reduce) { .tf .tf-chip.no { animation:none; } }
@media (max-width:600px) {
  .tf .tf-bar { padding:6px 6px 6px 10px; }
  .tf button.tf-b { min-height:44px; }
}
</style>"""

JS = r"""<script id="tf-js">
(function () {
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function init(root) {
    var stage = root.querySelector('.tf-stage'), msg = root.querySelector('.tf-msg'), btns = root.querySelector('.tf-btns');
    var chips = Array.prototype.slice.call(root.querySelectorAll('.tf-chip'));
    var names = [], seen = {};
    chips.forEach(function (c) { var n = c.dataset.n; if (!seen[n]) { seen[n] = 1; names.push(n); } });
    var order = [], k = 0, wrong = 0, gave = 0, live = false, lock = false;
    var total = names.length;
    function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
    function btn(label, fn, pri) { var b = document.createElement('button'); b.type = 'button'; b.className = 'tf-b' + (pri ? ' pri' : ''); b.textContent = label; b.addEventListener('click', fn); btns.appendChild(b); return b; }
    function idle() {
      live = false; root.classList.remove('quiz'); btns.innerHTML = '';
      chips.forEach(function (c) { c.className = 'tf-chip'; c.tabIndex = -1; });
      msg.innerHTML = 'Test yourself on the <b>' + total + '</b> labels in this diagram.';
      btn('Quiz me', start, true);
      if (root.querySelector('.sp-svg')) btn('Path of sperm', function () { root.spStart(); });
    }
    function start() {
      live = true; order = shuffle(names.slice()); k = 0; wrong = 0; gave = 0;
      root.classList.add('quiz'); chips.forEach(function (c) { c.className = 'tf-chip'; c.tabIndex = 0; });
      btns.innerHTML = ''; btn('Show me', give); btn('End', idle);
      ask('');
      var sc = root.querySelector('.tf-scroll'); if (sc) sc.scrollLeft = 0;
    }
    function ask(pre) {
      if (k >= order.length) { finish(); return; }
      msg.innerHTML = pre + 'Find: <b>' + esc(order[k]) + '</b> <span class="tf-n">' + (k + 1) + ' of ' + total + '</span>';
    }
    function finish() {
      live = false; btns.innerHTML = '';
      var miss = wrong + gave;
      msg.innerHTML = '<span class="tf-yes"><b>All ' + total + ' found.</b></span> ' +
        (miss ? (wrong ? wrong + ' wrong tap' + (wrong > 1 ? 's' : '') : '') + (wrong && gave ? ', ' : '') + (gave ? gave + ' shown' : '') + '.' : 'No wrong taps.');
      btn('Again', start, true); btn('Done', idle);
    }
    function of(n) { return chips.filter(function (c) { return c.dataset.n === n; }); }
    function mark(n, cls) {
      of(n).forEach(function (c) { c.classList.add(cls); c.tabIndex = -1; });
      lock = true;
      setTimeout(function () { of(n).forEach(function (c) { c.classList.remove(cls); c.classList.add('done'); }); lock = false; }, 650);
    }
    function give() { if (!live || lock) return; gave++; var n = order[k]; mark(n, 'gave'); k++; ask('That one is shown in orange. '); }
    function pick(c) {
      if (!live || lock || !c || c.classList.contains('done')) return;
      var n = order[k];
      if (c.dataset.n === n) { mark(n, 'ok'); k++; ask('<span class="tf-yes">Yes.</span> '); return; }
      wrong++; c.classList.remove('no'); void c.offsetWidth; c.classList.add('no');
      setTimeout(function () { c.classList.remove('no'); }, 700);
      msg.innerHTML = '<span class="tf-no">That is the <b>' + esc(c.dataset.n.toLowerCase()) + '</b>.</span> Find: <b>' + esc(n) + '</b> <span class="tf-n">' + (k + 1) + ' of ' + total + '</span>';
    }
    // a printed label can be a few pixels tall, so a tap goes to the nearest chip within reach rather than needing a direct hit
    stage.addEventListener('click', function (e) {
      if (!live) return;
      if (e.detail === 0 && e.target.classList.contains('tf-chip')) { pick(e.target); return; }
      var best = null, bd = 1e9, x = e.clientX, y = e.clientY, reach = 18;
      chips.forEach(function (c) {
        if (c.classList.contains('done')) return;
        var r = c.getBoundingClientRect(), dx = Math.max(r.left - x, 0, x - r.right), dy = Math.max(r.top - y, 0, y - r.bottom), d = Math.hypot(dx, dy);
        if (d <= reach && d < bd) { bd = d; best = c; }
      });
      if (best) pick(best);
    });
    root.addEventListener('keydown', function (e) { if (e.key === 'Escape' && live) { e.preventDefault(); idle(); } });
    root.tfIdle = idle;
    idle();
  }
  function go() { document.querySelectorAll('.tf').forEach(init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
</script>"""

def widget(img, entry):
    W, Hh = entry["size"]
    hs = sorted(l[4] for l in entry["labels"])
    line = hs[len(hs) // 4]                                   # a single printed line, roughly
    minw = min(760, round(W * 10.5 / line))                   # wide enough that a label is ~10px tall
    m = re.search(r'class="([^"]*)"', img); cls = m.group(1) if m else ""
    width = " ".join(c for c in cls.split() if c.startswith(("image-wide", "image-right")))
    padx, pady = .006 * W, .006 * W
    chips = []
    for i, (name, x, y, w, h) in enumerate(entry["labels"]):
        n = SHOW.get(name, name)
        l, t = max(0, x - padx), max(0, y - pady); r, b = min(W, x + w + padx), min(Hh, y + h + pady)
        chips.append('<button type="button" class="tf-chip" tabindex="-1" data-n="%s" aria-label="Hidden label %d" '
                     'style="left:%.2f%%;top:%.2f%%;width:%.2f%%;height:%.2f%%"></button>'
                     % (H.escape(n), i + 1, 100 * l / W, 100 * t / Hh, 100 * (r - l) / W, 100 * (b - t) / Hh))
    if entry["key"] == "01-male":
        chips.append(sperm_path.overlay(entry))
    return ('<figure class="tf %s" style="--tf-min:%dpx">\n<div class="tf-bar" role="status" aria-live="polite"><span class="tf-msg"></span>'
            '<span class="tf-btns"></span></div>\n<div class="tf-scroll"><div class="tf-stage">\n%s\n%s\n</div></div>\n</figure>'
            % (width, minw, img.strip(), "\n".join(chips)))

def build(src, out):
    t = open(src, encoding="utf-8").read()
    n = 0
    for f, entry in BOXES.items():
        pat = re.compile(r'<img\s[^>]*?src="[^"]*/' + re.escape(f) + r'"[^>]*?/?>', re.S)
        hits = pat.findall(t); assert len(hits) == 1, (f, len(hits))
        t = t.replace(hits[0], widget(hits[0], entry)); n += 1
    # the cycle scrubber goes after the cervix and endometrium passages it draws on
    h = "<h2>Ligaments of the Internal Genitalia</h2>"
    assert t.count(h) == 1 and 'id="oc-cycle"' not in t
    t = t.replace(h, cycle.widget() + "\n\n" + h)
    assert t.count("</head>") == 1
    t = t.replace("</head>", CSS + "\n" + sperm_path.CSS + "\n" + JS + "\n" + sperm_path.JS + "\n</head>")
    open(out, "w", encoding="utf-8").write(t)
    print("wrote", out, "-", n, "diagrams,", sum(len(e["labels"]) for e in BOXES.values()), "labels")

if __name__ == "__main__":
    build(*sys.argv[1:3])
