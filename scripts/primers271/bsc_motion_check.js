// Motion and collision check for the BSC2010 / BSC2011 / BUL4310 / GEB3373 primer figures, round 2 (2026-12-10).
//
//   NODE_PATH=$(npm root -g) node scripts/primers271/bsc_motion_check.js PAGE.html OUTDIR id [id ...]
//
// An id is a figure's element id (bh-hyd, bl-agt, gb-hof ...) or sdg:N for the page's Nth sd-graph widget.
// At 1100px and at 390px, for every figure:
//  * collisions, about every 80 ms through every change and at rest:
//      - canvas films (bsc_common.film): CanvasRenderingContext2D is instrumented before the page loads, so every
//        frame's draw calls are known: each fillText's box (measureText, through the transform, inflated 1px)
//        is tested against points every 1.5px along every stroke (inflated by half its width) with alpha > .05.
//        The film is walked through its whole timeline at 80 ms with its test hook (root._snf.jump). A stroke is
//        excused where an opaque fill or the label's own halo was painted over it afterwards, or where it is a
//        two-point leader that ends at that label's edge.
//      - SVG and HTML figures: every visible SVG <text> and every HTML text line lying over a drawing is tested
//        against every visible stroked SVG shape (sampled with getPointAtLength through getScreenCTM) and every
//        thin HTML bar (an arrow shaft), sampled for 1.6 s after every click. A point is excused where
//        elementsFromPoint shows an opaque box painted over the line there, or the label carries a halo.
//  * motion (1100px): a CDP screencast (JPEG at half size, every frame) of all the clicks, written to OUTDIR/<id>/ with
//    meta.json (frame times, click times, figure box), for bsc_motion_pops.py to score; the figure's height
//    after every click; and, for films, a playback scan: the canvas is rendered every 1/60 s of its timeline and
//    any single frame carrying more than half the change of the second around it is reported as a jump.
const { chromium } = require('playwright');
const fs = require('fs');
const [file, out, ...IDS] = process.argv.slice(2);
const sleep = ms => new Promise(r => setTimeout(r, ms));

