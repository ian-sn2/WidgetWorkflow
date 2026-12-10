"""MAN4504 Spring '27 primer (Full): the page's four figures, each built one idea at a time (2026-12-10).

  01  buyer's / seller's incentive  -> a value bar that stacks cost, price and utility, braces the two incentives,
                                        then shows operations widening both: cost pushed down, utility pushed up.
  02  economic system               -> inputs, transformation processes and outputs arrive in turn with the examples
                                        the list under the figure gives, then the feedback loop closes and runs.
  03  time-series graph             -> the demand line is decomposed: the average over four years, then the
                                        (downward, as the page says) trend, seasonal peaks, a cyclical wave and
                                        irregular variation, each added on top of the last.
  04  decision tree                 -> the tree grows from the decision node to the payoffs in the decision table,
                                        then is rolled back under a rule the reader picks (equally likely, maximax,
                                        maximin). The page gives no probabilities, so no EMV is computed: "equally
                                        likely" weights the two markets the same, as the page defines it.
No number appears that the page does not give or that is not the page's own rule applied to its table.

    python scripts/primers271/man4504.py SRC_FULL.html OUT_FULL.html
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from biz_common import film, apply

# ---------------------------------------------------------------- 1. incentives
INC_PARTS = [
    ("Cost", 1.2, 2.4, "Start from the bottom: the cost of producing one unit is the floor the price has to clear."),
    ("Price", 1.2, 2.8, "The gap from cost up to price is what the seller keeps, which is why the seller wants to offer the product."),
    ("Utility", 1.2, 2.8, "The gap from price up to utility is what the buyer gains, which is why the buyer wants to purchase it."),
    ("Lower the cost", 1.4, 3.0, "Working with engineers on efficiency pushes cost down, so the seller's incentive grows without touching the price."),
    ("Raise the utility", 1.4, 3.6, "Working with marketing on what customers need pushes utility up, so the buyer's incentive grows too."),
]
INC_JS = r"""
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, bx = nar ? 64 : 230, bw = nar ? 86 : 120, base = L.H - 34, topY = 30;
    var c0 = .30, p0 = .55, u0 = .78;                         // heights as fractions of the bar
    var c = c0 - .12 * S(3), u = u0 + .12 * S(4);
    var Y = function (v) { return base - v * (base - topY); };
    var s0 = S(0), s1 = S(1), s2 = S(2);
    var navy = '#003366', red = '#c62828';
    // the bar: cost (grey), seller's incentive (light blue), buyer's incentive (teal)
    ctx.save();
    ctx.strokeStyle = '#33415c'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(bx - 30, base); ctx.lineTo(bx + bw + 30, base); ctx.stroke();
    ctx.globalAlpha = seg(s0, 0, .7); ctx.fillStyle = '#c9d3e0'; ctx.fillRect(bx, Y(c * seg(s0, 0, .7)), bw, base - Y(c * seg(s0, 0, .7)));
    ctx.globalAlpha = 1;
    if (s1 > 0) { var pt = lerp(c, p0, seg(s1, 0, .7)); ctx.fillStyle = '#9cc3ea'; ctx.fillRect(bx, Y(pt), bw, Y(c) - Y(pt)); }
    if (s2 > 0) { var ut = lerp(p0, u, seg(s2, 0, .7)); ctx.fillStyle = '#7cc7b5'; ctx.fillRect(bx, Y(ut), bw, Y(p0) - Y(ut)); }
    // where cost and utility started, once they move
    ctx.setLineDash([5, 4]); ctx.lineWidth = 1.6; ctx.strokeStyle = '#5b6474';
    if (S(3) > 0) { ctx.globalAlpha = seg(S(3), 0, .4); ctx.beginPath(); ctx.moveTo(bx - 14, Y(c0)); ctx.lineTo(bx + bw + 14, Y(c0)); ctx.stroke(); }
    if (S(4) > 0) { ctx.globalAlpha = seg(S(4), 0, .4); ctx.beginPath(); ctx.moveTo(bx - 14, Y(u0)); ctx.lineTo(bx + bw + 14, Y(u0)); ctx.stroke(); }
    ctx.restore();
    // level lines and their names, left of the bar
    function level(v, name, a, col) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = col; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(bx - 10, Y(v)); ctx.lineTo(bx + bw + 10, Y(v)); ctx.stroke(); ctx.restore();
      text(ctx, name, bx - 18, Y(v), { size: nar ? 14 : 16, weight: 800, align: 'right', color: col, a: a }); }
    level(c, 'Cost', seg(s0, .3, 1), mixc('#1c2a44', red, seg(S(3), 0, .4)));
    level(p0, 'Price', seg(s1, .3, 1), '#1c2a44');
    level(u, 'Utility', seg(s2, .3, 1), mixc('#1c2a44', red, seg(S(4), 0, .4)));
    // the moves
    if (S(3) > 0) arrow(ctx, bx + bw * .5, Y(c0) + 4, bx + bw * .5, Y(c0) + 4 + (Y(c) - Y(c0) - 6) * seg(S(3), 0, .8), { a: seg(S(3), 0, .3), head: 9 });
    if (S(4) > 0) arrow(ctx, bx + bw * .5, Y(u0) - 4, bx + bw * .5, Y(u0) - 4 + (Y(u) - Y(u0) + 6) * seg(S(4), 0, .8), { a: seg(S(4), 0, .3), head: 9 });
    // braces and the two incentives, right of the bar
    var rx = bx + bw + 16, tx = rx + 22, sz = nar ? 13.5 : 16;
    if (s1 > .4) { var a1 = seg(s1, .4, 1); brace(ctx, rx, Y(p0) + 2, Y(c) - 2, 1, { a: a1, depth: 11 });
      text(ctx, nar ? "Seller's\nIncentive" : "Seller's Incentive", tx, (Y(p0) + Y(c)) / 2, { size: sz, weight: 800, color: navy, a: a1 });
      if (!nar) text(ctx, 'price − cost', tx, (Y(p0) + Y(c)) / 2 + 20, { size: 13, weight: 600, color: '#5b6474', a: a1 }); }
    if (s2 > .4) { var a2 = seg(s2, .4, 1); brace(ctx, rx, Y(u) + 2, Y(p0) - 2, 1, { a: a2, depth: 11 });
      text(ctx, nar ? "Buyer's\nIncentive" : "Buyer's Incentive", tx, (Y(u) + Y(p0)) / 2, { size: sz, weight: 800, color: '#0f6b57', a: a2 });
      if (!nar) text(ctx, 'utility − price', tx, (Y(u) + Y(p0)) / 2 + 20, { size: 13, weight: 600, color: '#5b6474', a: a2 }); }
    if (S(3) > 0) text(ctx, nar ? 'efficiency' : 'engineers: efficiency', bx + bw * .5, Y(c) + 16, { size: nar ? 12 : 13, weight: 800, align: 'center', color: red, a: seg(S(3), .5, 1) });
    if (S(4) > 0) text(ctx, nar ? 'customer needs' : 'marketing: customer needs', bx + bw * .5, Y(u) - 16, { size: nar ? 12 : 13, weight: 800, align: 'center', color: red, a: seg(S(4), .5, 1) });
  } };
