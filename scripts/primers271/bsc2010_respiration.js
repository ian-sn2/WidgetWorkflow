  // ---------- aerobic respiration: glucose through the cytosol and the mitochondrion ----------
  var LW = { mito: [305, 58, 397, 296, 92], kc: [505, 182], kr: 56, g: [150, 180], p1: [150, 120], p2: [150, 240],
    a1: [392, 140], a2: [392, 224], gy: [[100, 322], [205, 322]], kyield: [[628, 128], [628, 176], [628, 224]],
    etc: [428, 488, 548], syn: 604, memY: 342, o2: [562, 306], ox: [[628, 128], [628, 170]],
    fer: { g: [150, 92], p: [150, 180], l: [150, 262] } };
  var LN = { mito: [12, 112, 336, 300, 58], kc: [180, 250], kr: 46, g: [180, 50], p1: [92, 50], p2: [268, 50],
    a1: [92, 174], a2: [268, 174], gy: [[180, 68], [180, 94]], kyield: [[70, 318], [180, 318], [290, 318]],
    etc: [86, 146, 206], syn: 282, memY: 401, o2: [238, 372], ox: [[92, 300], [92, 326]],
    fer: { g: [60, 50], p: [176, 50], l: [296, 50] } };
  var C_ATP = '#e0a100', C_NADH = '#1565c0', C_FAD = '#6a1b9a', C_PYR = '#d9731c', C_GLU = '#4b5d73';
  function mix(a, b, u) { var p = [a, b].map(function (h) { return [1, 3, 5].map(function (i) { return parseInt(h.slice(i, i + 2), 16); }); });
    return 'rgb(' + [0, 1, 2].map(function (i) { return Math.round(lerp(p[0][i], p[1][i], u)); }).join(',') + ')'; }
  function beadsAt(n, c, sp) { var o = []; for (var i = 0; i < n; i++) o.push([c[0] + (i - (n - 1) / 2) * sp, c[1]]); return o; }
  function beads(pts, col, alpha) {
    if (!pts.length) return; ctx.save(); ctx.globalAlpha *= alpha == null ? 1 : alpha;
    ctx.beginPath(); pts.forEach(function (p, i) { if (i) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }); ctx.lineWidth = 3; ctx.strokeStyle = col; ctx.stroke();
    pts.forEach(function (p) { var g2 = ctx.createRadialGradient(p[0] - 2, p[1] - 2, 1, p[0], p[1], 8); g2.addColorStop(0, '#fff'); g2.addColorStop(.35, col); g2.addColorStop(1, col);
      ctx.beginPath(); ctx.arc(p[0], p[1], 7.5, 0, 6.2832); ctx.fillStyle = g2; ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.stroke(); });
    ctx.restore();
  }
  function coA(p, alpha) { ctx.save(); ctx.globalAlpha *= alpha; rr(p[0], p[1] - 9, 34, 18, 6); ctx.fillStyle = '#2e7d32'; ctx.fill();
    ctx.font = font(11, 800); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('CoA', p[0] + 17, p[1] + .5); ctx.restore(); }
  function co2(p, t, rise) { if (t <= 0 || t >= 1) return; var y = p[1] - (rise || 28) * t; ctx.save(); ctx.globalAlpha *= Math.sin(Math.PI * Math.min(1, t * 1.2));
    dot(p[0], y, 7.5, '#9aa5b4'); ctx.font = font(11, 800); ctx.fillStyle = '#4b5563'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('CO₂', p[0] + 10, y); ctx.restore(); }
  function tok(t, p, a, sc) {            // an energy carrier or a yield badge
    if (a <= 0) return; var col = /ATP/.test(t) ? C_ATP : /FAD/.test(t) ? C_FAD : /NAD/.test(t) ? C_NADH : '#003366';
    pill(t, p[0], p[1], { fill: col, color: col === C_ATP ? '#2b1d00' : '#fff', size: 12.5, alpha: a, scale: sc == null ? .6 + .4 * ss(0, 1, a) : sc });
  }
  function mito(L, a, grey) {
    var m = L.mito, x = m[0], y = m[1], w = m[2], h = m[3], r = m[4];
    ctx.save(); ctx.globalAlpha *= a;
    rr(x, y, w, h, r); ctx.fillStyle = '#fde9e1'; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = '#c4573a'; ctx.stroke();       // outer membrane
    rr(x + 11, y + 11, w - 22, h - 22, Math.max(8, r - 11)); ctx.fillStyle = '#fff6ee'; ctx.fill(); ctx.lineWidth = 2.6; ctx.strokeStyle = '#d9785a'; ctx.stroke();  // inner membrane
    var n = L === LW ? [392, 452, 640] : [106, 254], fy = y + 11, fl = L === LW ? 40 : 30;   // cristae from the top edge
    n.forEach(function (cx) { ctx.beginPath(); ctx.moveTo(cx - 7, fy); ctx.lineTo(cx - 7, fy + fl); ctx.arc(cx, fy + fl, 7, Math.PI, 0, true); ctx.lineTo(cx + 7, fy);
      ctx.fillStyle = '#fde9e1'; ctx.fill(); ctx.lineWidth = 2.2; ctx.strokeStyle = '#d9785a'; ctx.stroke(); });
    ctx.fillStyle = '#fff6ee'; ctx.fillRect(x + 13, fy - 1.6, w - 26, 3);   // hide the membrane line across each fold's mouth
    ctx.beginPath(); ctx.moveTo(x + r, fy); ctx.lineTo(x + w - r, fy); ctx.lineWidth = 2.6; ctx.strokeStyle = '#d9785a'; ctx.stroke();
    n.forEach(function (cx) { ctx.fillStyle = '#fde9e1'; ctx.fillRect(cx - 5.8, fy - 1.6, 11.6, 3.2); });
    if (grey) { rr(x - 2, y - 2, w + 4, h + 4, r); ctx.fillStyle = 'rgba(236,239,243,' + (.72 * grey).toFixed(3) + ')'; ctx.fill(); }
    ctx.restore();
  }
  function chainETC(L, a, on) {
    var y = L.memY; ctx.save(); ctx.globalAlpha *= a;
    L.etc.forEach(function (x, i) { var hh = [34, 27, 31][i]; rr(x - 17, y - hh / 2 - 2, 34, hh, 10); ctx.fillStyle = ['#7e57c2', '#5c6bc0', '#26a69a'][i]; ctx.fill(); });
    var sx = L.syn; ctx.fillStyle = '#ef6c00'; rr(sx - 11, y - 12, 22, 22, 6); ctx.fill(); ctx.fillRect(sx - 3.5, y - 32, 7, 22);   // ATP synthase: rotor and stalk
    ctx.beginPath(); ctx.ellipse(sx, y - 40, 17, 12, 0, 0, 6.2832); ctx.fill();
    if (on) {
      for (var j = 0; j < 4; j++) {            // electrons hopping down the chain to oxygen
        var u = (clockE * .45 + j / 4) % 1, xs = [L.etc[0], L.etc[1], L.etc[2], L.o2[0]], seg = Math.min(2, Math.floor(u * 3)), v2 = u * 3 - seg;
        var ex = lerp(xs[seg], xs[seg + 1], v2), ey = (seg === 2 ? lerp(y, L.o2[1], v2) : y) - 16 * Math.sin(Math.PI * v2);
        glow(ex, ey, 9, 'rgba(255,214,0,.9)', on); dot(ex, ey, 3.2, '#ffd600', '#b38f00', 1);
      }
      for (j = 0; j < 6; j++) {                // protons pumped across, then back through the synthase
        var w2 = (clockE * .32 + j / 6) % 1, px, py;
        if (w2 < .5) { px = L.etc[j % 3] + 4; py = lerp(y - 30, y + 20, w2 * 2); } else { px = lerp(L.etc[j % 3] + 4, sx, ss(0, .35, w2 - .5)); py = w2 < .68 ? y + 20 : lerp(y + 20, y - 46, ss(.68, 1, w2)); if (w2 >= .68) px = sx + 4; }
        ctx.save(); ctx.globalAlpha *= on * .9; dot(px, py, 3, '#e53935'); ctx.restore();   // a proton: a dot, so no name crosses the membranes
      }
    }
    ctx.restore();
  }
  var clockE = 0;
  function scene(g) {
    var L = g.nar ? LN : LW, k = g.k, f = g.f, F = g.F; clockE = g.clock;
    var ferm = k === 5 ? ss(0, .35, f) : 0;
    // the cell
    if (g.nar) lab('Cytosol', 352, 100, { size: 13, weight: 900, align: 'right', color: '#5b6474', halo: false });   // clear of the pyruvates' path
    else lab('Cytosol', 16, 22, { size: 14, weight: 900, align: 'left', color: '#5b6474', halo: false });
    mito(L, ss(0, .5, F(0)) * 1, ferm);
    var m = L.mito;
    // every name fades in with its part and out over the start of the next one
    var la = k === 0 ? ss(.4, .8, f) : k === 1 ? 1 - ss(0, .25, f) : 0;
    if (la > 0) {
      if (g.nar) lab('Mitochondrion', m[0] + m[2] / 2, m[1] + 30, { size: 13, color: '#a3402a', alpha: la });
      lab('Matrix', g.nar ? m[0] + 64 : m[0] + 60, g.nar ? m[1] + 64 : m[1] + 140, { size: 13, color: '#5b6474', alpha: la });
      lab('Inner\nmembrane', g.nar ? m[0] + m[2] - 52 : m[0] + m[2] - 66, g.nar ? m[1] + 76 : m[1] + 84, { size: 12.5, color: '#5b6474', alpha: la, tx: g.nar ? m[0] + m[2] - 30 : m[0] + m[2] - 52, ty: m[1] + 11 });
    }
    if (!g.nar) { var mla = k === 0 ? la : (k === 1 ? lerp(1, .75, ss(0, .25, f)) : .75) * (1 - ferm);
      if (mla > 0) lab('Mitochondrion', m[0] + m[2] / 2, m[1] - 12, { size: 14, color: '#a3402a', alpha: mla }); }
    // glycolysis
    var gl = F(1), split = ss(.1, .55, gl);
    if (k <= 1) {
      var g6 = beadsAt(6, L.g, 17), l3 = beadsAt(3, L.p1, 17), r3 = beadsAt(3, L.p2, 17), pts1 = [], pts2 = [];
      for (var i = 0; i < 3; i++) { pts1.push([lerp(g6[i][0], l3[i][0], split), lerp(g6[i][1], l3[i][1], split)]); pts2.push([lerp(g6[i + 3][0], r3[i][0], split), lerp(g6[i + 3][1], r3[i][1], split)]); }
      var bc = mix(C_GLU, C_PYR, ss(.4, .65, split));                      // glucose's grey turns pyruvate's orange as it splits
      if (split < .02) beads(g6, C_GLU, ss(0, .4, F(0))); else { beads(pts1, bc); beads(pts2, bc); }
      var gla = ss(0, .4, F(0)) * (1 - ss(0, .1, gl));                     // gone before the halves move through it
      if (gla > 0) lab('Glucose', L.g[0], L.g[1] + 26, { size: 14, color: C_GLU, alpha: gla });
      if (k === 1 && split > 0 && split < .5) glow(L.g[0], L.g[1], 30, 'rgba(198,40,40,.4)', Math.sin(split * 2 * Math.PI));
    }
    var pya = k === 1 ? ss(.6, .8, gl) : k === 2 ? 1 - ss(0, .15, f) : 0;
    if (pya > 0) { lab('Pyruvate', L.p1[0], L.p1[1] + (g.nar ? -20 : 25), { size: 13, color: '#a3520f', alpha: pya }); lab('Pyruvate', L.p2[0], L.p2[1] + (g.nar ? -20 : 25), { size: 13, color: '#a3520f', alpha: pya }); }
    var gya = k === 1 ? ss(.62, .82, f) : k === 2 ? 1 - .45 * ss(0, .3, f) : k > 2 ? (g.nar ? .55 * (1 - ferm) : .55 + .45 * ferm) : 0;   // dimmed, then bright again without oxygen (on a phone the fermentation row replaces them)
    tok('+2 ATP', L.gy[0], gya, k === 1 ? undefined : 1); tok('+2 NADH', L.gy[1], gya, k === 1 ? undefined : 1);
    var gna = k === 1 ? ss(.62, .82, f) : k === 2 ? 1 - ss(0, .2, f) : 0;
    if (gna > 0 && !g.nar) lab('Glycolysis: net', (L.gy[0][0] + L.gy[1][0]) / 2, L.gy[0][1] - 24, { size: 12.5, color: '#5b6474', alpha: gna });
    // pyruvate oxidation
    if (k === 2 || (k === 3 && f < .5)) {
      var po = k === 2 ? f : 1, mv = ss(0, .5, po), cut = ss(.55, .75, po), enter = k === 3 ? ss(.15, .45, f) : 0;
      [[L.p1, L.a1], [L.p2, L.a2]].forEach(function (pa, j) {
        var c = [lerp(pa[0][0], pa[1][0], mv), lerp(pa[0][1], pa[1][1], mv)], pts = beadsAt(3, c, 17);
        if (cut <= 0) { beads(pts, C_PYR); return; }
        var two = beadsAt(2, [c[0] - 8.5, c[1]], 17), toK = [L.kc[0] + L.kr * Math.cos(Math.PI + (j ? .5 : -.5)), L.kc[1] + L.kr * Math.sin(Math.PI + (j ? .5 : -.5))];
        two = two.map(function (p) { return [lerp(p[0], toK[0] + (p[0] - c[0]) * .4, enter), lerp(p[1], toK[1], enter)]; });
        beads(two, '#3f8f3f', 1 - ss(.8, 1, enter)); coA([two[1][0] + 9, two[1][1]], ss(0, .4, cut) * (1 - ss(0, .2, enter)));
        co2([pts[2][0] + 4, pts[2][1] - 6], k === 2 ? ss(.55, 1, po) : 1, g.nar ? 28 : 10);
      });
      var aca = k === 2 ? ss(.7, .9, f) : 1 - ss(0, .15, f);
      if (aca > 0) { lab('Acetyl-CoA', g.nar ? 180 : L.a1[0] + 6, g.nar ? L.a1[1] : (L.a1[1] + L.a2[1]) / 2 + 13, { size: 12.5, color: '#2e6b2e', alpha: aca }); }
    }
    var pna = k === 2 ? ss(.75, .95, f) : k === 3 ? 1 - ss(.45, .7, f) * .45 : k === 4 ? .55 * (1 - ss(0, .3, f)) : 0;   // full strength while the acetyl groups pass over it
    if (pna > 0) { tok('NADH', [L.a1[0] + (g.nar ? 0 : 0), L.a1[1] + 24], pna, k === 2 ? undefined : 1); tok('NADH', [L.a2[0], L.a2[1] + 24], pna, k === 2 ? undefined : 1); }
    // the citric acid cycle
    var kc = L.kc, kr = L.kr, cy = k >= 3 ? (k === 3 ? ss(0, .3, f) : 1) : 0;
    if (cy > 0) {
      ctx.save(); ctx.globalAlpha *= cy * (1 - .6 * ferm); ctx.beginPath(); ctx.arc(kc[0], kc[1], kr, 0, 6.2832 * cy); ctx.lineWidth = 9; ctx.strokeStyle = 'rgba(46,125,50,.18)'; ctx.stroke();
      ctx.lineWidth = 2.4; ctx.strokeStyle = '#2e7d32'; ctx.stroke();
      var spin = (k === 3 ? f * 2.2 : 2.2) + g.clock * .15;
      for (var q = 0; q < 3; q++) { var an = spin * 6.2832 / 3 + q * 2.094, hx = kc[0] + kr * Math.cos(an), hy = kc[1] + kr * Math.sin(an);
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(an + Math.PI / 2); ctx.beginPath(); ctx.moveTo(7, 0); ctx.lineTo(-5, -6); ctx.lineTo(-5, 6); ctx.closePath(); ctx.fillStyle = '#2e7d32'; ctx.fill(); ctx.restore(); }
      ctx.restore();
      lab(g.nar ? 'Citric acid\ncycle' : 'Citric acid\ncycle', kc[0], kc[1], { size: 13, color: '#2e6b2e', alpha: cy * (1 - .6 * ferm) });
      if (k === 3) { [0, 1].forEach(function (j) { var an2 = -1.2 + j * 1.6, pp = [kc[0] + (kr + 16) * Math.cos(an2), kc[1] + (kr + 16) * Math.sin(an2)]; co2(pp, ss(.35 + j * .12, .85 + j * .12, f), 22); });
        var ba = ss(.4, .48, f) * (1 - ss(.88, .96, f));
        for (var b = 0; b < 2; b++) { var ab = Math.PI + (b ? .5 : -.5) + ss(.4, 1, f) * 4.4; if (ba > 0) { ctx.save(); ctx.globalAlpha *= ba; dot(kc[0] + kr * Math.cos(ab), kc[1] + kr * Math.sin(ab), 7, '#3f8f3f', 'rgba(0,0,0,.25)', 1); ctx.restore(); } } }
      var ky = k === 3 ? [ss(.55, .7, f), ss(.65, .8, f), ss(.75, .9, f)] : k === 4 ? [1, 1 - ss(0, .3, f), 1 - ss(0, .3, f)] : [0, 0, 0];
      tok('+2 ATP', L.kyield[0], k === 4 ? 1 - ss(.05, .3, f) : ky[0], k === 3 ? undefined : 1);
      tok('+6 NADH', L.kyield[1], ky[1], k === 3 ? undefined : 1); tok('+2 FADH₂', L.kyield[2], ky[2], k === 3 ? undefined : 1);
    }
    // oxidative phosphorylation on the inner membrane
    if (k >= 4) {
      chainETC(L, k === 4 ? ss(0, .3, f) : 1 - .55 * ferm, k === 4 ? ss(.25, .45, f) : 1 - ferm);
      var oxA = k === 4 ? ss(.45, .6, f) : 1 - ferm;
      for (var at = 0; at < 3; at++) { var u2 = (g.clock * .5 + at / 3) % 1; if (!g.nar && oxA > 0) tok('ATP', [L.syn + (at - 1) * 12 * u2, L.memY - 60 - 30 * u2], Math.sin(Math.PI * u2) * oxA, .8); }
      var etA = k === 4 ? ss(.4, .6, f) : 1 - ferm;
      if (etA > 0) { lab(g.nar ? 'Electron\ntransport chain' : 'Electron transport chain', g.nar ? 100 : 482, L.memY + (g.nar ? -40 : -54), { size: 12.5, color: '#4527a0', alpha: etA });
        lab('ATP synthase', L.syn + (g.nar ? 6 : 0), L.memY - (g.nar ? 100 : 120), { size: 12.5, color: '#bf5b00', alpha: etA }); }
      if (k === 4) {
        [L.kyield[1], L.kyield[2]].forEach(function (p, j) { var t = ss(.02 + j * .06, .32 + j * .06, f); if (t > 0 && t < 1) tok(j ? 'FADH₂' : 'NADH', [lerp(p[0], L.etc[0] - 4, t), lerp(p[1], L.memY - 26, t)], 1 - ss(.8, 1, t), 1); });
        var o2a = ss(.3, .45, f), wat = ss(.5, .7, f);
        if (o2a * (1 - wat) > 0) lab('O₂', L.o2[0] + (g.nar ? 20 : 14), L.o2[1] - 2, { size: 13, color: '#c62828', alpha: o2a * (1 - wat) });   // oxygen becomes water
        if (o2a * wat > 0) lab('H₂O', L.o2[0] + (g.nar ? 20 : 14), L.o2[1] - 2, { size: 13, color: '#1565c0', alpha: o2a * wat });
        tok('3 ATP per NADH', L.ox[0], ss(.6, .78, f), undefined); tok('2 ATP per FADH₂', L.ox[1], ss(.7, .88, f), undefined);
      } else {
        tok('3 ATP per NADH', L.ox[0], 1 - ferm, 1); tok('2 ATP per FADH₂', L.ox[1], 1 - ferm, 1);
        lab('H₂O', L.o2[0] + (g.nar ? 20 : 14), L.o2[1] - 2, { size: 13, color: '#1565c0', alpha: 1 - ferm });   // no oxygen, no water: it fades away
      }
    }
    // no oxygen: fermentation in the cytosol
    if (k === 5) {
      var fa = ss(.25, .55, f), fl = L.fer;
      lab('No oxygen', m[0] + m[2] / 2, g.nar ? m[1] + 26 : m[1] - 12, { size: 14, color: '#c62828', alpha: ferm });
      var na = ss(.78, .95, f);                // NAD+ goes back to keep glycolysis running
      if (g.nar) {                             // one row across the top: glucose -> pyruvate -> lactate or ethanol
        beads(beadsAt(6, fl.g, 14), C_GLU, fa); lab('Glucose', fl.g[0], fl.g[1] - 20, { size: 12.5, color: C_GLU, alpha: fa });
        arrow(fl.g[0] + 46, fl.g[1], fl.p[0] - 26, fl.p[1], { color: '#003366', t: ss(.35, .55, f), w: 2.2, head: 8 });
        beads(beadsAt(3, fl.p, 14), C_PYR, ss(.45, .6, f)); lab('Pyruvate', fl.p[0], fl.p[1] - 20, { size: 12.5, color: '#a3520f', alpha: ss(.45, .6, f) });
        arrow(fl.p[0] + 26, fl.p[1], fl.l[0] - 42, fl.l[1], { color: '#003366', t: ss(.55, .72, f), w: 2.2, head: 8 });
        lab('Lactate\nor ethanol', fl.l[0], fl.l[1], { size: 12.5, color: '#003366', alpha: ss(.68, .82, f), box: '#e6f2ff', boxLine: '#c5d7ec' });
        arrow(fl.l[0], fl.l[1] + 22, fl.g[0] + 64, fl.g[1] + 10, { color: '#c62828', t: na, bend: -16, w: 2, head: 8 });
        lab('NAD⁺', (fl.g[0] + fl.l[0]) / 2 + 20, fl.l[1] + 40, { size: 12.5, color: '#c62828', alpha: na });
      } else {
      beads(beadsAt(6, fl.g, 15), C_GLU, fa); lab('Glucose', fl.g[0], fl.g[1] - 22, { size: 12.5, color: C_GLU, alpha: fa });
      arrow(fl.g[0], fl.g[1] + 14, fl.p[0], fl.p[1] - 16, { color: '#003366', t: ss(.35, .55, f), w: 2.2, head: 9 });
      lab('glycolysis', fl.g[0] - 14, (fl.g[1] + fl.p[1]) / 2, { size: 12, color: '#003366', align: 'right', alpha: ss(.4, .6, f) });
      beads(beadsAt(3, fl.p, 15), C_PYR, ss(.45, .6, f)); lab('Pyruvate', fl.p[0], fl.p[1] + 22, { size: 12.5, color: '#a3520f', alpha: ss(.45, .6, f) });
      arrow(fl.p[0], fl.p[1] + 34, fl.l[0], fl.l[1] - 16, { color: '#003366', t: ss(.55, .72, f), w: 2.2, head: 9 });
      lab('Lactate\nor ethanol', fl.l[0], fl.l[1] + 6, { size: 13.5, color: '#003366', alpha: ss(.68, .82, f), box: '#e6f2ff', boxLine: '#c5d7ec' });
      arrow(fl.l[0] + 58, fl.l[1] - 6, fl.g[0] + 58, fl.g[1] + 2, { color: '#c62828', t: na, bend: -40, w: 2, head: 8 }); lab('NAD⁺\nrecycled', fl.g[0] + 112, (fl.g[1] + fl.l[1]) / 2 + 8, { size: 12.5, color: '#c62828', alpha: na }); }
    }
  }
