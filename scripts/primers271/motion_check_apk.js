// motion_check_apk.js -- smooth-motion and label-collision check for the 271 primer figures built by
// apk2100.py, apk2105.py, psy2012.py and sta2023.py (blocks whose id starts "p271").  2026-12-10.
//
//   NODE_PATH=$(npm root -g) node scripts/primers271/motion_check_apk.js PAGE.html [--only p271reg,p271z1] [--no-pops] [--no-coll]
//
// 1. Collisions (canvas films, the epithelium builder, the z-table): every label against every stroked line, at
//    every 80 ms of each figure's own timeline and at every rest state, at 1100 px and 390 px. Canvas calls are
//    logged through an init script that wraps CanvasRenderingContext2D (text boxes from measureText under the current
//    transform; stroked paths sampled every 2 px). A sample inside a label box (inflated 1 px) is a collision unless
//    an opaque fill painted after the line covers it, or the line is a leader/arrow that ends at the label's edge.
//    HTML figures: text boxes from Range rects against the figure's line elements (arrows, ring).
// 2. Pops (1100 px): each figure is recorded with a CDP screencast (everyNthFrame 1) while its controls are pressed:
//    Next through every part, Back through every part, then Play again from the end (films); each type (epithelium
//    builder); tabs and quiz buttons (regional overlay). For every press the per-frame pixel difference inside the
//    figure box is computed; a pop is one frame carrying more than 40% of that press's change, or a single-frame spike (over
//    2.5% of the box's pixels, three times either neighbour, arriving within 50 ms of the frame or press before it).
//    Gaps over 50 ms between the page's own animation frames while the picture changes are reported as slow frames. The figure box height is read after every press.
const { chromium } = require('playwright'); const fs = require('fs');
const args = process.argv.slice(2); const FILE = args[0];
const opt = (n) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : null; };
const ONLY = opt('--only') ? opt('--only').split(',') : null;
const DO_POPS = !args.includes('--no-pops'), DO_COLL = !args.includes('--no-coll');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const INSTRUMENT = () => {
  const P = CanvasRenderingContext2D.prototype; const LOG = new Map(); window.__cvlog = LOG;
  const get = (ctx) => { let L = LOG.get(ctx.canvas); if (!L) { L = { items: [], path: [], cur: null }; LOG.set(ctx.canvas, L); } return L; };
  const tf = (ctx, x, y) => { const m = ctx.getTransform(); return [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; };
  const alphaOf = (style) => { if (typeof style !== 'string') return 1; const m = style.match(/rgba?\(([^)]+)\)/); if (m) { const p = m[1].split(','); return p.length > 3 ? +p[3] : 1; }
    if (/^#[0-9a-f]{8}$/i.test(style)) return parseInt(style.slice(7), 16) / 255; return 1; };
  const wrap = (name, fn) => { const o = P[name]; P[name] = function (...a) { try { fn(this, a); } catch (e) {} return o.apply(this, a); }; };
  const push = (L, p) => { if (!L.cur) { L.cur = [p]; L.path.push(L.cur); } else L.cur.push(p); };
  wrap('clearRect', (c, a) => { const L = get(c); const m = c.getTransform(); if (a[2] * m.a >= c.canvas.width - 2 && a[3] * m.d >= c.canvas.height - 2) L.items = []; });
  wrap('beginPath', (c) => { const L = get(c); L.path = []; L.cur = null; });
  wrap('moveTo', (c, a) => { const L = get(c); L.cur = null; push(L, tf(c, a[0], a[1])); });
  wrap('lineTo', (c, a) => { const L = get(c); if (!L.cur) push(L, tf(c, a[0], a[1])); else { const q = L.cur[L.cur.length - 1], p = tf(c, a[0], a[1]); const n = Math.max(1, Math.ceil(Math.hypot(p[0] - q[0], p[1] - q[1]) / 2)); for (let i = 1; i <= n; i++) L.cur.push([q[0] + (p[0] - q[0]) * i / n, q[1] + (p[1] - q[1]) * i / n]); } });
  wrap('closePath', (c) => { const L = get(c); if (L.cur && L.cur.length) { const f = L.cur[0], q = L.cur[L.cur.length - 1]; const n = Math.max(1, Math.ceil(Math.hypot(f[0] - q[0], f[1] - q[1]) / 2)); for (let i = 1; i <= n; i++) L.cur.push([q[0] + (f[0] - q[0]) * i / n, q[1] + (f[1] - q[1]) * i / n]); L.cur.closed = true; } });
  const curve = (c, pts) => { const L = get(c); for (const p of pts) push(L, tf(c, p[0], p[1])); };
  wrap('quadraticCurveTo', (c, a) => { const L = get(c); const m = c.getTransform(), inv = m.inverse(); const q = L.cur ? L.cur[L.cur.length - 1] : tf(c, a[0], a[1]);
    const s = [inv.a * q[0] + inv.c * q[1] + inv.e, inv.b * q[0] + inv.d * q[1] + inv.f]; const pts = []; for (let i = 1; i <= 16; i++) { const t = i / 16, u = 1 - t; pts.push([u * u * s[0] + 2 * u * t * a[0] + t * t * a[2], u * u * s[1] + 2 * u * t * a[1] + t * t * a[3]]); } curve(c, pts); });
  wrap('bezierCurveTo', (c, a) => { const L = get(c); const m = c.getTransform(), inv = m.inverse(); const q = L.cur ? L.cur[L.cur.length - 1] : tf(c, a[0], a[1]);
    const s = [inv.a * q[0] + inv.c * q[1] + inv.e, inv.b * q[0] + inv.d * q[1] + inv.f]; const pts = []; for (let i = 1; i <= 20; i++) { const t = i / 20, u = 1 - t; pts.push([u * u * u * s[0] + 3 * u * u * t * a[0] + 3 * u * t * t * a[2] + t * t * t * a[4], u * u * u * s[1] + 3 * u * u * t * a[1] + 3 * u * t * t * a[3] + t * t * t * a[5]]); } curve(c, pts); });
  wrap('arc', (c, a) => { const [x, y, r, s0, s1, ccw] = a; let d = s1 - s0; if (ccw) d = -((s0 - s1) % (2 * Math.PI) || 2 * Math.PI); else if (d > 2 * Math.PI) d = 2 * Math.PI;
    const n = Math.max(8, Math.ceil(Math.abs(d) * r / 2)); const pts = []; for (let i = 0; i <= n; i++) { const t = s0 + d * i / n; pts.push([x + r * Math.cos(t), y + r * Math.sin(t)]); } const L = get(c); if (L.cur) { L.cur.push(tf(c, pts[0][0], pts[0][1])); } curve(c, pts); });
  wrap('ellipse', (c, a) => { const [x, y, rx, ry, rot, s0, s1] = a; const n = 48; const pts = []; for (let i = 0; i <= n; i++) { const t = s0 + (s1 - s0) * i / n, ex = rx * Math.cos(t), ey = ry * Math.sin(t);
    pts.push([x + ex * Math.cos(rot) - ey * Math.sin(rot), y + ex * Math.sin(rot) + ey * Math.cos(rot)]); } const L = get(c); L.cur = null; curve(c, pts); });
  wrap('arcTo', (c, a) => { const L = get(c); if (!L.cur) return; L.cur.push(tf(c, a[0], a[1])); });
  wrap('rect', (c, a) => { const L = get(c); L.cur = null; const [x, y, w, h] = a; curve(c, [[x, y]]); for (const p of [[x + w, y], [x + w, y + h], [x, y + h], [x, y]]) { const q = L.cur[L.cur.length - 1], t = tf(c, p[0], p[1]); const n = Math.max(1, Math.ceil(Math.hypot(t[0] - q[0], t[1] - q[1]) / 2)); for (let i = 1; i <= n; i++) L.cur.push([q[0] + (t[0] - q[0]) * i / n, q[1] + (t[1] - q[1]) * i / n]); } L.cur.closed = true; L.cur = null; });
  wrap('stroke', (c) => { const L = get(c); const al = c.globalAlpha * alphaOf(c.strokeStyle); if (al <= .05 || c.lineWidth <= 0) return;
    L.items.push({ k: 's', paths: L.path.filter((p) => p.length > 1).map((p) => p.slice()), lw: c.lineWidth * c.getTransform().a, col: String(c.strokeStyle), al }); });
  wrap('fill', (c) => { const L = get(c); const al = c.globalAlpha * alphaOf(c.fillStyle); if (al < .9) return; L.items.push({ k: 'f', paths: L.path.filter((p) => p.length > 2).map((p) => p.slice()) }); });
  wrap('fillRect', (c, a) => { const L = get(c); const al = c.globalAlpha * alphaOf(c.fillStyle); if (al < .9) return; const [x, y, w, h] = a; L.items.push({ k: 'f', paths: [[tf(c, x, y), tf(c, x + w, y), tf(c, x + w, y + h), tf(c, x, y + h)]] }); });
  wrap('fillText', (c, a) => { const L = get(c); const al = c.globalAlpha * alphaOf(c.fillStyle); if (al <= .05 || !String(a[0]).trim()) return; const m = c.measureText(a[0]);
    const x = a[1], y = a[2], cs = [[x - m.actualBoundingBoxLeft, y - m.actualBoundingBoxAscent], [x + m.actualBoundingBoxRight, y - m.actualBoundingBoxAscent], [x + m.actualBoundingBoxRight, y + m.actualBoundingBoxDescent], [x - m.actualBoundingBoxLeft, y + m.actualBoundingBoxDescent]].map((p) => tf(c, p[0], p[1]));
    const xs = cs.map((p) => p[0]), ys = cs.map((p) => p[1]); L.items.push({ k: 't', s: String(a[0]), box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], al }); });
};

// collisions in one logged frame (device px); sc = device px per CSS px
function frameCollisions(items, sc) {
  const out = []; const inf = 1 * sc, lead = 9 * sc;
  const inPoly = (pt, poly) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const a = poly[i], b = poly[j]; if ((a[1] > pt[1]) !== (b[1] > pt[1]) && pt[0] < (b[0] - a[0]) * (pt[1] - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  items.forEach((t, ti) => { if (t.k !== 't') return; const b = [t.box[0] - inf, t.box[1] - inf, t.box[2] + inf, t.box[3] + inf];
    const near = (p, d) => p[0] >= b[0] - d && p[0] <= b[2] + d && p[1] >= b[1] - d && p[1] <= b[3] + d;
    items.forEach((s, si) => { if (s.k !== 's') return; let hit = null;
      for (const path of s.paths) { const ends = path.closed ? [] : [path[0], path[path.length - 1]].filter((e) => near(e, 4 * sc));
        for (const p of path) { if (!near(p, s.lw / 2)) continue;
          if (ends.some((e) => Math.hypot(e[0] - p[0], e[1] - p[1]) < lead)) continue;                    // a leader or arrow ending at the label
          let covered = false; for (let fi = si + 1; fi < items.length && !covered; fi++) { const f = items[fi]; if (f.k === 'f' && fi < ti + 1e9) for (const poly of f.paths) if (inPoly(p, poly)) { covered = true; break; } }
          if (covered) continue; hit = p; break; }
        if (hit) break; }
      if (hit) { const all = s.paths.flat(); const xs = all.map((q) => q[0]), ys = all.map((q) => q[1]);
        out.push({ label: t.s, at: [Math.round(hit[0] / sc), Math.round(hit[1] / sc)], line: s.col + ' ' + [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)].map((v) => Math.round(v / sc)).join(',') }); } }); });
  return out;
}

async function collisions(browser, width, ids) {
  const ctx = await browser.newContext({ viewport: { width, height: 900 }, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
  await ctx.addInitScript(INSTRUMENT); const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto('file://' + FILE); await sleep(1200); const res = {};
  for (const id of ids) {
    const kind = await p.evaluate((id) => { const r = document.getElementById(id); r.scrollIntoView({ block: 'center' }); return r.p271 ? 'film' : r.p271ep ? 'ep' : 'other'; }, id);
    await sleep(300); const found = new Map(); let frames = 0;
    const take = async (when) => { const fr = await p.evaluate((id) => { const r = document.getElementById(id), cv = r.querySelector('canvas'); const o = { dom: [] };
        if (cv) { const L = window.__cvlog.get(cv); o.items = L ? L.items : []; o.sc = cv.width / cv.clientWidth; }
        // HTML lines over HTML text (the z-table's arrows and ring)
        const lines = [...r.querySelectorAll('[class*="-ar "],[class$="-ar"],[class*="-ar arh"],[class*="-ar arv"],[class*="-ring"]')].filter((e) => { const cs = getComputedStyle(e); return cs.display !== 'none' && +cs.opacity > .05 && e.offsetWidth > 0; });
        if (lines.length) { const texts = []; const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (!n.textContent.trim() || n.parentElement.closest('script,style,noscript')) continue; const el = n.parentElement; const cs = getComputedStyle(el); if (+cs.opacity <= .05 || cs.visibility === 'hidden') continue; const rg = document.createRange(); rg.selectNodeContents(n); for (const b of rg.getClientRects()) texts.push({ s: n.textContent.trim(), b: [b.left, b.top, b.right, b.bottom] }); }
          for (const e of lines) { const b = e.getBoundingClientRect(); const ring = /ring/.test(e.className); const pts = [];
            const cs2 = getComputedStyle(e), bw = parseFloat(cs2.borderTopWidth) || 0;
            if (ring && cs2.borderRadius === '50%') for (let i = 0; i < 90; i++) { const a = i / 90 * 6.283; pts.push([(b.left + b.right) / 2 + Math.cos(a) * (b.width - bw) / 2, (b.top + b.bottom) / 2 + Math.sin(a) * (b.height - bw) / 2]); }
            else if (ring) { const l = b.left + bw / 2, r = b.right - bw / 2, t = b.top + bw / 2, u = b.bottom - bw / 2; for (let x = l; x <= r; x += 2) pts.push([x, t], [x, u]); for (let y = t; y <= u; y += 2) pts.push([l, y], [r, y]); }
            else for (let x = b.left; x <= b.right; x += 2) for (let y = b.top; y <= b.bottom; y += 2) pts.push([x, y]);
            for (const t of texts) if (!(e.contains && false)) { const q = pts.find((p) => p[0] >= t.b[0] - 1 && p[0] <= t.b[2] + 1 && p[1] >= t.b[1] - 1 && p[1] <= t.b[3] + 1); if (q) o.dom.push({ label: t.s, at: [Math.round(q[0]), Math.round(q[1])] }); } } }
        return o; }, id);
      frames++; const cs = fr.items ? frameCollisions(fr.items, fr.sc) : []; for (const c of cs.concat(fr.dom)) { const key = c.label; if (!found.has(key)) found.set(key, { label: c.label, at: c.at, line: c.line, when, n: 0 }); found.get(key).n++; } };
    if (kind === 'film') {
      const D = await p.evaluate((id) => { const r = document.getElementById(id); r.p271.setPlay(false); return JSON.parse(r.querySelector('script[type="application/json"]').textContent); }, id);
      let T = 0; const ends = []; D.forEach((d) => { ends.push(T + d[1]); T += d[1] + d[2]; });
      const ts = []; for (let t = 0; t <= T + 1e-6; t += 0.08) ts.push(+t.toFixed(3)); ends.forEach((e) => ts.push(e)); ts.push(T);
      for (const t of ts.sort((a, b) => a - b)) { await p.evaluate(([id, t]) => { const r = document.getElementById(id); r.p271.setPlay(false); r.p271.jump(t); }, [id, t]); await take('t=' + t.toFixed(2)); }
    } else if (kind === 'ep') {
      const n = await p.evaluate((id) => { const r = document.getElementById(id); r.p271ep.stopTour(); return r.p271ep.n; }, id);
      for (let i = 0; i < n; i++) { await p.evaluate(([id, i]) => document.getElementById(id).p271ep.show(i, true), [id, (i + 1) % n]);
        const t0 = Date.now(); while (Date.now() - t0 < 1400) { await take('type ' + ((i + 1) % n) + ' +' + (Date.now() - t0) + 'ms'); await sleep(80); } }
    } else { await take('rest'); }
    res[id] = { kind, frames, collisions: [...found.values()] };
  }
  await ctx.close(); return { res, errs };
}

// ---------------------------------------------------------------- pops
async function pops(browser, ids) {
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 1000 }, deviceScaleFactor: 1 });
  await ctx.addInitScript(() => { window.__raf = []; const f = () => { window.__raf.push(performance.timeOrigin + performance.now()); requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto('file://' + FILE); await sleep(1500);
  await p.addStyleTag({ content: '#sticky-header{display:none!important}' }).catch(() => {});
  const cdp = await ctx.newCDPSession(p); const res = {};
  for (const id of ids) {
    const kind = await p.evaluate((id) => { const r = document.getElementById(id); r.scrollIntoView({ block: 'center' }); return r.p271 ? 'film' : r.p271ep ? 'ep' : r.querySelector('.p271rg-tabs') ? 'rg' : 'other'; }, id);
    await sleep(600);
    { const h = await p.evaluate((id) => Math.ceil(document.getElementById(id).getBoundingClientRect().height), id); await p.setViewportSize({ width: 1100, height: Math.min(1000, h + 40) });
      await p.evaluate((id) => { const r = document.getElementById(id); window.scrollBy(0, r.getBoundingClientRect().top - 20); }, id); await sleep(300); }
    // stop any autoplay and settle
    await p.evaluate((id) => { const r = document.getElementById(id); if (r.p271) { r.p271.setPlay(false); r.p271.jump(0); } if (r.p271ep) r.p271ep.stopTour(); }, id);
    await sleep(700);
    const box = await p.evaluate((id) => { const b = document.getElementById(id).getBoundingClientRect(); return { x: b.left, y: b.top, w: b.width, h: b.height }; }, id);
    const frames = []; const onF = (f) => { frames.push({ t: f.metadata.timestamp * 1000, d: f.data }); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); };
    cdp.on('Page.screencastFrame', onF);
    await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, everyNthFrame: 1 }); await sleep(400);
    const presses = []; const heights = [];
    const press = async (label, fn, wait) => { const t = Date.now(); await p.evaluate(fn[0], fn[1]); presses.push({ label, t, wait });
      await sleep(wait); const pause = (id) => { const r = document.getElementById(id); if (r.p271) r.p271.setPlay(false); }; await p.evaluate(pause, id);
      await sleep(150); heights.push(await p.evaluate((id) => document.getElementById(id).getBoundingClientRect().height, id)); };
    const click = (sel) => [([id, sel]) => { const b = document.getElementById(id).querySelector(sel); if (b && !b.disabled) b.click(); }, [id, sel]];
    if (kind === 'film') {
      const D = await p.evaluate((id) => JSON.parse(document.getElementById(id).querySelector('script[type="application/json"]').textContent), id);
      const pre = '.' + id;
      await press('play part 1', click(pre + '-play'), D[0][1] * 1000 + 600);
      for (let j = 1; j < D.length; j++) await press('next -> ' + (j + 1), click(pre + '-next'), D[j][1] * 1000 + 700);
      for (let j = D.length - 2; j >= 0; j--) await press('back -> ' + (j + 1), click(pre + '-prev'), D[j][1] * 1000 + 1300);
      await p.evaluate((id) => { const r = document.getElementById(id); r.p271.jump(1e9); }, id); await sleep(400);
      await press('play again from the end', click(pre + '-play'), D[0][1] * 1000 + 1500);
    } else if (kind === 'ep') {
      const n = await p.evaluate((id) => document.getElementById(id).p271ep.n, id);
      for (let i = 1; i <= n; i++) await press('type ' + (i % n + 1), [([id, i]) => document.getElementById(id).p271ep.show(i, true), [id, i % n]], 1500);
    } else if (kind === 'rg') {
      await press('tab: back', click('.p271rg-tabs button:nth-child(2)'), 700);
      await press('tab: front', click('.p271rg-tabs button:nth-child(1)'), 700);
      await press('quiz me', click('.p271rg-btns button'), 700);
      await press('show me', click('.p271rg-btns button'), 1200);
      await press('show me', click('.p271rg-btns button'), 1200);
      await press('end', click('.p271rg-btns button:nth-child(2)'), 700);
    }
    await sleep(300); await cdp.send('Page.stopScreencast');
    frames.sort((x, y) => x.t - y.t);
    const rafT = await p.evaluate(() => { const r = window.__raf; window.__raf = []; return r; }); cdp.off('Page.screencastFrame', onF);
    // decode and diff inside the figure box (browser does the jpeg decoding)
    const an = await ctx.newPage();
    await an.evaluate((box) => { const W = Math.round(box.w), H = Math.round(box.h); window.__b = box; window.__g = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true }); window.__prev = null; }, box);
    const diffs = [];
    for (let i = 0; i < frames.length; i += 12) {
      const part = await an.evaluate(async (ds) => { const out = [], box = window.__b, g = window.__g, W = g.canvas.width, H = g.canvas.height;
        for (const d64 of ds) { const im = await createImageBitmap(await (await fetch('data:image/jpeg;base64,' + d64)).blob());
          g.clearRect(0, 0, W, H); g.drawImage(im, -box.x, -box.y); im.close(); const d = g.getImageData(0, 0, W, H).data, prev = window.__prev; let s = 0, c = 0;
          if (prev) for (let i = 0; i < d.length; i += 4) { const e = Math.abs(d[i] - prev[i]) + Math.abs(d[i + 1] - prev[i + 1]) + Math.abs(d[i + 2] - prev[i + 2]); if (e > 30) { s += e; c++; } }
          out.push([s, c]); window.__prev = d; }
        return out; }, frames.slice(i, i + 12).map((f) => f.d));
      diffs.push(...part); }
    await an.close();
    const rep = []; const T = frames.map((f) => f.t);
    // the seek bar and counter move on every frame of play; they are part of the figure and count like anything else
    const px = Math.round(box.w) * Math.round(box.h);
    presses.forEach((pr, i) => { const t1 = pr.t - 30, t2 = pr.t + pr.wait; const idx = T.map((t, j) => j).filter((j) => T[j] >= t1 && T[j] <= t2);
      if (!idx.length) { rep.push({ label: pr.label, frames: 0 }); return; }
      const ds = idx.map((j) => diffs[j][0]), cs = idx.map((j) => diffs[j][1]); const tot = ds.reduce((a, b) => a + b, 0); const mx = Math.max(...ds);
      let gap = 0, rgap = 0;
      for (let q = 1; q < idx.length; q++) { const dt = T[idx[q]] - T[idx[q - 1]]; if (diffs[idx[q]][0] > tot * .02 && diffs[idx[q - 1]][0] > 0 && dt > gap) {
        gap = dt; const rr = rafT.filter((x) => x >= T[idx[q - 1]] - 5 && x <= T[idx[q]] + 5); let m = 0; for (let z = 1; z < rr.length; z++) m = Math.max(m, rr[z] - rr[z - 1]);
        if (rr.length < 2) m = dt; rgap = Math.max(rgap, m); } }
      // a big one-frame change counts only when it arrived one normal frame after the last (a long capture gap under load
      // lumps several smooth frames together; that is reported as a gap, not as a pop)
      // the reference time is the frame before, or the press when the picture was still before it
      let big = 0; for (let q = 0; q < idx.length; q++) { const prevT = q ? T[idx[q - 1]] : -1e15, idle = !q || cs[q - 1] < px * .0005;
        const ref = idle ? Math.max(prevT, pr.t) : prevT;
        // a pop is a spike: in a smooth change the nearest moving frames change about as much (capture jitter can lump two
        // frames into one and leave an empty one beside it, so the neighbours are the two moving frames on each side)
        const near = []; for (let z = q - 1; z >= 0 && near.length < 2; z--) if (cs[z] >= px * .0005) near.push(cs[z]);
        const after = []; for (let z = q + 1; z < idx.length && after.length < 2; z++) if (cs[z] >= px * .0005) after.push(cs[z]);
        const nbs = near.concat(after).sort((x, y) => x - y), nb = nbs.length ? nbs[Math.floor((nbs.length - 1) / 2)] : 0;
        if (T[idx[q]] - ref <= 50 && cs[q] > 3 * nb) big = Math.max(big, cs[q] / px); }
      rep.push({ label: pr.label, frames: idx.length, share: tot ? +(mx / tot).toFixed(3) : 0, maxFramePx: +(big * 100).toFixed(2) + '%', gapMs: Math.round(gap), pageFrameGapMs: Math.round(rgap),
        pop: tot > 2e5 && (mx / tot > .4 || big > .025), slow: rgap > 50, series: cs.map((c, q) => [Math.round(T[idx[q]] - pr.t), +(c / px * 100).toFixed(2)]), height: heights[i] }); });
    res[id] = { kind, presses: rep, heights: [...new Set(heights.map((h) => Math.round(h * 10) / 10))] };
  }
  await ctx.close(); return { res, errs };
}

