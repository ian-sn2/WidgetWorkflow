  // ---------- alternation of generations: one trip round the cycle ----------
  var D2 = Math.PI / 180;
  var LAYW = { c: [360, 205], rx: 235, ry: 150, sc: 1,
    lab: { spo: [412, 386, 'left'], spg: [582, 297, 'left'], spr: [570, 104, 'left'], gam: [430, 50, 'left'],
      anth: [140, 92, 'right'], arch: [140, 130, 'right'], zyg: [140, 296, 'right'], emb: [242, 382, 'center'],
      mei: [582, 190, 'right'], fer: [138, 190, 'left'], mit: [[452, 96], [268, 96], [160, 340]] } };
  var LAYN = { c: [180, 212], rx: 146, ry: 170, sc: .8,          // label x here is mirrored at draw time, like the stations
    lab: { spo: [204, 402, 'left'], spg: [280, 309, 'right'], spr: [270, 128, 'right'], gam: [180, 80, 'center'],
      anth: [94, 96, 'left'], arch: [94, 114, 'left'], zyg: [78, 309, 'left'], emb: [120, 336, 'center'],
      mei: [318, 198, 'right'], fer: [42, 198, 'left'], mit: [[290, 38], [70, 38], [42, 394]] } };
  var GREEN = '#2e7d32';
  // mirrored so the cycle runs as in the original figure: meiosis on the left, fertilization on the right
  function P(L, a) { return [L.c[0] - L.rx * Math.cos(a * D2), L.c[1] + L.ry * Math.sin(a * D2)]; }
  function arc(L, a0, a1, t, col) {                   // a red arrow along the cycle, drawn to fraction t
    if (t <= 0) return; var n = 40, pts = [], i; for (i = 0; i <= n * t; i++) pts.push(P(L, lerp(a0, a1, i / n)));
    if (pts.length < 2) return; var a = pts[pts.length - 1], b = pts[pts.length - 2];
    ctx.save(); ctx.lineCap = 'round'; ctx.lineWidth = 2.6; ctx.strokeStyle = col || '#c62828'; ctx.beginPath();
    pts.forEach(function (p, j) { if (j) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.stroke();
    var an = Math.atan2(a[1] - b[1], a[0] - b[0]); ctx.fillStyle = col || '#c62828'; ctx.beginPath(); ctx.moveTo(a[0] + Math.cos(an) * 4, a[1] + Math.sin(an) * 4);
    ctx.lineTo(a[0] - Math.cos(an - .45) * 10, a[1] - Math.sin(an - .45) * 10); ctx.lineTo(a[0] - Math.cos(an + .45) * 10, a[1] - Math.sin(an + .45) * 10); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  function sporophyte(x, y, s, a) {                  // a leafy diploid plant standing on y
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(s, s); ctx.lineCap = 'round';
    ctx.strokeStyle = '#1b5e20'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, 16); ctx.quadraticCurveTo(-3, -8, 0, -30); ctx.stroke();
    [[-1, 6], [1, -4], [-1, -14], [1, -22]].forEach(function (q) { ctx.save(); ctx.translate(0, q[1]); ctx.rotate(q[0] * -.7); ctx.beginPath();
      ctx.ellipse(q[0] * 11, 0, 11, 4.6, 0, 0, 6.2832); ctx.fillStyle = '#43a047'; ctx.fill(); ctx.restore(); });
    ctx.strokeStyle = '#6d4c41'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-10, 17); ctx.lineTo(10, 17); ctx.stroke(); ctx.restore();
  }
  function sporangium(x, y, s, a, burst) {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(s, s);
    ctx.strokeStyle = '#1b5e20'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.moveTo(0, 18); ctx.lineTo(0, 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(0, -6, 8, 11, 0, 0, 6.2832); ctx.fillStyle = '#a1887f'; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = '#6d4c41'; ctx.stroke();
    for (var i = 0; i < 5; i++) dot(-3 + (i % 2) * 5, -12 + i * 3, 1.6, '#c5e1a5'); ctx.restore();
  }
  function spores(x, y, s, a, spread) {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a;
    for (var i = 0; i < 7; i++) { var an = i * 0.9 + .3, r = (6 + 9 * rnd(i + 5)) * (spread == null ? 1 : spread) * s; dot(x + r * Math.cos(an), y + r * Math.sin(an), 3.4 * s, '#9ccc65', '#558b2f', 1); }
    ctx.restore();
  }
  function thallus(x, y, s, a) {                     // a small flat haploid gametophyte
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(s, s); ctx.beginPath();
    ctx.moveTo(0, 12); ctx.bezierCurveTo(-22, 6, -24, -12, -9, -12); ctx.bezierCurveTo(-4, -12, -1, -8, 0, -5); ctx.bezierCurveTo(1, -8, 4, -12, 9, -12);
    ctx.bezierCurveTo(24, -12, 22, 6, 0, 12); ctx.fillStyle = '#aed581'; ctx.fill(); ctx.lineWidth = 1.6; ctx.strokeStyle = '#558b2f'; ctx.stroke();
    ctx.strokeStyle = '#8d6e63'; ctx.lineWidth = 1; for (var i = -1; i <= 1; i++) { ctx.beginPath(); ctx.moveTo(i * 5, 11); ctx.lineTo(i * 6, 17); ctx.stroke(); } ctx.restore();
  }
  function sperm(x, y, s, a, ph) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = '#1565c0'; ctx.lineWidth = 1.3 * s; ctx.beginPath();
    for (var i = 0; i <= 10; i++) { var u = i / 10; ctx.lineTo(x - 12 * s * u, y + 2.2 * s * Math.sin(u * 9 + (ph || 0))); } ctx.stroke(); dot(x, y, 2.6 * s, '#1565c0'); ctx.restore(); }
  function antheridium(x, y, s, a, rel) {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(s, s);
    ctx.beginPath(); ctx.ellipse(0, 0, 8, 14, 0, 0, 6.2832); ctx.fillStyle = '#dcedc8'; ctx.fill(); ctx.lineWidth = 1.8; ctx.strokeStyle = '#558b2f'; ctx.stroke(); ctx.restore();
    for (var i = 0; i < 3; i++) sperm(x + 2 * s, y + (i - 1) * 7 * s, s * .7, a * (1 - (rel || 0)), i);
  }
  function archegonium(x, y, s, a, egg) {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(s, s); ctx.beginPath();
    ctx.moveTo(-3, -18); ctx.lineTo(-3, -6); ctx.bezierCurveTo(-13, -4, -13, 14, 0, 14); ctx.bezierCurveTo(13, 14, 13, -4, 3, -6); ctx.lineTo(3, -18);
    ctx.fillStyle = '#dcedc8'; ctx.fill(); ctx.lineWidth = 1.8; ctx.strokeStyle = '#558b2f'; ctx.stroke();
    if (egg > 0) { ctx.save(); ctx.globalAlpha *= egg; ctx.beginPath(); ctx.arc(0, 5, 5.2, 0, 6.2832); ctx.fillStyle = '#f48fb1'; ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = '#ad1457'; ctx.stroke(); ctx.restore(); }
    ctx.restore();
  }
  function zygote(x, y, s, a) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; dot(x, y, 11 * s, '#ce93d8', '#6a1b9a', 1.8); dot(x, y, 4 * s, '#6a1b9a');
    ctx.restore(); }
  function embryo(x, y, s, a) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.beginPath(); ctx.ellipse(x, y + 4 * s, 20 * s, 12 * s, 0, 0, 6.2832); ctx.fillStyle = '#c5e1a5'; ctx.fill();
    for (var i = 0; i < 6; i++) dot(x + ((i % 3) - 1) * 6 * s, y + (Math.floor(i / 3) - .5) * 6 * s, 3.4 * s, '#ce93d8', '#6a1b9a', .9); ctx.restore(); }
  var FLIP = { left: 'right', right: 'left', center: 'center' }, GW = 720;
  function tag(t, x, y, al, a) { lab(t, GW - x, y, { size: 12.5, weight: 900, align: FLIP[al], color: '#0d1b5e', alpha: a, box: '#fbe39a', boxLine: '#e3c35a' }); }
  function scene(g) {
    GW = g.W; var L = g.nar ? LAYN : LAYW, s = L.sc, k = g.k, f = g.f, F = g.F, c = L.c, B = L.lab;
    // the two halves
    var h0 = ss(0, .5, F(0)), env = k === 6 ? ss(.02, .15, f) : 0;   // env: the closing message takes over the dividing line
    ctx.save(); ctx.globalAlpha = h0;
    ctx.beginPath(); ctx.ellipse(c[0], c[1], L.rx + 22, L.ry + 22, 0, Math.PI, 2 * Math.PI); ctx.closePath(); ctx.fillStyle = 'rgba(66,165,245,.12)'; ctx.fill();
    ctx.beginPath(); ctx.ellipse(c[0], c[1], L.rx + 22, L.ry + 22, 0, 0, Math.PI); ctx.closePath(); ctx.fillStyle = 'rgba(255,152,0,.11)'; ctx.fill();
    ctx.globalAlpha = h0 * (1 - env); ctx.setLineDash([6, 6]); ctx.lineWidth = 1.6; ctx.strokeStyle = '#7b8794'; ctx.beginPath(); ctx.moveTo(c[0] - L.rx - 26, c[1]); ctx.lineTo(c[0] + L.rx + 26, c[1]); ctx.stroke(); ctx.restore();
    lab(g.nar ? 'HAPLOID (n)' : 'HAPLOID (n)', c[0], c[1] - (g.nar ? 40 : 34), { size: g.nar ? 13 : 15, weight: 900, color: '#1565c0', alpha: h0 });
        // dominance at the end: bryophyte balance first, then the later lineages'
    // one message, then the other: never both at once, so neither box's edge crosses the other's words
    var dm = k === 6 ? ss(.15, .3, f) * (1 - ss(.5, .64, f)) : 0, dl = k === 6 ? ss(.66, .8, f) : 0;
    lab('DIPLOID (2n)', c[0], c[1] + (g.nar ? 40 : 34), { size: g.nar ? 13 : 15, weight: 900, color: '#e65100', alpha: h0 * (g.nar ? 1 - env : 1) });
    var by = c[1] + (g.nar ? 40 : 0);
    var gS = s * (1 + .7 * dm - .45 * dl), pS = s * (1 - .4 * dm + .75 * dl);
    // stations
    var spo = P(L, 90), spg = P(L, 35), spr = P(L, -40), gam = P(L, -90), gmt = P(L, -140), zyg = P(L, 145), emb = P(L, 118);
    var glowAt = function (p, on) { if (on > 0) glow(p[0], p[1], 34 * s, 'rgba(255,193,7,.55)', on); };
    glowAt(spo, k === 5 ? ss(.7, 1, f) : k === 6 ? 1 - ss(0, .2, f) : 0); glowAt(gam, k === 2 ? ss(.6, 1, f) : k === 3 ? 1 - ss(0, .2, f) : 0);
    sporophyte(spo[0], spo[1] - 4, pS * (k === 5 ? 1 + .15 * Math.sin(Math.PI * ss(.7, 1, f)) : 1), ss(.2, .6, F(0)));
    thallus(gam[0] - 30 * s, gam[1], gS, ss(.3, .7, F(0))); thallus(gam[0] + 30 * s, gam[1], gS, ss(.3, .7, F(0)));
    sporangium(spg[0], spg[1], s, k >= 1 ? ss(0, .25, F(1)) : 0);
    spores(spr[0], spr[1], s, k >= 1 ? ss(.65, .85, F(1)) : 0, k === 1 ? .4 + .6 * ss(.65, 1, f) : 1);
    var mature = k >= 3 ? ss(.2, .5, F(3)) : 0;
    antheridium(gmt[0] - 13 * s, gmt[1] - 2, s, mature, k >= 4 ? ss(0, .3, F(4)) : 0);
    archegonium(gmt[0] + 13 * s, gmt[1] + 2, s, mature, 1 - (k >= 4 ? ss(.55, .7, F(4)) : 0));   // the egg fades as the zygote forms
    if (k === 3 && f > .6) sperm(gmt[0] - 30 * s, gmt[1] + 18 * s, s, ss(.6, .8, f), g.clock * 8);
    // fertilization: one sperm swims to the egg and they fuse, crossing into the diploid half
    if (k === 4) {
      // the sperm swims on from where the last part left it, and fades into the egg
      var sw = ss(.05, .55, f), sx = lerp(gmt[0] - 30 * s, gmt[0] + 13 * s, sw), sy = lerp(gmt[1] + 18 * s, gmt[1] - 2, sw) + Math.sin(sw * Math.PI) * -16 * s;
      if (f < .6) sperm(sx, sy, s, 1 - ss(.45, .58, f), g.clock * 10);
      var fz = ss(.6, 1, f); var fp = P(L, lerp(-140, -215, fz)); zygote(fp[0], fp[1], s, ss(.55, .7, f));
    }
    if (k >= 5) { var zt = k === 5 ? ss(0, .3, f) : 1; zygote(zyg[0], zyg[1], s, 1 - .6 * ss(.2, .45, F(5))); embryo(emb[0], emb[1], s, k === 5 ? ss(.2, .45, f) : 1); }
    // arrows
    arc(L, 82, 47, F(1) > 0 ? ss(0, .3, F(1)) : 0); arc(L, 25, -30, F(1) > 0 ? ss(.3, .7, F(1)) : 0);
    arc(L, -50, -78, ss(0, .6, F(2))); arc(L, -102, -128, ss(0, .4, F(3)));
    arc(L, -150, -207, ss(.1, .65, F(4)));
    arc(L, 137, 125, ss(0, .25, F(5))); arc(L, 110, 98, ss(.4, .7, F(5)));
    // events on the dividing line, and the station names
    tag('MEIOSIS', B.mei[0], B.mei[1], B.mei[2], (k >= 1 ? ss(.3, .5, F(1)) : 0) * (1 - env));
    tag('FERTILIZATION', B.fer[0], B.fer[1], B.fer[2], (k >= 4 ? ss(.45, .65, F(4)) : 0) * (1 - env));
    if (k === 1) glow(P(L, 0)[0], P(L, 0)[1], 30, 'rgba(198,40,40,.4)', Math.sin(Math.PI * ss(.3, .7, f)));
    if (k === 4) glow(P(L, 180)[0], P(L, 180)[1], 30, 'rgba(198,40,40,.4)', Math.sin(Math.PI * ss(.45, .85, f)));
    var nm = function (t, b, a, col) { lab(t, g.W - b[0], b[1], { size: g.nar ? 12 : 13, weight: 800, align: FLIP[b[2]], color: col || '#1c2a44', alpha: a }); };
    nm('Sporophyte (2n)', B.spo, ss(.4, .8, F(0)), '#e65100'); nm('Gametophytes (n)', B.gam, ss(.5, .9, F(0)), '#1565c0');
    nm('Sporangium', B.spg, k >= 1 ? ss(.1, .3, F(1)) : 0); nm('Spores (n)', B.spr, k >= 1 ? ss(.7, .9, F(1)) : 0);
    nm(g.nar ? 'Antheridium: sperm' : 'Antheridium: sperm', B.anth, mature); nm('Archegonium: egg', B.arch, mature);
    nm('Zygote (2n)', B.zyg, k >= 4 ? ss(.75, .95, F(4)) : 0, '#e65100');
    nm(g.nar ? 'Embryo' : 'Embryo, fed through\nplacental transfer cells', B.emb, k >= 5 ? ss(.3, .5, F(5)) : 0, '#e65100');
    var mi = [ss(.4, .7, F(2)), ss(.2, .5, F(3)), ss(.2, .5, F(5))];
    mi.forEach(function (a, i) { lab('mitosis', g.W - L.lab.mit[i][0], L.lab.mit[i][1], { size: 12, weight: 700, color: '#5b6474', alpha: a }); });
    if (k === 6) {
      var t1 = dm, t2 = dl;
      if (t1 > .05) lab(g.nar ? 'Bryophytes:\ngametophyte dominant' : 'Bryophytes: gametophyte dominant', c[0], by, { size: g.nar ? 11.5 : 14, color: '#33691e', alpha: t1, box: '#f1f8e9', boxLine: '#c5e1a5' });
      if (t2 > .05) lab(g.nar ? 'Later lineages:\nsporophyte dominant' : 'Later lineages: sporophyte dominant', c[0], by, { size: g.nar ? 11.5 : 14, color: '#e65100', alpha: t2, box: '#f3e5f5', boxLine: '#e1bee7' });
    }
  }
