  // ---------- sucrose hydrolysis: one molecule, one water, one bond ----------
  var WC = '#1565c0', WB = '#6f9fd8';   // the water's own atoms stay blue, so the reader can see where they go
  var GC = [-88, 0], FC = [92, 4], RG = 50, RF = 44, D2R = Math.PI / 180;
  var BG = []; for (var bi = 0; bi < 18; bi++) BG.push({ x: rnd(bi + 3), y: rnd(bi + 11), a: rnd(bi + 23) * 6.28, s: .4 + rnd(bi + 41) });
  function v(c, r, a) { return [c[0] + r * Math.cos(a * D2R), c[1] + r * Math.sin(a * D2R)]; }
  function bond(a, b, ta, tb, col, w, alpha) {          // a line between two atoms, trimmed clear of their letters
    var dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1;
    ctx.save(); ctx.globalAlpha *= alpha == null ? 1 : alpha; ctx.beginPath();
    ctx.moveTo(a[0] + dx / d * ta, a[1] + dy / d * ta); ctx.lineTo(b[0] - dx / d * tb, b[1] - dy / d * tb);
    ctx.lineWidth = w || 2.6; ctx.lineCap = 'round'; ctx.strokeStyle = col || '#33465c'; ctx.stroke(); ctx.restore();
  }
  function atom(t, p, col, size, alpha) {
    ctx.save(); ctx.globalAlpha *= alpha == null ? 1 : alpha; ctx.font = font(size || 16, 800); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.lineWidth = 5; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(246,250,255,.96)'; ctx.strokeText(t, p[0], p[1]);
    ctx.fillStyle = col || '#33465c'; ctx.fillText(t, p[0], p[1]); ctx.restore();
  }
  function water(p, ang, alpha, parts) {                 // O with two H; parts.hb / parts.ha false leaves that H off
    parts = parts || {}; var ha = v(p, 24, ang - 52), hb = v(p, 24, ang + 52);
    if (parts.ha !== false) { bond(p, ha, 9, 7, WB, 2.2, alpha); atom('H', ha, WC, 15, alpha); }
    if (parts.hb !== false) { bond(p, hb, 9, 7, WB, 2.2, alpha); atom('H', hb, WC, 15, alpha); }
    atom('O', p, WC, 17, alpha);
  }
  function scene(g) {
    var nar = g.nar, s = nar ? .84 : 1.22, ox = g.W / 2 + (nar ? -2 : 0), oy = nar ? g.H * .46 : g.H * .47;
    var k = g.k, f = g.f, F = g.F;
    // the water around it: faint molecules drifting in the background
    BG.forEach(function (b, i) { var x = (b.x * g.W + g.clock * 6 * b.s) % g.W, y = b.y * g.H + 6 * Math.sin(g.clock * .6 + b.a);
      ctx.save(); ctx.globalAlpha = .16; ctx.translate(x, y); ctx.rotate(b.a + g.clock * .2 * b.s); ctx.strokeStyle = '#2a78d6'; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(-6, 5); ctx.lineTo(0, 0); ctx.lineTo(6, 5); ctx.stroke(); dot(0, 0, 2.6, '#2a78d6'); ctx.restore(); });
    var cond = k === 4, apart = cond ? 1 - ss(0, .3, f) : F(3), drift = (nar ? 12 : 46) * ss(0, 1, apart);
    var cut = cond ? 1 - ss(.55, .85, f) : ss(.05, .3, F(2));                    // 1 = the O-fructose bond is broken
    var move = cond ? 1 - ss(.3, .65, f) : ss(.3, .95, F(2));                    // 1 = the water's parts are on the sugars
    var leave = cond ? ss(.65, 1, f) : 0;                                         // the new water floating off
    var gx = -drift * (nar ? 1.3 : 1), fx = drift * (nar ? .45 : 1);
    var gc = [GC[0] + gx, GC[1]], fc = [FC[0] + fx, FC[1]];
    ctx.save(); ctx.translate(ox, oy); ctx.scale(s, s);
    var gv = [0, 60, 120, 180, 240, 300].map(function (a) { return v(gc, RG, a); });
    var fv = [270, 342, 54, 126, 198].map(function (a) { return v(fc, RF, a); });   // O, C5, C4, C3, C2
    var ob = [6 + gx, 8];                                                          // the bridging oxygen stays with glucose
    // ring faces in the figure's colours: glucose a magenta hexagon, fructose a green pentagon
    function face(vs, c, r, c0, c1) { var gr = ctx.createRadialGradient(c[0] - r * .2, c[1] - r * .25, 2, c[0], c[1], r * 1.1);
      gr.addColorStop(0, c0); gr.addColorStop(1, c1); ctx.beginPath(); vs.forEach(function (q, j) { if (j) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
      ctx.closePath(); ctx.fillStyle = gr; ctx.fill(); }
    face(gv, gc, RG, '#fdf0f6', '#e8a3c9'); face(fv, fc, RF, '#f4fbee', '#b5dd97');
    // ring bonds
    for (var i = 0; i < 6; i++) bond(gv[i], gv[(i + 1) % 6], i === 4 ? 0 : (i === 5 ? 10 : 0), i === 4 ? 10 : 0);
    for (i = 0; i < 5; i++) bond(fv[i], fv[(i + 1) % 5], i === 0 ? 10 : 0, i === 4 ? 10 : 0);
    atom('O', gv[5], '#c62828'); atom('O', fv[0], '#c62828');
    // glucose: OH on C2, C3, C4, CH2OH on C5
    [[1, 60], [2, 120], [3, 180]].forEach(function (q) { var p = v(gc, RG + 30, q[1]); bond(gv[q[0]], p, 0, 13); atom('OH', p); });
    var c6 = v(gc, RG + 34, 240); bond(gv[4], c6, 0, 14); atom('CH₂OH', [c6[0] - 6, c6[1]]);
    // fructose: CH2OH on C2 and C5, OH on C3 and C4
    var f1 = [fv[4][0] - 12, fv[4][1] - 36]; bond(fv[4], f1, 0, 12); atom('CH₂OH', [f1[0] - 10, f1[1] - 4]);
    var f6 = v(fc, RF + 34, 342); bond(fv[1], f6, 0, 14); atom('CH₂OH', [f6[0] + 14, f6[1]]);
    [[3, 126], [2, 54]].forEach(function (q) { var p = v(fc, RF + 30, q[1]); bond(fv[q[0]], p, 0, 13); atom('OH', p); });
    // the linkage: C1 of glucose to the bridging O, and the O to C2 of fructose (the bond that breaks)
    bond(gv[0], ob, 0, 10);
    if (cut < 1) {
      var fl = k === 2 ? Math.sin(Math.min(1, f / .3) * Math.PI) : 0;
      bond(ob, fv[4], 10, 0, fl > .05 ? '#c62828' : '#33465c', 2.6 + 2 * fl, 1 - cut);
    }
    if (cut > 0 && cut < 1) {                                                        // the break: a red flash at the old bond
      var mid = [(ob[0] + fv[4][0]) / 2, (ob[1] + fv[4][1]) / 2]; glow(mid[0], mid[1], 26, 'rgba(198,40,40,.55)', Math.sin(cut * Math.PI));
    }
    var obGlow = k === 0 ? ss(.35, .7, f) * (.75 + .25 * Math.sin(g.clock * 3)) : 0;
    glow(ob[0], ob[1], 30, 'rgba(42,120,214,.5)', obGlow);
    atom('O', ob, '#c62828', 17);
    // the water: arriving, then split across the bond (H to the bridging O, OH to fructose C2)
    var wIn = k === 1 ? ss(0, .85, f) : F(1), home = [10, 66], wob = (1 - wIn) * Math.sin(g.clock * 2.4) * 6;
    var start = [nar ? 95 : 150, 150], wp = [lerp(start[0], home[0], wIn) + wob, lerp(start[1], home[1], wIn)];
    var haOn = [ob[0] + 4, ob[1] + 24], fOH = [fv[4][0] - 18, fv[4][1] + 30];       // where the two parts end up
    if (!cond && k <= 1) { if (k === 1 || f > .02) water(wp, -90, k === 1 ? ss(0, .2, f) : 0); }
    else if (!cond || leave === 0) {
      var m = ss(0, 1, move), wo = [lerp(home[0], fOH[0], m), lerp(home[1], fOH[1], m)], ha = [lerp(home[0] - 15, haOn[0], m), lerp(home[1] - 19, haOn[1], m)];
      // H on the bridging O
      bond(ob, ha, 10, 7, WB, 2.2, m > .9 ? 1 : .35); atom('H', ha, WC, 15);
      // the OH (water's O and its other H) on fructose
      var hb = [wo[0] + 15, wo[1] + 16]; bond(wo, hb, 9, 7, WB, 2.2); atom('H', hb, WC, 15);
      bond(fv[4], wo, 0, 10, '#33465c', 2.6, ss(.8, 1, m)); atom('O', wo, WC, 17);
    } else {
      var lp = [lerp(home[0], nar ? 70 : 120, leave), lerp(home[1], 150, leave)];
      water(lp, -90 + 40 * leave, 1 - ss(.7, 1, leave));
    }
    ctx.restore();
    function T(p) { return [ox + p[0] * s, oy + p[1] * s]; }
    // names
    var ny = oy + (nar ? 92 : 118), nameA = k <= 2 ? 1 : 1;
    var gl = T([gc[0], 0]), fl2 = T([fc[0], 0]);
    lab('Glucose', gl[0], ny, { size: nar ? 15 : 17, color: '#003366', alpha: nameA });
    lab('Fructose', fl2[0], ny, { size: nar ? 15 : 17, color: '#003366', alpha: nameA });
    var sucA = k <= 2 ? 1 : k === 4 ? ss(.8, 1, f) : 1 - ss(0, .3, f), monoA = k === 3 ? ss(.3, .6, f) : k === 4 ? 1 - ss(0, .25, f) : 0;
    var ry2 = ny + (nar ? 22 : 25);
    if (nar && k === 4) sucA = 0;
    if (sucA > 0) lab('Sucrose (a disaccharide)', g.W / 2, nar ? ny + 44 : ry2, { size: nar ? 13 : 14, color: '#5b6474', weight: 700, alpha: sucA });
    if (monoA > 0) lab('(monosaccharides)', g.W / 2, ry2, { size: nar ? 13 : 14, color: '#5b6474', weight: 700, alpha: monoA });
    if (k === 0 && f > .45) { var lo = T(ob); if (nar) lab('Glycosidic\nlinkage', lo[0] + 2, oy + 104, { size: 13, tx: lo[0] + 2, ty: lo[1] + 11, alpha: ss(.45, .7, f) });
      else lab('Glycosidic\nlinkage', lo[0] + 70, oy - 140, { size: 14, tx: lo[0] + 2, ty: lo[1] - 12, alpha: ss(.45, .7, f) }); }
    if (k === 1 && f > .3) { var wl = T(wp); lab(nar ? 'H₂O' : 'Water (H₂O)', wl[0] + 2, oy + (nar ? 92 : 118), { size: nar ? 14 : 15, color: WC, alpha: ss(.3, .6, f) }); }
    // banner and equation
    var hyd = k < 4, bt = hyd ? 'HYDROLYSIS' : 'CONDENSATION', bc = hyd ? '#c62828' : '#003366';
    lab(bt, 16, 22, { size: 15, weight: 900, align: 'left', color: bc, halo: false });
    var eqA = hyd ? (k === 3 ? ss(.4, .8, f) : 0) : ss(.75, 1, f);
    if (eqA > 0) {
      var eq = hyd ? 'Sucrose + H₂O  →  Glucose + Fructose' : 'Glucose + Fructose  →  Sucrose + H₂O';
      lab(eq, g.W / 2, g.H - (nar ? 26 : 24), { size: nar ? 14 : 16, color: '#003366', alpha: eqA, box: '#e6f2ff', boxLine: '#c5d7ec' });
      var en = hyd ? 'energy released (exergonic)' : 'energy needed (endergonic)';
      if (!nar) lab(en, g.W - 16, 22, { size: 13, align: 'right', color: hyd ? '#a0521b' : '#5b6474', alpha: eqA, halo: false });
      else lab(en, g.W - 12, 22, { size: 12, align: 'right', color: hyd ? '#a0521b' : '#5b6474', alpha: eqA, halo: false });
    }
  }