const INSTRUMENT = () => {
  const P = CanvasRenderingContext2D.prototype, S = new WeakMap();
  const st = c => { let s = S.get(c); if (!s) { s = { path: [], sub: null, raw: null }; S.set(c, s); } return s; };
  const T = (c, x, y) => { const m = c.getTransform(); return [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; };
  const scl = c => { const m = c.getTransform(); return Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)); };
  const ops = c => c.canvas.__ops || (c.canvas.__ops = []);
  const alphaOf = s => { if (typeof s !== 'string') return -1; const m = s.match(/rgba?\(([^)]+)\)/);
    if (m) { const p = m[1].split(/[\s,\/]+/).filter(Boolean); return p.length > 3 ? parseFloat(p[3]) * (p[3].endsWith('%') ? .01 : 1) : 1; }
    if (/^#[0-9a-f]{8}$/i.test(s)) return parseInt(s.slice(7), 16) / 255; if (s === 'transparent') return 0; return 1; };
  const add = (c, x, y, s) => { s = s || st(c); const p = T(c, x, y); if (!s.sub) { s.sub = [p]; s.path.push(s.sub); } else s.sub.push(p); s.raw = [x, y]; };
  const wrap = (name, fn) => { const o = P[name]; P[name] = function () { try { fn.apply(this, arguments); } catch (e) {} return o.apply(this, arguments); }; };
  wrap('beginPath', function () { const s = st(this); s.path = []; s.sub = null; s.raw = null; });
  wrap('moveTo', function (x, y) { const s = st(this); s.sub = [T(this, x, y)]; s.path.push(s.sub); s.raw = [x, y]; });
  wrap('lineTo', function (x, y) { add(this, x, y); });
  wrap('closePath', function () { const s = st(this); if (s.sub && s.sub.length) { s.sub.push(s.sub[0].slice()); } });
  const arcPts = (c, x, y, r, a0, a1, ccw, rx, ry, rot) => {
    let sw = a1 - a0; const TAU = Math.PI * 2;
    if (!ccw) { if (sw >= TAU) sw = TAU; else { while (sw < 0) sw += TAU; } } else { if (-sw >= TAU) sw = -TAU; else { while (sw > 0) sw -= TAU; } }
    rx = rx == null ? r : rx; ry = ry == null ? r : ry; rot = rot || 0;
    const n = Math.max(8, Math.ceil(Math.abs(sw) * Math.max(rx, ry) * scl(c) / 2));
    for (let i = 0; i <= n; i++) { const a = a0 + sw * i / n, cx = Math.cos(a) * rx, cy = Math.sin(a) * ry;
      add(c, x + cx * Math.cos(rot) - cy * Math.sin(rot), y + cx * Math.sin(rot) + cy * Math.cos(rot)); }
  };
  wrap('arc', function (x, y, r, a0, a1, ccw) { arcPts(this, x, y, r, a0, a1, ccw); });
  wrap('ellipse', function (x, y, rx, ry, rot, a0, a1, ccw) { arcPts(this, x, y, 0, a0, a1, ccw, rx, ry, rot); });
  wrap('arcTo', function (x1, y1, x2, y2, r) {
    const s = st(this); if (!s.raw) { add(this, x1, y1); return; }
    const [x0, y0] = s.raw, v1 = [x0 - x1, y0 - y1], v2 = [x2 - x1, y2 - y1], l1 = Math.hypot(...v1), l2 = Math.hypot(...v2);
    if (!l1 || !l2 || !r) { add(this, x1, y1); return; }
    const u1 = [v1[0] / l1, v1[1] / l1], u2 = [v2[0] / l2, v2[1] / l2], th = Math.acos(Math.max(-1, Math.min(1, u1[0] * u2[0] + u1[1] * u2[1])));
    if (th < 1e-3 || Math.abs(th - Math.PI) < 1e-3) { add(this, x1, y1); return; }
    const d = r / Math.tan(th / 2), bis = [u1[0] + u2[0], u1[1] + u2[1]], bl = Math.hypot(...bis), h = r / Math.sin(th / 2);
    const c = [x1 + bis[0] / bl * h, y1 + bis[1] / bl * h], t1 = [x1 + u1[0] * d, y1 + u1[1] * d], t2 = [x1 + u2[0] * d, y1 + u2[1] * d];
    const a0 = Math.atan2(t1[1] - c[1], t1[0] - c[0]), a1 = Math.atan2(t2[1] - c[1], t2[0] - c[0]);
    let sw = a1 - a0; while (sw > Math.PI) sw -= 2 * Math.PI; while (sw < -Math.PI) sw += 2 * Math.PI;
    add(this, t1[0], t1[1]); for (let i = 1; i <= 8; i++) { const a = a0 + sw * i / 8; add(this, c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r); }
    s.raw = t2;
  });
  wrap('bezierCurveTo', function (a, b, c2, d, x, y) { const s = st(this); const [x0, y0] = s.raw || [a, b];
    for (let i = 1; i <= 16; i++) { const t = i / 16, u = 1 - t; add(this, u * u * u * x0 + 3 * u * u * t * a + 3 * u * t * t * c2 + t * t * t * x, u * u * u * y0 + 3 * u * u * t * b + 3 * u * t * t * d + t * t * t * y); } });
  wrap('quadraticCurveTo', function (a, b, x, y) { const s = st(this); const [x0, y0] = s.raw || [a, b];
    for (let i = 1; i <= 12; i++) { const t = i / 12, u = 1 - t; add(this, u * u * x0 + 2 * u * t * a + t * t * x, u * u * y0 + 2 * u * t * b + t * t * y); } });
  wrap('rect', function (x, y, w, h) { const s = st(this); s.sub = [T(this, x, y), T(this, x + w, y), T(this, x + w, y + h), T(this, x, y + h), T(this, x, y)]; s.path.push(s.sub); s.sub = null; s.raw = [x, y]; });
  const copy = s => s.path.filter(q => q.length).map(q => q.map(p => p.slice()));
  wrap('stroke', function () { if (arguments.length) return; const s = st(this);
    ops(this).push({ k: 'S', polys: copy(s), lw: this.lineWidth * scl(this), a: this.globalAlpha * Math.max(0, alphaOf(this.strokeStyle)) || (alphaOf(this.strokeStyle) < 0 ? this.globalAlpha : 0),
      col: typeof this.strokeStyle === 'string' ? this.strokeStyle : 'gradient' }); });
  wrap('fill', function () { if (arguments.length && typeof arguments[0] !== 'string') return; const s = st(this); const al = alphaOf(this.fillStyle);
    ops(this).push({ k: 'F', polys: copy(s), a: al < 0 ? 0 : this.globalAlpha * al }); });
  wrap('fillRect', function (x, y, w, h) { const al = alphaOf(this.fillStyle);
    ops(this).push({ k: 'F', polys: [[T(this, x, y), T(this, x + w, y), T(this, x + w, y + h), T(this, x, y + h), T(this, x, y)]], a: al < 0 ? 0 : this.globalAlpha * al }); });
  wrap('strokeRect', function (x, y, w, h) { ops(this).push({ k: 'S', polys: [[T(this, x, y), T(this, x + w, y), T(this, x + w, y + h), T(this, x, y + h), T(this, x, y)]], lw: this.lineWidth * scl(this), a: this.globalAlpha, col: String(this.strokeStyle) }); });
  wrap('clearRect', function (x, y, w, h) { const a = T(this, x, y), b = T(this, x + w, y + h);
    if (a[0] <= 1 && a[1] <= 1 && b[0] >= this.canvas.width - 1 && b[1] >= this.canvas.height - 1) this.canvas.__ops = []; });
  const tbox = (c, text, x, y, pad) => { const m = c.measureText(text);
    const l = x - m.actualBoundingBoxLeft, r = x + m.actualBoundingBoxRight, t = y - m.actualBoundingBoxAscent, b = y + m.actualBoundingBoxDescent;
    const q = [T(c, l, t), T(c, r, t), T(c, r, b), T(c, l, b)], xs = q.map(p => p[0]), ys = q.map(p => p[1]);
    return [Math.min(...xs) - pad, Math.min(...ys) - pad, Math.max(...xs) + pad, Math.max(...ys) + pad]; };
  wrap('fillText', function (text, x, y) { const al = alphaOf(this.fillStyle);
    ops(this).push({ k: 'T', text: String(text), box: tbox(this, String(text), x, y, 0), a: this.globalAlpha * (al < 0 ? 1 : al) }); });
  wrap('strokeText', function (text, x, y) { const lw = this.lineWidth * scl(this), al = alphaOf(this.strokeStyle);
    if (lw >= 2) ops(this).push({ k: 'H', text: String(text), box: tbox(this, String(text), x, y, lw / 2), a: this.globalAlpha * (al < 0 ? 1 : al) });
    else ops(this).push({ k: 'T', text: String(text), box: tbox(this, String(text), x, y, 0), a: this.globalAlpha * (al < 0 ? 1 : al) }); });
};

