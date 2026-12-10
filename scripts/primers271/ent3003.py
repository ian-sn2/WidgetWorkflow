"""ENT3003 Spring '27 primer (Full): the page's diagrams, each built one idea at a time (2026-12-10).

  01  Entrepreneurship Method       -> the six components arrive clockwise as the printed ring has them (impact,
                                        means, idea in pink; stakeholders, actions, affordable loss in blue), "act,
                                        learn, build" fills the centre, the thought and action halves are named, then the
                                        loop is run both ways, since the page says the method can
                                        start anywhere and go in either direction.
  02  value-creation matrix         -> the two headings, then the four example cells one at a time, worded as printed.
  03  stakeholder salience model    -> the power, legitimacy and urgency circles in turn, then each of the seven
                                        stakeholder types lit as its region, with the attributes it holds.
  04  opportunity evaluation matrix -> the two axes, then the four kinds of idea one quadrant at a time, ending on
                                        innovation (high novelty, high value).
Every word on a figure is the page's own name for the thing.

    python scripts/primers271/ent3003.py SRC_FULL.html OUT_FULL.html
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from biz_common import film, apply

# ---------------------------------------------------------------- 1. the Entrepreneurship Method
# Clockwise from the top, as the printed ring has them: the thought side (pink) then the action side (blue).
METHOD = [("Impact", "the impact you\nwant to have", 0), ("Means", "start with\nwhat you have", 0), ("Idea", "describe the\nidea today", 0),
          ("Stake-\nholders", "enroll\nstakeholders", 1), ("Actions", "the first or\nnext action", 1), ("Affordable\nLoss", "what you can\nafford to lose", 1)]
METH_PARTS = [
    ("Impact", 0.9, 2.0, "Begin with purpose: what difference do you want to make? It points every later choice."),
    ("Means", 0.9, 2.0, "Take stock of who you are, what you know and whom you know, rather than waiting for ideal resources."),
    ("Idea", 0.9, 2.0, "Put the idea into words as it stands now, knowing it will change as you learn."),
    ("Stakeholders", 0.9, 2.0, "Bring other people in early. Their commitments add resources and reshape the idea."),
    ("Actions", 0.9, 2.0, "Pick one small, concrete step you can take right away; this is where thinking turns into doing."),
    ("Affordable Loss", 0.9, 2.2, "Before each step, decide how much you are willing to lose, so a failed test is survivable."),
    ("Act, Learn, Build", 1.0, 2.4, "At the centre of the method: every action produces evidence, and that learning is built into the next pass."),
    ("Two sides", 1.0, 2.6, "The pink half works from what you already know; the blue half goes out to gather what you do not."),
    ("Round again, either way", 4.0, 1.6, "There is no fixed start or direction. Entrepreneurs cycle through the method again and again, going whichever way the situation needs."),
]
METH_JS = r"""
  var M = @M;
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, cx = L.W / 2, cy = L.H / 2, R = nar ? 124 : 142, nr = nar ? 40 : 52, navy = '#003366', red = '#c62828';
    var PK = '#c9849c', BL = '#7b9cc2', PU = '#9e86c0';
    var ang = function (i) { return -Math.PI / 2 + i * Math.PI / 3; };
    var ra = Math.max(S(0), 0);
    ctx.save(); ctx.strokeStyle = PU; ctx.lineWidth = nar ? 10 : 14; ctx.globalAlpha = .55 * seg(ra, 0, .5);
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
    // the two sides: a wash over each half of the ring and its name in the corner, as printed
    var sd = S(7);
    if (sd > 0) { var sa = seg(sd, 0, .6);
      [[0, PK, 'Entrepreneurial\nThought'], [1, BL, 'Entrepreneurial\nAction']].forEach(function (s) {
        var a0 = ang(s[0] ? 3 : 0) - .5, a1 = ang(s[0] ? 5 : 2) + .5;
        ctx.save(); ctx.globalAlpha *= .35 * sa; ctx.strokeStyle = s[1]; ctx.lineWidth = nr * 2 + 18; ctx.beginPath(); ctx.arc(cx, cy, R, a0, a1); ctx.stroke(); ctx.restore();
        text(ctx, s[2], s[0] ? (nar ? 6 : 16) : L.W - (nar ? 6 : 16), s[0] ? L.H - (nar ? 22 : 30) : (nar ? 20 : 30),
          { size: nar ? 12.5 : 16, weight: 900, align: s[0] ? 'left' : 'right', color: s[0] ? '#3d6496' : '#a44a6b', a: sa }); }); }
    var s7 = S(8), dl = (nr + 8) / R;
    if (s7 > 0) {
      if (k === 8 && f < 1) for (var d = 0; d < 2; d++) { var aa = -Math.PI / 2 + (d ? -1 : 1) * f * Math.PI * 2;
        ctx.save(); ctx.globalAlpha *= seg(f, 0, .06) * (1 - seg(f, .94, 1)); ctx.fillStyle = d ? '#c45d12' : red; ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(cx + Math.cos(aa) * R, cy + Math.sin(aa) * R, nar ? 7 : 9, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); ctx.restore(); }
      var ga = seg(s7, .75, 1);
      if (ga > 0) for (var i = 0; i < 6; i++) { var a0 = ang(i) + dl, a1 = ang(i + 1) - dl;
        ctx.save(); ctx.globalAlpha *= ga; ctx.strokeStyle = red; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx, cy, R, a0 + .05, a1 - .05); ctx.stroke(); ctx.restore();
        [[a1, 1], [a0, -1]].forEach(function (e) { var x = cx + Math.cos(e[0]) * R, y = cy + Math.sin(e[0]) * R, tg = e[0] + e[1] * Math.PI / 2;
          arrow(ctx, x - Math.cos(tg) * 10, y - Math.sin(tg) * 10, x, y, { head: 10, w: 3, a: ga }); }); }
    }
    for (var i = 0; i < 6; i++) { var a = S(i); if (a <= 0) continue;
      var x = cx + Math.cos(ang(i)) * R, y = cy + Math.sin(ang(i)) * R, sc = .7 + .3 * seg(a, 0, .6), em = L.E(i), col = M[i][2] ? BL : PK;
      ctx.save(); ctx.globalAlpha *= seg(a, 0, .4); ctx.translate(x, y); ctx.scale(sc, sc);
      ctx.fillStyle = col; ctx.beginPath(); ctx.arc(0, 0, nr, 0, Math.PI * 2); ctx.fill();
      if (em > 0) { ctx.globalAlpha *= em; ctx.strokeStyle = navy; ctx.lineWidth = 4; ctx.stroke(); } ctx.restore();
      text(ctx, M[i][0], x, y, { size: nar ? (M[i][0].length > 8 ? 11.5 : 13) : (M[i][0].length > 8 ? 14 : 16), weight: 900, align: 'center', color: '#fff', halo: false, a: seg(a, .3, 1) });
      if (!nar) { var ox = Math.cos(ang(i)), oy = Math.sin(ang(i)), vert = Math.abs(ox) < .2;
        var lx = vert ? x + nr + 16 : x + ox * (nr + 14), ly = vert ? y + (oy < 0 ? -12 : 12) : y + oy * (nr + 14);   // clear of the ring either side
        text(ctx, M[i][1], lx, ly, { size: 13, weight: 600, color: '#33415c', align: vert || ox > 0 ? 'left' : 'right', a: seg(a, .4, 1) }); }
    }
    var c = S(6);
    if (c > 0) { var sc2 = .6 + .4 * seg(c, 0, .6), ex = (nar ? 50 : 62) * sc2, ey = (nar ? 40 : 50) * sc2;
      ctx.save(); ctx.globalAlpha *= seg(c, 0, .5); ctx.fillStyle = PU; ctx.beginPath(); ctx.ellipse(cx, cy, ex, ey, 0, 0, Math.PI * 2); ctx.fill();
      var e6 = L.E(6); if (e6 > 0) { ctx.globalAlpha *= e6; ctx.strokeStyle = navy; ctx.lineWidth = 4; ctx.stroke(); } ctx.restore();
      text(ctx, 'Act,\nLearn,\nBuild', cx, cy, { size: nar ? 14 : 17, weight: 800, align: 'center', color: '#fff', halo: false, a: seg(c, .3, 1) }); }
  } };
