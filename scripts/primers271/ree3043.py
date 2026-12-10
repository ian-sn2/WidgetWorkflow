"""REE3043 Spring '27 primer (Full): calculators that type their keystrokes, and timelines where the money moves (2026-12-10).

The page has nine images:
  01  the HP 10bII+ button picture         -> kept as it is: the bullet list under it already names every key,
                                               so a tap-to-name legend would only repeat the list.
  02  the "convention" input boxes          -> HP 10bII+ widget: 1 P/YR, N = 5, I/YR = 8, FV = 7,500, solve PV
                                               (-5,104.37). The shaded fourth box is P/YR, as the prose says.
  03  timeline, $1,000 today, FV = ? in 1   -> animated timeline: the $1,000 travels from 0 to year 1 and grows by
                                               5% on the way, then the answer the page computes, $1,050, lands.
  04  calculator, 1 year at 5%              -> HP widget, FV = 1,050.0000
  05  calculator, 5 years at 5%             -> HP widget, FV = 1,276.2816 (its own timeline off: 06 follows)
  06  timeline -1,000 / 1,276.28            -> animated timeline, five hops of +5%
  07  calculator, 5 years at 10%            -> HP widget, FV = 1,610.5100 (timeline off: 08 follows)
  08  timeline -1,000 / 1,610.51            -> animated timeline at +10%, then the 5% path laid beside it
  09  calculator, solve I/YR               -> HP widget, I/YR = 10.0000

The calculator is engine/hp10bii.js + .css (the FIN3403 widget), carried once inside the first calculator's block
rather than in the head. Each widget keeps its <img> in a <noscript> and carries data-expect, the number the page
prints, which scripts/check_calc_widgets.py compares against the widget's own result.
Every number on a timeline is the page's own: $1,000, 5%, 10%, 1 and 5 years, $1,050, 1,276.28, 1,610.51. The
in-between balances are drawn to scale but never written.

    python scripts/primers271/ree3043.py SRC_FULL.html OUT_FULL.html
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from biz_common import film, apply, check_caption
import apply_widgets  # hp_html / hp_block: the same calculator markup the FIN3403 set used

# ---------------------------------------------------------------- the page's own numbers, checked
assert round(7500 / 1.08 ** 5, 2) == 5104.37
assert round(1000 * 1.05, 2) == 1050.00
assert round(1000 * 1.05 ** 5, 4) == 1276.2816
assert round(1000 * 1.10 ** 5, 4) == 1610.5100

CALCS = {
    "02-CalculatorInputExample": dict(hp="tvm", n="5", iyr="8", fv="7500", pyr="1", solve="PV", order="N,I/YR,PV,FV",
                                      disp="2", regs="typed", brief="1", expect="-5,104.37"),
    "04-Calculator1Year5Percent": dict(hp="tvm", n="1", iyr="5", pv="-1000", pmt="0", solve="FV", regs="typed", brief="1", expect="1,050.0000"),
    "05-Calculator5Years5Percent": dict(hp="tvm", n="5", iyr="5", pv="-1000", pmt="0", solve="FV", regs="typed", brief="1", timeline="0",
                                        expect="1,276.2816"),
    "07-Calculator5Years10Percent": dict(hp="tvm", n="5", iyr="10", pv="-1000", pmt="0", solve="FV", regs="typed", brief="1", timeline="0",
                                         expect="1,610.5100"),
    "09-CalculatorSolveInterestRate": dict(hp="tvm", n="5", iyr="0", pv="-1000", pmt="0", fv="1610.51", regs="typed", brief="1", solve="I/YR",
                                           expect="10.0000"),
}

HP_WRAP_CSS = """<style>
.p271hp { margin:18px auto 22px; clear:both; max-width:100%; }
.p271hp .hp-controls button { min-height:44px; min-width:44px; }
.p271hp .p271hp-kb { display:none; }
/* on a phone the keystroke strip names every key, so the keypad folds away behind a button and the display, the
   registers, the caption and the controls fit on one screen */
