// motion_check_biz.js FILE [--width 1100] [--only ID] [--no-rec] [--json OUT]
//
// The motion and collision check for the 271 business primers (REE3043, MAN3025, MAN4504, ENT3003; BRIEF2.md
// sections 2 and 3). Two passes per figure:
//
//  1. SWEEP (canvas films, deterministic): the film is driven through its whole timeline at 1/60 s a frame with
//     root.p271.jump(t), every chip in turn. Each frame's canvas is diffed against the last (pixels whose largest
//     channel moved by more than 40); a POP is a frame whose change is over 300 px and over 4x the busiest of its
//     8 neighbours' median, i.e. something that arrived or left in one frame while the frames around it were calm (the neighbours
//     are counted before the shift filter below, so the last step of a glide is compared with the glide).
//     (A change a 1 px shift of the last frame explains is a sub-pixel glide snapping to the pixel grid, and is
//     not counted.) Every 5th frame (83 ms) and at every rest state the canvas calls are logged by an init script (fillText with
//     measureText and the transform; moveTo/lineTo/arc/arcTo/quadratic/bezier/rect/ellipse/strokeRect and
//     stroke) and every stroked line is sampled every 1.5 px against every text's ink box, inflated by 1 px plus
//     half the line's width: a sample inside is a COLLISION. Text under 5% opacity and strokes under 5% are skipped.
//     HTML-stage films and the HP 10bII+ widgets are checked in the DOM at rest: text boxes against SVG strokes
//     (getTotalLength/getPointAtLength through getScreenCTM) and against visible element borders.
//  2. RECORD (what a reader sees): a CDP screencast (everyNthFrame 1) of the figure while it autoplays to the
//     end, then Back twice, Next once mid-part, then each chip; for an HP widget, Next through every step and
//     Back twice. Each frame is diffed inside the figure box; a step window runs from one visible change of step
//     (caption swap) to the next. A POP is one frame carrying over half of a window's change (windows with over
//     800 px of change); a GAP is a captured frame arriving over 50 ms after the previous one while both frames moved (the capture's
//     own rate, which a loaded machine lowers), and the page's requestAnimationFrame intervals over 50 ms are counted
//     separately: those are frames the page itself dropped. The first 0.3 s of a recording settles and is not counted.
//     The figure box height is read at every step; HEIGHT JUMPS counts the times it changed.
//
// Prints one line per figure and, with --json, writes the numbers.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const args = process.argv.slice(2); const FILE = args[0];
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const DUMP = opt('--dump', ''), WIDTH = +opt('--width', 1100), ONLY = opt('--only', ''), NOREC = args.includes('--no-rec'), JSONOUT = opt('--json', '');
const sleep = ms => new Promise(r => setTimeout(r, ms));
let clk;   // a click that skips a disabled control (it is doing its job) rather than waiting on it