""".replace("@M", json.dumps(METHOD))

# ---------------------------------------------------------------- 3. stakeholder salience
# region membership: (power, legitimacy, urgency)
TYPES = [("Dormant", (1, 0, 0)), ("Discretionary", (0, 1, 0)), ("Demanding", (0, 0, 1)), ("Dominant", (1, 1, 0)),
         ("Dangerous", (1, 0, 1)), ("Dependent", (0, 1, 1)), ("Definitive", (1, 1, 1))]
SAL_PARTS = [
    ("Three circles", 1.6, 2.4, "Each circle is one attribute. A stakeholder's place in the diagram depends on which of the three it holds."),
    ("Dormant", 0.8, 2.4, "Power alone. They could affect the venture but have no recognized claim and nothing pressing, for now."),
    ("Discretionary", 0.8, 2.4, "Legitimacy alone. Their interest is welcome but they neither press nor can force anything, like many donors."),
    ("Demanding", 0.8, 2.4, "Urgency alone. They are loud and insistent but lack the power or standing to make their demands stick."),
    ("Dominant", 0.8, 2.4, "Power plus legitimacy: they can act and their claim is accepted, so their voice carries real weight."),
    ("Dangerous", 0.8, 2.4, "Power plus urgency without legitimacy: able and impatient to act, with nothing holding them to proper means."),
    ("Dependent", 0.8, 2.4, "Legitimacy plus urgency without power: they rely on others with power to carry their claim for them."),
    ("Definitive", 0.8, 3.6, "All three attributes at once. These stakeholders have the strongest claim on the venture's attention."),
]
SAL_JS = r"""
  var T = @T;
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, navy = '#003366';
    var R = nar ? 88 : 120, d = nar ? 86 : 112, cx = nar ? L.W / 2 : 240, cy = nar ? 150 : 168;
    var C = [{ x: cx - d / 2, y: cy - d * .29, n: 'Power', col: '#d32f2f', lx: -1 }, { x: cx + d / 2, y: cy - d * .29, n: 'Legitimacy', col: '#4f8f3a', lx: 1 }, { x: cx, y: cy + d * .58, n: 'Urgency', col: '#a88400', lx: 0 }];
    function region(m) {   // clip to the region holding exactly the attributes in m
      for (var j = 0; j < 3; j++) { var p = new Path2D(); if (!m[j]) p.rect(-10, -10, L.W + 20, L.H + 20); p.arc(C[j].x, C[j].y, R, 0, Math.PI * 2); ctx.clip(p, m[j] ? 'nonzero' : 'evenodd'); } }
    function inside(x, y, m) { for (var j = 0; j < 3; j++) { var dd = Math.hypot(x - C[j].x, y - C[j].y) < R; if (dd !== !!m[j]) return false; } return true; }
    // each name goes where its whole box sits inside its region farthest from every circle's line
    function lsz(i) { return nar ? (i === 6 ? 10.5 : 11.5) : (i === 6 ? 12.5 : 14); }
    if (!FIG.cent || FIG.nar !== nar) { FIG.nar = nar; FIG.cent = T.map(function (t, i) { var best = null, bv = -1;
      ctx.save(); ctx.font = '800 ' + lsz(i) + 'px ' + FONT; var hw = ctx.measureText(t[0]).width / 2 + 2, hh = lsz(i) * .5 + 2; ctx.restore();
      for (var x = cx - 2 * R; x <= cx + 2 * R; x += 2) for (var y = cy - 2 * R; y <= cy + 2 * R; y += 2) { if (!inside(x, y, t[1])) continue;
        var v = 1e9, ok = true;
        for (var q = 0; q < 12 && ok; q++) { var px = x + hw * [-1, -.5, 0, .5, 1, 1, 1, .5, 0, -.5, -1, -1][q], py = y + hh * [-1, -1, -1, -1, -1, 0, 1, 1, 1, 1, 1, 0][q];
          if (!inside(px, py, t[1])) { ok = false; break; }
          for (var j = 0; j < 3; j++) v = Math.min(v, Math.abs(Math.hypot(px - C[j].x, py - C[j].y) - R)); }
        if (!ok) continue;
        if (v > bv) { bv = v; best = [x, y]; } }
      if (!best) {   // a sliver too thin for the name: its centre, on a white pill painted over the lines
        for (var x = cx - 2 * R; x <= cx + 2 * R; x += 2) for (var y = cy - 2 * R; y <= cy + 2 * R; y += 2) { if (!inside(x, y, t[1])) continue;
          var v = 1e9; for (var j = 0; j < 3; j++) v = Math.min(v, Math.abs(Math.hypot(x - C[j].x, y - C[j].y) - R)); if (v > bv) { bv = v; best = [x, y, 1]; } } }
      return best; }); }
    var cur = k - 1;
    // fills: every region revealed so far, the current one strongest
    for (var i = 0; i < 7; i++) { var a = S(i + 1); if (a <= 0) continue;
      var em = L.E(i + 1);
      ctx.save(); region(T[i][1]); ctx.globalAlpha = .38 * seg(a, 0, .6); ctx.fillStyle = '#9cc3ea'; ctx.fillRect(0, 0, L.W, L.H);
      if (em > 0) { ctx.globalAlpha = .9 * em; ctx.fillStyle = '#f2a900'; ctx.fillRect(0, 0, L.W, L.H); } ctx.restore(); }
    // the circles
    for (var j = 0; j < 3; j++) { var a = seg(S(0), j * .25, j * .25 + .45); if (a <= 0) continue;
      ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = C[j].col; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(C[j].x, C[j].y, R * (.85 + .15 * a), 0, Math.PI * 2); ctx.stroke(); ctx.restore();
      var lx = nar && C[j].lx ? C[j].x + C[j].lx * R * .45 : C[j].x + (C[j].lx || -1) * R * (C[j].lx ? .74 : .86), ly = !C[j].lx ? C[j].y + R * .86 : nar ? C[j].y - R - 16 : C[j].y - R * .8;
      text(ctx, C[j].n, lx, ly, { size: nar ? 14 : 17, weight: 900, align: nar && C[j].lx ? 'center' : C[j].lx > 0 ? 'left' : 'right', color: C[j].col, a: a }); }
    // names in their regions
    for (var i = 0; i < 7; i++) { var a = S(i + 1); if (a <= 0) continue; var p = FIG.cent[i];
      if (p[2]) { ctx.save(); ctx.font = '800 ' + lsz(i) + 'px ' + FONT; var pw = ctx.measureText(T[i][0]).width + 10; ctx.globalAlpha *= seg(a, 0, .3);
        ctx.fillStyle = '#fff'; rr(ctx, p[0] - pw / 2, p[1] - lsz(i) * .5 - 4, pw, lsz(i) + 8, 6); ctx.fill(); ctx.restore(); }
      text(ctx, T[i][0], p[0], p[1], { size: lsz(i), weight: 800, align: 'center', color: '#1c2a44', a: seg(a, .3, 1), halo: 'rgba(255,255,255,' + (.85 * (1 - L.E(i + 1))).toFixed(3) + ')' }); }
    // the attribute tally for the type being shown
    for (var ti = 0; ti < 7; ti++) { var al = L.E(ti + 1); if (al <= 0) continue; var t = T[ti], px = nar ? 24 : 520, py = nar ? 334 : 120;   // each type's tally crossfades into the next
      text(ctx, t[0], px, py, { size: nar ? 18 : 24, weight: 900, color: navy, a: al });
      for (var j = 0; j < 3; j++) { var on = t[1][j], by = py + (nar ? 26 : 40) + j * (nar ? 26 : 34), bx = nar ? px + (j * 96) : px;
        if (nar) { by = py + 28; }
        ctx.save(); ctx.globalAlpha *= al; ctx.fillStyle = on ? C[j].col : '#fff'; ctx.strokeStyle = on ? C[j].col : '#c9d6e6'; ctx.lineWidth = 2;
        rr(ctx, bx, by - 12, nar ? 90 : 160, 24, 12); ctx.fill(); ctx.stroke(); ctx.restore();
        text(ctx, (on ? '✓ ' : '– ') + C[j].n, bx + (nar ? 45 : 80), by, { size: nar ? 12 : 14, weight: 800, align: 'center', color: on ? '#fff' : '#9aa6b8', halo: false, a: al }); }
    }
  } };