"""

# ---------------------------------------------------------------- 2. economic system
ECO_PARTS = [
    ("Inputs", 1.0, 2.4, "Everything starts with resources going in: the labor, capital and management the firm can draw on."),
    ("Transformation", 1.0, 2.6, "The firm's techniques, strategies, technology and mechanisms are where the inputs are turned into something new."),
    ("Outputs", 1.0, 2.4, "What comes out is the finished goods and services, the value the whole system exists to create."),
    ("Feedback Loop", 1.4, 2.8, "Word on how the outputs are received flows back to shape both the next round of inputs and the way they are transformed."),
    ("The system runs", 4.0, 1.5, "Round and round: each pass through the system is adjusted by what the last one taught."),
]
ECO_JS = r"""
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, red = '#c62828', navy = '#003366';
    var B = [{ n: 'Inputs', d: nar ? 'labor, capital,\nmanagement' : 'labor\ncapital\nmanagement' },
             { n: 'Transformation\nProcesses', d: nar ? 'techniques, strategies,\ntechnology, mechanisms' : 'techniques, strategies,\ntechnology,\nmechanisms' },
             { n: 'Outputs', d: nar ? 'goods and services' : 'goods\nand services' }];
    var box = [];
    if (!nar) { var w = 178, h = 150, y = 46; [26, 271, 516].forEach(function (x) { box.push({ x: x, y: y, w: w, h: h }); }); }
    else { var w = 232, h = 96; [18, 160, 302].forEach(function (y) { box.push({ x: 18, y: y, w: w, h: h }); }); }
    var pts = [];
    if (!nar) { var o = box[2], n0 = box[0], yb = o.y + o.h + 52;
      pts = [[o.x + o.w / 2, o.y + o.h + 6], [o.x + o.w / 2, yb], [n0.x + n0.w / 2, yb], [n0.x + n0.w / 2, n0.y + n0.h + 8]]; }
    else { var o = box[2], n0 = box[0], xr = o.x + o.w + 34;
      pts = [[o.x + o.w + 6, o.y + o.h / 2], [xr, o.y + o.h / 2], [xr, n0.y + n0.h / 2], [n0.x + n0.w + 8, n0.y + n0.h / 2]]; }
    // tokens travelling round the whole system
    var s4 = S(4);
    if (s4 > 0 && k === 4) {
      var route = [];
      if (!nar) { route = [[box[0].x + box[0].w / 2, box[0].y + box[0].h / 2], [box[2].x + box[2].w / 2, box[2].y + box[2].h / 2]].concat([pts[1], pts[2]]).concat([[box[0].x + box[0].w / 2, box[0].y + box[0].h / 2]]); }
      else { route = [[box[0].x + box[0].w / 2, box[0].y + box[0].h / 2], [box[2].x + box[2].w / 2, box[2].y + box[2].h / 2], pts[0], pts[1], pts[2], pts[3], [box[0].x + box[0].w / 2, box[0].y + box[0].h / 2]]; }
      var rl = [], rt = 0; for (var j = 1; j < route.length; j++) { var l = Math.hypot(route[j][0] - route[j - 1][0], route[j][1] - route[j - 1][1]); rl.push(l); rt += l; }
      for (var m = 0; m < 3; m++) { var d = ((f * 2 + m / 3) % 1) * rt, j = 0; while (j < rl.length - 1 && d > rl[j]) { d -= rl[j]; j++; }
        var u = Math.min(1, d / rl[j]), X = lerp(route[j][0], route[j + 1][0], u), Yp = lerp(route[j][1], route[j + 1][1], u);
        var onLoop = (!nar && j >= 1) || (nar && j >= 2);
        ctx.save(); ctx.globalAlpha = seg(s4, 0, .1); ctx.fillStyle = onLoop ? red : '#f2a900'; ctx.strokeStyle = '#fff'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(X, Yp, 7, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); ctx.restore(); }
    }
    for (var i = 0; i < 3; i++) { var a = seg(S(i), 0, .6), b = box[i]; if (a <= 0) continue;
      ctx.save(); ctx.globalAlpha *= a; ctx.translate(b.x + b.w / 2, b.y + b.h / 2); var sc = .9 + .1 * a; ctx.scale(sc, sc); ctx.translate(-(b.x + b.w / 2), -(b.y + b.h / 2));
      ctx.fillStyle = i === 1 ? '#e6f2ff' : '#fff'; ctx.strokeStyle = navy; ctx.lineWidth = 2.4; rr(ctx, b.x, b.y, b.w, b.h, 10); ctx.fill(); ctx.stroke(); ctx.restore();
      var nl = B[i].n.split('\n').length;
      text(ctx, B[i].n, b.x + b.w / 2, b.y + (nar ? 24 : 28) + (nl - 1) * 9, { size: nar ? 16 : 18, weight: 900, align: 'center', color: navy, a: a, halo: false });
      text(ctx, B[i].d, b.x + b.w / 2, b.y + b.h - (nar ? 24 : 42), { size: nar ? 13 : 14, weight: 600, align: 'center', color: '#33415c', a: seg(S(i), .4, 1), halo: false });
    }
    // forward arrows between the boxes
    for (var i = 0; i < 2; i++) { var a = seg(S(i + 1), 0, .5); if (a <= 0) continue; var p = box[i], q = box[i + 1];
      if (!nar) arrow(ctx, p.x + p.w + 6, p.y + p.h / 2, lerp(p.x + p.w + 6, q.x - 8, a), p.y + p.h / 2, { color: navy, w: 3, head: 12 });
      else arrow(ctx, p.x + p.w / 2, p.y + p.h + 5, p.x + p.w / 2, lerp(p.y + p.h + 5, q.y - 6, a), { color: navy, w: 3, head: 11 }); }
    // the feedback loop: from outputs back to inputs, underneath (wide) or up the right side (narrow)
    var s3 = S(3);
    var lens = [], tot = 0; for (var j = 1; j < pts.length; j++) { var l = Math.hypot(pts[j][0] - pts[j - 1][0], pts[j][1] - pts[j - 1][1]); lens.push(l); tot += l; }
    function at(d) { for (var j = 0; j < lens.length; j++) { if (d <= lens[j] || j === lens.length - 1) { var u = Math.min(1, d / lens[j]);
      return [lerp(pts[j][0], pts[j + 1][0], u), lerp(pts[j][1], pts[j + 1][1], u)]; } d -= lens[j]; } }
    if (s3 > 0) { var dr = tot * seg(s3, 0, .8);
      ctx.save(); ctx.strokeStyle = red; ctx.lineWidth = 3; ctx.lineJoin = 'round'; ctx.setLineDash([9, 6]); ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      var acc = 0; for (var j = 1; j < pts.length; j++) { if (acc + lens[j - 1] <= dr) { ctx.lineTo(pts[j][0], pts[j][1]); acc += lens[j - 1]; } else { var e = at(dr); ctx.lineTo(e[0], e[1]); break; } }
      ctx.stroke(); ctx.restore();
      if (s3 >= .8) { var hA = pts[pts.length - 2], hB = pts[pts.length - 1]; arrow(ctx, lerp(hA[0], hB[0], .5), lerp(hA[1], hB[1], .5), hB[0], hB[1], { head: 12, w: 3 });
        // the loop also feeds the transformation processes, as the printed figure shows
        var b1 = box[1], ba = seg(s3, .8, 1);
        if (!nar) arrow(ctx, b1.x + b1.w / 2, pts[1][1], b1.x + b1.w / 2, lerp(pts[1][1], b1.y + b1.h + 8, ba), { head: 11, w: 3, a: ba });
        else arrow(ctx, pts[1][0], b1.y + b1.h / 2, lerp(pts[1][0], b1.x + b1.w + 8, ba), b1.y + b1.h / 2, { head: 11, w: 3, a: ba }); }
      var mid = !nar ? [(pts[1][0] + pts[2][0]) / 2, pts[1][1] + 18] : [pts[1][0] - 10, (pts[1][1] + pts[2][1]) / 2];
      if (!nar) text(ctx, 'Feedback Loop', mid[0], mid[1], { size: 16, weight: 800, align: 'center', color: red, a: seg(s3, .5, 1) });
      else { ctx.save(); ctx.translate(pts[1][0] + 19, (pts[1][1] + pts[2][1]) / 2); ctx.rotate(-Math.PI / 2);
        text(ctx, 'Feedback Loop', 0, 0, { size: 14, weight: 800, align: 'center', color: red, a: seg(s3, .5, 1) }); ctx.restore(); }
    }
  } };