// collisions in the canvas's current frame; returns ["label x stroke", ...]
const CANVAS_HITS = (cv) => {
  const O = cv.__ops || [], r = cv.getBoundingClientRect(), k = cv.width / r.width, hits = [];
  const inPoly = (p, poly) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const a = poly[i], b = poly[j]; if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  const inside = (p, B, e) => p[0] >= B[0] - e && p[0] <= B[2] + e && p[1] >= B[1] - e && p[1] <= B[3] + e;
  O.forEach((t, i) => {
    if (t.k !== 'T' || t.a <= .05 || !t.text.trim()) return;
    const B = [t.box[0] - k, t.box[1] - k, t.box[2] + k, t.box[3] + k];
    O.forEach((s, j) => {
      if (s.k !== 'S' || s.a <= .05 || !s.polys.length) return;
      const e = s.lw / 2;
      // a two-point leader ending at this label's edge is the label's own pointer
      if (s.polys.length === 1 && s.polys[0].length === 2 && s.polys[0].some(p => inside(p, B, 2.5 * k))) return;
      for (const poly of s.polys) for (let q = 1; q < poly.length; q++) {
        const a = poly[q - 1], b = poly[q], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / (1.5 * k)));
        for (let u = 0; u <= n; u++) {
          const p = [a[0] + (b[0] - a[0]) * u / n, a[1] + (b[1] - a[1]) * u / n];
          if (!inside(p, B, e)) continue;
          if (j < i && O.some((c, m) => m > j && m < i && ((c.k === 'F' && c.a > .8 && c.polys.some(pl => inPoly(p, pl))) ||
                                                           (c.k === 'H' && c.a > .8 && c.text === t.text && inside(p, c.box, 0))))) continue;
          const at = poly[0].map(v => Math.round(v / k)).join(',');
          hits.push(`"${t.text.slice(0, 40)}" x ${s.col} stroke from (${at})`); return;
        }
      }
    });
  });
  return hits;
};