""".replace("@T", json.dumps(TYPES))

# ---------------------------------------------------------------- 4. opportunity evaluation matrix
# axes as the printed figure has them: NOVELTY_AXIS is "x" (across) or "y" (up)
NOVELTY_AXIS = "y"
QUADS = [("Irrelevant", 0, 0, "low novelty, low value"), ("Improvement", 0, 1, "low novelty, high value"),
         ("Invention", 1, 0, "high novelty, low value"), ("Innovation", 1, 1, "high novelty, high value")]
OPP_PARTS = [
    ("Two questions", 1.2, 2.4, "Rate an idea twice: how new is it, and how valuable and useful is it to the people it is meant for?"),
    ("Irrelevant", 0.9, 2.4, "Neither new nor useful: nothing makes anyone want it, so these ideas fade fast."),
    ("Improvement", 0.9, 2.4, "Not new, but useful: a better version of something customers already want."),
    ("Invention", 0.9, 2.4, "New, but of little use: a clever creation that too few people want to pay for."),
    ("Innovation", 1.0, 3.6, "New and valuable at once: the corner worth aiming for, and the strongest starting point for an opportunity."),
]
OPP_JS = r"""
  var Q = @Q, NX = @NX;
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, navy = '#003366', red = '#c62828';
    var x0 = nar ? 50 : 150, x1 = L.W - (nar ? 12 : 150), y0 = nar ? 16 : 18, y1 = L.H - (nar ? 54 : 58), mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
    var s0 = S(0);
    ctx.save(); ctx.strokeStyle = '#c9d6e6'; ctx.lineWidth = 1.5; ctx.globalAlpha = seg(s0, .2, .8);
    ctx.strokeRect(x0, y0, x1 - x0, y1 - y0); ctx.beginPath(); ctx.moveTo(mx, y0); ctx.lineTo(mx, y1); ctx.moveTo(x0, my); ctx.lineTo(x1, my); ctx.stroke(); ctx.restore();
    arrow(ctx, x0, y1, lerp(x0, x1 + 8, seg(s0, 0, .6)), y1, { color: navy, w: 2.6, head: 11 });
    arrow(ctx, x0, y1, x0, lerp(y1, y0 - 8, seg(s0, 0, .6)), { color: navy, w: 2.6, head: 11 });
    var xt = NX ? 'Degree of Novelty' : 'Degree of Value and Usefulness', yt = NX ? 'Degree of Value\nand Usefulness' : 'Degree of\nNovelty';
    text(ctx, xt + '  →', mx, y1 + (nar ? 32 : 36), { size: nar ? 13 : 15, weight: 800, align: 'center', color: navy, a: seg(s0, .5, 1) });
    text(ctx, 'Low', x0 + 4, y1 + 14, { size: 12, weight: 700, color: '#5b6474', a: seg(s0, .5, 1) });
    text(ctx, 'High', x1, y1 + 14, { size: 12, weight: 700, align: 'right', color: '#5b6474', a: seg(s0, .5, 1) });
    if (!nar) { text(ctx, yt + '\n↑', x0 - 16, my, { size: 15, weight: 800, align: 'right', color: navy, a: seg(s0, .5, 1) });
      text(ctx, 'High', x0 - 10, y0 + 8, { size: 12, weight: 700, align: 'right', color: '#5b6474', a: seg(s0, .5, 1) });
      text(ctx, 'Low', x0 - 10, y1 - 8, { size: 12, weight: 700, align: 'right', color: '#5b6474', a: seg(s0, .5, 1) }); }
    else { ctx.save(); ctx.translate(16, my); ctx.rotate(-Math.PI / 2); text(ctx, yt.replace('\n', ' ') + '  →', 0, 0, { size: 12.5, weight: 800, align: 'center', color: navy, a: seg(s0, .5, 1) }); ctx.restore();
      text(ctx, 'High', x0 - 6, y0 + 8, { size: 11, weight: 700, align: 'right', color: '#5b6474', a: seg(s0, .5, 1) });
      text(ctx, 'Low', x0 - 6, y1 - 8, { size: 11, weight: 700, align: 'right', color: '#5b6474', a: seg(s0, .5, 1) }); }
    var fills = ['#e3e7ed', '#cfe2f6', '#cfe2f6', '#003366'];
    for (var i = 0; i < 4; i++) { var a = S(i + 1); if (a <= 0) continue; var q = Q[i];
      var hx = NX ? q[1] : q[2], hy = NX ? q[2] : q[1];   // high on x?, high on y?
      var qx = hx ? mx : x0, qy = hy ? y0 : my, w = (x1 - x0) / 2, h = (y1 - y0) / 2, em = L.E(i + 1);
      ctx.save(); ctx.globalAlpha *= seg(a, 0, .6); ctx.fillStyle = fills[i]; rr(ctx, qx + 3, qy + 3, w - 6, h - 6, 8); ctx.fill();
      if (em > 0) { ctx.globalAlpha *= em; ctx.strokeStyle = i === 3 ? '#f2a900' : red; ctx.lineWidth = 3; ctx.stroke(); } ctx.restore();
      var tc = i === 3 ? '#fff' : navy;
      text(ctx, q[0], qx + w / 2, qy + h / 2 - (nar ? 8 : 10), { size: nar ? 15 : 20, weight: 900, align: 'center', color: tc, halo: false, a: seg(a, .3, 1) });
      text(ctx, q[3], qx + w / 2, qy + h / 2 + (nar ? 12 : 16), { size: nar ? 11 : 13.5, weight: 600, align: 'center', color: i === 3 ? '#cfe2f6' : '#33415c', halo: false, a: seg(a, .4, 1) });
    }
  } };