"""

# ---------------------------------------------------------------- 3. time series
TS_PARTS = [
    ("Average demand", 1.4, 2.4, "The starting point is one flat level: the average demand across the four years."),
    ("Trend", 1.4, 2.6, "A trend tilts that level. Here it slopes down, so demand is drifting lower year after year."),
    ("Seasonal", 1.8, 2.8, "Seasonal swings ride on the trend: a peak at the same point in every year, repeating within each year."),
    ("Cyclical", 1.8, 2.8, "A cyclical wave is slower, rising and falling over several years, so it bends the whole pattern."),
    ("Irregular", 1.8, 4.0, "Finally, random jolts that never repeat. What is left is the demand line actually seen, made of all four parts."),
]
TS_JS = r"""
  function rnd(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  var NOISE = []; for (var i = 0; i <= 48; i++) NOISE.push((rnd(i) - .5) * 2);
  function noise(t) { var p = t / 4 * 48, i = Math.floor(p), u = p - i; u = u * u * (3 - 2 * u); return lerp(NOISE[Math.min(48, i)], NOISE[Math.min(48, i + 1)], u); }
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, x0 = nar ? 34 : 60, x1 = L.W - (nar ? 12 : 24), y0 = nar ? 12 : 14, y1 = L.H - (nar ? 46 : 54), red = '#c62828', navy = '#1c2a44';
    var X = function (t) { return x0 + t / 4 * (x1 - x0); }, Y = function (v) { return y1 - v * (y1 - y0); };
    var s = [S(0), S(1), S(2), S(3), S(4)];
    ctx.save(); ctx.strokeStyle = '#33415c'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0, y1); ctx.lineTo(x1 + 4, y1); ctx.stroke(); ctx.restore();
    for (var yr = 1; yr <= 4; yr++) { text(ctx, 'Year ' + yr, X(yr - .5), y1 + 15, { size: nar ? 12 : 14, weight: 700, align: 'center', color: '#33415c' });
      if (yr < 4) { ctx.save(); ctx.strokeStyle = '#dfe6ef'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(X(yr), Y(.6)); ctx.lineTo(X(yr), y1); ctx.stroke(); ctx.restore(); } }
    text(ctx, 'TIME', (x0 + x1) / 2, y1 + (nar ? 33 : 38), { size: 13, weight: 700, align: 'center', color: '#5b6474' });
    ctx.save(); ctx.translate(nar ? 13 : 24, (Y(.36) + y1) / 2 - 10); ctx.rotate(-Math.PI / 2);
    text(ctx, 'DEMAND', 0, 0, { size: 13, weight: 700, align: 'center', color: '#5b6474' }); ctx.restore();
    var A = .40, tr = .12 * s[1], se = .11 * s[2], cy = .05 * s[3], ir = .022 * s[4];
    function trend(t) { return A + tr * (2 - t) / 2; }
    function cyc(t) { return trend(t) + cy * Math.sin(2 * Math.PI * t / 3.2 + .6); }
    function val(t, upto) { var v = upto >= 3 ? cyc(t) : trend(t);
      if (upto >= 2) v += se * (Math.pow(Math.max(0, Math.sin(2 * Math.PI * (t - .2))), 3) * 1.7 - .35);
      if (upto >= 4) v += ir * noise(t);
      return v; }
    function line(fn, upto, col, w, dash, a) { if (a <= 0 || upto <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = col; ctx.lineWidth = w; ctx.lineJoin = 'round'; if (dash) ctx.setLineDash(dash);
      ctx.beginPath(); for (var q = 0; q <= 400 * upto; q++) { var t = q / 100; if (!q) ctx.moveTo(X(t), Y(fn(t))); else ctx.lineTo(X(t), Y(fn(t))); } ctx.stroke(); ctx.restore(); }
    line(function () { return A; }, seg(s[0], 0, .8), '#5b6474', 2, [7, 5], 1);
    if (s[1] > 0) line(trend, seg(s[1], 0, .8), '#3d6b2a', 3.6, [14, 8], 1);
    if (k >= 3) line(cyc, seg(s[3], 0, .8), mixc(navy, red, L.E(3)), 2, [2, 4], 1);
    var upto = k >= 4 ? 4 : k >= 3 ? 3 : k >= 2 ? 2 : 0;
    if (upto >= 2) {
      if (k > 2) line(function (t) { return val(t, k - 1); }, 1, '#9aa6b8', 2, null, .5 * (1 - seg(f, .6, 1)));
      line(function (t) { return val(t, upto); }, k === 2 ? seg(s[2], 0, .9) : 1, red, 3, null, 1);
    }
    // the seasonal peaks, pointed at
    if (k >= 2) { var a2 = seg(s[2], .6, 1), lx = X(nar ? 2.05 : 2.0), ly = Y(.70);
      ctx.save(); ctx.font = '800 ' + (nar ? 12 : 14) + 'px ' + FONT; var hw = ctx.measureText('Seasonal Peaks').width / 2 + 5, hh = (nar ? 12 : 14) * .5 + 5; ctx.restore();
      [.45, 1.45, 2.45, 3.45].forEach(function (tp) { var ex = X(tp), ey = Y(val(tp, upto)) - 7, dx = ex - lx, dy = ey - ly, dl = Math.hypot(dx, dy);
        var u = Math.min(Math.abs(dx) > 1e-6 ? hw / Math.abs(dx) : 1e9, Math.abs(dy) > 1e-6 ? hh / Math.abs(dy) : 1e9);   // leave from the edge of the name's box
        arrow(ctx, lx + dx * u, ly + dy * u, ex - dx / dl * 5, ey, { color: '#6b1030', w: 1.6, head: 7, a: a2 }); });
      text(ctx, 'Seasonal Peaks', lx, ly, { size: nar ? 12 : 14, weight: 800, align: 'center', color: '#6b1030', a: a2 }); }
    // the key: one row per component, as it arrives
    var rows = [['dash', '#5b6474', nar ? 'Average demand' : 'Average demand over 4 years', s[0]], ['trend', '#3d6b2a', 'Trend Component', s[1]],
                ['dot', mixc(navy, red, L.E(3)), 'Cyclical Component', k >= 3 ? s[3] : 0], ['red', red, nar ? 'Actual demand' : 'Actual demand line (with random variation)', k >= 4 ? s[4] : 0]];
    var kx = x0 + (nar ? 10 : 16), ky = y0 + (nar ? 8 : 10), rh = nar ? 17 : 20, colW = nar ? 0 : 300;
    rows.forEach(function (r, i) { var a = seg(r[3], .2, .8); if (a <= 0) return;
      var cx = kx + (nar ? 0 : (i % 2) * colW), yy = ky + (nar ? i : Math.floor(i / 2)) * rh;
      ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = r[1]; ctx.lineWidth = r[0] === 'red' ? 3 : r[0] === 'dot' ? 2 : r[0] === 'trend' ? 3.4 : 2.4;
      if (r[0] === 'dash') ctx.setLineDash([6, 4]); if (r[0] === 'trend') ctx.setLineDash([9, 5]); if (r[0] === 'dot') ctx.setLineDash([2, 4]);
      ctx.beginPath(); ctx.moveTo(cx, yy); ctx.lineTo(cx + 24, yy); ctx.stroke(); ctx.restore();
      text(ctx, r[2], cx + 32, yy, { size: nar ? 12 : 13.5, weight: 700, color: '#1c2a44', a: a }); });
  } };