(async () => {
  const browser = await chromium.launch({ proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined });
  const probe = await browser.newPage(); await probe.goto('file://' + FILE); await sleep(800);
  let ids = await probe.evaluate(() => [...document.querySelectorAll('[id^="p271"]')].map((e) => e.id)); await probe.close();
  if (ONLY) ids = ids.filter((i) => ONLY.includes(i));
  const report = { file: FILE, ids };
  if (DO_COLL) for (const w of [1100, 390]) { const { res, errs } = await collisions(browser, w, ids); report['coll' + w] = res; if (errs.length) report['errs' + w] = errs; }
  if (DO_POPS) { const { res, errs } = await pops(browser, ids); report.pops = res; if (errs.length) report.errsPops = errs; }
  await browser.close();
  // summary
  for (const id of ids) {
    const c1 = DO_COLL ? report.coll1100[id].collisions : [], c3 = DO_COLL ? report.coll390[id].collisions : [];
    const pp = DO_POPS ? report.pops[id] : null; const np = pp ? pp.presses.filter((x) => x.pop).length : '-'; const ns = pp ? pp.presses.filter((x) => x.slow).length : '-';
    console.log(`${id}: collisions 1100=${c1.length} 390=${c3.length}  pops=${np}${pp ? '/' + pp.presses.length + ' presses (slow-frame presses ' + ns + '), heights ' + JSON.stringify(pp.heights) : ''}`);
    for (const c of c1) console.log(`   1100 "${c.label}" at ${c.at} line ${c.line || ''} (${c.when}, ${c.n} frames)`);
    for (const c of c3) console.log(`   390  "${c.label}" at ${c.at} line ${c.line || ''} (${c.when}, ${c.n} frames)`);
    if (pp) for (const x of pp.presses) if (x.pop) console.log(`   POP ${x.label}: share ${x.share}, biggest frame ${x.maxFramePx} of the box, page frame gap ${x.pageFrameGapMs}ms (capture gap ${x.gapMs}ms), ${x.frames} frames`);
  }
  for (const k of Object.keys(report)) if (k.startsWith('errs')) console.log(k, report[k]);
  const outp = opt('--json'); if (outp) fs.writeFileSync(outp, JSON.stringify(report, null, 1));
})();
