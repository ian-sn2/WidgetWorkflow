"""STA2023 Spring '27 primer (Full): animated figures in place of the page's seven images (2026-12-10).

  1. Empirical rule (the three side-by-side curves, 68 / 95 / 99.7) -> one bell curve that shades outward one
     standard deviation at a time, with a nested bracket and percentage for each band.
  2. Regression line -> the scatter appears, the least-squares line draws through it, then a, b, a prediction at
     x1 and one residual are marked in turn. The dots are placed where the printed figure has them; no axis numbers,
     because the figure has none.
  3. IQ example, step 2 (curve with 105, 125, z = 1.33, "???") -> the curve, then 125 marked and turned into
     z = 20 / 15 = 1.33, then the area left of it shaded.
  4. z-table excerpt -> the table rebuilt in HTML from the printed excerpt (rows 1.1 to 1.5, columns .00 to .04):
     z = 1.33 splits into 1.3 and 0.03, the row and the column are followed, and 0.9082 is ringed.
  5. Curve with 0.9082 -> the "???" fills in as 0.9082 and is then read as 90.82%.
Every number is the page's own (68, 95, 99.7; 105, 15, 125, 20, 1.33, 0.9082, 90.82%) or printed in its z-table.

    python scripts/primers271/sta2023.py SRC_FULL.html OUT_FULL.html
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apk_common import film, apply

# ---------------------------------------------------------------- 1. empirical rule
EMP_PARTS = [
    ("The bell curve", 1.8, 3.0, "A bell-shaped, symmetric distribution, marked off in standard deviations (s) on each side of the mean."),
    ("Within 1 s: 68%", 1.4, 3.6, "About 68% of observations sit within one standard deviation of the mean, so most of the data crowds the centre."),
    ("Within 2 s: 95%", 1.4, 3.6, "Reach out to two standard deviations each way and the share rises to 95%: nearly everything."),
    ("Within 3 s: 99.7%", 1.4, 4.2, "By three standard deviations, 99.7% are inside, so an observation beyond ±3s is very unusual."),
]

NORMAL = r"""
  function pdf(z) { return Math.exp(-z * z / 2); }
  function curveGeo(L, zmax) {
    var padL = L.nar ? 16 : 40, padR = L.nar ? 16 : 40;
    return { x0: padL, x1: L.W - padR, zmax: zmax, base: L.BASE, top: L.TOP,
      X: function (z) { return this.x0 + (z + this.zmax) / (2 * this.zmax) * (this.x1 - this.x0); },
      Y: function (z) { return this.base - pdf(z) * (this.base - this.top); } };
  }
  function area(ctx, g, za, zb, fill) {
    if (zb <= za) return; ctx.beginPath(); ctx.moveTo(g.X(za), g.base);
    for (var z = za; z <= zb + 1e-9; z += .02) ctx.lineTo(g.X(Math.min(z, zb)), g.Y(Math.min(z, zb)));
    ctx.lineTo(g.X(zb), g.Y(zb)); ctx.lineTo(g.X(zb), g.base); ctx.closePath(); ctx.fillStyle = fill; ctx.fill();
  }
  function curve(ctx, g, upto, col, w) {
    ctx.save(); ctx.beginPath(); var zEnd = -g.zmax + 2 * g.zmax * upto;
    for (var z = -g.zmax; z <= zEnd + 1e-9; z += .02) { var X = g.X(z), Y = g.Y(z); if (z === -g.zmax) ctx.moveTo(X, Y); else ctx.lineTo(X, Y); }
    ctx.strokeStyle = col || '#0f2a5c'; ctx.lineWidth = w || 4; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.stroke(); ctx.restore();
  }
  function axis(ctx, g, a) {
    ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = '#0f2a5c'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(g.x0 - 6, g.base); ctx.lineTo(g.x1 + 6, g.base); ctx.stroke(); ctx.restore();
  }