""".replace("@Q", json.dumps(QUADS)).replace("@NX", "true" if NOVELTY_AXIS == "x" else "false")

# ---------------------------------------------------------------- 2. value creation matrix
# The cells as the printed matrix words them: columns are the level (personal, societal), rows the type (economic, social).
VALUE = [("Personal\nwealth", 0, 0), ("Job creation,\nEconomic\ngrowth", 1, 0), ("Meaning,\nHappiness,\nChallenge", 0, 1),
         ("Environmental\nbenefits,\nImproved\nquality of life", 1, 1)]
VAL_PARTS = [
    ("Two ways to cut it", 1.2, 2.4, "Value is sorted twice: by who gains (one person or the wider society) and by its kind (money or well-being)."),
    ("Personal, economic", 0.9, 2.4, "The most familiar payoff: the founder's own financial reward."),
    ("Societal, economic", 0.9, 2.4, "The same venture's money spreads outward as jobs and a larger economy."),
    ("Personal, social", 0.9, 2.4, "Gains that are not counted in dollars: purpose, satisfaction and the stretch of a hard problem."),
    ("Societal, social", 1.0, 3.4, "The widest reach: a healthier environment and better lives for people who never deal with the venture directly."),
]
VAL_JS = r"""
  var V = @V;
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, navy = '#003366', red = '#c62828';
    var x0 = nar ? 58 : 190, x1 = L.W - (nar ? 8 : 150), y0 = nar ? 74 : 92, y1 = L.H - (nar ? 10 : 14), mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
    var s0 = seg(S(0), 0, 1), fills = ['#d4e6e1', '#ecebdf', '#d6e3ee', '#e6eef8'];
    text(ctx, 'Levels of Value Creation', (x0 + x1) / 2, nar ? 14 : 20, { size: nar ? 14 : 19, weight: 900, align: 'center', color: navy, a: seg(s0, 0, .5) });
    text(ctx, 'Personal', (x0 + mx) / 2, y0 - (nar ? 20 : 26), { size: nar ? 13 : 17, weight: 700, align: 'center', color: '#33415c', a: seg(s0, .2, .7) });
    text(ctx, 'Societal', (mx + x1) / 2, y0 - (nar ? 20 : 26), { size: nar ? 13 : 17, weight: 700, align: 'center', color: '#33415c', a: seg(s0, .2, .7) });
    ctx.save(); ctx.translate(nar ? 12 : (x0 - 130), my); ctx.rotate(-Math.PI / 2);
    text(ctx, 'Value Creation Types', 0, 0, { size: nar ? 14 : 19, weight: 900, align: 'center', color: navy, a: seg(s0, .3, .8) }); ctx.restore();
    [['Economic', (y0 + my) / 2], ['Social', (my + y1) / 2]].forEach(function (r) {
      ctx.save(); ctx.translate(nar ? 38 : x0 - 24, r[1]); ctx.rotate(-Math.PI / 2);
      text(ctx, r[0], 0, 0, { size: nar ? 13 : 17, weight: 700, align: 'center', color: '#33415c', a: seg(s0, .5, 1) }); ctx.restore(); });
    ctx.save(); ctx.globalAlpha *= seg(s0, .2, .8); ctx.strokeStyle = '#c9d6e6'; ctx.lineWidth = 1.5; rr(ctx, x0, y0, x1 - x0, y1 - y0, 10); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(mx, y0); ctx.lineTo(mx, y1); ctx.moveTo(x0, my); ctx.lineTo(x1, my); ctx.stroke(); ctx.restore();
    var w = (x1 - x0) / 2, h = (y1 - y0) / 2;
    for (var i = 0; i < 4; i++) { var a = S(i + 1); if (a <= 0) continue; var v = V[i], qx = v[1] ? mx : x0, qy = v[2] ? my : y0, em = L.E(i + 1);
      ctx.save(); ctx.globalAlpha *= seg(a, 0, .6); ctx.fillStyle = fills[i]; rr(ctx, qx + 3, qy + 3, w - 6, h - 6, 8); ctx.fill();
      if (em > 0) { ctx.globalAlpha *= em; ctx.strokeStyle = red; ctx.lineWidth = 3; ctx.stroke(); } ctx.restore();
      text(ctx, v[0], qx + w / 2, qy + h / 2, { size: nar ? (i === 3 ? 12 : 13) : 18, weight: 700, align: 'center', color: '#1c2a44', halo: false, a: seg(a, .3, 1) }); }
  } };
