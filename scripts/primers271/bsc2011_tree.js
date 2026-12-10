  // ---------- a phylogenetic tree that grows one branch at a time; TREE is set by the builder ----------
  function prog(s, a, b, g) { return g.k > s ? 1 : g.k < s ? 0 : ss(a, b, g.f); }
  function scene(g) {
    var T = g.nar ? TREE.narrow : TREE.wide, lw = g.nar ? 3.4 : 4;
    // the clade the newest trait defines, tinted while that part plays
    (T.zones || []).forEach(function (z) { if (z[4] !== g.k) return; var a = ss(.0, .3, g.f);
      ctx.save(); ctx.globalAlpha = a; rr(z[0], z[1], z[2] - z[0], z[3] - z[1], 12); ctx.fillStyle = 'rgba(198,40,40,.07)'; ctx.fill();
      ctx.setLineDash([5, 5]); ctx.lineWidth = 1.2; ctx.strokeStyle = 'rgba(198,40,40,.35)'; ctx.stroke(); ctx.restore(); });
    ctx.save(); ctx.lineCap = 'round'; ctx.strokeStyle = '#1e2b3c'; ctx.lineWidth = lw;
    T.segs.forEach(function (q) { var p = prog(q[4], q[5], q[6], g); if (p <= 0) return;
      ctx.beginPath(); ctx.moveTo(q[0], q[1]); ctx.lineTo(lerp(q[0], q[2], p), lerp(q[1], q[3], p)); ctx.stroke(); });
    ctx.restore();
    (T.labels || []).forEach(function (l) { var a = prog(l[3], l[4], l[4] + .2, g); if (a > 0) lab(l[0], l[1], l[2], { size: l[5], color: l[6], align: l[7], weight: l[8] || 700, alpha: a }); });
    (T.pills || []).forEach(function (q) { var a = prog(q[3], q[4], q[4] + .2, g); if (a <= 0) return;
      ctx.save(); ctx.font = font(g.nar ? 9.5 : 10.5, 900); var w = ctx.measureText(q[0]).width + (g.nar ? 12 : 16); ctx.restore();
      pill(q[0], q[1] + w / 2, q[2], { fill: q[5], size: g.nar ? 9.5 : 10.5, weight: 900, alpha: a, pad: g.nar ? 12 : 16 }); });
    (T.braces || []).forEach(function (q) { var a = prog(q[4], q[5], q[5] + .2, g); if (a <= 0) return;
      var x = q[0], y0 = q[1], y1 = q[2], ym = (y0 + y1) / 2;
      ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = q[6]; ctx.lineWidth = 2; ctx.lineJoin = 'round'; ctx.beginPath();
      ctx.moveTo(x - 6, y0); ctx.quadraticCurveTo(x, y0, x, y0 + 6); ctx.lineTo(x, ym - 5); ctx.lineTo(x + 6, ym); ctx.lineTo(x, ym + 5);
      ctx.lineTo(x, y1 - 6); ctx.quadraticCurveTo(x, y1, x - 6, y1); ctx.stroke(); ctx.restore();
      lab(q[3], x + 11, ym, { size: 12.5, weight: 900, color: q[6], align: 'left', alpha: a }); });
    T.tips.forEach(function (t) { var a = prog(t[4], t[5], t[5] + .18, g); if (a <= 0) return;
      lab(t[0], t[2] + 6 * (1 - a), t[3], { size: T.tipSize || (g.nar ? 15 : 17), weight: 900, color: '#1e2b3c', align: 'left', alpha: a });
      if (t[1]) lab(t[1], t[2] + 6 * (1 - a), t[3] + (g.nar ? 17 : 19) + (t[1].indexOf('\n') > 0 ? 6 : 0), { size: g.nar ? 11.5 : 12.5, weight: 600, color: '#5b6474', align: 'left', alpha: a }); });
    T.marks.forEach(function (m, i) {
      var a = prog(m[5], m[6], m[6] + .2, g); if (a <= 0) return;
      var newest = m[5] === g.k, pulse = newest ? .5 + .5 * Math.sin(g.clock * 3.2) : 0;
      if (newest) glow(m[0], m[1], 26, 'rgba(198,40,40,.45)', a * (.5 + .5 * pulse));
      ctx.save(); ctx.globalAlpha = a; var h = (g.nar ? 20 : 24) * (.4 + .6 * ss(0, 1, a));
      rr(m[0] - 3, m[1] - h / 2, 6, h, 3); ctx.fillStyle = '#d32f2f'; ctx.fill(); ctx.restore();
      if (g.nar) {                                   // a numbered badge on the tick, and a line in the key below
        ctx.save(); ctx.globalAlpha = a; dot(m[0], m[1] - 20, 8.5, '#d32f2f'); ctx.font = font(11, 900); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(String(m[7]), m[0], m[1] - 19.5); ctx.restore();
        var K = T.key, ky = K[1] + (m[7] - 1) * K[2];
        ctx.save(); ctx.globalAlpha = a; dot(K[0] + 8, ky, 8.5, '#d32f2f'); ctx.font = font(11, 900); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(String(m[7]), K[0] + 8, ky + .5); ctx.restore();
        lab(m[2].replace(/\n/g, ' '), K[0] + 24, ky, { size: 12.5, color: '#b71c1c', align: 'left', alpha: a, weight: newest ? 900 : 700 });
      } else { var o = { size: 13.5, color: '#c62828', alpha: a, weight: newest ? 900 : 800, align: m[8] === 2 ? 'left' : 'center' };
        if (m[8] === 1) { o.tx = m[0]; o.ty = m[1] + 6; o.lc = '#c62828'; }
        lab(m[2], m[3], m[4], o); }
    });
  }