"""

# ---------------------------------------------------------------- 4. decision tree
PAY = {"large": (200000, -180000), "small": (100000, -20000), "none": (0, 0)}   # the decision table
RULES = {"eq": lambda a, b: (a + b) / 2, "max": max, "min": min}
VAL = {r: {alt: RULES[r](*PAY[alt]) for alt in PAY} for r in RULES}
BEST = {r: max(VAL[r], key=VAL[r].get) for r in RULES}
assert VAL["eq"] == {"large": 10000, "small": 40000, "none": 0} and BEST["eq"] == "small"
assert BEST["max"] == "large" and VAL["max"]["large"] == 200000
assert BEST["min"] == "none" and VAL["min"]["none"] == 0 and VAL["min"]["small"] == -20000
DT_PARTS = [
    ("The decision", 1.2, 2.4, "The square is the choice the firm controls, and each branch out of it is one alternative."),
    ("States of nature", 1.2, 2.6, "Each circle is out of the firm's hands: whatever is chosen, the market then turns out favorable or unfavorable."),
    ("Payoffs", 1.2, 2.8, "The tips carry the decision table's payoffs, one for each alternative under each state of nature."),
    ("Roll back the circles", 1.4, 3.0, {
        "eq": "With both markets weighted equally, each circle is replaced by the average of the two payoffs behind it.",
        "max": "An optimist keeps only the best payoff behind each circle, the favorable-market one.",
        "min": "A pessimist keeps only the worst payoff behind each circle, the unfavorable-market one."}),
    ("Choose at the square", 1.4, 4.0, {
        "eq": "The square takes the best of the three averages, $40,000, so the small plant is chosen and the other branches are cut.",
        "max": "The best of those is $200,000, so the large plant wins: the highest possible gain, along with the largest possible loss.",
        "min": "The best of the worst cases is $0, so doing nothing wins: it is the only choice that can never lose money."}),
]
DT_CSS = "@media (max-width:600px) { .@P .@P-chips button { padding:4px 10px; font-size:.82rem; } .@P .@P-chips { gap:5px; } }"
DT_JS = r"""
  var PAY = @PAY, VAL = @VAL, BEST = @BEST;
  function along(s, x0, y0, x1, y1, t, off, o) {   // text along a branch, centred at t, lifted off it by `off`
    var ang = Math.atan2(y1 - y0, x1 - x0), x = lerp(x0, x1, t), y = lerp(y0, y1, t);
    ctx.save(); ctx.translate(x + Math.sin(ang) * off, y - Math.cos(ang) * off); ctx.rotate(ang); text(ctx, s, 0, 0, o); ctx.restore(); }
  function money(v) { var s = '$' + Math.abs(v).toLocaleString('en-US'); return v < 0 ? '−' + s : s; }
  function signed(v) { return (v < 0 ? '− ' : '+ ') + '$' + Math.abs(v).toLocaleString('en-US'); }
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, sc = L.sc || 'eq', navy = '#003366', red = '#c62828', green = '#0f6b57';
    var s0 = S(0), s1 = S(1), s2 = S(2), s3 = S(3), s4 = S(4);
    var dX = nar ? 22 : 48, dY = nar ? 200 : L.H / 2, cX = nar ? 156 : 360, lX = nar ? 236 : 560, alts = ['large', 'small', 'none'];
    var aY = nar ? { large: 66, small: 200, none: 334 } : { large: 70, small: 196, none: 322 };
    var spread = nar ? 44 : 42;
    var names = nar ? { large: 'Large Plant', small: 'Small Plant', none: 'Do Nothing' } : { large: 'Construct Large Plant', small: 'Construct Small Plant', none: 'Do Nothing' };
    function seg2(x0, y0, x1, y1, p, o) { if (p <= 0) return; ctx.save(); ctx.strokeStyle = o.col; ctx.lineWidth = o.w; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(lerp(x0, x1, p), lerp(y0, y1, p)); ctx.stroke(); ctx.restore(); }
    function cut(x0, y0, x1, y1, a) { if (a <= 0) return; var mx = lerp(x0, x1, .8), my = lerp(y0, y1, .8), ang = Math.atan2(y1 - y0, x1 - x0) + Math.PI / 2 + .5;
      ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = red; ctx.lineWidth = 3; ctx.lineCap = 'round';
      [-4, 4].forEach(function (o) { var ox = Math.cos(ang - .5 - Math.PI / 2) * o, oy = Math.sin(ang - .5 - Math.PI / 2) * o;
        ctx.beginPath(); ctx.moveTo(mx + ox - Math.cos(ang) * 9, my + oy - Math.sin(ang) * 9); ctx.lineTo(mx + ox + Math.cos(ang) * 9, my + oy + Math.sin(ang) * 9); ctx.stroke(); }); ctx.restore(); }
    function pill(x, y, s, a, col, al) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.font = '800 ' + (nar ? 12.5 : 14) + 'px ' + FONT;
      var w = ctx.measureText(s).width + 14, h = nar ? 22 : 24, xl = al === 'left' ? x : al === 'right' ? x - w : x - w / 2;
      ctx.fillStyle = col; rr(ctx, xl, y - h / 2, w, h, h / 2); ctx.fill(); ctx.restore();
      text(ctx, s, xl + w / 2, y + .5, { size: nar ? 12.5 : 14, weight: 800, align: 'center', color: '#fff', halo: false, a: a }); }
    var win = BEST[sc];
    alts.forEach(function (al, i) {
      var p = seg(s0, .15 + i * .15, .55 + i * .15), lose = s4 > 0 && al !== win, wv = al === win ? seg(s4, 0, .5) : 0;   // the chosen branch thickens and turns green as part 5 draws
      var endX = cX;
      seg2(dX + 14, dY, endX - 14, aY[al], p, { col: mixc('#1c2a44', green, wv), w: 2.4 + 1.6 * wv });
      // the alternative's name, along its branch
      along(names[al], dX + 14, dY, endX - 14, aY[al], nar ? (al === 'small' ? .66 : .5) : .5, al === 'none' ? -16 : 16, { size: nar ? 12.5 : 14, weight: 700, align: 'center', a: seg(p, .5, 1) });
      if (lose) cut(dX + 14, dY, endX - 14, aY[al], seg(s4, .3, .7));
      // chance node and its two branches
      var ca = seg(s1, 0, .4);
      if (ca > 0) { ctx.save(); ctx.globalAlpha *= ca; ctx.fillStyle = '#fff'; ctx.strokeStyle = navy; ctx.lineWidth = 2.6; ctx.beginPath(); ctx.arc(cX, aY[al], nar ? 11 : 13, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); ctx.restore(); }
      [[-1, 'Favorable Market', 0], [1, 'Unfavorable Market', 1]].forEach(function (b) {
        var y2 = aY[al] + b[0] * spread, bp = seg(s1, .25, .9);
        var keep = s3 > 0 && ((sc === 'max' && b[2] === 0) || (sc === 'min' && b[2] === 1));
        seg2(cX + 12, aY[al] + b[0] * 8, lX, y2, bp, { col: '#1c2a44', w: 2.2 });
        along(nar ? (b[2] ? 'Unfavorable' : 'Favorable') : b[1], cX + 12, aY[al] + b[0] * 8, lX, y2, nar ? .6 : .52, b[0] < 0 ? 10 : -10, { size: nar ? 11 : 13, weight: 600, align: 'center', color: '#33415c', a: seg(bp, .5, 1) });
        var v = PAY[al][b[2]];
        text(ctx, signed(v), lX + 8, y2, { size: nar ? 13 : 15, weight: 800, color: v < 0 ? red : navy, a: seg(s2, .2 + b[2] * .2, .7 + b[2] * .2) });
        if (keep) { ctx.save(); ctx.globalAlpha *= seg(s3, 0, .5); ctx.strokeStyle = '#f2a900'; ctx.lineWidth = 2.5; ctx.font = '800 ' + (nar ? 13 : 15) + 'px ' + FONT;
          var w = ctx.measureText(signed(v)).width; rr(ctx, lX + 2, y2 - 13, w + 12, 26, 8); ctx.stroke(); ctx.restore(); }
      });
      // rolled-back value of the circle
      pill(nar ? cX + 8 : cX, aY[al] + (nar ? (al !== 'large' ? 28 : -26) : -30), money(VAL[sc][al]), seg(s3, .3, .9), '#c45d12', nar ? 'right' : undefined);
    });
    // the decision node
    var da = seg(s0, 0, .3);
    ctx.save(); ctx.globalAlpha *= da; ctx.fillStyle = navy; ctx.fillRect(dX - 13, dY - 13, 26, 26); ctx.restore();
    if (s4 > 0 && !nar) pill(dX - 14, dY + 36, money(VAL[sc][win]), seg(s4, .5, 1), green, 'left');
    if (s4 > 0 && nar) {   // on a phone the branches leave no room beside the node: the value sits under the fan, on a leader up to it
      var pa = seg(s4, .5, 1); ctx.save(); ctx.globalAlpha *= pa; ctx.strokeStyle = green; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(dX, dY + 16); ctx.lineTo(dX, 317); ctx.stroke(); ctx.restore();
      pill(dX - 14, 330, money(VAL[sc][win]), pa, green, 'left'); }
    // the key, as the printed tree gives it
    if (!nar) { var ka = seg(s1, 0, .5), ky = L.H - 16;
      ctx.save(); ctx.globalAlpha *= da; ctx.fillStyle = navy; ctx.fillRect(16, ky - 7, 14, 14); ctx.restore();
      text(ctx, '= decision node (the firm chooses)', 38, ky, { size: 12.5, weight: 600, color: '#33415c', a: da });
      ctx.save(); ctx.globalAlpha *= ka; ctx.fillStyle = '#fff'; ctx.strokeStyle = navy; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.arc(283, ky, 7, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); ctx.restore();
      text(ctx, '= chance node (state of nature)', 296, ky, { size: 12.5, weight: 600, color: '#33415c', a: ka }); }
  } };