const DOM_HITS = (root) => {
  const eff = el => { let o = 1; for (let e = el; e && e !== root.parentNode; e = e.parentNode) { if (!(e instanceof Element)) continue; const cs = getComputedStyle(e);
    if (cs.display === 'none' || cs.visibility === 'hidden') return 0; o *= +cs.opacity; } return o; };
  const svgs = [...root.querySelectorAll('svg')].filter(s => { const b = s.getBoundingClientRect(); return b.width > 0 && b.height > 0 && eff(s) > .05; });
  const opaque = el => { const cs = getComputedStyle(el), m = cs.backgroundColor.match(/rgba?\(([^)]+)\)/);
    const a = m ? (m[1].split(',').length > 3 ? parseFloat(m[1].split(',')[3]) : 1) : 0; return (a > .8 || cs.backgroundImage !== 'none') && eff(el) > .8; };
  // a label's rects, cut to what its overflow-clipping ancestors let show (a collapsed panel's text is not drawn)
  const clip = (el, rects) => { for (let e = el.parentElement; e && e !== root.parentNode; e = e.parentElement) {
      const cs = getComputedStyle(e); if (cs.overflow === 'visible' && cs.overflowX === 'visible' && cs.overflowY === 'visible') continue;
      const c = e.getBoundingClientRect();
      rects = rects.map(r => ({ left: Math.max(r.left, c.left), right: Math.min(r.right, c.right), top: Math.max(r.top, c.top), bottom: Math.min(r.bottom, c.bottom) }))
        .filter(r => r.right - r.left > 1 && r.bottom - r.top > 1); }
    return rects; };
  // labels: SVG text, and HTML text lines lying over a drawing (an svg's box, or a thin bar's)
  const labels = [];
  root.querySelectorAll('svg text').forEach(t => { if (eff(t) <= .05 || !t.textContent.trim()) return; const r = t.getBoundingClientRect();
    if (!r.width) return; const cs = getComputedStyle(t); const rc = clip(t, [r]); if (!rc.length) return;
    labels.push({ el: t, s: t.textContent.trim(), rects: rc, halo: cs.stroke !== 'none' && parseFloat(cs.strokeWidth) >= 2 && /stroke/.test(cs.paintOrder) && !/^normal|fill/.test(cs.paintOrder) }); });
  const bars = [...root.querySelectorAll('*')].filter(e => { if (e.closest('svg') || e.closest('button')) return false; const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && (r.width <= 4 || r.height <= 4) && Math.max(r.width, r.height) >= 12 && cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && eff(e) > .05; });
  const zones = svgs.map(s => s.getBoundingClientRect()).concat(bars.map(b => b.getBoundingClientRect()));
  const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n; (n = tw.nextNode());) {
    const el = n.parentElement; if (!n.textContent.trim() || el.closest('svg') || el.closest('script,style,noscript') || eff(el) <= .05) continue;
    const rg = document.createRange(); rg.selectNodeContents(n); const rects = clip(el, [...rg.getClientRects()].filter(r => r.width > 0));
    if (!rects.length) continue;
    if (!rects.some(r => zones.some(z => !(z.right < r.left || z.left > r.right || z.bottom < r.top || z.top > r.bottom)))) continue;
    labels.push({ el, s: n.textContent.trim(), rects, halo: false });
  }
  const shapes = 'path,line,polyline,polygon,circle,ellipse,rect';
  const strokes = [];
  svgs.forEach(svg => svg.querySelectorAll(shapes).forEach(e => { const cs = getComputedStyle(e);
    if (cs.stroke !== 'none' && parseFloat(cs.strokeWidth) > 0 && +cs.strokeOpacity > .05 && eff(e) > .05 && !e.closest('defs,mask,clipPath')) strokes.push(e); }));
  const hits = [];
  const covered = (p, e, L) => {
    const stack = document.elementsFromPoint(p.x, p.y), k = stack.indexOf(e);
    const above = k < 0 ? stack : stack.slice(0, k);
    return above.some(x => x !== e && !x.contains(e) && root.contains(x) && x !== root && (opaque(x) ||
      (x instanceof SVGElement && x.tagName !== 'svg' && x.tagName !== 'g' && getComputedStyle(x).fill !== 'none' && +getComputedStyle(x).fillOpacity > .8 && eff(x) > .8 &&
        !(x.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_FOLLOWING))));
  };
  const test = (pts, e, name, lw) => {
    for (const L of labels) {
      if (L.el === e || e.contains && e.contains(L.el)) continue;
      // sd-graph: an axis title is anchored to its own axis by design (CLAUDE.md rule 5)
      if (L.el.closest && L.el.closest('.axlbl') && e.classList && e.classList.contains('ax')) continue;
      const hit = pts.find(p => L.rects.some(r => p.x >= r.left - 1 - lw && p.x <= r.right + 1 + lw && p.y >= r.top - 1 - lw && p.y <= r.bottom + 1 + lw) &&
        !(L.halo && (e.compareDocumentPosition(L.el) & Node.DOCUMENT_POSITION_FOLLOWING)) && !covered(p, e, L));
      if (hit) hits.push(`"${L.s.slice(0, 40)}" x ${name}`);
    }
  };
  for (const e of strokes) {
    const b = e.getBoundingClientRect(), lw = parseFloat(getComputedStyle(e).strokeWidth) * (e.getScreenCTM() ? Math.hypot(e.getScreenCTM().a, e.getScreenCTM().b) : 1) / 2;
    if (!labels.some(L => L.rects.some(r => !(b.right + lw < r.left - 1 || b.left - lw > r.right + 1 || b.bottom + lw < r.top - 1 || b.top - lw > r.bottom + 1)))) continue;
    const m = e.getScreenCTM(); let Ln; try { Ln = e.getTotalLength(); } catch (_) { continue; }
    const n = Math.max(2, Math.ceil(Ln * Math.hypot(m.a, m.b) / 1.5)), pts = [];
    for (let i = 0; i <= n; i++) pts.push(e.getPointAtLength(Ln * i / n).matrixTransform(m));
    const vectorFx = getComputedStyle(e).vectorEffect === 'non-scaling-stroke';
    test(pts, e, `${e.tagName}${e.getAttribute('class') ? '.' + e.getAttribute('class').split(' ')[0] : ''} ${e.getAttribute('stroke') || getComputedStyle(e).stroke}`,
      vectorFx ? parseFloat(getComputedStyle(e).strokeWidth) / 2 : lw);
  }
  for (const e of bars) {
    const r = e.getBoundingClientRect(), pts = [], vert = r.height > r.width, n = Math.ceil((vert ? r.height : r.width) / 1.5);
    for (let i = 0; i <= n; i++) pts.push(vert ? { x: r.left + r.width / 2, y: r.top + r.height * i / n } : { x: r.left + r.width * i / n, y: r.top + r.height / 2 });
    test(pts, e, `bar.${(e.className || '').toString().split(' ')[0]}`, (vert ? r.width : r.height) / 2);
  }
  return [...new Set(hits)];
};

