  var NS = 'http://www.w3.org/2000/svg', ST = __STAGES__, C = __CONST__;
  function q(s) { return root.querySelector(s); }
  function el(n, a, p) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); p.appendChild(e); return e; }
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ss(a, b, x) { var t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function f1(v) { return v.toFixed(1); }
  function set(e, a) { for (var k in a) e.setAttribute(k, typeof a[k] === 'number' ? f1(a[k]) : a[k]); }
  var tube = q('.oc-tube'), TL = tube.getTotalLength();
  var fol = q('.oc-fol'), th = q('.oc-th'), gr = q('.oc-gr'), an = q('.oc-an'), cu = q('.oc-cu');
  var egg = q('.oc-egg'), cor = q('.oc-cor'), clg = q('.oc-clg'), clp = q('.oc-clp'), fx = q('.oc-fx'), cil = q('.oc-cil');
  var tag = q('.oc-tag'), tagl = q('.oc-tagl'), tagd = q('.oc-tagd'), etag = q('.oc-etag'), etl = q('.oc-etl'), etd = q('.oc-etd');
  var flp = q('.oc-fl'), gl = q('.oc-gl'), art = q('.oc-art'), drops = q('.oc-drops'), fll = q('.oc-fll'), fll2 = q('.oc-fll2'), fld = q('.oc-fld'), fldd = q('.oc-fldd');
  var thick = q('.oc-thick'), thin = q('.oc-thin'), m1 = q('.oc-m1'), m2 = q('.oc-m2');
  var say = q('.oc-say'), range = q('input'), btn = q('.oc-play'), i;
  // the oocyte's corona of follicle cells
  for (i = 0; i < 11; i++) { var a0 = i / 11 * 6.283; el('circle', { cx: f1(6.1 * Math.cos(a0)), cy: f1(6.1 * Math.sin(a0)), r: 1.3 }, cor); }
  // direction out of the ovary at the stigma, for the bulge and the burst of follicular fluid
  var ox = C.st[0] - 156, oy = C.st[1] - 140, od = Math.hypot(ox, oy); ox /= od; oy /= od;
  var drops0 = []; for (i = 0; i < 12; i++) { var aa = Math.atan2(oy, ox) + (i / 11 - .5) * 1.9; drops0.push({ dx: Math.cos(aa), dy: Math.sin(aa), v: .6 + .4 * ((i * 7) % 5) / 4, e: el('circle', { r: 1.4 + (i % 3) * .5 }, fx) }); }
  var cils = []; C.tips.forEach(function (p, j) { for (var k = 0; k < 3; k++) cils.push({ x: p[0] + (k - 1) * 2.4, y: p[1] + (k - 1) * 1.6 + 2, j: j, e: el('line', {}, cil) }); });
  // lining: glands as tubes (a wall and a lumen) and coiled spiral arteries
  var glands = []; for (i = 0; i < 7; i++) glands.push([el('path', { stroke: '#d47282', 'stroke-width': 3.2 }, gl), el('path', { stroke: '#fff1f3', 'stroke-width': 1.2 }, gl)]);
  var arts = []; [28.5, 70.5, 133.5].forEach(function (x) { arts.push({ x: x, e: el('path', {}, art) }); });
  var dr = []; for (i = 0; i < 7; i++) dr.push({ x: 16 + i * 20 + (i % 2) * 6, p: i / 7, e: el('ellipse', { rx: 1.8, ry: 2.6 }, drops) });
  var waves = []; for (i = 0; i < 4; i++) waves.push(el('path', {}, thin));
  var u = 0, clock = 0, playing = false, last = null, stage = -1;
  function lining(u) { // functional layer thickness, 0..1, continuous round the loop
    if (u < .1) return .45 - .35 * ss(0, .1, u);
    if (u < .55) return .1 + .9 * ss(.1, .55, u);
    if (u < .92) return 1;
    return 1 - .55 * ss(.92, 1, u);
  }
  function lead(path, dot, x1, y1, x2, y2) { path.setAttribute('d', 'M' + f1(x1) + ' ' + f1(y1) + ' L' + f1(x2) + ' ' + f1(y2)); set(dot, { cx: x2, cy: y2 }); }
  function render() {
    // ---- ovary: one follicle grows from deep in the cortex to the surface, bursts, and leaves a corpus luteum
    var g = ss(0, .45, u), px = C.fs[0] + (C.fe[0] - C.fs[0]) * g, py = C.fs[1] + (C.fe[1] - C.fs[1]) * g, r = 4 + 16 * g;
    var burst = ss(.46, .52, u), ant = ss(.12, .42, u);
    set(th, { cx: px, cy: py, r: r }); set(gr, { cx: px, cy: py, r: r * .86, 'stroke-width': 1 + r * .1 });
    set(an, { cx: px + ox * r * .14, cy: py + oy * r * .14, r: Math.max(.01, r * .62 * ant) });
    var cx = px - ox * r * .46 * ant, cy = py - oy * r * .46 * ant;
    set(cu, { cx: cx, cy: cy, r: r * .34 * ant });
    fol.setAttribute('opacity', (1 - burst).toFixed(2));
    var f = cl((u - .45) / .16, 0, 1);
    drops0.forEach(function (d) { set(d.e, { cx: C.st[0] + d.dx * (4 + 30 * f * d.v), cy: C.st[1] + d.dy * (4 + 30 * f * d.v) - 6 * f * f }); d.e.setAttribute('opacity', ((1 - f) * ss(.455, .47, u)).toFixed(2)); });
    var c = ss(.5, .62, u), reg = ss(.8, .97, u), sc = 13 * (.35 + .65 * c) * (1 - .4 * reg);
    clg.setAttribute('transform', 'translate(' + f1(C.cl[0]) + ' ' + f1(C.cl[1]) + ') scale(' + sc.toFixed(2) + ')');
    clg.setAttribute('opacity', (c * (1 - ss(.96, 1, u))).toFixed(2)); clp.setAttribute('opacity', (.8 * reg).toFixed(2));
    // ---- the oocyte: on its mound in the follicle, out to the fimbriae, then down the tube
    var ex, ey, eo = 1, es = 1;
    if (u < .48) { ex = cx; ey = cy; es = .5 + .5 * g; eo = ss(.01, .06, u); }
    else if (u < .58) { var t = ss(.48, .58, u), m = 1 - t, kx = (C.st[0] + C.mouth[0]) / 2 + 4, ky = Math.min(C.st[1], C.mouth[1]) - 20;
      ex = m * m * C.st[0] + 2 * m * t * kx + t * t * C.mouth[0]; ey = m * m * C.st[1] + 2 * m * t * ky + t * t * C.mouth[1]; }
    else { var s = ss(.58, .92, u), p = tube.getPointAtLength(s * TL * .97); ex = p.x; ey = p.y; eo = 1 - ss(.9, .95, u); }
    egg.setAttribute('transform', 'translate(' + f1(ex) + ' ' + f1(ey) + ') scale(' + es.toFixed(2) + ')');
    egg.setAttribute('opacity', eo.toFixed(2)); cor.setAttribute('opacity', ss(.32, .44, u).toFixed(2));
    // ---- the names that move: the follicle (then the corpus luteum) and the oocyte, each on a leader
    var tx = C.tag[0], ty = C.tag[1], tg = '', ax = px, ay = py - r;
    if (u < .3) tg = 'Follicle'; else if (u < .465) tg = 'Mature follicle';
    else if (u > .56 && u < .97) { tg = 'Corpus luteum'; ax = C.cl[0] - sc * .2; ay = C.cl[1] - sc * .85; }
    tag.textContent = tg; tag.parentNode.setAttribute('opacity', tg ? 1 : 0);
    lead(tagl, tagd, tx, ty + 5, ax, ay);
    var eshow = u > .47 && u < .82, inTube = u >= .58;
    etag.textContent = inTube ? 'Oocyte' : 'Ovulated oocyte';
    if (inTube) { set(etag, { x: ex - 8, y: ey + 30, 'text-anchor': 'end' }); lead(etl, etd, ex - 6, ey + 20, ex - 1.5, ey + 5); }
    else { set(etag, { x: tx + 30, y: ty, 'text-anchor': 'end' }); lead(etl, etd, tx + 14, ty + 5, ex - 2, ey - 4); }
    etag.parentNode.setAttribute('opacity', eshow ? 1 : 0);
    cils.forEach(function (s, j) { var a = Math.sin(clock / 110 + j * .8) * .7 - 2.4; set(s.e, { x1: s.x, y1: s.y, x2: s.x + 3.6 * Math.cos(a), y2: s.y + 3.6 * Math.sin(a) }); });
    // ---- lining: the functional layer, its glands and coiled arteries, a ragged edge and drops while it is shed
    var T = lining(u), h = 6 + 64 * T, y0 = 50, shed = u < .1 ? 1 - ss(.06, .1, u) : ss(.92, .97, u), x;
    var edge = []; for (x = 8; x <= 158; x += 5) edge.push([x, y0 + h + (shed ? Math.sin(x * 1.7) * 3.5 * shed : Math.sin(x / 11) * 1.2)]);
    flp.setAttribute('d', 'M8 ' + y0 + ' H158 ' + edge.slice().reverse().map(function (p) { return 'L' + p[0] + ' ' + p[1].toFixed(1); }).join(' ') + ' Z');
    glands.forEach(function (gp, j) { var gx = 18 + j * 21, dd = 'M' + gx + ' ' + y0; for (var s = 1; s <= 7; s++) dd += ' L' + f1(gx + (s % 2 ? 2.6 : -2.6) * T) + ' ' + f1(y0 + h * .82 * s / 7); gp[0].setAttribute('d', dd); gp[1].setAttribute('d', dd); gp[0].parentNode.setAttribute('opacity', (.35 + .65 * T).toFixed(2)); });
    arts.forEach(function (a, j) { var dd = 'M' + a.x + ' ' + y0, top = h * .9; for (var yy = 1.5; yy <= top; yy += 1.5) dd += ' L' + f1(a.x + 2.6 * (.35 + .65 * T) * Math.sin(yy / 2.2 + j)) + ' ' + f1(y0 + yy); a.e.setAttribute('d', dd); });
    art.setAttribute('opacity', (.2 + .8 * T).toFixed(2));
    dr.forEach(function (o) { var t = (o.p + clock / 1400) % 1; o.e.setAttribute('cx', o.x); o.e.setAttribute('cy', (y0 + h + 2 + t * (146 - y0 - h)).toFixed(1)); o.e.setAttribute('opacity', (shed * (1 - t)).toFixed(2)); });
    var ly = y0 + Math.max(h / 2, 17); fll.setAttribute('y', f1(ly - 1)); fll2.setAttribute('y', f1(ly + 13));
    var fy = Math.min(y0 + h - 3, ly + 2); fld.setAttribute('d', 'M163 ' + f1(ly + 2) + ' L150 ' + f1(fy)); fldd.setAttribute('cy', f1(fy));
    // ---- cervical mucus: a mesh of sticky strands, giving way to a thin watery flow about midway
    var w = ss(.36, .46, u) * (1 - ss(.56, .66, u));
    thick.setAttribute('opacity', (1 - .92 * w).toFixed(2)); thin.setAttribute('opacity', w.toFixed(2));
    waves.forEach(function (wp, j) { var yy = 22 + j * 7, dd = 'M10 ' + yy; for (var xx = 10; xx <= 162; xx += 8) dd += ' L' + xx + ' ' + (yy + Math.sin(xx / 10 + clock / 300 + j) * 1.6).toFixed(1); wp.setAttribute('d', dd); });
    m1.textContent = w > .5 ? 'Watery:' : 'Thick and'; m2.textContent = w > .5 ? 'canal open' : 'sticky';
    var st = 0; ST.forEach(function (x, j) { if (u >= x[0]) st = j; });
    if (st !== stage) { stage = st; say.innerHTML = '<b>' + ST[st][1] + '</b>' + ST[st][2]; }
    range.value = Math.round(u * 1000);
    range.setAttribute('aria-valuetext', ST[st][1]);
  }