@media (max-width:640px) {
  .p271hp .hp-keys { display:none; }
  .p271hp.p271hp-open .hp-keys { display:grid; }
  .p271hp .p271hp-kb { display:block; width:100%; min-height:44px; margin:0 0 8px; font:inherit; font-weight:700; font-size:.9rem;
    border:1.5px solid #003366; border-radius:22px; background:#fff; color:#003366; cursor:pointer; }
  .p271hp.p271hp-open .p271hp-kb { background:#003366; color:#fff; }
  .p271hp .hp-hint { display:none; }
  .p271hp .hp-regs, .p271hp .hp-regs.hp-regs6 { grid-template-columns:repeat(3, 1fr); }
  .p271hp .hp-controls { gap:5px; flex-wrap:nowrap; }
  .p271hp .hp-controls button { padding:6px 9px; }
  .p271hp .hp-prog { white-space:nowrap; font-size:12px; }
}
@media (max-width:420px) { .p271hp .hp-tl { display:none; } .p271hp .hp-prog { display:none; } }
.p271hp .hp-k button { transition: background .22s, color .22s, border-color .22s, box-shadow .22s, transform .05s; }
.p271hp .hp-strip .hp-grp { transition: opacity .35s, background-color .35s, border-color .35s; }
.p271hp .hp-regs > div { transition: background-color .35s, border-color .35s; }
@media (prefers-reduced-motion: reduce) { .p271hp .hp-k button, .p271hp .hp-strip .hp-grp, .p271hp .hp-regs > div { transition: none; } }
</style>
<script>
/* motion for the calculator widgets: a caption crossfades instead of swapping, its box is held at the tallest
   step's height so the figure never changes height, and a lit key fades rather than blinking */
(function () {
  var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function setup(w) {
    var P = w.hpPlayer, cap = w.querySelector('.hp-caption'); if (!P || !cap || cap.__p271) return; cap.__p271 = 1;
    var side = cap.parentNode; if (getComputedStyle(side).position === 'static') side.style.position = 'relative';
    function texts() {
      var out = [P.steps.intro || ''], i, j, n, evs;
      P.restart();
      for (n = 0; n < P.steps.length; n++) {
        P.engine.reset();
        for (i = 0; i < n; i++) for (j = 0; j < P.steps[i].keys.length; j++) P.engine.press(P.steps[i].keys[j]);
        evs = []; for (j = 0; j < P.steps[n].keys.length; j++) evs.push(P.engine.press(P.steps[n].keys[j]));
        try { out.push(P.steps[n].text(evs)); } catch (e) {}
      }
      P.restart(); return out;
    }
    var all = texts();
    function reserve() {
      var m = cap.cloneNode(false); m.style.cssText = 'position:absolute;visibility:hidden;left:0;top:0;min-height:0;width:' + cap.clientWidth + 'px';
      side.appendChild(m); var h = 0; all.forEach(function (t) { m.innerHTML = t; h = Math.max(h, m.offsetHeight); }); side.removeChild(m);
      cap.style.minHeight = h + 'px';
    }
    reserve(); var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(reserve, 120); });
    var prev = cap.innerHTML;
    new MutationObserver(function () {
      var now = cap.innerHTML; if (now === prev) return;
      if (!RM && prev) {
        var g = cap.cloneNode(false); g.innerHTML = prev; g.setAttribute('aria-hidden', 'true');
        g.style.cssText = 'position:absolute;pointer-events:none;margin:0;min-height:0;left:' + cap.offsetLeft + 'px;top:' + cap.offsetTop + 'px;width:' + cap.clientWidth + 'px';
        side.appendChild(g);
        var a = g.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 260, easing: 'ease-out', fill: 'forwards' });
        a.onfinish = function () { if (g.parentNode) g.parentNode.removeChild(g); };
      }
      if (!RM && now) cap.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 340, delay: prev ? 140 : 0, easing: 'ease-in-out', fill: 'backwards' });
      prev = now;
    }).observe(cap, { childList: true, characterData: true, subtree: true });
    // a register or the display that changes value fades its new value in, so Back does not swap them in one frame
    if (!RM) Array.prototype.forEach.call(w.querySelectorAll('.hp-regs b, .hp-lcd-num'), function (el) {
      var was = el.textContent;
      new MutationObserver(function () { if (el.textContent === was) return; was = el.textContent;
        el.animate([{ opacity: .1 }, { opacity: 1 }], { duration: 240, easing: 'ease-out' }); }).observe(el, { childList: true, characterData: true, subtree: true });
    });
  }
  function all() { Array.prototype.forEach.call(document.querySelectorAll('.p271hp .hp-widget'), setup); }
  if (document.readyState === 'complete') all(); else window.addEventListener('load', all);
})();
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('.p271hp-kb'); if (!b) return;
  var w = b.closest('.p271hp'), open = w.classList.toggle('p271hp-open');
  b.setAttribute('aria-expanded', open ? 'true' : 'false'); b.textContent = open ? 'Hide the keypad' : 'Show the keypad';
});
</script>"""

# ---------------------------------------------------------------- the animated timeline
TL_JS = r"""
  var C = @CFG;
  function fmtTicks(L) { var rm = C.cmp ? (L.nar ? 66 : 110) : (L.nar ? 40 : 86); return { x0: L.nar ? 40 : 86, x1: L.W - rm, ax: L.H - (L.nar ? 66 : 62) }; }
  var FIG = { draw: function (ctx, S, k, f, L) {
    var g = fmtTicks(L), n = C.n, r = C.r, ax = g.ax;
    var X = function (t) { return g.x0 + t * (g.x1 - g.x0) / n; };
    var maxM = Math.pow(1 + Math.max(r, C.cmp ? C.cmp.r : 0), n);
    var h0 = Math.min(L.nar ? 120 : 130, (ax - (L.nar ? 92 : 84)) / maxM), bw = L.nar ? Math.min(30, (g.x1 - g.x0) / n * .42) : Math.min(40, (g.x1 - g.x0) / n * .4);
    var s0 = S(0), s1 = S(1), s2 = S(2), s3 = S(3), s4 = C.cmp ? S(4) : 0;
    var navy = '#003366', green = '#2e8b57', red = '#c62828';
    // 1. the axis, ticks and period numbers
    var ext = seg(s0, 0, .6);
    ctx.save(); ctx.strokeStyle = '#33415c'; ctx.lineWidth = 2.4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(g.x0 - 26, ax); ctx.lineTo(lerp(g.x0 - 26, g.x1 + 26, ext), ax); ctx.stroke();
    for (var t = 0; t <= n; t++) { var a = seg(s0, .25 + .5 * t / (n + 1), .45 + .5 * t / (n + 1)); if (a <= 0) continue;
      ctx.globalAlpha = a; ctx.beginPath(); ctx.moveTo(X(t), ax - 8); ctx.lineTo(X(t), ax + 8); ctx.stroke();
      text(ctx, String(t), X(t), ax + 24, { size: 16, weight: 800, align: 'center', color: '#33415c' }); }
    ctx.restore();
    text(ctx, C.unit, (g.x0 + g.x1) / 2, ax + 48, { size: 13, weight: 600, align: 'center', color: '#5b6474', a: seg(s0, .6, 1) });
    function bar(x, m, a, ghost) {   // principal (navy) with the interest it has earned (green) on top
      if (a <= 0) return; var hp = h0, hi = h0 * (m - 1);
      ctx.save(); ctx.globalAlpha *= a;
      if (ghost) { ctx.setLineDash([4, 3]); ctx.strokeStyle = ghost; ctx.lineWidth = 1.6; rr(ctx, x - bw / 2, ax - 10 - hp - hi, bw, hp + hi, 4); ctx.stroke(); ctx.restore(); return; }
      ctx.fillStyle = navy; rr(ctx, x - bw / 2, ax - 10 - hp, bw, hp, 4); ctx.fill();
      if (hi > .5) { ctx.fillStyle = green; rr(ctx, x - bw / 2, ax - 10 - hp - hi, bw, hi + 3, 4); ctx.fill();
        ctx.fillStyle = navy; ctx.fillRect(x - bw / 2, ax - 10 - hp, bw, 3); }
      ctx.restore();
    }
    var top = function (m) { return ax - 10 - h0 * m; };
    // 2. the money appears at time 0
    var pa = seg(s1, 0, .6);
    // 3. it travels and grows, year by year
    var p = s2 * n, i = Math.min(n - 1, Math.floor(p)), fr = s2 >= 1 ? 1 : p - i; if (s2 <= 0) { i = 0; fr = 0; }
    var e = s2 >= 1 ? 1 : ease(fr), pos = s2 > 0 ? i + e : 0, m = Math.pow(1 + r, pos);
    // ghosts of the balance at each year already passed
    for (var t = 0; t <= n; t++) { if (s2 <= 0 || t > pos + 1e-6) continue; if (t === n && s2 >= 1) continue;
      bar(X(t), Math.pow(1 + r, t), t === 0 ? .28 : .22); }
    // hop arrows: one red arrow per year, across the gap between two balances, with the rate over it
    for (var t = 0; t < n; t++) { var hp = t < i ? 1 : t === i ? (s2 >= 1 ? 1 : e) : 0; if (s2 <= 0 || hp <= 0) continue;
      var xa = X(t) + bw / 2 + 5, xb = X(t + 1) - bw / 2 - 5, ya = ax - 10 - h0 * .5;
      arrow(ctx, xa, ya, lerp(xa, xb, hp), ya, { head: L.nar ? 8 : 10, w: 2.4 });
      if (!L.nar || n === 1) text(ctx, C.hop, (xa + xb) / 2, ya - 15, { size: 14, weight: 800, align: 'center', color: red, a: seg(hp, .3, .8) });
    }
    if (L.nar && n > 1 && s2 > 0) {   // no room over a narrow gap: the rate is named once, top right
      var ha = seg(s2, 0, .15); ctx.save(); ctx.font = '800 13px ' + FONT; var tw = ctx.measureText(C.hop + ' a year').width; ctx.restore();
      arrow(ctx, L.W - 10 - tw - 34, 20, L.W - 10 - tw - 10, 20, { head: 8, w: 2.2, a: ha });
      text(ctx, C.hop + ' a year', L.W - 10, 20, { size: 13, weight: 800, align: 'right', color: red, a: ha });
    }
    // the moving balance
    if (pa > 0) {
      var xm = s2 > 0 ? (s2 >= 1 ? X(n) : lerp(X(i), X(i + 1), e)) : X(0), sc = s2 > 0 ? 1 : .6 + .4 * pa;
      ctx.save(); ctx.translate(xm, ax - 10); ctx.scale(1, sc); ctx.translate(-xm, -(ax - 10)); bar(xm, s2 > 0 ? m : 1, s2 > 0 ? 1 : pa); ctx.restore();
    }
    // labels: the present value at 0, the future value at n
    var lsz = L.nar ? 14 : 16;
    text(ctx, C.pv, X(0), top(1) - (L.nar ? 16 : 18), { size: lsz, weight: 800, align: L.nar ? 'left' : 'center', color: navy, a: seg(s1, .4, 1) });
    if (C.ask && s2 > .6 && s3 < .5) text(ctx, C.ask, X(n), top(Math.pow(1 + r, n)) - 18, { size: lsz, weight: 800, align: L.nar ? 'right' : 'center', color: '#c45d12', a: seg(s2, .85, 1) * (1 - seg(s3, 0, .45)) });   // hands over to the answer
    if (s3 > 0) {
      var fy = top(Math.pow(1 + r, n)) - 18;
      text(ctx, C.fv, X(n) + (L.nar ? 4 : 0), fy - 8 * (1 - seg(s3, 0, .6)), { size: lsz + 1, weight: 900, align: L.nar ? 'right' : 'center', color: navy, a: seg(s3, .35, .8) });
      // the key: what the two colours are
      var ka = seg(s3, .4, 1), ky = L.nar ? 18 : 22, kx = L.nar ? 14 : 18;
      ctx.save(); ctx.globalAlpha *= ka; ctx.fillStyle = navy; ctx.fillRect(kx, ky - 7, 14, 14); ctx.fillStyle = green; ctx.fillRect(kx, ky + 15, 14, 14); ctx.restore();
      text(ctx, C.keyP, kx + 22, ky, { size: 13, weight: 700, a: ka });
      text(ctx, 'interest earned', kx + 22, ky + 22, { size: 13, weight: 700, a: ka });
    }
    if (C.cmp && s4 > 0) {   // the same $1,000 at the other rate: a dashed level on each bar, the last one named
      for (var t = 1; t <= n; t++) { var a = seg(s4, .05 + .6 * (t - 1) / n, .3 + .6 * (t - 1) / n); if (a <= 0) continue;
        var yy = top(Math.pow(1 + C.cmp.r, t));
        ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = '#1c2a44'; ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
        ctx.beginPath(); ctx.moveTo(X(t) - bw / 2 - 5, yy); ctx.lineTo(X(t) + bw / 2 + 5, yy); ctx.stroke(); ctx.restore(); }
      var ca = seg(s4, .7, 1);
      text(ctx, C.cmp.label, X(n) + bw / 2 + 8, top(Math.pow(1 + C.cmp.r, n)), { size: L.nar ? 12 : 13.5, weight: 800, color: '#1c2a44', a: ca });
      var ky2 = (L.nar ? 18 : 22) + 44, kx2 = L.nar ? 14 : 18;
      ctx.save(); ctx.globalAlpha *= seg(s4, 0, .4); ctx.strokeStyle = '#1c2a44'; ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(kx2 - 1, ky2); ctx.lineTo(kx2 + 15, ky2); ctx.stroke(); ctx.restore();
      text(ctx, C.cmp.key, kx2 + 22, ky2, { size: 13, weight: 700, a: seg(s4, 0, .4) });
    }
  } };