// the drive plan for each kind of figure: a list of [selector inside the figure, label]
const PLANS = {
  'bl-agt': () => [0, 1, 2, 3, 0].map(i => [`.bl-agt-tabs button:nth-child(${i + 1})`, `case ${i}`]),
  'bl-biz': () => [0, 1, 2, 3, 4, 5].map(i => [`.bl-biz-tabs button:nth-child(${i + 1})`, `form ${i}`])
    .concat([['.bl-biz-pierce button', 'pierce on'], ['.bl-biz-pierce button', 'pierce off'], ['.bl-biz-pierce button', 'pierce on'],
      ['.bl-biz-tabs button:nth-child(7)', 'form 6'], ['.bl-biz-tabs button:nth-child(1)', 'form 0'], ['.bl-biz-tabs button:nth-child(2)', 'form 1'], ['.bl-biz-tabs button:nth-child(1)', 'form 0']]),
  'bl-sox': () => [1, 2, 3, 4].map(i => ['.bl-sox-next', `step ${i}`]).concat([3, 2, 1, 0].map(i => ['.bl-sox-prev', `back to ${i}`])),
  'gb-hof': () => [0, 1, 2, 3, 4, 5, 5, 0].map((i, j) => [`.gb-hof-row[data-i="${i}"]`, j === 6 ? `close ${i}` : `open ${i}`]),
};