""".replace("@PAY", json.dumps(PAY)).replace("@VAL", json.dumps(VAL)).replace("@BEST", json.dumps(BEST))


def build(src, out):
    t = open(src, encoding="utf-8").read()
    imgs = re.findall(r"<img\b[^>]*>", t, re.S)
    assert len(imgs) == 4, len(imgs)

    def img(name):
        hits = [i for i in imgs if name in i]
        assert len(hits) == 1, name
        return hits[0]

    items = [
        ("m45-inc", img("01-BuyerSellerIncentive"), film(
            "p271inc", "Seller's and Buyer's Incentives", INC_PARTS,
            "A bar rising from cost to price to utility: the gap from cost to price is the seller's incentive, the gap from price to utility the buyer's.",
            img("01-BuyerSellerIncentive"), INC_JS, W=640, H=380, nW=340, nH=380), None),
        ("m45-eco", img("02-EconomicSystem"), film(
            "p271eco", "The Economic System", ECO_PARTS,
            "Inputs flow into transformation processes and out as outputs, with a feedback loop running from the outputs back to the inputs and the transformation processes.",
            img("02-EconomicSystem"), ECO_JS, W=720, H=300, nW=330, nH=420), None),
        ("m45-ts", img("03-TimeSeriesGraph"), film(
            "p271ts", "Decomposing a Time Series", TS_PARTS,
            "Demand over four years built from its parts: an average level, a downward trend, seasonal peaks, a cyclical wave and irregular variation.",
            img("03-TimeSeriesGraph"), TS_JS, W=720, H=360, nW=340, nH=330), None),
        ("m45-dt", img("04-DecisionTree"), film(
            "p271dt", "Rolling Back a Decision Tree", DT_PARTS,
            "A decision tree: build a large plant, a small plant, or do nothing; each plant faces a favorable or unfavorable market with the table's payoffs.",
            img("04-DecisionTree"), DT_JS, extra_css=DT_CSS, W=720, H=420, nW=340, nH=388,
            chips=[("eq", "Equally likely"), ("max", "Maximax"), ("min", "Maximin")]), None),
    ]
    apply(src, out, items)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