const INIT = `(() => {
  const P = CanvasRenderingContext2D.prototype; const L = window.__mc = { on: false, texts: [], strokes: [] };
  const st = new WeakMap(); const get = c => { let s = st.get(c); if (!s) { s = { subs: [], cur: null }; st.set(c, s); } return s; };
  const T = (c, x, y) => { const m = c.getTransform(); return [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; };
  const wrap = (n, f) => { const o = P[n]; P[n] = function (...a) { if (L.on) try { f.call(this, a); } catch (e) {} return o.apply(this, a); }; };
  const start = (c, p) => { const s = get(c); s.cur = [p]; s.subs.push(s.cur); };
  const push = (c, p) => { const s = get(c); if (!s.cur) start(c, p); else s.cur.push(p); };
  wrap('beginPath', function () { const s = get(this); s.subs = []; s.cur = null; });
  wrap('moveTo', function ([x, y]) { start(this, T(this, x, y)); });
  wrap('lineTo', function ([x, y]) { push(this, T(this, x, y)); });
  wrap('closePath', function () { const s = get(this); if (s.cur && s.cur.length) s.cur.push(s.cur[0]); });
  wrap('rect', function ([x, y, w, h]) { start(this, T(this, x, y)); [[x + w, y], [x + w, y + h], [x, y + h], [x, y]].forEach(p => push(this, T(this, p[0], p[1]))); });
  const arcPts = (c, cx, cy, rx, ry, rot, a0, a1, ccw) => { let d = a1 - a0; if (!ccw && d < 0) d += Math.PI * 2 * Math.ceil(-d / (Math.PI * 2)); if (ccw && d > 0) d -= Math.PI * 2 * Math.ceil(d / (Math.PI * 2));
    if (Math.abs(a1 - a0) >= Math.PI * 2) d = ccw ? -Math.PI * 2 : Math.PI * 2; const n = Math.max(8, Math.ceil(Math.abs(d) * Math.max(rx, ry) / 2));
    for (let i = 0; i <= n; i++) { const a = a0 + d * i / n, ex = Math.cos(a) * rx, ey = Math.sin(a) * ry; push(c, T(c, cx + ex * Math.cos(rot) - ey * Math.sin(rot), cy + ex * Math.sin(rot) + ey * Math.cos(rot))); } };
  wrap('arc', function ([x, y, r, a0, a1, ccw]) { arcPts(this, x, y, r, r, 0, a0, a1, ccw); });
  wrap('ellipse', function ([x, y, rx, ry, rot, a0, a1, ccw]) { arcPts(this, x, y, rx, ry, rot, a0, a1, ccw); });
  const inv = c => { const m = c.getTransform().inverse(); return m; };
  const last = c => { const s = get(c); return s.cur && s.cur.length ? s.cur[s.cur.length - 1] : null; };
  wrap('quadraticCurveTo', function ([qx, qy, x, y]) { const p0 = last(this); if (!p0) return; const m = inv(this); const lx = m.a * p0[0] + m.c * p0[1] + m.e, ly = m.b * p0[0] + m.d * p0[1] + m.f;
    for (let i = 1; i <= 16; i++) { const t = i / 16, u = 1 - t; push(this, T(this, u * u * lx + 2 * u * t * qx + t * t * x, u * u * ly + 2 * u * t * qy + t * t * y)); } });
  wrap('bezierCurveTo', function ([ax, ay, bx, by, x, y]) { const p0 = last(this); if (!p0) return; const m = inv(this); const lx = m.a * p0[0] + m.c * p0[1] + m.e, ly = m.b * p0[0] + m.d * p0[1] + m.f;
    for (let i = 1; i <= 20; i++) { const t = i / 20, u = 1 - t; push(this, T(this, u*u*u*lx + 3*u*u*t*ax + 3*u*t*t*bx + t*t*t*x, u*u*u*ly + 3*u*u*t*ay + 3*u*t*t*by + t*t*t*y)); } });
  wrap('arcTo', function ([x1, y1, x2, y2, r]) { const p0 = last(this); if (!p0) return; const m = inv(this); const x0 = m.a * p0[0] + m.c * p0[1] + m.e, y0 = m.b * p0[0] + m.d * p0[1] + m.f;
    const ux = x0 - x1, uy = y0 - y1, vx = x2 - x1, vy = y2 - y1, lu = Math.hypot(ux, uy), lv = Math.hypot(vx, vy); if (!lu || !lv || !r) { push(this, T(this, x1, y1)); return; }
    const th = Math.acos(Math.max(-1, Math.min(1, (ux * vx + uy * vy) / lu / lv))), d = r / Math.tan(th / 2);
    const t1 = [x1 + ux / lu * d, y1 + uy / lu * d], t2 = [x1 + vx / lv * d, y1 + vy / lv * d]; push(this, T(this, t1[0], t1[1]));
    for (let i = 1; i <= 8; i++) { const t = i / 8, u = 1 - t; push(this, T(this, u * u * t1[0] + 2 * u * t * x1 + t * t * t2[0], u * u * t1[1] + 2 * u * t * y1 + t * t * t2[1])); } });
  const alphaOf = s => { if (typeof s !== 'string') return 1; const m = s.match(/rgba?\\(([^)]+)\\)/); if (m) { const p = m[1].split(','); return p.length > 3 ? +p[3] : 1; } return s === 'transparent' ? 0 : 1; };
  const sc = c => { const m = c.getTransform(); return Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)); };
  L.seq = 0; L.fills = [];
  wrap('stroke', function (a) { if (a.length) return; const al = this.globalAlpha * alphaOf(this.strokeStyle); if (al <= .05) return; const lw = this.lineWidth * sc(this); if (lw > 16) return;
    get(this).subs.forEach(sp => { if (sp.length > 1) L.strokes.push({ pts: sp, lw, seq: L.seq++ }); }); });
  wrap('fill', function (a) { if (a.length) return; const al = this.globalAlpha * alphaOf(this.fillStyle); if (al < .9) return;
    get(this).subs.forEach(sp => { if (sp.length > 2) L.fills.push({ pts: sp, seq: L.seq++ }); }); });
  wrap('fillRect', function ([x, y, w, h]) { const al = this.globalAlpha * alphaOf(this.fillStyle); if (al < .9) return;
    L.fills.push({ pts: [[x, y], [x + w, y], [x + w, y + h], [x, y + h]].map(p => T(this, p[0], p[1])), seq: L.seq++ }); });
  wrap('clearRect', function () { L.strokes = []; L.texts = []; L.fills = []; });
  wrap('strokeRect', function ([x, y, w, h]) { const al = this.globalAlpha * alphaOf(this.strokeStyle); if (al <= .05) return;
    L.strokes.push({ pts: [[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]].map(p => T(this, p[0], p[1])), lw: this.lineWidth * sc(this), seq: L.seq++ }); });
  wrap('fillText', function ([s, x, y]) { const al = this.globalAlpha * alphaOf(this.fillStyle); if (al <= .05 || !String(s).trim()) return;
    const mt = this.measureText(s), m = this.getTransform();
    L.texts.push({ s: String(s), box: [x - mt.actualBoundingBoxLeft, y - mt.actualBoundingBoxAscent, x + mt.actualBoundingBoxRight, y + mt.actualBoundingBoxDescent],
      inv: [m.inverse().a, m.inverse().b, m.inverse().c, m.inverse().d, m.inverse().e, m.inverse().f], sc: sc(this), seq: L.seq++ }); });
})();`;

