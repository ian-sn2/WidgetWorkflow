"""APK2105 Spring '27 primer (Full): the activation-energy diagram as an animated reaction-energy profile (2026-12-10).

Replaces the page's one image (APK2105-252b-Overview-01-ActivationEnergyDiagram.PNG, "energy diagram showing
activation energy barrier for reaction with reactants, products, and energy released"). The system starts as
reactants, climbs the hump to the transition state (EA marked), rolls down to lower-energy products (the energy
released, a negative change in energy), and is then run backward to show the larger reverse activation energy -
the four things the paragraph above the figure says. No numbers: the page gives none.

The page says enzymes speed reactions up and that rates depend on the activation-energy barrier, but it never says
that an enzyme lowers that barrier, so no "with enzyme" curve is drawn.

    python scripts/primers271/apk2105.py SRC_FULL.html OUT_FULL.html
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apk_common import film, apply

PARTS = [
    ("Reactants", 1.3, 3.0, "Reactants start at one energy level. Before anything new can form, they have to climb, not slide downhill."),
    ("Activation energy", 2.2, 3.8, "The climb to the unstable transition state at the top is the activation energy, EA. Until that much energy is supplied, the reaction does not go."),
    ("Products", 2.2, 3.8, "Past the peak the reaction runs downhill. The products end lower than the reactants, so ΔE is negative and the difference is released."),
    ("The reverse reaction", 2.0, 4.4, "Run backward, the reaction starts from the lower products, so its climb to the same peak is taller: the reverse activation energy is larger."),
]

JS = r"""
  var FIG = { draw: function (ctx, S, k, f, L) {
    var n = L.nar, W = L.W, H = L.H, ox = n ? 34 : 70, oy = H - (n ? 46 : 52), x1 = W - (n ? 14 : 40), top = n ? 34 : 30;
    var yR = oy - (oy - top) * .42, yT = oy - (oy - top) * .92, yP = oy - (oy - top) * .14;
    var xa = lerp(ox, x1, .2), xp = lerp(ox, x1, .42), xb = lerp(ox, x1, .66), xs = ox + 6;
    function E(x) { return x <= xa ? yR : x <= xp ? lerp(yR, yT, ease((x - xa) / (xp - xa))) : x <= xb ? lerp(yT, yP, ease((x - xp) / (xb - xp))) : yP; }
    var navy = '#0f2a5c', red = '#c62828', fs = n ? 14 : 16, s0 = S(0), s1 = S(1), s2 = S(2), s3 = S(3);
    // axes
    var aa = seg(s0, 0, .35);
    ctx.save(); ctx.globalAlpha = aa; ctx.strokeStyle = navy; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(ox, top - 8); ctx.lineTo(ox, oy); ctx.lineTo(x1 + 4, oy); ctx.stroke(); ctx.restore();
    arrow(ctx, ox, top + 4, ox, top - 12, { color: navy, w: 2, head: 9, a: aa }); arrow(ctx, x1 - 6, oy, x1 + 8, oy, { color: navy, w: 2, head: 9, a: aa });
    ctx.save(); ctx.translate(ox - (n ? 14 : 22), (top + oy) / 2); ctx.rotate(-Math.PI / 2); text(ctx, 'Potential energy', 0, 0, { size: fs, weight: 800, color: navy, align: 'center', a: aa }); ctx.restore();
    text(ctx, 'Progress of the reaction', (ox + x1) / 2, oy + (n ? 22 : 26), { size: fs, weight: 800, color: navy, align: 'center', a: aa });
    // reference levels
    function level(y, xFrom, xTo, a) { ctx.save(); ctx.globalAlpha = a; ctx.setLineDash([5, 5]); ctx.strokeStyle = '#8a97ab'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(xFrom, y); ctx.lineTo(xTo, y); ctx.stroke(); ctx.restore(); }
    // the curve, drawn as far as the story has reached
    var xEnd = k === 0 ? lerp(xs, xa, seg(s0, .2, .8)) : k === 1 ? lerp(xa, xp, seg(s1, 0, .7)) : k >= 2 ? lerp(xp, x1, seg(s2, 0, .75)) : xa;
    if (k >= 3) xEnd = x1;
    ctx.save(); ctx.beginPath(); ctx.moveTo(xs, E(xs)); for (var x = xs; x <= xEnd; x += 2) ctx.lineTo(x, E(x)); ctx.lineTo(xEnd, E(xEnd));
    ctx.strokeStyle = '#1c1c1c'; ctx.lineWidth = n ? 4 : 5; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.stroke(); ctx.restore();
    // the travelling system
    var bx = xs + 34;
    if (k === 0) bx = lerp(xs + 10, xa - 30, seg(s0, .4, 1));
    if (k === 1) bx = lerp(xa - 30, xp, seg(s1, .1, .75));
    if (k === 2) bx = lerp(xp, lerp(xb, x1, .45), seg(s2, .05, .7));
    if (k === 3) bx = lerp(lerp(xb, x1, .45), lerp(xp, xb, .2), seg(s3, 0, .55));
    var ba = k === 0 ? seg(s0, .4, .7) : 1;
    var by = E(bx) - 11;
    ctx.save(); ctx.globalAlpha = ba; var gr = ctx.createRadialGradient(bx - 3, by - 3, 1, bx, by, 11); gr.addColorStop(0, '#ffd27a'); gr.addColorStop(1, '#e08a00');
    ctx.beginPath(); ctx.arc(bx, by, n ? 9 : 10, 0, 6.283); ctx.fillStyle = gr; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = '#8a5200'; ctx.stroke(); ctx.restore();
    // labels
    text(ctx, 'Reactants', n ? ox + 8 : (xs + xa) / 2, yR + (n ? 22 : 24), { size: fs, weight: 800, align: n ? 'left' : 'center', a: seg(s0, .6, 1) });
    if (k >= 1) text(ctx, 'Transition state', xp, yT - (n ? 32 : 34), { size: fs, weight: 800, align: 'center', a: seg(s1, .6, .9) });
    if (k >= 2) text(ctx, 'Products', lerp(xb, x1, .5), yP + (n ? 20 : 22), { size: fs, weight: 800, align: 'center', a: seg(s2, .55, .85) });
    // EA: reactant level up to the peak
    if (k >= 1) { var ea = seg(s1, .7, 1), ex = n ? xa - 4 : lerp(xa, xp, .2);
      level(yR, xa - 6, xp + 30, ea); level(yT, ex - 14, xp, ea);
      arrow(ctx, ex, yR - 2, ex, lerp(yR - 2, yT + 3, ea), { color: red, w: 3, head: 11, a: ea > 0 ? 1 : 0 });
      ctx.font = '900 ' + (n ? 11 : 13) + 'px ' + FONT; var wA = ctx.measureText('A').width;   // E with its subscript A, both clear of the arrow
      text(ctx, 'E', ex - 9 - wA, (yR + yT) / 2, { size: n ? 18 : 22, weight: 900, color: red, align: 'right', a: seg(s1, .85, 1) });
      text(ctx, 'A', ex - 8, (yR + yT) / 2 + 8, { size: n ? 11 : 13, weight: 900, color: red, align: 'right', a: seg(s1, .85, 1) }); }
    // the energy released
    if (k >= 2) { var ra = seg(s2, .75, 1), dx = lerp(xb, x1, n ? .2 : .12);
      level(yR, xp, dx + 12, ra);
      arrow(ctx, dx, yR + 2, dx, lerp(yR + 2, yP - 3, ra), { color: navy, w: 3, head: 11, a: ra > 0 ? 1 : 0 });
      text(ctx, n ? 'Energy\nreleased\n(ΔE < 0)' : 'Energy released\n(ΔE < 0)', dx + 12, (yR + yP) / 2 - (n ? 7 : 0), { size: n ? 13 : 15, weight: 800, color: navy, a: seg(s2, .85, 1) }); }
    // the reverse barrier: products up to the same peak
    if (k >= 3) { var rv = seg(s3, .45, .95), rx = lerp(xb, x1, n ? .86 : .8);
      level(yT, xp, rx + 10, rv);
      arrow(ctx, rx, yP - 2, rx, lerp(yP - 2, yT + 3, rv), { color: red, w: 3, head: 11, a: rv > 0 ? 1 : 0 });
      text(ctx, 'Reverse EA\n(larger)', rx - 10, lerp(yP, yT, .74), { size: n ? 13 : 15, weight: 900, color: red, align: 'right', a: seg(s3, .85, 1) }); }
  } };
"""


def build(src, out):
    t = open(src, encoding="utf-8").read()
    imgs = re.findall(r"<img\b[^>]*>", t, re.S)
    assert len(imgs) == 1 and "ActivationEnergyDiagram" in imgs[0], imgs
    blk = film("p271ae", "Getting Over the Activation-Energy Barrier", PARTS,
               "A reaction-energy profile: reactants climb a hump to the transition state (the activation energy), fall to "
               "lower-energy products as energy is released, and face a larger barrier in reverse.",
               imgs[0], JS, W=720, H=400, nW=380, nH=380)
    apply(src, out, [("apk2105-ae", imgs[0], blk, None)])


if __name__ == "__main__":
    build(*sys.argv[1:3])
