"""PSY2012 Spring '27 primer (Full): the Milgram setup as an animated scene (2026-12-10).

Replaces the page's one image (PSY2012-252b-Overview-01-MilgramSetup.png, "Milgram experiment setup showing
experimenter, teacher, and learner positions") and follows the page's own account of the study, in order:
the roles (the participant is the teacher; the learner sits in the next room, wired to a shock generator at the
teacher's desk); a wrong answer; the experimenter's instruction and a shock; shocks of increasing intensity while
the learner screams and objects; the reveal that the learner is a confederate and no shock is delivered; and the
many teachers who went on to the last switch, 450 volts, though the experimenter had no real authority.
The only number drawn is the page's 450 volts; the generator's other switches carry no values.

    python scripts/primers271/psy2012.py SRC_FULL.html OUT_FULL.html
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apk_common import film, apply

PARTS = [
    ("The setup", 1.6, 4.0, "Each real participant was cast as the teacher. The learner sat in the next room, wired to a shock generator on the teacher's desk."),
    ("A wrong answer", 1.2, 3.0, "The teacher tested the learner. Each wrong answer was the signal for a punishment."),
    ("The order", 1.8, 3.6, "The experimenter told the teacher to give a shock, and each new mistake meant the next switch up: a stronger shock every time."),
    ("Rising shocks", 3.0, 3.8, "As the level climbed, the learner screamed and protested, yet the experimenter kept instructing the teacher to continue."),
    ("The deception", 1.4, 4.0, "The learner was an actor working with the researchers, and the wire carried nothing. Only the teacher believed the shocks were real."),
    ("450 volts", 1.8, 4.4, "A disturbingly large share of teachers went on to the last switch, 450 volts, obeying someone with no real power over them."),
]

JS = r"""
  var NSW = 15, WALL = 470, FLOOR = 340;
  function levelAt(k, f) {   // switches lit, as a fraction of the row; each new switch comes on over part of its shock
    if (k < 2) return 0; if (k === 2) return seg(f, .4, .62) / NSW;
    if (k === 3) { var c = Math.min(10, seg(f, 0, .92) * 10), w = Math.floor(c); return (1 + (w >= 10 ? 10 : w + seg(c - w, 0, .6))) / NSW; }
    if (k === 4) return 11 / NSW;
    return (11 + 4 * seg(f, 0, .7)) / NSW;
  }
  function pulseAt(k, f) {   // position of a shock pulse along the wire, or -1
    if (k === 2) return f > .45 && f < .95 ? (f - .45) / .5 : -1;
    if (k === 3) { var c = seg(f, 0, .92) * 10, p = c - Math.floor(c); return f < .92 ? p : -1; }
    return -1;
  }
  function joltAt(k, f) {   // how strongly the learner's jolt shows, 0..1, rising as a pulse lands and dying away after
    if (k === 2) return seg(f, .86, .95) * (1 - seg(f, .95, 1));
    if (k === 3) { var c = seg(f, 0, .92) * 10, p = c - Math.floor(c); if (f >= .92) return 1 - seg(f, .92, 1);
      return p > .82 ? seg(p, .82, 1) : c >= 1 ? 1 - seg(p, 0, .3) : 0; }
    return 0;
  }
  function bump(x, a, b) { return x <= a || x >= b ? 0 : Math.sin(Math.PI * (x - a) / (b - a)); }
  var WIRE = [[452, 252], [470, 252], [470, 262], [492, 262], [548, 266], [572, 268]];
  function wirePt(t) { var L = 0, segs = []; for (var i = 1; i < WIRE.length; i++) { var d = Math.hypot(WIRE[i][0] - WIRE[i - 1][0], WIRE[i][1] - WIRE[i - 1][1]); segs.push(d); L += d; }
    var s = t * L; for (i = 0; i < segs.length; i++) { if (s <= segs[i]) { var u = s / segs[i]; return [lerp(WIRE[i][0], WIRE[i + 1][0], u), lerp(WIRE[i][1], WIRE[i + 1][1], u)]; } s -= segs[i]; } return WIRE[WIRE.length - 1]; }
  function limb(ctx, pts, w, col) { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.lineWidth = w + 4; ctx.strokeStyle = '#2a2f3a'; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); ctx.lineWidth = w; ctx.strokeStyle = col; ctx.stroke(); }
  function head(ctx, x, y, hair) { ctx.beginPath(); ctx.arc(x, y, 17, 0, 6.283); ctx.fillStyle = '#f1c7a5'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#2a2f3a'; ctx.stroke();
    ctx.beginPath(); ctx.arc(x, y - 3, 17, Math.PI * 1.05, Math.PI * 1.95); ctx.lineTo(x + 12, y - 9); ctx.quadraticCurveTo(x, y - 14, x - 13, y - 8); ctx.closePath(); ctx.fillStyle = hair; ctx.fill(); }
  function torso(ctx, x, y0, y1, w, col) { rr(ctx, x - w / 2, y0, w, y1 - y0, 12); ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#2a2f3a'; ctx.stroke(); }
  function chair(ctx, x, d) { ctx.save(); ctx.strokeStyle = '#59606e'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x - d * 26, FLOOR - 58); ctx.lineTo(x + d * 30, FLOOR - 58); ctx.moveTo(x - d * 22, FLOOR - 58); ctx.lineTo(x - d * 22, FLOOR);
    ctx.moveTo(x + d * 26, FLOOR - 58); ctx.lineTo(x + d * 26, FLOOR); ctx.moveTo(x - d * 26, FLOOR - 58); ctx.lineTo(x - d * 30, FLOOR - 138); ctx.stroke(); ctx.restore(); }
  function experimenter(ctx, x, a) {
    ctx.save(); ctx.globalAlpha = a;
    limb(ctx, [[x - 9, FLOOR - 66], [x - 11, FLOOR - 2]], 11, '#3a3f4b'); limb(ctx, [[x + 9, FLOOR - 66], [x + 11, FLOOR - 2]], 11, '#3a3f4b');
    rr(ctx, x - 24, FLOOR - 140, 48, 104, 12); ctx.fillStyle = '#f7f9fc'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = '#2a2f3a'; ctx.stroke();   // lab coat
    ctx.beginPath(); ctx.moveTo(x, FLOOR - 138); ctx.lineTo(x, FLOOR - 38); ctx.strokeStyle = '#b8c0cc'; ctx.lineWidth = 1.5; ctx.stroke();
    limb(ctx, [[x - 20, FLOOR - 128], [x - 26, FLOOR - 80]], 10, '#f7f9fc');
    limb(ctx, [[x + 20, FLOOR - 128], [x + 34, FLOOR - 98]], 10, '#f7f9fc');
    rr(ctx, x + 28, FLOOR - 122, 24, 32, 3); ctx.fillStyle = '#b5845a'; ctx.fill(); ctx.strokeStyle = '#2a2f3a'; ctx.lineWidth = 1.5; ctx.stroke();   // clipboard
    ctx.fillStyle = '#fff'; ctx.fillRect(x + 32, FLOOR - 116, 16, 22);
    head(ctx, x, FLOOR - 162, '#6b6f78'); ctx.restore();
  }
  function seated(ctx, x, d, shirt, hair, hand, a) {
    ctx.save(); ctx.globalAlpha = a; chair(ctx, x, d);
    limb(ctx, [[x, FLOOR - 66], [x + d * 40, FLOOR - 66], [x + d * 42, FLOOR - 2]], 12, '#38455c');
    torso(ctx, x - d * 4, FLOOR - 138, FLOOR - 58, 40, shirt);
    limb(ctx, [[x + d * 6, FLOOR - 124], hand], 10, shirt);
    head(ctx, x - d * 2, FLOOR - 160, hair); ctx.restore();
  }
  function bubble(ctx, x, y, w, h, tx, ty, a, jag) {
    ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#fff'; ctx.strokeStyle = jag ? '#c62828' : '#2a2f3a'; ctx.lineWidth = 2.5;
    if (jag) { ctx.beginPath(); var n = 14; for (var i = 0; i <= n; i++) { var an = i / n * 6.283, r = i % 2 ? .78 : 1; var px = x + Math.cos(an) * w / 2 * r, py = y + Math.sin(an) * h / 2 * r; if (!i) ctx.moveTo(px, py); else ctx.lineTo(px, py); } ctx.closePath(); }
    else { rr(ctx, x - w / 2, y - h / 2, w, h, 12); }
    ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x + (tx - x) * .15 - 7, y + h / 2 - 2); ctx.lineTo(tx, ty); ctx.lineTo(x + (tx - x) * .15 + 7, y + h / 2 - 2); ctx.fillStyle = '#fff'; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + (tx - x) * .15 - 7, y + h / 2 - 1); ctx.lineTo(tx, ty); ctx.lineTo(x + (tx - x) * .15 + 7, y + h / 2 - 1); ctx.stroke(); ctx.restore();
  }
  function bolt(ctx, x, y, s, col) { ctx.beginPath(); ctx.moveTo(x + 2 * s, y - 10 * s); ctx.lineTo(x - 5 * s, y + 1 * s); ctx.lineTo(x, y + 1 * s); ctx.lineTo(x - 2 * s, y + 10 * s);
    ctx.lineTo(x + 5 * s, y - 2 * s); ctx.lineTo(x, y - 2 * s); ctx.closePath(); ctx.fillStyle = col; ctx.fill(); }
  var FIG = { draw: function (ctx, S, k, f, L) {
    var n = L.nar, sc = n ? L.W / 720 : 1, dy = n ? 64 : 0, fs = n ? 13 : 15;
    function P(x, y) { return [x * sc, y * sc + dy]; }
    var s0 = S(0), lv = levelAt(k, f), pu = pulseAt(k, f), fake = k >= 4 ? seg(S(4), 0, .5) : 0;
    ctx.save(); ctx.translate(0, dy); ctx.scale(sc, sc);
    // rooms
    var ra = seg(s0, 0, .4);
    ctx.save(); ctx.globalAlpha = ra; ctx.fillStyle = '#eef3f9'; ctx.fillRect(14, 36, WALL - 20, FLOOR - 36); ctx.fillStyle = '#f6f0ea'; ctx.fillRect(WALL + 12, 36, 708 - WALL - 12, FLOOR - 36);
    ctx.fillStyle = '#7d8695'; ctx.fillRect(WALL - 6, 30, 12, FLOOR - 30 + 6); ctx.fillStyle = '#4b5261'; ctx.fillRect(8, FLOOR, 704, 6); ctx.restore();
    // desk and generator
    ctx.save(); ctx.globalAlpha = seg(s0, .2, .6);
    ctx.fillStyle = '#8b6a4f'; ctx.fillRect(318, 270, 142, 8); ctx.fillRect(324, 278, 7, FLOOR - 278); ctx.fillRect(447, 278, 7, FLOOR - 278);
    rr(ctx, 326, 212, 128, 58, 6); ctx.fillStyle = '#3b4250'; ctx.fill();
    ctx.fillStyle = '#20252f'; ctx.fillRect(336, 222, 108, 10);
    var lit = lv * NSW;
    if (lv > 0) { var gr = ctx.createLinearGradient(336, 0, 444, 0); gr.addColorStop(0, '#f2c94c'); gr.addColorStop(.6, '#f2994a'); gr.addColorStop(1, '#d62828'); ctx.fillStyle = gr; ctx.fillRect(336, 222, 108 * lv, 10); }
    for (var i = 0; i < NSW; i++) { var sx = 336 + i * 7.3, on = cl(lit - i, 0, 1); ctx.fillStyle = '#9aa3b2'; ctx.fillRect(sx, 244, 4.5, 12);
      if (on > 0) { ctx.save(); ctx.globalAlpha *= on; ctx.fillStyle = i === NSW - 1 ? '#ff3b3b' : '#f2994a'; ctx.fillRect(sx, 244, 4.5, 12); ctx.restore(); } }
    if (k === 5) { var gl = seg(S(5), .65, 1); ctx.save(); ctx.globalAlpha = gl * .5; ctx.beginPath(); ctx.arc(336 + 14 * 7.3 + 2, 250, 12, 0, 6.283); ctx.fillStyle = '#ff3b3b'; ctx.fill(); ctx.restore(); }
    ctx.restore();
    // wire
    ctx.save(); ctx.globalAlpha = seg(s0, .3, .7); ctx.beginPath(); ctx.moveTo(WIRE[0][0], WIRE[0][1]); WIRE.forEach(function (p) { ctx.lineTo(p[0], p[1]); });
    ctx.lineWidth = 3; var wa = ctx.globalAlpha;
    if (fake < 1) { ctx.globalAlpha = wa * (1 - fake); ctx.strokeStyle = '#2a2f3a'; ctx.stroke(); }
    if (fake > 0) { ctx.globalAlpha = wa * fake; ctx.strokeStyle = 'rgba(120,128,140,.55)'; ctx.setLineDash([6, 6]); ctx.stroke(); }
    ctx.restore();
    if (pu >= 0) { var wp = wirePt(pu), ps = seg(pu, 0, .25) * (1 - seg(pu, .85, 1)); if (ps > 0) { ctx.save(); ctx.translate(wp[0], wp[1]); ctx.scale(ps, ps);
      ctx.beginPath(); ctx.arc(0, 0, 8, 0, 6.283); ctx.fillStyle = 'rgba(255,200,40,.55)'; ctx.fill(); bolt(ctx, 0, 0, .9, '#e0a800'); ctx.restore(); } }
    // people
    var press = 6 * (k === 2 ? bump(f, .28, .6) : k === 3 && pu >= 0 ? bump(pu, 0, .4) : k === 5 ? seg(S(5), 0, .12) * (1 - seg(S(5), .6, .75)) : 0);
    experimenter(ctx, 120, seg(s0, .3, .7));
    seated(ctx, 262, 1, '#1f4e8c', '#5a3d2b', [336 + Math.max(0, lit - 1) * 7.3 + 2, 244 + press - 6], seg(s0, .45, .85));
    seated(ctx, 620, -1, '#2f8f83', '#2b2b2b', [572, 268], seg(s0, .6, 1));
    // the learner's straps and electrode
    ctx.save(); ctx.globalAlpha = seg(s0, .6, 1); ctx.fillStyle = '#6b4b2b'; ctx.fillRect(566, 258, 6, 20); ctx.fillRect(612, 220, 6, 50);
    ctx.beginPath(); ctx.arc(572, 268, 4.5, 0, 6.283); ctx.fillStyle = '#c62828'; ctx.fill(); if (fake > 0) { ctx.globalAlpha *= fake; ctx.fillStyle = '#9aa3b2'; ctx.fill(); } ctx.restore();
    // a jolt on the learner, as the teacher believes it
    var jo = joltAt(k, f); if (jo > 0) { ctx.save(); ctx.globalAlpha = jo; ctx.strokeStyle = '#e0a800'; ctx.lineWidth = 3; for (var j = 0; j < 5; j++) { var an = j * 1.25; ctx.beginPath(); ctx.moveTo(620 + Math.cos(an) * 34, 180 + Math.sin(an) * 34); ctx.lineTo(620 + Math.cos(an) * 46, 180 + Math.sin(an) * 46); ctx.stroke(); } ctx.restore(); }
    // speech
    var b1 = seg(S(1), .1, .5) * (1 - seg(S(2), 0, .25));
    if (b1 > 0) { bubble(ctx, 560, 96, 62, 48, 600, 150, b1); ctx.save(); ctx.globalAlpha = b1; ctx.strokeStyle = '#c62828'; ctx.lineWidth = 5; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(548, 84); ctx.lineTo(572, 108); ctx.moveTo(572, 84); ctx.lineTo(548, 108); ctx.stroke(); ctx.restore(); }
    var b2 = seg(S(2), 0, .3) * (1 - seg(S(4), 0, .25)) + (k === 5 ? seg(S(5), 0, .15) * (1 - seg(S(5), .65, .8)) : 0);
    if (b2 > 0) { bubble(ctx, 190, 86, 62, 48, 140, 150, b2); ctx.save(); ctx.globalAlpha = b2; bolt(ctx, 190, 86, 1.7, '#c62828'); ctx.restore(); }
    var b3 = seg(S(3), .3, .45) * (1 - seg(S(4), 0, .25)) + (k === 5 ? seg(S(5), .2, .5) : 0);
    if (b3 > 0) { bubble(ctx, 600, 92, 86, 58, 616, 146, b3, true);
      text(ctx, '!!!', 600, 93, { size: 26, weight: 900, color: '#c62828', align: 'center', a: b3, halo: false }); }
    if (k >= 4) { var xm = wirePt(.62), xa = seg(S(4), .3, .7);
      ctx.save(); ctx.globalAlpha = xa; ctx.strokeStyle = '#c62828'; ctx.lineWidth = 4; ctx.lineCap = 'round'; ctx.beginPath();
      ctx.moveTo(xm[0] - 9, xm[1] - 9); ctx.lineTo(xm[0] + 9, xm[1] + 9); ctx.moveTo(xm[0] + 9, xm[1] - 9); ctx.lineTo(xm[0] - 9, xm[1] + 9); ctx.stroke(); ctx.restore(); }
    ctx.restore();
    // labels, at reading size whatever the scale
    var la = seg(s0, .5, 1), E = P(120, 0), T = P(262, 0), Lr = P(620, 0), top = n ? 22 : 18;
    if (!n) {
      text(ctx, 'Experimenter', E[0], top + 4, { size: fs, weight: 800, align: 'center', a: la, color: '#0f2a5c' });
      text(ctx, 'Teacher', T[0] + 30, top + 4, { size: fs, weight: 800, align: 'center', a: la, color: '#0f2a5c' });
      text(ctx, '(the real participant)', T[0] + 30, top + 22, { size: 13, weight: 600, align: 'center', a: la, color: '#5b6474' });
      text(ctx, 'Learner', Lr[0], top + 4, { size: fs, weight: 800, align: 'center', a: la * (1 - fake), color: '#0f2a5c' });
      text(ctx, 'Confederate (actor)', Lr[0] - 10, top + 4, { size: fs, weight: 900, align: 'center', a: fake, color: '#c62828' });
    } else {
      text(ctx, 'Experimenter', E[0] - 4, top, { size: fs, weight: 800, align: 'center', a: la, color: '#0f2a5c' });
      text(ctx, 'Teacher', T[0] + 22, top, { size: fs, weight: 800, align: 'center', a: la, color: '#0f2a5c' });
      text(ctx, '(participant)', T[0] + 22, top + 17, { size: 12, weight: 600, align: 'center', a: la, color: '#5b6474' });
      text(ctx, 'Learner', Lr[0], top, { size: fs, weight: 800, align: 'center', a: la * (1 - fake), color: '#0f2a5c' });
      text(ctx, 'Confederate\n(actor)', Lr[0] - 4, top + 8, { size: fs, weight: 900, align: 'center', a: fake, color: '#c62828' });
    }
    if (k >= 1) { var g450 = P(452, 204), rd = seg(S(5), 0, .4), va = seg(S(1), 0, .4);
      if (rd < 1) text(ctx, '450 V', g450[0], g450[1], { size: n ? 12 : 14, weight: 900, align: 'right', color: '#3b4250', a: va * (1 - rd) });
      if (rd > 0) text(ctx, '450 V', g450[0], g450[1], { size: n ? 12 : 14, weight: 900, align: 'right', color: '#c62828', a: rd }); }
    if (k >= 4) { var wm = P(wirePt(.62)[0], wirePt(.62)[1] + 30); text(ctx, n ? 'no\nshock' : 'no shock\ndelivered', n ? P(527, 0)[0] : wm[0], wm[1] + (n ? 6 : 10), { size: n ? 12 : 14, weight: 900, align: 'center', color: '#c62828', a: seg(S(4), .5, .9) }); }
    if (k === 5) { var ea = P(120, FLOOR + 6); text(ctx, n ? 'no real\nauthority' : 'no real authority', ea[0] + (n ? 0 : 10), ea[1] + (n ? 24 : 26), { size: n ? 12 : 14, weight: 900, align: 'center', color: '#c62828', a: seg(S(5), .6, 1) }); }
  } };
"""


def build(src, out):
    t = open(src, encoding="utf-8").read()
    imgs = re.findall(r"<img\b[^>]*>", t, re.S)
    assert len(imgs) == 1 and "MilgramSetup" in imgs[0], imgs
    blk = film("p271mg", "Inside Milgram's Obedience Study", PARTS,
               "The experimenter and the teacher share one room with a shock generator; the learner sits strapped in the next "
               "room. Shocks seem to rise to 450 volts, but the learner is an actor and no current flows.",
               imgs[0], JS, W=720, H=400, nW=380, nH=300)
    apply(src, out, [("psy2012-milgram", imgs[0], blk, None)], FIXES)


# mechanical prose fixes only (Ian, 2026-12-10)
FIXES = [
    ("acetylcholine, monamines, and neuropeptides.", "acetylcholine, monoamines, and neuropeptides.", 1),
    ("to assess the effectiveness of the manipulation Experimenters have to give", "to assess the effectiveness of the manipulation. Experimenters have to give", 1),
]


if __name__ == "__main__":
    build(*sys.argv[1:3])