"""

EMP_JS = NORMAL + r"""
  var BANDS = [[1, '#4f79bd', '68%'], [2, '#8eadde', '95%'], [3, '#c3d5f0', '99.7%']];
  var FIG = { draw: function (ctx, S, k, f, L) {
    L.BASE = L.nar ? 196 : 206; L.TOP = 30; var g = curveGeo(L, 3.5), s0 = S(0);
    // bands, widest first so the narrower ones sit on top
    for (var b = 2; b >= 0; b--) { var p = S(b + 1); if (p <= 0) continue; var z = BANDS[b][0], lo = b ? BANDS[b - 1][0] : 0;
      area(ctx, g, -lo - (z - lo) * p, lo + (z - lo) * p, BANDS[b][1]); }
    axis(ctx, g, seg(s0, 0, .3));
    curve(ctx, g, seg(s0, .1, 1));
    // the mean, dotted
    var mA = seg(s0, .6, 1);
    ctx.save(); ctx.globalAlpha = mA; ctx.setLineDash([3, 4]); ctx.strokeStyle = '#0f2a5c'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(g.X(0), g.base); ctx.lineTo(g.X(0), g.Y(0)); ctx.stroke(); ctx.restore();
    var fs = L.nar ? 14 : 15;
    for (var i = -3; i <= 3; i++) {
      var X = g.X(i), ta = seg(s0, .5 + .06 * Math.abs(i), .75 + .06 * Math.abs(i));
      ctx.save(); ctx.globalAlpha = ta; ctx.strokeStyle = '#0f2a5c'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X, g.base); ctx.lineTo(X, g.base + 7); ctx.stroke(); ctx.restore();
      text(ctx, i === 0 ? 'mean' : (i < 0 ? '−' : '+') + Math.abs(i) + 's', X, g.base + 20, { size: fs, a: ta, align: 'center', color: '#0f2a5c', weight: 800 });
    }
    // nested brackets under the axis, and the share inside the band
    for (b = 0; b < 3; b++) {
      var q = S(b + 1); if (q <= 0) continue; var zz = BANDS[b][0], y = g.base + 42 + b * 22, xa = g.X(-zz), xb = g.X(zz), cx = g.X(0);
      var w = (xb - xa) / 2 * seg(q, 0, .7);
      ctx.save(); ctx.strokeStyle = b === 0 ? '#2b4f8c' : b === 1 ? '#5f86c4' : '#8ea9d6'; ctx.lineWidth = 2.4; ctx.lineCap = 'round';
      ctx.font = '900 ' + fs + 'px ' + FONT; var gap = Math.min(w, ctx.measureText(BANDS[b][2]).width / 2 + 7);
      ctx.beginPath(); ctx.moveTo(cx - w, y - 6); ctx.lineTo(cx - w, y); ctx.lineTo(cx - gap, y); ctx.moveTo(cx + gap, y); ctx.lineTo(cx + w, y); ctx.lineTo(cx + w, y - 6); ctx.stroke(); ctx.restore();
      var la = seg(q, .55, 1);
      text(ctx, BANDS[b][2], cx, y, { size: fs, a: la, align: 'center', color: '#0f2a5c', weight: 900 });
    }
    // the current band's share, big, in the open space at upper right
    var bxR = L.nar ? L.W - 14 : L.W - 46;
    function share(j, a) { if (a <= 0) return;
      text(ctx, BANDS[j][2], bxR, 46, { size: L.nar ? 26 : 32, weight: 900, align: 'right', color: '#003366', a: a });
      text(ctx, 'within ±' + BANDS[j][0] + 's', bxR, 76, { size: fs, weight: 700, align: 'right', color: '#5b6474', a: a }); }
    if (k > 0) { var pb = S(k); share(k - 1, seg(pb, .35, .8)); if (k > 1) share(k - 2, 1 - seg(pb, 0, .3)); }
    else if (k === 0) share(0, 0);
  } };
