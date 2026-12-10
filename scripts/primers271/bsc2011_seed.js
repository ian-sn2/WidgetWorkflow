  // ---------- angiosperm seed formation inside one ovule, as the original figure draws it ----------
  // Local units: the ovule is centred on (0,0) with its long axis along x and the micropyle toward -x; both layouts
  // stand it upright with the micropyle at the top, the way the figure does, and name the parts in a column on the right.
  var LW = { cx: 250, cy: 192, s: .84 }, LN = { cx: 128, cy: 214, s: .7 };
  var LAB = { // key: [wide x, y, narrow x, y, anchor x, anchor y (local)]
    micro: [430, 26, 236, 72, -166, 0],
    egg: [430, 74, 236, 112, -110, 8],
    syn: [430, 116, 236, 148, -84, 30],
    cen: [430, 186, 236, 214, 12, 40],
    ant: [430, 262, 236, 280, 80, 26],
    integ: [430, 326, 236, 340, 132, 78],
    tube: [90, 40, 14, 40, -212, -70]
  };
  var GRN = '#1fa34a', GRN_D = '#0b5d2a', NUC = '#5a2d0c', YEL = '#ffcb2f', YEL_D = '#b8860b';
  var LV1 = [[-48, 0], [48, 0]], LV2 = [[-70, -22], [-70, 22], [70, -22], [70, 22]];
  var LV3 = [[-108, -10], [-95, -30], [-95, 30], [-108, 10], [108, -10], [95, -30], [95, 30], [108, 10]];
  // aligned: egg, synergid, synergid, polar (micropyle end) | antipodal, antipodal, antipodal, polar
  var FIN = [[-110, 0], [-86, -28], [-86, 28], [-14, -20], [104, 0], [80, -26], [80, 26], [14, 20]];
  function M(L, x, y) { return [L.cx + y * L.s, L.cy + x * L.s]; }
  function E(L, x, y, ra, rc, fill, line, lw) {        // ra along the axis, rc across it
    var p = M(L, x, y); ctx.beginPath(); ctx.ellipse(p[0], p[1], rc * L.s, ra * L.s, 0, 0, 6.2832);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (line) { ctx.lineWidth = lw || 1.5; ctx.strokeStyle = line; ctx.stroke(); }
  }
  function nuc(L, x, y, r, a, col) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; E(L, x, y, r, r, col || NUC, null); ctx.restore(); }
  function integ(L, ra, rc, w, col) {                  // one integument: a thick U open at the micropyle
    var p = M(L, 0, 0); ctx.save(); ctx.lineCap = 'round'; ctx.beginPath();
    ctx.ellipse(p[0], p[1], rc * L.s, ra * L.s, 0, -Math.PI / 2 + .22, 3 * Math.PI / 2 - .22);
    ctx.lineWidth = w * L.s + 2.4; ctx.strokeStyle = '#08381a'; ctx.stroke(); ctx.lineWidth = w * L.s; ctx.strokeStyle = col; ctx.stroke(); ctx.restore();
  }
  function scene(g) {
    var L = g.nar ? LN : LW, k = g.k, f = g.f, F = g.F;
    var name = function (key, text, a, col) {
      if (a <= 0) return; var d = LAB[key], q = M(L, d[4], d[5]);
      lab(text, g.nar ? d[2] : d[0], g.nar ? d[3] : d[1], { size: g.nar ? 12.5 : 14, weight: 800, align: 'left', color: col || '#c62828', alpha: a, tx: q[0], ty: q[1], lc: '#1c2a44' });
    };
    var seed = k >= 5 ? ss(.1, .7, F(5)) : 0;
    // the ovule: two integuments round the nucellus, the micropyle open at the top
    var coat = seed > 0 ? 'rgb(' + Math.round(lerp(31, 141, seed)) + ',' + Math.round(lerp(163, 110, seed)) + ',' + Math.round(lerp(74, 70, seed)) + ')' : GRN;
    integ(L, 170, 122, 15 + 6 * seed, coat); integ(L, 146, 100, 14 + 6 * seed, coat);
    E(L, 6, 0, 128, 82, '#55bd72', '#08381a', 2);
    // the cell: mother cell, then the megaspore, then the growing gametophyte
    var grow = k < 2 ? 0 : k === 2 ? ss(0, .9, f) : 1, sacA = lerp(40, 122, grow), sacC = lerp(26, 62, grow);
    var mei = k === 1 ? f : k > 1 ? 1 : 0;
    var split = ss(0, .3, mei), die = ss(.4, .7, mei), merge = ss(.7, 1, mei);
    if (k <= 1 && split > 0) {
      // meiosis: four nuclei, the survivor toward the micropyle and three small ones below it that degenerate
      var big = [lerp(0, -38, split * (1 - merge)), 0];
      E(L, big[0], 0, lerp(28, 26, split), lerp(26, 22, split) + 6 * merge, YEL, YEL_D, 1.4); nuc(L, big[0], 0, 8, 1);
      [[8, 0], [30, 0], [52, 0]].forEach(function (q, i) {
        var a = split * (1 - die); if (a <= 0) return; ctx.save(); ctx.globalAlpha = a;
        E(L, q[0] * (.3 + .7 * split), 0, 9, 14, YEL, YEL_D, 1.2); nuc(L, q[0] * (.3 + .7 * split), 0, 3.4, 1); ctx.restore();
      });
    } else E(L, 0, 0, k === 0 ? 28 : sacA, k === 0 ? 26 : sacC, seed > 0 ? 'rgba(255,224,130,' + (1 - .2 * seed) + ')' : YEL, YEL_D, 1.6);
    if (seed > 0) { ctx.save(); ctx.globalAlpha = seed; for (var e = 0; e < 22; e++) { var ea = e * 2.4, er = .3 + .6 * rnd(e + 3);
      E(L, Math.cos(ea) * er * 100, Math.sin(ea) * er * 50, 7, 7, null, 'rgba(230,120,0,.6)', 1); } ctx.restore(); }
    if (k === 0) nuc(L, 0, 0, 8, 1);
    // three rounds of mitosis, then the nuclei align
    var c2 = k === 2 ? f : k > 2 ? 1 : 0, al = k === 3 ? ss(.05, .5, f) : k > 3 ? 1 : 0;
    var r1 = ss(.05, .3, c2), r2 = ss(.38, .62, c2), r3 = ss(.7, .95, c2);
    var walls = k === 3 ? ss(.5, .85, f) : k > 3 ? 1 : 0, fert = k === 4 ? f : k > 4 ? 1 : 0;
    var fuseEgg = ss(.62, .78, fert), fuseCen = ss(.78, .94, fert);
    if (walls > 0) {                                     // the cells the aligned nuclei sit in
      ctx.save(); ctx.globalAlpha = walls;
      E(L, 0, 0, 44 * (1 - .15 * seed), 54, 'rgba(255,214,79,' + (1 - seed) + ')', 'rgba(150,100,0,' + (1 - seed) + ')', 1.4);
      ctx.globalAlpha = walls * (1 - .9 * seed);
      [[1, -86, -28], [2, -86, 28]].forEach(function (q) { E(L, q[1], q[2], 15, 15, '#9e9d24', '#33691e', 1.6); });
      [[80, -26], [80, 26], [104, 0]].forEach(function (q) { E(L, q[0], q[1], 15, 15, '#ff8a3d', '#8a3b00', 1.6); });
      ctx.globalAlpha = walls * (1 - seed); E(L, -110, 0, 16, 16, '#ff5a3c', '#8a1f00', 1.6); ctx.restore();
    }
    if (k >= 2) {
      for (var i = 0; i < 8; i++) {
        var p0 = [0, 0], p1 = LV1[i >> 2], p2 = LV2[i >> 1], p3 = LV3[i];
        var x = lerp(lerp(lerp(p0[0], p1[0], r1), p2[0], r2), p3[0], r3), y = lerp(lerp(lerp(p0[1], p1[1], r1), p2[1], r2), p3[1], r3);
        x = lerp(x, FIN[i][0], al); y = lerp(y, FIN[i][1], al);
        var a = 1, r = 7.5, col = NUC;
        if (i === 0 && fuseEgg > 0) col = '#6a1b9a';
        if (i === 0) a = 1 - seed;
        if (i === 1 || i === 2 || (i >= 4 && i <= 6)) a = 1 - .9 * seed;
        if (i === 3 || i === 7) { var fz = fuseCen; x = lerp(x, 0, fz); y = lerp(y, 0, fz); if (fz >= 1 && i === 7) continue; if (fz > 0) { col = '#e65100'; r = 7.5 + 2.5 * fz; } }
        nuc(L, x, y, r, a, col);
      }
      if (k === 2) { var gq = M(L, 0, 0), sp = Math.sin(Math.PI * r1) + Math.sin(Math.PI * r2) + Math.sin(Math.PI * r3); glow(gq[0], gq[1], 90 * L.s, 'rgba(255,255,255,.45)', Math.min(1, sp)); }
    }
    // the pollen tube and its two sperm (double fertilization)
    if (k >= 4) {
      var tt = ss(0, .35, fert), pts = [], j, P0 = [-212, -70], P1 = [-196, -6], P2 = [-124, 0];
      for (j = 0; j <= 30 * tt; j++) { var u = j / 30; pts.push(M(L, (1 - u) * (1 - u) * P0[0] + 2 * (1 - u) * u * P1[0] + u * u * P2[0], (1 - u) * (1 - u) * P0[1] + 2 * (1 - u) * u * P1[1] + u * u * P2[1])); }
      if (pts.length > 1) { ctx.save(); ctx.globalAlpha = 1 - ss(.2, .9, seed); ctx.lineCap = 'round'; ctx.strokeStyle = 'rgba(255,236,179,.95)'; ctx.lineWidth = 11 * L.s;
        ctx.beginPath(); pts.forEach(function (q, j2) { if (j2) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }); ctx.stroke();
        ctx.strokeStyle = '#c77800'; ctx.lineWidth = 1.4; ctx.stroke(); ctx.restore(); }
      var mv = ss(.38, .62, fert), mv2 = ss(.38, .78, fert);
      if (fert > .3 && fuseEgg < 1) { var s1 = M(L, lerp(-126, -110, mv), lerp(-4, 0, mv)); dot(s1[0], s1[1], 4.4, '#c62828', '#fff', 1.2); }
      if (fert > .3 && fuseCen < 1) { var s2 = M(L, lerp(-126, 0, mv2), lerp(4, 0, mv2) + Math.sin(mv2 * Math.PI) * 44); dot(s2[0], s2[1], 4.4, '#c62828', '#fff', 1.2); }
      var ge = M(L, -110, 0), gc = M(L, 0, 0), on = k === 4 ? 1 : 0;
      glow(ge[0], ge[1], 30, 'rgba(198,40,40,.45)', Math.sin(Math.PI * ss(.6, .85, fert)) * on);
      glow(gc[0], gc[1], 30, 'rgba(198,40,40,.45)', Math.sin(Math.PI * ss(.76, 1, fert)) * on);
    }
    if (seed > 0) {                                      // the zygote grows into the embryo
      ctx.save(); ctx.globalAlpha = seed; var b = 1 + seed;
      E(L, -96, 0, 12 * b, 9 * b, '#ce93d8', '#6a1b9a', 1.6); E(L, -84 + 8 * seed, -9 * b, 6 * b, 8 * b, '#ce93d8', '#6a1b9a', 1.4);
      E(L, -84 + 8 * seed, 9 * b, 6 * b, 8 * b, '#ce93d8', '#6a1b9a', 1.4); ctx.restore();
    }
    // names, in the original figure's column and colours
    var A = function (s, a0, a1) { return k === s ? ss(a0, a1, f) : k > s ? 1 : 0; };
    var until = function (s) { return k < s ? 1 : k === s ? 1 - ss(0, .2, f) : 0; };
    name('micro', 'Micropyle', A(0, .2, .5) * until(4), '#0d1b5e');
    name('integ', 'Integuments', A(0, .3, .6) * until(5), '#0d1b5e');
    name('integ', g.nar ? 'Seed coat (from\ntwo integuments)' : 'Seed coat, from the\ntwo integuments', A(5, .5, .8), '#4e342e');
    name('cen', g.nar ? 'Megaspore\nmother cell' : 'Megaspore\nmother cell', k === 0 ? ss(.3, .6, f) : k === 1 ? 1 - ss(0, .2, f) : 0, '#0d1b5e');
    name('cen', g.nar ? 'Megaspore (n);\nthree degenerate' : 'Surviving megaspore (n);\nthree nuclei degenerate', k === 1 ? ss(.45, .65, f) : k === 2 ? 1 - ss(0, .15, f) : 0, '#0d1b5e');
    name('cen', g.nar ? 'Central cell\nwith 2 nuclei' : 'Central cell\nwith 2 nuclei', A(3, .6, .85) * (k === 4 ? 1 - ss(.75, .9, f) : until(4)));
    name('cen', g.nar ? 'Triploid\nnucleus (3n)' : 'Triploid nucleus (3n)', k === 4 ? ss(.85, 1, f) : k === 5 ? 1 - ss(0, .2, f) : 0, '#e65100');
    name('cen', 'Endosperm (3n)', A(5, .5, .8), '#e65100');
    name('syn', 'Synergids', A(3, .6, .85) * until(5));
    name('egg', 'Egg', A(3, .6, .85) * (k === 4 ? 1 - ss(.6, .72, f) : until(4)));
    name('egg', 'Zygote (2n)', k === 4 ? ss(.72, .85, f) : k === 5 ? 1 - ss(0, .2, f) : 0, '#6a1b9a');
    name('egg', 'Embryo (2n)', A(5, .5, .8), '#6a1b9a');
    name('ant', g.nar ? 'Antipodal\ncells' : 'Antipodal cells', A(3, .6, .85) * until(5));
    if (k === 4) lab('Pollen tube', g.nar ? LAB.tube[2] : LAB.tube[0], g.nar ? LAB.tube[3] : LAB.tube[1], { size: g.nar ? 12.5 : 14, weight: 800, align: 'left', color: '#c77800', alpha: ss(.1, .3, f) * (1 - ss(.95, 1, f)) });
    // a running count while the nuclei multiply
    // (each count crossfades into the next, and the pill fades in and out with its part)
    var pa = k === 2 ? ss(0, .1, f) : k === 3 ? 1 - ss(0, .2, f) : 0;
    if (pa > 0) { var u1 = ss(.4, .6, r1), u2 = ss(.4, .6, r2), u3 = ss(.4, .6, r3);
      [[1 - u1, '1 nucleus'], [u1 * (1 - u2), '2 nuclei  ·  mitosis 1 of 3'], [u2 * (1 - u3), '4 nuclei  ·  mitosis 2 of 3'], [u3, '8 nuclei  ·  mitosis 3 of 3']].forEach(function (q) {
        if (q[0] * pa > .01) pill(q[1], g.nar ? 128 : 250, g.nar ? 404 : 364, { fill: '#0d1b5e', size: 12.5, alpha: q[0] * pa }); }); }
  }