// collision test over one logged frame; returns [{text, n}] one entry per colliding text
const COLLIDE = `(L) => {
  const out = [];
  const inPoly = (x, y, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  const hidden = (x, y, s, t) => L.fills.some(f => f.seq > s.seq && f.seq < t.seq && inPoly(x, y, f.pts));
  L.texts.forEach(t => { let hits = 0; const [a, b, c, d, e, f] = t.inv;
    L.strokes.forEach(s => { const pad = (1 + s.lw / 2) / t.sc;
      for (let i = 1; i < s.pts.length; i++) { const p = s.pts[i - 1], q = s.pts[i], len = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.ceil(len / 1.5));
        for (let j = 0; j <= n; j++) { const x = p[0] + (q[0] - p[0]) * j / n, y = p[1] + (q[1] - p[1]) * j / n, lx = a * x + c * y + e, ly = b * x + d * y + f;
          if (lx > t.box[0] - pad && lx < t.box[2] + pad && ly > t.box[1] - pad && ly < t.box[3] + pad && !hidden(x, y, s, t)) { hits++; if (!t.at) t.at = [Math.round(x), Math.round(y), +s.lw.toFixed(1), Math.round(s.pts[0][0]), Math.round(s.pts[0][1]), Math.round(s.pts[s.pts.length - 1][0]), Math.round(s.pts[s.pts.length - 1][1])]; return; } } } });
    if (hits) out.push({ text: t.s, n: hits, at: t.at }); });
  return out; }`;