"""

# ---------------------------------------------------------------- 2. regression line
REG_PARTS = [
    ("The data", 1.6, 3.2, "Each dot is one observation: its explanatory value x across, its response y up. The cloud rises, but no single line passes through every dot."),
    ("The regression line", 1.4, 3.4, "The least-squares line runs through the middle of the cloud and gives a predicted response, ŷ, for any x."),
    ("Vertical intercept a", 1.2, 3.6, "The line meets the vertical axis at a, the predicted y when x is zero. Interpret it only when an x of zero makes sense."),
    ("Slope b", 1.4, 3.6, "Step one unit to the right and the line climbs by b. That rise is the change in ŷ expected from a one-unit change in x."),
    ("A prediction", 1.8, 3.6, "To predict, start at a value x₁, go up to the line, then across. The height there is ŷ, the predicted response."),
    ("A residual", 1.4, 4.0, "A dot's residual is its vertical gap to the line, y − ŷ. Least squares picks the line that makes these gaps, squared and summed, smallest."),
]

REG_JS = r"""
  // dots and line as the printed figure places them (image pixels: origin 262,478; line 262,397 to 750,92)
  var PTS = [[307,312],[362,356],[355,402],[428,299],[451,356],[455,215],[497,310],[511,180],[545,249],[562,126],[577,188],[637,186],[636,126],[681,126],[730,95]];
  var LA = 397, LS = (92 - 397) / (750 - 262), XP = 516, RES = 9, BX0 = 560;   // RES: the dot whose residual is drawn
  function lineY(ix) { return LA + LS * (ix - 262); }
  var FIG = { draw: function (ctx, S, k, f, L) {
    var n = L.nar, ox = n ? 64 : 150, oy = L.H - (n ? 66 : 70), x1 = L.W - (n ? 16 : 120), y1 = n ? 40 : 50;
    var sx = (x1 - ox) / (800 - 262), sy = (oy - y1) / (478 - 40);
    function X(ix) { return ox + (ix - 262) * sx; } function Y(iy) { return oy - (478 - iy) * sy; }
    var fs = n ? 14 : 15, navy = '#0f2a5c', red = '#c62828';
    // axes
    ctx.save(); ctx.strokeStyle = navy; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(ox, y1 - 14); ctx.lineTo(ox, oy); ctx.lineTo(x1 + 12, oy); ctx.stroke(); ctx.restore();
    arrow(ctx, ox, y1 - 4, ox, y1 - 16, { color: navy, w: 2, head: 9 }); arrow(ctx, x1 + 2, oy, x1 + 14, oy, { color: navy, w: 2, head: 9 });
    text(ctx, n ? 'Response\nvariable (y)' : 'Response variable (y)', n ? ox + 8 : ox - 8, n ? y1 + 2 : y1 - 30, { size: fs, italic: true, weight: 800, color: navy, align: n ? 'left' : 'left' });
    text(ctx, n ? 'Explanatory\nvariable (x)' : 'Explanatory\nvariable (x)', x1 + (n ? 10 : 14), oy + (n ? 34 : 34), { size: fs, italic: true, weight: 800, color: navy, align: 'right' });
    // dots pop in
    var s0 = S(0);
    PTS.forEach(function (p, i) { var a = seg(s0, i / PTS.length * .8, i / PTS.length * .8 + .2); if (a <= 0) return;
      var hl = i === RES ? seg(S(5), 0, .35) : 0, rad = (n ? 5.5 : 6.5) * (0.6 + .4 * a);
      ctx.beginPath(); ctx.arc(X(p[0]), Y(p[1]), rad, 0, 6.283); ctx.fillStyle = '#3d7be6'; ctx.globalAlpha = a; ctx.fill();
      ctx.lineWidth = 1.5; ctx.strokeStyle = '#123f8a'; ctx.stroke();
      if (hl > 0) { ctx.globalAlpha = hl; ctx.fillStyle = '#e0574f'; ctx.fill(); ctx.strokeStyle = '#8e1c16'; ctx.stroke(); }
      ctx.globalAlpha = 1; });
    // the line
    var s1 = S(1); if (s1 > 0) { var xe = lerp(262, 750, s1);
      ctx.save(); ctx.strokeStyle = navy; ctx.lineWidth = n ? 5 : 6; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.moveTo(X(262), Y(lineY(262))); ctx.lineTo(X(xe), Y(lineY(xe))); ctx.stroke(); ctx.restore();
      text(ctx, 'ŷ = a + bx', X(n ? 300 : 290), n ? y1 + 62 : Y(110), { size: n ? 17 : 20, weight: 900, color: navy, a: seg(s1, .7, 1), italic: true }); }
    // a
    var s2 = S(2); if (s2 > 0) { var ay = Y(LA);
      ctx.save(); ctx.globalAlpha = seg(s2, 0, .4); ctx.beginPath(); ctx.arc(ox, ay, 7 + 5 * (1 - seg(s2, 0, .6)), 0, 6.283); ctx.fillStyle = red; ctx.fill(); ctx.restore();
      text(ctx, 'a', ox - 14, ay, { size: n ? 20 : 22, weight: 900, italic: true, color: red, align: 'right', a: seg(s2, .2, .6) });
      if (!n) { text(ctx, 'vertical\nintercept', ox - 40, ay + 40, { size: 14, color: '#4a4a4a', align: 'right', a: seg(s2, .4, 1) }); }
      else text(ctx, 'vertical intercept', ox + 14, ay + 26, { size: 13, color: '#4a4a4a', a: seg(s2, .4, 1) }); }
    // b: run of one unit, rise of b
    var fade = 1 - .78 * seg(S(5), 0, .35);
    var s3 = S(3); if (s3 > 0) { ctx.save(); ctx.globalAlpha = fade; var bx0 = BX0, run = 90, bx1 = bx0 + run;
      var px0 = X(bx0), py0 = Y(lineY(bx0)), px1 = X(bx1), py1 = Y(lineY(bx1));
      var r = seg(s3, 0, .5), u = seg(s3, .45, .95);
      ctx.save(); ctx.strokeStyle = red; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(px0, py0); ctx.lineTo(lerp(px0, px1, r), py0);
      if (u > 0) { ctx.lineTo(px1, lerp(py0, py1, u)); } ctx.stroke(); ctx.restore();
      text(ctx, '1 unit', (px0 + px1) / 2, py0 + 15, { size: n ? 13 : 14, color: red, align: 'center', a: seg(s3, .3, .6) });
      text(ctx, 'b', px1 + 8, (py0 + py1) / 2, { size: n ? 20 : 22, weight: 900, italic: true, color: red, a: seg(s3, .7, 1) });
      if (!n) text(ctx, '= slope', px1 + 24, (py0 + py1) / 2 + 1, { size: 15, color: '#4a4a4a', a: seg(s3, .8, 1) }); ctx.restore(); }
    // prediction at x1
    var s4 = S(4); if (s4 > 0) { ctx.save(); ctx.globalAlpha = fade; var qx = X(XP), qy = Y(lineY(XP)), up = seg(s4, .1, .5), ac = seg(s4, .5, .9);
      text(ctx, 'x₁', qx, oy + 18, { size: n ? 17 : 19, weight: 900, italic: true, color: red, align: 'center', a: seg(s4, 0, .2) });
      ctx.save(); ctx.setLineDash([6, 5]); ctx.strokeStyle = red; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(qx, oy); ctx.lineTo(qx, lerp(oy, qy, up));
      if (ac > 0) { ctx.moveTo(qx, qy); ctx.lineTo(lerp(qx, ox, ac), qy); } ctx.stroke(); ctx.restore();
      var da = seg(s4, .42, .55); if (da > 0) { ctx.save(); ctx.globalAlpha *= da; ctx.beginPath(); ctx.arc(qx, qy, 7.5, 0, 6.283); ctx.fillStyle = '#123f8a'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#fff'; ctx.stroke(); ctx.restore(); }
      text(ctx, 'ŷ', ox - 14, qy, { size: n ? 20 : 22, weight: 900, italic: true, color: red, align: 'right', a: seg(s4, .85, 1) });
      if (!n) text(ctx, 'predicted\nvalue', ox - 40, qy - 44, { size: 14, color: '#4a4a4a', align: 'right', a: seg(s4, .9, 1) }); ctx.restore(); }
    // residual
    var s5 = S(5); if (s5 > 0) { var p = PTS[RES], rx = X(p[0]), ry = Y(p[1]), ly = Y(lineY(p[0])), g = seg(s5, .1, .7);
      ctx.save(); ctx.strokeStyle = red; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(rx, ly); ctx.lineTo(rx, lerp(ly, ry + 7, g)); ctx.stroke(); ctx.restore();
      text(ctx, 'residual = y − ŷ', rx, ry - 22, { size: n ? 14 : 15, weight: 800, color: red, align: 'center', a: seg(s5, .6, 1) }); }
  } };
"""

# ---------------------------------------------------------------- 3 and 5. the IQ curve
ZCURVE = NORMAL + r"""
  var MU = 105, SD = 15, XV = 125, Z = 1.33, MINT = '#9ff0cc';
  function iqGeo(L) { L.BASE = L.nar ? 210 : 214; L.TOP = 36; var g = curveGeo(L, 3.3); g.zb = (XV - MU) / SD; return g; }
  function iqFrame(ctx, g, L, showMean, showBound, a) {
    axis(ctx, g, a); curve(ctx, g, 1);
    var fs = L.nar ? 15 : 16;
    if (showMean > 0) { ctx.save(); ctx.globalAlpha = showMean; ctx.setLineDash([3, 4]); ctx.strokeStyle = '#0f2a5c'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(g.X(0), g.base); ctx.lineTo(g.X(0), g.Y(0)); ctx.stroke(); ctx.restore();
      text(ctx, '105', g.X(0), g.base + 20, { size: fs, weight: 600, align: 'center', color: '#0f2a5c', a: showMean }); }
    if (showBound > 0) { var bx = g.X(g.zb);
      ctx.save(); ctx.globalAlpha = showBound; ctx.strokeStyle = '#0f2a5c'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.moveTo(bx, g.base); ctx.lineTo(bx, g.Y(g.zb)); ctx.stroke(); ctx.restore();
      text(ctx, '125', bx, g.base + 20, { size: fs, weight: 900, align: 'center', color: '#0f2a5c', a: showBound });
      text(ctx, 'z = 1.33', bx, g.base + 42, { size: fs - 1, weight: 800, italic: true, align: 'center', color: '#2a5fc0', a: showBound }); }
  }
  function tag(ctx, g, L, s, a, col) {   // the label with its leader into the shaded area, as printed
    var tx = g.X(-1.95), ty = L.nar ? 40 : 44, px = g.X(-.95), py = g.Y(-.95) + (g.base - g.Y(-.95)) * .45;
    ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(tx + 14, ty + 18); ctx.lineTo(px, py); ctx.stroke(); ctx.restore();
    text(ctx, s, tx, ty, { size: L.nar ? 24 : 28, weight: 900, color: col, align: 'center', a: a });
  }
"""

Z1_PARTS = [
    ("Draw the curve", 1.6, 3.2, "Sketch a bell curve centred on the mean IQ of 105. Each standard deviation of 15 points is one step out from the centre."),
    ("Mark 125", 1.8, 3.8, "125 sits 20 points above the mean, and 20 ÷ 15 turns that gap into z = 1.33: a bit more than one step to the right."),
    ("Shade the question", 1.6, 3.8, "The question asks about IQs less than 125, so everything left of the line is shaded. That area, still unknown, is the answer."),
]

Z1_JS = ZCURVE + r"""
  var FIG = { draw: function (ctx, S, k, f, L) {
    var g = iqGeo(L), s0 = S(0), s1 = S(1), s2 = S(2), fs = L.nar ? 15 : 16;
    if (s2 > 0) area(ctx, g, -g.zmax, lerp(-g.zmax, g.zb, s2), MINT);
    axis(ctx, g, 1); curve(ctx, g, seg(s0, 0, .8));
    iqFrame(ctx, g, L, seg(s0, .6, 1), s1 >= 1 ? 1 : 0, 1);
    if (s0 > 0) text(ctx, 'μ = 105   σ = 15', L.W - (L.nar ? 12 : 40), 40, { size: fs, weight: 800, align: 'right', color: '#0f2a5c', a: seg(s0, .7, 1) });
    if (s1 > 0 && s1 < 1) {   // a marker walks from the mean to 125, with the gap bracketed
      var zx = lerp(0, g.zb, seg(s1, 0, .6)), mx = g.X(zx), y = g.base + 62;
      ctx.save(); ctx.globalAlpha = 1 - seg(s1, .75, .98); ctx.beginPath(); ctx.arc(mx, g.base, 6, 0, 6.283); ctx.fillStyle = '#c62828'; ctx.fill(); ctx.restore();
      arrow(ctx, g.X(0), y, Math.max(g.X(0) + 2, mx), y, { color: '#c62828', w: 2.4, head: 8 });
    }
    if (s1 > 0) { var y2 = g.base + 62, mid = (g.X(0) + g.X(g.zb)) / 2;
      if (s1 >= 1) arrow(ctx, g.X(0), y2, g.X(g.zb), y2, { color: '#c62828', w: 2.4, head: 8 });
      text(ctx, '125 − 105 = 20', mid, y2 + 18, { size: fs - 1, weight: 800, align: 'center', color: '#c62828', a: seg(s1, .5, .75) });
      text(ctx, 'z = 20 ÷ 15 = 1.33', L.W - (L.nar ? 12 : 40), 66, { size: fs, weight: 800, align: 'right', color: '#2a5fc0', italic: true, a: seg(s1, .75, 1) });
      if (s1 > .6 && s1 < 1) iqFrame(ctx, g, L, 0, seg(s1, .6, 1), 0);
    }
    if (s2 > 0) tag(ctx, g, L, '???', seg(s2, .6, 1), '#0f2a5c');
  } };
"""

Z3_PARTS = [
    ("Back to the sketch", 1.0, 3.0, "Back on the sketch, the shaded area is the probability asked for. The table has now given its size."),
    ("Fill in the area", 1.8, 3.8, "The cumulative probability from the table, 0.9082, is exactly the shaded area, because it counts everything to the left of z = 1.33."),
    ("Read it as a percentage", 1.2, 4.2, "As a percentage that is 90.82%, well over half, which is what a value above the mean must give when shading to the left."),
]

Z3_JS = ZCURVE + r"""
  var FIG = { draw: function (ctx, S, k, f, L) {
    var g = iqGeo(L), s0 = S(0), s1 = S(1), s2 = S(2), PUR = '#7b3fa6';
    area(ctx, g, -g.zmax, g.zb, MINT);   // the sketch's shading stays; the table's area sweeps over it
    var fillTo = lerp(-g.zmax, g.zb, seg(s1, 0, .8)); if (s1 > 0) area(ctx, g, -g.zmax, fillTo, '#7fe6bb');
    iqFrame(ctx, g, L, 1, 1, 1);
    var qa = 1 - seg(s1, 0, .15); if (qa > 0) tag(ctx, g, L, '???', qa, '#0f2a5c');
    if (s1 > 0) { var v = 0.9082 * seg(s1, 0, .8), na = seg(s1, .08, .25), pa = seg(s2, .3, .6);
      if (pa < 1) tag(ctx, g, L, v.toFixed(4), na * (1 - pa), PUR);
      if (pa > 0) tag(ctx, g, L, '90.82%', pa, PUR); }
    if (s2 > 0) text(ctx, '90.82% of IQs\nfall below 125', L.W - (L.nar ? 12 : 40), 82, { size: L.nar ? 14 : 15, weight: 800, align: 'right', color: PUR, a: seg(s2, .5, 1) });
    text(ctx, 'P(IQ < 125)', L.W - (L.nar ? 12 : 40), 44, { size: L.nar ? 15 : 16, weight: 800, align: 'right', color: '#0f2a5c', italic: true, a: 1 });
  } };
"""

# ---------------------------------------------------------------- 4. the z-table, in HTML
ZT_ROWS = [("1.1", "0.8643 0.8665 0.8686 0.8708 0.8729"), ("1.2", "0.8849 0.8869 0.8888 0.8907 0.8925"),
           ("1.3", "0.9032 0.9049 0.9066 0.9082 0.9099"), ("1.4", "0.9192 0.9207 0.9222 0.9236 0.9251"),
           ("1.5", "0.9332 0.9345 0.9357 0.9370 0.9382")]
ZT_COLS = [".00", ".01", ".02", ".03", ".04"]

ZT_PARTS = [
    ("Split the z-score", 1.0, 3.4, "Break z = 1.33 into 1.3, its first two digits, and 0.03, its last digit. Each piece points to one edge of the table."),
    ("Find the row", 1.4, 3.2, "The leftmost column holds the first two digits. Go down it to 1.3 and follow that row across."),
    ("Find the column", 1.4, 3.2, "The top row holds the last digit. Find .03 and follow that column down."),
    ("Read the area", 0.9, 4.0, "Row and column meet at 0.9082. That is the cumulative probability: the area to the left of z = 1.33."),
]

ZT_CSS = r"""
.@P .@P-zt { padding:12px 10px 12px; }
.@P .@P-split { display:flex; justify-content:center; align-items:center; gap:10px; min-height:44px; margin:0 0 10px; font-weight:800; }
.@P .@P-chip { display:inline-block; padding:6px 12px; border-radius:20px; background:#e6f2ff; color:#003366; font-size:1.05rem; white-space:nowrap;
  border:2px solid #9cbbe0; transition:background-color .35s, color .35s, border-color .35s; font-variant-numeric:tabular-nums; }
.@P .@P-chip.z { background:#003366; color:#fff; border-color:#003366; }
.@P .@P-plus { color:#5b6474; font-size:1.1rem; }
.@P .@P-grid { position:relative; display:grid; grid-template-columns:.8fr repeat(5, 1fr); font-variant-numeric:tabular-nums; border-radius:8px; overflow:hidden; }
.@P .@P-grid div { padding:8px 4px; text-align:center; font-size:1.02rem; color:#1c2a44; position:relative; z-index:1;
  transition:background-color .35s, color .35s, opacity .45s; }
.@P .@P-grid .h { background:#003366; color:#fff; font-weight:800; }
.@P .@P-grid .r { font-weight:900; color:#0f2a5c; }
.@P .@P-grid .g { background:#eef1f5; }
.@P .@P-grid .hit { color:#c62828; font-weight:900; }
.@P .@P-grid .dim { opacity:.35; }
.@P .@P-grid .lit { background:#fde8e6 !important; }
.@P .@P-grid .h.lit { background:#c62828 !important; color:#fff; }
.@P .@P-grid .r.lit { background:#c62828 !important; color:#fff; }
.@P .@P-ar { position:absolute; z-index:2; background:#c62828; pointer-events:none; border-radius:2px; }
.@P .@P-ar::after { content:""; position:absolute; border:7px solid transparent; }
.@P .@P-ar.arh::after { right:-12px; top:50%; margin-top:-7px; border-left:9px solid #c62828; border-right:0; }
.@P .@P-ar.arv::after { bottom:-12px; left:50%; margin-left:-7px; border-top:9px solid #c62828; border-bottom:0; }
.@P .@P-ring { position:absolute; z-index:3; border:3px solid #c62828; border-radius:50%; pointer-events:none; }
@media (prefers-reduced-motion: reduce) { .@P .@P-grid div, .@P .@P-chip { transition:none; } }
@media (max-width:600px) { .@P .@P-zt { padding:10px 2px; } .@P .@P-grid div { font-size:.84rem; padding:7px 1px; } .@P .@P-chip { font-size:.95rem; padding:5px 9px; } }
@media (max-width:360px) { .@P .@P-grid div { font-size:.74rem; padding:7px 0; letter-spacing:-.01em; } }
"""


def zt_stage(pfx):
    cells = ['<div class="h">z</div>'] + ['<div class="h c%d">%s</div>' % (j, c) for j, c in enumerate(ZT_COLS)]
    for i, (r, vals) in enumerate(ZT_ROWS):
        g = " g" if i % 2 == 0 else ""
        cells.append('<div class="r%s rw%d">%s</div>' % (g, i, r))
        cells += ['<div class="v%s rw%d c%d">%s</div>' % (g, i, j, v) for j, v in enumerate(vals.split())]
    return ('<div class="%s-zt"><div class="%s-split"><span class="%s-chip z">z = 1.33</span><span class="%s-plus" style="opacity:0">=</span>'
            '<span class="%s-chip a" style="opacity:0">1.3</span><span class="%s-plus p2" style="opacity:0">+</span><span class="%s-chip b" style="opacity:0">0.03</span></div>'
            '<div class="%s-grid" role="table" aria-label="Standard normal table, rows 1.1 to 1.5, columns .00 to .04">%s'
            '<span class="%s-ar arh"></span><span class="%s-ar arv"></span><span class="%s-ring"></span></div></div>'
            % (pfx, pfx, pfx, pfx, pfx, pfx, pfx, pfx, "".join(cells), pfx, pfx, pfx))


ZT_JS = r"""
  var FIG = { draw: function (ctx, S, k, f, L) {
    var R = L.root, q = function (s) { return R.querySelector(s); }, qa = function (s) { return R.querySelectorAll(s); };
    var s0 = S(0), s1 = S(1), s2 = S(2), s3 = S(3), ROW = 2, COL = 3;
    var a = q('.@P-chip.a'), b = q('.@P-chip.b'), pl = qa('.@P-plus');
    pl[0].style.opacity = seg(s0, 0, .4); a.style.opacity = seg(s0, .2, .6); pl[1].style.opacity = seg(s0, .4, .8); b.style.opacity = seg(s0, .5, 1);
    a.style.transform = 'translateX(' + (-14 * (1 - seg(s0, .2, .6))) + 'px)'; b.style.transform = 'translateX(' + (14 * (1 - seg(s0, .5, 1))) + 'px)';
    a.classList.toggle('lit', s1 > 0); a.style.background = s1 > 0 ? '#c62828' : ''; a.style.color = s1 > 0 ? '#fff' : ''; a.style.borderColor = s1 > 0 ? '#c62828' : '';
    b.style.background = s2 > 0 ? '#c62828' : ''; b.style.color = s2 > 0 ? '#fff' : ''; b.style.borderColor = s2 > 0 ? '#c62828' : '';
    var g = q('.@P-grid'), rh = q('.r.rw' + ROW), ch = q('.h.c' + COL), hit = q('.v.rw' + ROW + '.c' + COL);
    rh.classList.toggle('lit', s1 > 0); ch.classList.toggle('lit', s2 > 0);
    qa('.@P-grid div.v').forEach(function (c) {
      var i = +c.className.match(/rw(\d)/)[1], j = +c.className.match(/c(\d)/)[1];
      var inRow = i === ROW && s1 > 0 && j <= COL && (j + .5) / (COL + 1) <= s1 + .01, inCol = j === COL && s2 > 0 && i <= ROW && (i + .5) / (ROW + 1) <= s2 + .01;
      c.classList.toggle('lit', (inRow || inCol) && s3 <= 0); c.classList.toggle('hit', i === ROW && j === COL && s3 > 0);
      c.classList.toggle('dim', s3 > .3 && !(i === ROW && j === COL));
    });
    var ar = q('.@P-ar.arh'), av = q('.@P-ar.arv'), ring = q('.@P-ring');
    var x0 = rh.offsetLeft + rh.offsetWidth - 6, x1 = hit.offsetLeft - 4, yr = rh.offsetTop + rh.offsetHeight - 4;
    var arA = 1 - seg(s3, 0, .3);
    ar.style.display = s1 > 0 && arA > 0 ? 'block' : 'none'; ar.style.opacity = arA; ar.style.left = x0 + 'px'; ar.style.top = yr + 'px'; ar.style.height = '3px'; ar.style.width = Math.max(0, (x1 - x0 - 10) * seg(s1, 0, 1)) + 'px';
    var yv0 = ch.offsetTop + ch.offsetHeight - 2, yv1 = hit.offsetTop - 2, xv = ch.offsetLeft;
    av.style.display = s2 > 0 && arA > 0 ? 'block' : 'none'; av.style.opacity = arA; av.style.left = (xv - 1) + 'px'; av.style.top = yv0 + 'px'; av.style.width = '3px'; av.style.height = Math.max(0, (yv1 - yv0 - 10) * seg(s2, 0, 1)) + 'px';
    var sc = 1.25 - .25 * seg(s3, 0, .8);
    ring.style.display = s3 > 0 ? 'block' : 'none'; ring.style.opacity = seg(s3, 0, .5);
    var w = hit.offsetWidth + 10, h = hit.offsetHeight + 8;
    ring.style.width = w + 'px'; ring.style.height = h + 'px'; ring.style.left = (hit.offsetLeft - 5) + 'px'; ring.style.top = (hit.offsetTop - 4) + 'px'; ring.style.transform = 'scale(' + sc + ')';
  } };
"""


def build(src, out):
    t = open(src, encoding="utf-8").read()
    imgs = re.findall(r"<img\b[^>]*>", t, re.S)
    assert len(imgs) == 7, len(imgs)
    def img(name):
        hits = [i for i in imgs if name in i]; assert len(hits) == 1, name; return hits[0]
    m = re.search(r'<div class="empirical-flex-container">.*?</div>', t, re.S); assert m
    flex = m.group(0)
    items = [
        ("sta-emp", flex, film("p271emp", "The Empirical Rule (68–95–99.7)", EMP_PARTS,
            "A bell curve shaded outward from the mean: 68% within one standard deviation, 95% within two, 99.7% within three.",
            flex, EMP_JS, W=720, H=300, nW=360, nH=290), None),
        ("sta-reg", img("04-regressionline"), film("p271reg", "The Regression Line", REG_PARTS,
            "A scatterplot with its regression line, marking the vertical intercept a, the slope b, a predicted value at x1 and one residual.",
            img("04-regressionline"), REG_JS, W=720, H=440, nW=420, nH=400), None),
        ("sta-z1", img("05-normalcurve.png"), film("p271z1", "Step 2: Draw, Label and Shade", Z1_PARTS,
            "A normal curve centred at 105 with a boundary at 125, z = 1.33, and the area to its left shaded.",
            img("05-normalcurve.png"), Z1_JS, W=720, H=320, nW=360, nH=320), None),
        ("sta-zt", img("06-ztable"), film("p271zt", "Step 3: Look Up z = 1.33", ZT_PARTS, "", img("06-ztable"), ZT_JS,
            canvas=False, stage_html=zt_stage("p271zt"), extra_css=ZT_CSS), None),
        ("sta-z3", img("07-normalcurve9082"), film("p271z3", "The Answer: 0.9082", Z3_PARTS,
            "The normal curve with the area left of 125 shaded and labelled 0.9082, or 90.82%.",
            img("07-normalcurve9082"), Z3_JS, W=720, H=300, nW=360, nH=290), None),
    ]
    apply(src, out, items, FIXES)


# mechanical prose fixes only (Ian, 2026-12-10): step 4 of the z-score example sat in a <ul> of its own after the <ol>
# closed. The list now stays open through it; the table look-up (step 3's figure) sits inside step 3, which ends with a colon
# introducing it. No words change.
FIXES = [
    ('move to the right until you reach the column with "0.03":</li>\n</ol>', 'move to the right until you reach the column with "0.03":', 1),
    ('\n\n<ul>\n<li><strong>If you shaded the area to the left, this cumulative probability is your answer.</strong>',
     '\n</li>\n\n<li><strong>If you shaded the area to the left, this cumulative probability is your answer.</strong>', 1),
    ('to have an IQ below 125.</li>\n</ul>', 'to have an IQ below 125.</li>\n</ol>', 1),
]


if __name__ == "__main__":
    build(*sys.argv[1:3])