(async () => {
  const exe = require('child_process').execSync('ls /opt/pw-browsers/chromium-*/chrome-linux*/chrome | head -1').toString().trim();
  const b = await chromium.launch({ executablePath: exe, args: ['--no-sandbox', '--ignore-certificate-errors'], proxy: { server: process.env.HTTPS_PROXY } });
  const report = {};
  // three passes: 1100px recorded (nothing else running in the page, so the screencast sees what a reader sees),
  // then 1100px and 390px for collisions
  for (const [W, REC] of [[1100, true], [1100, false], [390, false]]) {
    const ctx = await b.newContext({ viewport: { width: W, height: W > 700 ? 900 : 844 }, deviceScaleFactor: 1 });
    await ctx.addInitScript(INSTRUMENT);
    const p = await ctx.newPage();
    p.on('pageerror', e => console.log('PAGE ERROR', e.message));
    await p.goto('file://' + file, { waitUntil: 'load' });
    await p.addStyleTag({ content: '#sticky-header{display:none!important}' });
    await sleep(1500);
    for (const id of IDS) {
      const R = report[id] = report[id] || { hits: {}, heights: [], jumps: [] };
      const sel = id.startsWith('sdg:') ? `.sdg >> nth=${+id.slice(4)}` : '#' + id;
      const el = p.locator(sel).first();
      await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(700);
      const note = (hs, label) => { for (const h of hs) { const key = `${W}px ${h}`; if (!(key in R.hits)) R.hits[key] = label; } };
      const isFilm = await el.evaluate(e => !!e._snf);
      let cdp = null; const frames = [], clicks = [], dir = `${out}/${id.replace(':', '')}`;
      if (isFilm && !REC) {
        // collisions over the whole timeline, every 80 ms
        const hs = await el.evaluate((root, fn) => { const f = new Function('return ' + fn)(); const cv = root.querySelector('canvas'), H = {}, T = root._snf.total();
          for (let t = 0; t <= T + 1e-9; t += .08) { root._snf.jump(t); for (const h of f(cv)) if (!(h in H)) H[h] = 't=' + t.toFixed(2) + 's'; } return H; }, CANVAS_HITS.toString());
        for (const [h, at] of Object.entries(hs)) { const key = `${W}px ${h}`; if (!(key in R.hits)) R.hits[key] = at; }
      }
      if (isFilm && REC) {
        {
          // playback: frame-to-frame change of the canvas at 60 fps of timeline, a jump is one frame carrying > half its second's change
          R.jumps = await el.evaluate(root => { const cv = root.querySelector('canvas'), T = root._snf.total(), s = document.createElement('canvas');
            s.width = Math.round(cv.width / 3); s.height = Math.round(cv.height / 3); const g = s.getContext('2d', { willReadFrequently: true });
            let prev = null; const d = [];
            for (let t = 0; t <= T + 1e-9; t += 1 / 60) { root._snf.jump(t); g.fillStyle = '#f3f8fe'; g.fillRect(0, 0, s.width, s.height); g.drawImage(cv, 0, 0, s.width, s.height);   // over the stage's colour: a transparent pixel's RGB means nothing
              const a = g.getImageData(0, 0, s.width, s.height).data; if (prev) { let sum = 0; for (let i = 0; i < a.length; i += 4) sum += Math.abs(a[i] - prev[i]) + Math.abs(a[i + 1] - prev[i + 1]) + Math.abs(a[i + 2] - prev[i + 2]); d.push([t, sum / (a.length / 4) / 3]); } prev = a; }
            const out = []; d.forEach(([t, v], i) => { let w = 0; for (let j = Math.max(0, i - 30); j < Math.min(d.length, i + 31); j++) w += d[j][1];
              if (v > .15 && v > .5 * w) out.push(`t=${t.toFixed(2)}s carries ${(100 * v / w).toFixed(0)}% of its second's change (${v.toFixed(2)})`); });
            return out; });
        }
      }
      if (REC) {
        fs.mkdirSync(dir + '/frames', { recursive: true });
        cdp = await ctx.newCDPSession(p);
        cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp);
          fs.writeFileSync(`${dir}/frames/${String(frames.length).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64'));
          cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
        // at half size: full-size JPEG frames cannot be encoded fast enough here and the screencast drops to ~25 fps
        // with 100+ ms holes even on a plain requestAnimationFrame fade; at half size it keeps 60 fps with none
        await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 85, everyNthFrame: 1, maxWidth: W / 2, maxHeight: 450 });
        await sleep(400);
      }
      const sample = async (label, ms) => {
        const t0 = Date.now();
        while (Date.now() - t0 < ms) {
          if (!isFilm && !REC) note(await el.evaluate(DOM_HITS), label);
          await sleep(REC || isFilm ? 80 : 40);
        }
        if (REC || W < 700) R.heights.push([W, label, Math.round((await el.boundingBox()).height)]);
      };
      const press = async (h, label, ms) => { clicks.push([Date.now() / 1000, label]); await h.click(); await sample(label, ms || 1600); };
      if (isFilm) {
        // pause at the start, then Next through every part and Back to the start
        await el.evaluate(root => root._snf.jump(0)); await sleep(300);
        const n = await el.evaluate(root => root._snf.n), next = el.locator('[class$=-next]'), prev = el.locator('[class$=-prev]');
        for (let i = 1; i < n; i++) await press(next, `next to part ${i + 1}`);
        for (let i = 0; i < n; i++) { if (await prev.isDisabled()) break; await press(prev, `back ${i + 1}`); }
      } else if (id === 'bh-venn') {
        await sample('start', 400);
        const ans = await el.evaluate(root => { const d = JSON.parse(root.querySelector('.bh-venn-data').textContent); return d.order.map(i => d.items[i][1]); });
        for (let i = 0; i < 4; i++) await press(el.locator(`.bh-venn-go button[data-r=${ans[i]}]`), `place ${i + 1}`);
        const wrong = ['a', 'b', 'p'].filter(r => r !== ans[4]);
        await press(el.locator(`.bh-venn-go button[data-r=${wrong[0]}]`), 'wrong once');
        await press(el.locator(`.bh-venn-go button[data-r=${wrong[1]}]`), 'wrong twice');
        await press(el.locator('.bh-venn-all'), 'show all', 6000);
        await press(el.locator('.bh-venn-reset'), 'start over');
      } else if (PLANS[id]) {
        await sample('start', 400);
        for (const [s, label] of PLANS[id]()) await press(el.locator(s).first(), label);
      } else {
        // a generic figure (an sd-graph widget): every scenario button, Next to the end, Back to the start
        await sample('start', 400);
        const bs = el.locator('button'), n = await bs.count();
        const lab = async i => ((await bs.nth(i).textContent()) || '').trim();
        const scen = [];
        for (let i = 0; i < n; i++) { const t = await lab(i); if (!/^(back|next step|start over)$/i.test(t)) scen.push(i); }
        for (const si of (scen.length ? scen : [-1])) {
          if (si >= 0) await press(bs.nth(si), `scenario ${await lab(si)}`);
          for (let i = 0; i < n; i++) if (/^next step$/i.test(await lab(i))) { let g = 0; while (!(await bs.nth(i).isDisabled()) && g++ < 12) await press(bs.nth(i), `next ${g}`); }
          for (let i = 0; i < n; i++) if (/^back$/i.test(await lab(i))) { let g = 0; while (!(await bs.nth(i).isDisabled()) && g++ < 12) await press(bs.nth(i), `back ${g}`); }
        }
      }
      if (cdp) {
        await cdp.send('Page.stopScreencast'); await sleep(200);
        fs.writeFileSync(`${dir}/meta.json`, JSON.stringify({ frames, clicks, box: await el.boundingBox(), scale: .5 }));
      }
    }
    await ctx.close();
  }
  await b.close();
  for (const [id, R] of Object.entries(report)) {
    const c = Object.entries(R.hits);
    const hs = {}; R.heights.forEach(([w, l, h]) => { (hs[w] = hs[w] || new Set()).add(h); });
    console.log(`${id}: ${c.length} collision(s); playback jumps ${R.jumps.length}; heights ${Object.entries(hs).map(([w, s]) => w + 'px ' + [...s].join('/')).join(', ')}`);
    for (const [k, v] of c) console.log(`   ${k}   [${v}]`);
    for (const j of R.jumps) console.log(`   jump ${j}`);
  }
  fs.writeFileSync(`${out}/report.json`, JSON.stringify(report, (k, v) => v instanceof Set ? [...v] : v, 1));
})();