// DOM check at rest: every text box in the figure against SVG strokes and visible borders
const DOMCHECK = `(root) => {
  const texts = []; const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) { const n = tw.currentNode; if (!n.textContent.trim()) continue; const el = n.parentElement; if (!el || el.closest('noscript,script,style,button,.hp-keys,.hp-strip')) continue;
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || +cs.opacity < .05 || el.closest('[aria-hidden="true"]')) continue;
    const r = document.createRange(); r.selectNodeContents(n); for (const b of r.getClientRects()) if (b.width > 1 && b.height > 1) texts.push({ s: n.textContent.trim().slice(0, 30), b, el }); }
  const segs = [];
  root.querySelectorAll('svg path, svg line, svg polyline, svg polygon, svg circle, svg ellipse, svg rect').forEach(e => {
    const cs = getComputedStyle(e); if (cs.stroke === 'none' || +cs.strokeOpacity * +cs.opacity < .05 || !e.getTotalLength || cs.display === 'none') return;
    let L; try { L = e.getTotalLength(); } catch (x) { return; } const m = e.getScreenCTM(); if (!m || !L) return; const pts = [];
    for (let d = 0; d <= L; d += 1.5) { const p = e.getPointAtLength(d); pts.push([m.a * p.x + m.c * p.y + m.e, m.b * p.x + m.d * p.y + m.f]); }
    segs.push({ pts, lw: parseFloat(cs.strokeWidth) || 1, own: null }); });
  root.querySelectorAll('*').forEach(e => { if (e.closest('noscript,.hp-keys,button,.hp-strip')) return; const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return;
    const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return;
    [['Top', [r.left, r.top], [r.right, r.top]], ['Bottom', [r.left, r.bottom], [r.right, r.bottom]], ['Left', [r.left, r.top], [r.left, r.bottom]], ['Right', [r.right, r.top], [r.right, r.bottom]]].forEach(([s, p, q]) => {
      const w = parseFloat(cs['border' + s + 'Width']); if (!w || cs['border' + s + 'Style'] === 'none' || /rgba\\([^)]*,\\s*0\\)|transparent/.test(cs['border' + s + 'Color'])) return;
      const pts = [], n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 1.5); for (let j = 0; j <= n; j++) pts.push([p[0] + (q[0] - p[0]) * j / n, p[1] + (q[1] - p[1]) * j / n]);
      segs.push({ pts, lw: w, own: e }); }); });
  const out = [];
  texts.forEach(t => { const hit = segs.some(s => { if (s.own && (s.own === t.el || s.own.contains(t.el)) && false) return false; const pad = 1 + s.lw / 2;
      return s.pts.some(([x, y]) => x > t.b.left - pad && x < t.b.right + pad && y > t.b.top - pad && y < t.b.bottom + pad); });
    if (hit) out.push({ text: t.s }); });
  return out; }`;