""".replace("@V", json.dumps(VALUE))


# mechanical prose fixes (BRIEF2.md 1): a doubled phrase only
FIXES = [("</strong> is the ability to ability to use knowledge in new ways.", "</strong> is the ability to use knowledge in new ways.", 1)]


def build(src, out):
    t = open(src, encoding="utf-8").read()
    imgs = re.findall(r"<img\b[^>]*>", t, re.S)
    assert len(imgs) == 4, len(imgs)

    def img(name):
        hits = [i for i in imgs if name in i]
        assert len(hits) == 1, name
        return hits[0]

    items = [
        ("e30-meth", img("01-Entrepreneurship-Method"), film(
            "p271meth", "The Entrepreneurship Method", METH_PARTS,
            "A ring of six components, clockwise impact, means, idea (entrepreneurial thought) then stakeholders, actions, affordable loss (entrepreneurial action), around a centre reading act, learn, build.",
            img("01-Entrepreneurship-Method"), METH_JS, W=720, H=440, nW=340, nH=390), None),
        ("e30-val", img("02-Value-Creation-Matrix"), film(
            "p271val", "Two Kinds of Value at Two Levels", VAL_PARTS,
            "A two-by-two matrix: levels of value creation (personal, societal) across the top and value creation types (economic, social) down the side, with an example in each cell.",
            img("02-Value-Creation-Matrix"), VAL_JS, W=720, H=420, nW=340, nH=400), None),
        ("e30-sal", img("03-Stakeholder-Salience"), film(
            "p271sal", "The Stakeholder Salience Model", SAL_PARTS,
            "Three overlapping circles, power, legitimacy and urgency, whose seven regions are the dormant, discretionary, demanding, dominant, dangerous, dependent and definitive stakeholders.",
            img("03-Stakeholder-Salience"), SAL_JS, W=720, H=400, nW=340, nH=400), None),
        ("e30-opp", img("04-Opportunity-Evaluation"), film(
            "p271opp", "Sorting Ideas: Novelty and Value", OPP_PARTS,
            "A two-by-two matrix with degree of novelty up the side and degree of value and usefulness across: invention top left, innovation top right, irrelevant bottom left, improvement bottom right.",
            img("04-Opportunity-Evaluation"), OPP_JS, W=720, H=380, nW=340, nH=340), None),
    ]
    apply(src, out, items, FIXES)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
