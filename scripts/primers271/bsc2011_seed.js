  // ---------- angiosperm seed formation inside one ovule ----------
  // Local units: the ovule is centred on (0,0), micropyle toward -x. Wide draws it lying down, narrow stands it up.
  var LW = { cx: 330, cy: 184, s: 1, rot: false }, LN = { cx: 180, cy: 200, s: .75, rot: true };
  var LAB = { // key: [wide x, y, align, narrow x, y, align, anchor x, anchor y (local)]
    mega: [330, 34, 'center', 180, 30, 'center', 0, -34],
    integ: [548, 300, 'left', 352, 116, 'right', 130, 77],
    micro: [132, 222, 'right', 8, 352, 'left', -168, 0],
    syn: [214, 34, 'center', 8, 290, 'left', -94, -24],
    egg: [254, 334, 'center', 352, 262, 'right', -70, 6],
    cen: [400, 34, 'center', 352, 186, 'right', 10, -34],
    ant: [556, 150, 'left', 8, 118, 'left', 100, -14],
    tube: [36, 60, 'left', 352, 406, 'right', -250, -100]
  };
  var LV2 = [[-70, -18], [-70, 18], [70, -18], [70, 18]], LV1 = [[-60, 0], [60, 0]];
  // final nuclei: egg, synergid, synergid, polar | antipodal x3, polar
  var FIN = [[-72, 0], [-94, -24], [-94, 24], [-50, 0], [96, -24], [106, 0], [96, 24], [50, 0]];
  function M(L, x, y) { return L.rot ? [L.cx - y * L.s, L.cy - x * L.s] : [L.cx + x * L.s, L.cy + y * L.s]; }
  function E(L, x, y, rx, ry, fill, line, lw, a0, a1) {
    var p = M(L, x, y); ctx.beginPath(); ctx.ellipse(p[0], p[1], rx * L.s, ry * L.s, L.rot ? -Math.PI / 2 : 0, a0 || 0, a1 == null ? 6.2832 : a1);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (line) { ctx.lineWidth = lw || 1.5; ctx.strokeStyle = line; ctx.stroke(); }
  }
  function nuc(L, x, y, r, fill, line, a) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; E(L, x, y, r, r, fill, line, 1.4); ctx.restore(); }
  function scene(g) {
    var L = g.nar ? LN : LW, k = g.k, f = g.f, F = g.F;
    var name = function (key, text, a, col) {
      if (a <= 0) return; var d = LAB[key], q = M(L, d[6], d[7]);
      lab(text, g.nar ? d[3] : d[0], g.nar ? d[4] : d[1], { size: g.nar ? 12 : 13, weight: 800, align: g.nar ? d[5] : d[2], color: col || '#1c2a44', alpha: a, tx: q[0], ty: q[1], lc: '#5b6474' });
    };
    var seed = k >= 5 ? ss(.1, .7, F(5)) : 0;
    // integuments (two layers) leave the micropyle open; at the end they darken into the seed coat
    var coat = 'rgba(141,110,99,' + (.35 + .5 * seed) + ')';
    E(L, 0, 0, 170, 120, '#f6efe3', null); E(L, 0, 0, 170, 120, null, seed > .02 ? '#6d4c41' : '#a1887f', 7 + 5 * seed, Math.PI + .16, 3 * Math.PI - .16);
    E(L, 0, 0, 152, 104, null, seed > .02 ? '#8d6e63' : '#bcaaa4', 6 + 4 * seed, Math.PI + .2, 3 * Math.PI - .2);
    E(L, 0, 0, 140, 94, '#fbf7ee', null);                                    // nucellus
    // the growing cell: the megaspore, then the embryo sac
    var grow = k === 0 ? 0 : k === 1 ? ss(0, 1, f) : 1;
    var rx = lerp(40, 124, grow), ry = lerp(32, 62, grow);
    var endo = seed;
    E(L, 0, 0, rx, ry, endo > 0 ? 'rgba(255,224,130,' + (.25 + .55 * endo) + ')' : '#ffffff', '#558b2f', 2);
    if (endo > 0) { ctx.save(); ctx.globalAlpha = endo; for (var e = 0; e < 26; e++) { var ea = e * 2.4, er = .25 + .65 * rnd(e + 3);
      E(L, Math.cos(ea) * er * 110, Math.sin(ea) * er * 52, 7, 7, null, 'rgba(230,145,0,.55)', 1); } ctx.restore(); }
    // nuclei
    var c1 = F(1);
    var pos = function (i) {
      var p0 = [0, 0], p1 = LV1[i >> 2], p2 = LV2[i >> 1], p3 = FIN[i];
      var a = ss(0, .3, c1), b = ss(.35, .62, c1), c = ss(.68, .95, c1);
      var x = lerp(lerp(lerp(p0[0], p1[0], a), p2[0], b), p3[0], c), y = lerp(lerp(lerp(p0[1], p1[1], a), p2[1], b), p3[1], c);
      if (i === 3 || i === 7) { var m = k >= 2 ? ss(.1, .8, F(2)) : 0; x = lerp(x, i === 3 ? -9 : 9, m); }
      return [x, y];
    };
    var walls = k >= 3 ? ss(.1, .6, F(3)) : 0, fert = k >= 4 ? F(4) : 0;
    var fuseEgg = ss(.62, .78, fert), fuseCen = ss(.78, .94, fert);
    // cell walls around egg, synergids and antipodal cells
    if (walls > 0) {
      ctx.save(); ctx.globalAlpha = walls * (1 - .85 * seed);
      E(L, -72, 0, 19, 17, 'rgba(244,143,177,.18)', '#ad1457', 1.5);
      E(L, -97, -24, 15, 12, 'rgba(129,212,250,.2)', '#0277bd', 1.4); E(L, -97, 24, 15, 12, 'rgba(129,212,250,.2)', '#0277bd', 1.4);
      [[96, -26], [110, 0], [96, 26]].forEach(function (q) { E(L, q[0], q[1], 12, 12, 'rgba(255,183,77,.2)', '#ef6c00', 1.4); });
      ctx.restore();
    }
    var n = k === 0 ? 1 : 8;
    for (var i = 0; i < n; i++) {
      var p = k === 0 ? [0, 0] : pos(i), col = '#6d8f3a', a = 1;
      if (i === 0 && walls > 0) col = '#ad1457';
      if ((i === 1 || i === 2) && walls > 0) col = '#0277bd';
      if (i >= 4 && i <= 6 && walls > 0) col = '#ef6c00';
      if (i === 0 && fuseEgg > 0) col = '#6a1b9a';
      if ((i === 1 || i === 2 || (i >= 4 && i <= 6))) a = 1 - .85 * seed;
      if (i === 0 && seed > 0) a = 1 - seed;
      if ((i === 3 || i === 7) && fuseCen > 0) { if (i === 7) continue; p = [0, 0]; col = '#e65100'; }
      if ((i === 3 || i === 7) && seed > 0) a = 1 - seed * .3;
      var r = (i === 3 && fuseCen > 0) ? 7 + 3 * fuseCen : 6.5;
      nuc(L, p[0], p[1], r, col, '#ffffff', a);
    }
    if (k === 1) { var sp = Math.sin(Math.PI * ss(0, .3, f)) + Math.sin(Math.PI * ss(.35, .62, f)) + Math.sin(Math.PI * ss(.68, .95, f));
      var gq = M(L, 0, 0); glow(gq[0], gq[1], 120 * L.s, 'rgba(85,139,47,.18)', sp); }
    // pollen tube and the two sperm
    if (k >= 4) {
      var tt = ss(0, .35, fert), pts = [], j, P0 = [-250, -100], P1 = [-205, -8], P2 = [-108, 0];
      for (j = 0; j <= 30 * tt; j++) { var u = j / 30; pts.push(M(L, (1 - u) * (1 - u) * P0[0] + 2 * (1 - u) * u * P1[0] + u * u * P2[0], (1 - u) * (1 - u) * P0[1] + 2 * (1 - u) * u * P1[1] + u * u * P2[1])); }
      var tubeA = 1 - ss(.2, .9, seed);
      if (pts.length > 1) { ctx.save(); ctx.globalAlpha = tubeA; ctx.lineCap = 'round'; ctx.strokeStyle = 'rgba(255,193,7,.55)'; ctx.lineWidth = 11 * L.s;
        ctx.beginPath(); pts.forEach(function (q, j2) { if (j2) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }); ctx.stroke();
        ctx.strokeStyle = '#f9a825'; ctx.lineWidth = 1.4; ctx.stroke(); ctx.restore(); }
      var mv = ss(.38, .62, fert), mv2 = ss(.38, .78, fert);
      if (fert > .3 && fuseEgg < 1) { var s1 = M(L, lerp(-112, -72, mv), lerp(-3, 0, mv)); dot(s1[0], s1[1], 4.2, '#c62828'); }
      if (fert > .3 && fuseCen < 1) { var s2 = M(L, lerp(-112, 0, mv2), lerp(3, 0, mv2) + Math.sin(mv2 * Math.PI) * 18); dot(s2[0], s2[1], 4.2, '#c62828'); }
      var ge = M(L, -72, 0), gc = M(L, 0, 0);
      glow(ge[0], ge[1], 30, 'rgba(198,40,40,.4)', Math.sin(Math.PI * ss(.6, .85, fert)) * (k === 4 ? 1 : 0));
      glow(gc[0], gc[1], 30, 'rgba(198,40,40,.4)', Math.sin(Math.PI * ss(.76, 1, fert)) * (k === 4 ? 1 : 0));
    }
    // the embryo grows from the zygote
    if (seed > 0) {
      ctx.save(); ctx.globalAlpha = seed; var b = 1 + seed;
      E(L, -66, 0, 14 * b, 10 * b, '#ce93d8', '#6a1b9a', 1.6); E(L, -52 + 10 * seed, -9 * b, 9 * b, 6 * b, '#ce93d8', '#6a1b9a', 1.4);
      E(L, -52 + 10 * seed, 9 * b, 9 * b, 6 * b, '#ce93d8', '#6a1b9a', 1.4); ctx.restore();
    }
    // names
    var A = function (s, a0, a1) { return k === s ? ss(a0, a1, f) : k > s ? 1 : 0; };
    var until = function (s) { return k < s ? 1 : k === s ? 1 - ss(0, .2, f) : 0; };
    name('mega', 'Megaspore (n)', A(0, .2, .5) * until(1));
    name('integ', 'Two integuments', A(0, .3, .6) * until(5));
    name('integ', g.nar ? 'Seed coat' : 'Seed coat, from the\ntwo integuments', A(5, .5, .8), '#4e342e');
    name('micro', 'Micropyle', A(0, .4, .7) * until(4));
    name('cen', g.nar ? 'Polar\nnuclei' : 'Polar nuclei', A(2, .6, .9) * until(3));
    name('cen', g.nar ? 'Central\ncell' : 'Central cell', A(3, .5, .8) * (k === 4 ? 1 - ss(.75, .9, f) : until(4)));
    name('cen', g.nar ? 'Triploid\nnucleus (3n)' : 'Triploid nucleus (3n)', k === 4 ? ss(.85, 1, f) : k === 5 ? 1 - ss(0, .2, f) : 0, '#e65100');
    name('cen', g.nar ? 'Endosperm\n(3n)' : 'Endosperm (3n)', A(5, .5, .8), '#e65100');
    name('syn', 'Synergids', A(3, .5, .8) * until(4));
    name('egg', 'Egg', A(3, .5, .8) * (k === 4 ? 1 - ss(.6, .72, f) : until(4)), '#ad1457');
    name('egg', 'Zygote (2n)', k === 4 ? ss(.72, .85, f) : k === 5 ? 1 - ss(0, .2, f) : 0, '#6a1b9a');
    name('egg', 'Embryo (2n)', A(5, .5, .8), '#6a1b9a');
    name('ant', g.nar ? 'Antipodal\ncells' : 'Antipodal cells', A(3, .5, .8) * until(4));
    if (k === 4) lab('Pollen tube', g.nar ? LAB.tube[3] : LAB.tube[0], g.nar ? LAB.tube[4] : LAB.tube[1], { size: g.nar ? 12 : 13, weight: 800, align: g.nar ? 'right' : 'left', color: '#c77800', alpha: ss(.1, .3, f) });
    if (k === 1) pill('mitosis', g.nar ? 180 : 330, g.nar ? 380 : 336, { fill: '#558b2f', size: 12, alpha: ss(0, .1, f) * (1 - ss(.95, 1, f)) });
  }