(async () => {
  const b = await chromium.launch({ proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined });
  const ctx = await b.newContext({ viewport: { width: WIDTH, height: WIDTH < 600 ? 844 : 1000 }, deviceScaleFactor: 1 });
  await ctx.addInitScript(INIT);
  const p = await ctx.newPage(); const errs = [];
  if (process.env.DBG) { await ctx.addInitScript('window.__dbg = 1'); p.on('console', m => { if (/^COLL/.test(m.text())) console.log(m.text()); }); }
  p.on('pageerror', e => errs.push(String(e)));
  clk = sel => p.evaluate(s => { const e = document.querySelector(s); if (e && !e.disabled) e.click(); }, sel);
  await p.goto('file://' + path.resolve(FILE), { waitUntil: 'networkidle', timeout: 60000 }).catch(e => errs.push('goto ' + e.message));
  await p.addStyleTag({ content: '#sticky-header{display:none!important}' }).catch(() => {});
  await sleep(1200);
  const figs = await p.evaluate(() => [...document.querySelectorAll('[id^=p271], .p271hp .hp-widget')].map((e, i) => {
    if (!e.id) e.id = 'hpw' + i; return { id: e.id, film: !!e.p271, canvas: !!(e.p271 && e.querySelector('canvas')), chips: e.p271 ? e.p271.chips : 0 }; }));
  const res = [];
  for (const F of figs) {
    if (ONLY && !ONLY.split(',').includes(F.id)) continue;
    const r = { id: F.id, width: WIDTH, pops: 0, popAt: [], collisions: 0, collideTexts: {}, rec: null };
    const el = await p.$('#' + F.id); await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(300);
    // ---- 1. sweep
    if (F.canvas) {
      const sw = await p.evaluate(async ([id, COL]) => {
        window.__dbgd = {}; const root = document.getElementById(id), P = root.p271, cv = root.querySelector('canvas'), cx = cv.getContext('2d'), collide = eval(COL), L = window.__mc;
        P.setPlay(false); const chips = root.querySelectorAll('[class$=-chips] button'); const nch = Math.max(1, chips.length);
        const pops = [], coll = {}; let ncoll = 0, frames = 0;
        const TOT = P.endOf(P.parts - 1) + 0.0001; let tot = 0; for (let j = 0; j < P.parts; j++) tot = Math.max(tot, P.endOf(j));
        const total = P.start(P.parts - 1) + (P.endOf(P.parts - 1) - P.start(P.parts - 1)) + 3;
        for (let c = 0; c < nch; c++) {
          if (chips.length) { chips[c].click(); P.setPlay(false); }
          const rest = new Set(); for (let j = 0; j < P.parts; j++) { rest.add(Math.round(P.endOf(j) * 60)); if (j) rest.add(Math.round(P.start(j) * 60) - 1); }
          let prev = null; const D = [], R = [];
          const N = Math.ceil(total * 60);
          for (let i = 0; i <= N; i++) {
            const check = i % 5 === 0 || rest.has(i);
            if (check) { L.texts = []; L.strokes = []; L.fills = []; L.on = true; }
            P.jump(i / 60); L.on = false;
            if (check) collide(L).forEach(h => { const key = h.text; coll[key] = (coll[key] || 0) + 1; ncoll++; if (window.__dbg && !window.__dbgd[key]) { window.__dbgd[key] = 1; console.log('COLL', id, key, 't=' + (i / 60).toFixed(2), JSON.stringify(h.at)); } });
            // the frame composited on white; a pixel counts as changed when a channel moves by more than 40
            const raw = cx.getImageData(0, 0, cv.width, cv.height).data, d = new Uint8Array(raw.length / 4 * 3);
            for (let q = 0, o = 0; q < raw.length; q += 4, o += 3) { const al = raw[q + 3] / 255; d[o] = 255 - al * (255 - raw[q]); d[o + 1] = 255 - al * (255 - raw[q + 1]); d[o + 2] = 255 - al * (255 - raw[q + 2]); }
            if (prev) { let n = 0; for (let q = 0; q < d.length; q += 3) { const m = Math.max(Math.abs(d[q] - prev[q]), Math.abs(d[q + 1] - prev[q + 1]), Math.abs(d[q + 2] - prev[q + 2])); if (m > 40) n++; }
              // a whole-pixel snap of something gliding by a fraction of a pixel is motion, not a pop: what a 1 px shift explains is not counted
              R.push(n);
              if (n > 300) { const W = cv.width, H = cv.height; let best = n;
                for (const [sx, sy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { let m2 = 0;
                  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const q = (y * W + x) * 3, o = ((y + sy) * W + x + sx) * 3;
                    if (Math.max(Math.abs(d[q] - prev[q]), Math.abs(d[q + 1] - prev[q + 1]), Math.abs(d[q + 2] - prev[q + 2])) > 40 &&
                        Math.max(Math.abs(d[q] - prev[o]), Math.abs(d[q + 1] - prev[o + 1]), Math.abs(d[q + 2] - prev[o + 2])) > 40) m2++; }
                  best = Math.min(best, m2); }
                n = best; }
              D.push(n); } else { D.push(0); R.push(0); }
            prev = d; frames++;
          }
          for (let i = 1; i < D.length; i++) { const nb = []; for (let j = i - 4; j <= i + 4; j++) if (j !== i && j > 0 && j < D.length) nb.push(R[j]);   // neighbours unfiltered: a glide's last sub-pixel step is not a pop nb.sort((a, b) => a - b);
            const med = nb[Math.floor(nb.length / 2)] || 0; if (D[i] > 300 && D[i] > 4 * Math.max(med, 10)) pops.push({ chip: c, t: +(i / 60).toFixed(2), px: D[i], med }); }
        }
        return { pops, coll, ncoll, frames };
      }, [F.id, COLLIDE]);
      r.pops = sw.pops.length; r.popAt = sw.pops.slice(0, 12); r.collisions = sw.ncoll; r.collideTexts = sw.coll;
    } else {
      // DOM figures: rest states only
      const dc = await p.evaluate(async ([id, DC, film]) => { const root = document.getElementById(id), chk = eval(DC), out = {};
        const add = a => a.forEach(h => { out[h.text] = (out[h.text] || 0) + 1; });
        if (film) { const P = root.p271; P.setPlay(false); for (let j = 0; j < P.parts; j++) { P.jump(P.endOf(j)); add(chk(root)); } }
        else { const nx = root.querySelector('.hp-next'); root.querySelector('.hp-reset').click(); add(chk(root));
          for (let s = 0; s < 12; s++) { if (nx.disabled) break; nx.click(); await new Promise(r => setTimeout(r, 5200)); add(chk(root)); const mm = root.querySelector('.hp-prog').textContent.match(/Step (\d+) of (\d+)/); if (mm && mm[1] === mm[2]) break; } }
        return out; }, [F.id, DOMCHECK, F.film]);
      r.collideTexts = dc; r.collisions = Object.values(dc).reduce((a, b) => a + b, 0);
    }
    // ---- 2. record
    if (!NOREC) {
      await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await sleep(300);
      const box = await el.boundingBox();
      const cdp = await ctx.newCDPSession(p); const frames = [];
      cdp.on('Page.screencastFrame', f => { frames.push({ t: f.metadata.timestamp, d: f.data }); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
      await p.evaluate(id => { const root = document.getElementById(id); window.__steps = []; window.__h = [];
        const log = () => { window.__steps.push(Date.now() / 1000); window.__h.push(root.getBoundingClientRect().height); };
        new MutationObserver(ms => { if (ms.some(m => (m.type === 'attributes' && m.target.classList && m.target.classList.contains('on')) || m.type !== 'attributes')) log(); })
          .observe(root.querySelector('[class$=-caps]') || root.querySelector('.hp-prog'), { attributes: true, subtree: true, attributeFilter: ['class'], childList: true, characterData: true });
        if (root.p271) { root.p271.setPlay(false); root.p271.jump(0); }
        // the page's own frame rate while recording: an interval over 50 ms is a frame the page itself dropped
        window.__raf = []; window.__rafOn = true; const tickr = t => { window.__raf.push(t); if (window.__rafOn) requestAnimationFrame(tickr); }; requestAnimationFrame(tickr); }, F.id);
      if (!F.film) { await clk(`#${F.id} .hp-reset`); await sleep(600); }   // start from the opening state, off the record
      await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 80, everyNthFrame: 1 });
      await sleep(400);   // let the first frames settle before anything moves
      const t0 = Date.now(); const heights = [];
      const H = async () => heights.push(await el.evaluate(e => Math.round(e.getBoundingClientRect().height)));
      if (F.film) {
        await H();
        await p.evaluate(id => document.getElementById(id).p271.setPlay(true), F.id);
        for (let w = 0; w < 120; w++) { await sleep(500); await H(); const done = await p.evaluate(id => { const b = document.getElementById(id).querySelector('[class$=-play]'); return /again/i.test(b.getAttribute('aria-label') || ''); }, F.id); if (done) break; }
        for (const sel of ['prev', 'prev']) { await clk(`#${F.id} [class$=-${sel}]`); await sleep(2600); await H(); }
        await p.evaluate(id => document.getElementById(id).p271.setPlay(false), F.id);
        await clk(`#${F.id} [class$=-next]`); await sleep(500); await clk(`#${F.id} [class$=-next]`); await sleep(2600); await H();
        await clk(`#${F.id} [class$=-play]`); await sleep(400);   // pause
        for (let c = 1; c < F.chips + (F.chips ? 1 : 0); c++) { await p.evaluate(([id, c]) => document.getElementById(id).querySelectorAll('[class$=-chips] button')[c % document.getElementById(id).querySelectorAll('[class$=-chips] button').length].click(), [F.id, c]); await sleep(2600); await H(); }
      } else {
        await H();
        for (let s = 0; s < 12; s++) { const dis = await p.evaluate(id => { const r = document.getElementById(id), t = r.querySelector('.hp-prog').textContent.match(/Step (\d+) of (\d+)/); return t && t[1] === t[2]; }, F.id); if (dis) break;
          await clk(`#${F.id} .hp-next`); await sleep(5200); await H(); }
        for (let s = 0; s < 2; s++) { await clk(`#${F.id} .hp-prev`); await sleep(4500); await H(); }
      }
      await cdp.send('Page.stopScreencast'); await sleep(200); await cdp.detach();
      const steps = await p.evaluate(() => window.__steps);
      const rafGaps = await p.evaluate(() => { window.__rafOn = false; const r = window.__raf; let n = 0, mx = 0; for (let i = 1; i < r.length; i++) { const d = r[i] - r[i - 1]; if (d > 50) n++; mx = Math.max(mx, d); } return { n, mx: Math.round(mx), frames: r.length }; });
      // diff the frames inside the box in a scratch page
      const q = await ctx.newPage();
      // in batches: one evaluate carrying every frame of a long film runs the browser out of memory
      await q.evaluate(() => { window.__D = []; window.__T = []; window.__prev = null; });
      for (let i0 = 0; i0 < frames.length; i0 += 40) await q.evaluate(async ([fs, box]) => {
        const cv = window.__cv || (window.__cv = document.createElement('canvas')), c = cv.getContext('2d', { willReadFrequently: true });
        for (const f of fs) { const img = await createImageBitmap(await (await fetch('data:image/jpeg;base64,' + f.d)).blob());
          cv.width = Math.round(box.width); cv.height = Math.round(box.height); c.drawImage(img, -box.x, -box.y); img.close(); const d = c.getImageData(0, 0, cv.width, cv.height).data, prev = window.__prev;
          let n = 0; if (prev) for (let i = 0; i < d.length; i += 4) { if (Math.max(Math.abs(d[i] - prev[i]), Math.abs(d[i + 1] - prev[i + 1]), Math.abs(d[i + 2] - prev[i + 2])) > 40) n++; }
          window.__D.push(n); window.__T.push(f.t); window.__prev = d; } }, [frames.slice(i0, i0 + 40), box]);
      const kept = DUMP ? frames.slice() : null; frames.length = 0;
      const stats = await q.evaluate(async ([box, steps]) => {
        const D = window.__D, T = window.__T;
        for (let i = 0; i < D.length; i++) if (T[i] - T[0] < .3) D[i] = 0;   // the first frames settle before anything is pressed
        // windows: from each step change to the next one (and the first one from the start)
        const cuts = [T[0]].concat(steps.filter(s => s > T[0])).concat([T[T.length - 1] + 1]); const wins = [];
        for (let w = 0; w + 1 < cuts.length; w++) { let tot = 0, mx = 0, at = 0, ix = 0; for (let i = 1; i < D.length; i++) if (T[i] >= cuts[w] - .02 && T[i] < cuts[w + 1] - .02) { tot += D[i]; if (D[i] > mx) { mx = D[i]; at = T[i]; ix = i; } }
          wins.push({ tot, mx, share: tot ? +(mx / tot).toFixed(2) : 0, at: +(at - T[0]).toFixed(2), ix }); }
        const pops = wins.filter(w => w.tot > 800 && w.share > .5);
        let gaps = 0, gapAt = []; for (let i = 2; i < D.length; i++) if (D[i] > 60 && D[i - 1] > 60 && T[i] - T[i - 1] > .05) { gaps++; gapAt.push(+(T[i] - T[0]).toFixed(2)); }
        return { frames: D.length, windows: wins.length, pops: pops.length, popWins: pops.slice(0, 8), gaps, gapAt: gapAt.slice(0, 8) };
      }, [box, steps]);
      await q.close();
      if (DUMP) { fs.mkdirSync(DUMP, { recursive: true }); stats.popWins.forEach(w => [-1, 0, 1].forEach(o => { const f = kept[w.ix + o]; if (f) fs.writeFileSync(path.join(DUMP, `${F.id}-${WIDTH}-${w.at}-${o + 1}.jpg`), Buffer.from(f.d, 'base64')); })); }
      const hj = heights.filter((h, i) => i && h !== heights[i - 1]).length;
      r.rec = Object.assign(stats, { heights: [...new Set(heights)], heightJumps: hj, rafGaps: rafGaps.n, rafMax: rafGaps.mx });
      if (F.film) await p.evaluate(id => document.getElementById(id).p271.setPlay(false), F.id);
    }
    res.push(r);
    console.log(`${F.id} @${WIDTH}: sweep pops ${r.pops}${r.pops ? ' ' + JSON.stringify(r.popAt.slice(0, 4)) : ''} | collisions ${r.collisions}${r.collisions ? ' ' + JSON.stringify(r.collideTexts) : ''}` +
      (r.rec ? ` | rec frames ${r.rec.frames} windows ${r.rec.windows} pops ${r.rec.pops}${r.rec.pops ? ' ' + JSON.stringify(r.rec.popWins) : ''} gaps ${r.rec.gaps}${r.rec.gaps ? ' ' + JSON.stringify(r.rec.gapAt) : ''} heights ${JSON.stringify(r.rec.heights)} jumps ${r.rec.heightJumps} | page frames over 50ms ${r.rec.rafGaps} (longest ${r.rec.rafMax}ms)` : ''));
  }
  if (errs.length) console.log('PAGE ERRORS', errs.slice(0, 5));
  if (JSONOUT) fs.writeFileSync(JSONOUT, JSON.stringify(res, null, 1));
  await b.close();
})();