"""


def timeline(pfx, title, cfg, parts, aria, img):
    js = TL_JS.replace("@CFG", json.dumps(cfg))
    return film(pfx, title, parts, aria, img, js, W=720, H=330, nW=330, nH=330)


T03 = dict(n=1, r=0.05, unit="Years", pv="PV = $1,000\n−1000", ask="FV = ???", fv="FV = $1,050", hop="+5%", keyP="the $1,000 invested")
T03_PARTS = [
    ("The timeline", 1.4, 2.4, "Periods are counted along the bottom: 0 is today, and 1 is the end of the first year."),
    ("$1,000 today", 1.0, 2.6, "The cash flow is written above the period it happens in, so the $1,000 sits over 0."),
    ("One year at 5%", 1.8, 3.0, "Leaving the money invested for a year carries it to period 1, and the interest is added on the way."),
    ("The future value", 1.0, 4.0, "The green slice on top is the interest, so the bar at period 1 is the $1,000 plus one year of 5%."),
]
T06 = dict(n=5, r=0.05, unit="Years", pv="−1000", ask="FV = ???", fv="1,276.28", hop="+5%", keyP="the $1,000 invested")
T06_PARTS = [
    ("The timeline", 1.4, 2.2, "Five years of investing need six marks: today (0) and the end of each year from 1 to 5."),
    ("−1000 at time 0", 1.0, 2.6, "The minus sign shows money leaving your pocket today, the same sign used for PV on the calculator."),
    ("Compounding", 5.0, 2.4, "Each hop adds 5% of the balance at that point, so the interest is earned on past interest as well as on the $1,000."),
    ("1,276.28 at year 5", 1.0, 4.2, "The green slice grows faster each year, which is compounding: five years at 5% earn more than five times one year's interest."),
]
T08 = dict(n=5, r=0.10, unit="Years", pv="−1000", ask="FV = ???", fv="1610.51", hop="+10%", keyP="the $1,000 invested",
           cmp=dict(r=0.05, label="1,276.28", key="the same $1,000 at 5%"))
T08_PARTS = [
    ("The timeline", 1.4, 2.0, "The same five years and the same −1000 at time 0; only the rate changes."),
    ("−1000 at time 0", 1.0, 2.2, "Money paid out today carries a minus sign, as it does when it is entered as PV."),
    ("Compounding at 10%", 5.0, 2.4, "Each hop now adds 10% of a balance that is itself growing faster, so the bars climb more steeply."),
    ("1610.51 at year 5", 1.0, 3.2, "The green slice is now far more than the 5% case's: interest earned on interest grows with the rate."),
    ("Beside the 5% path", 2.0, 4.4, "The dashed marks show where 5% had reached by each year. Doubling the rate more than doubles the interest, because extra interest earns interest too."),
]


# mechanical prose fixes (BRIEF2.md 1): a wrong word form, and the stray </p> after image 04 that closes nothing
FIXES = [
    ("As automation valuation models become more sophisticated", "As automated valuation models become more sophisticated", 1),
    ("\n        </p>\n\n        <p>(Note that you type in the number <em>before</em>", "\n\n        <p>(Note that you type in the number <em>before</em>", 1),
]

def build(src, out):
    t = open(src, encoding="utf-8").read()
    imgs = re.findall(r"<img\b[^>]*>", t, re.S)
    assert len(imgs) == 9, len(imgs)

    def img(name):
        hits = [i for i in imgs if name in i]
        assert len(hits) == 1, name
        return hits[0]

    items = []
    first = True
    for key in ("02-CalculatorInputExample", "04-Calculator1Year5Percent", "05-Calculator5Years5Percent",
                "07-Calculator5Years10Percent", "09-CalculatorSolveInterestRate"):
        tag = img(key)
        block = ('<div class="p271hp">\n<button type="button" class="p271hp-kb" aria-expanded="false">Show the keypad</button>\n%s\n</div>'
                 % apply_widgets.hp_html(CALCS[key], tag))
        if first:   # the engine travels with the first calculator, once
            block += "\n" + HP_WRAP_CSS + "\n" + apply_widgets.hp_block().rstrip("\n")
            first = False
        items.append(("ree-" + key[:2], tag, block, None))
    items.append(("ree-03", img("03-TimelineOneYear"), timeline(
        "p271tl1", "Investing $1,000 for One Year at 5%", T03, T03_PARTS,
        "A timeline from 0 to 1: $1,000 at 0 moves to period 1 and grows by 5% to a future value of $1,050.",
        img("03-TimelineOneYear")), None))
    items.append(("ree-06", img("06-Timeline5Years1276"), timeline(
        "p271tl5", "$1,000 Growing for Five Years at 5%", T06, T06_PARTS,
        "A timeline from 0 to 5: -1000 at 0 grows by 5% each year to 1,276.28 at year 5.",
        img("06-Timeline5Years1276")), None))
    items.append(("ree-08", img("08-Timeline5Years1610"), timeline(
        "p271tl10", "$1,000 Growing for Five Years at 10%", T08, T08_PARTS,
        "A timeline from 0 to 5: -1000 at 0 grows by 10% each year to 1610.51, beside the 5% path ending at 1,276.28.",
        img("08-Timeline5Years1610")), None))
    # 01 stays the picture it is (see the docstring); nothing is inserted for it
    assert img("01-HP10bIICalculatorDisplay")
    apply(src, out, items, FIXES)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
