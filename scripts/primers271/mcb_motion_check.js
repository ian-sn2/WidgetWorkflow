// Motion and collision check for the MCB primer figures (the mcb_common.py stepper), round 2 (2026-12-10).
//
//   NODE_PATH=$(npm root -g) node scripts/primers271/mcb_motion_check.js PAGE.html OUTDIR [ids,comma,separated]
//
// For every figure (div[id^=mcb]) at 1100px and 390px it presses Next through every step, Back through every
// step and every scenario button, and:
//  * collisions: about every 80 ms through each transition and at rest, every visible SVG text's box (inflated
//    1px) is tested against points sampled every 1.5px along every visible stroked element. A point is excused
//    only where an opaque filled shape painted over the line (later in the document) covers it: a pill under a label. Prints each colliding (label, line) pair once per figure.
//  * motion (a separate 1100px pass, so the sampling does not starve the recorder): records with a CDP screencast (PNG, everyNthFrame 1) and writes
//    OUTDIR/<id>/frames + meta.json (frame timestamps, the click times and the figure box at every step), for
//    mcb_motion_pops.py to score; also records the figure's height at every step.
//  * page frames (a first 1100px pass with nothing recording): the longest gap between requestAnimationFrame
//    callbacks in the 1.6 s after each click, the click made from inside the page. The screencast itself stalls
//    the renderer by up to ~150 ms, so its gaps are the recorder's; this says whether the page ever drops a frame.
const { chromium } = require('playwright');
const fs = require('fs');
const [file, out, only] = process.argv.slice(2);
const sleep = ms => new Promise(r => setTimeout(r, ms));

const COLLIDE = (id) => {
  const root = document.getElementById(id);
  const sc = [...root.querySelectorAll(`.${id}-sc`)].find(e => !e.hidden);
  const svg = [...sc.querySelectorAll('svg')].find(s => s.getBoundingClientRect().width > 0);
  if (!svg) return [];
  const eff = el => { let o = 1; for (let e = el; e && e !== svg.parentNode; e = e.parentNode) { const cs = getComputedStyle(e);
    if (cs.display === 'none' || cs.visibility === 'hidden') return 0; o *= +cs.opacity; } return o; };
  const texts = [...svg.querySelectorAll('text')].filter(t => eff(t) > .05 && t.textContent.trim()).map(t => {
    const r = t.getBoundingClientRect(); return { t, x0: r.left - 1, y0: r.top - 1, x1: r.right + 1, y1: r.bottom + 1, s: t.textContent.trim() }; });
  const shapes = 'path,line,polyline,polygon,circle,ellipse,rect';
  const strokes = [...svg.querySelectorAll(shapes)].filter(e => { const cs = getComputedStyle(e);
    return cs.stroke !== 'none' && parseFloat(cs.strokeWidth) > 0 && +cs.strokeOpacity > .05 && eff(e) > .05; });
  // an opaque fill covers a line when it is opaque relative to the line: opacity shared with the line (a group
  // both sit in, fading together) is composited as one layer and does not let the line show through
  const relEff = (c, line) => { let o = 1; for (let e = c; e && !e.contains(line); e = e.parentNode) o *= +getComputedStyle(e).opacity; return o; };
  const covers = new Set([...svg.querySelectorAll(shapes)].filter(e => { const cs = getComputedStyle(e);
    return cs.fill !== 'none' && +cs.fillOpacity > .8 && eff(e) > .05; }));
  const hits = [];
  for (const e of strokes) {
    const b = e.getBoundingClientRect();
    const near = texts.filter(T => !(b.right < T.x0 || b.left > T.x1 || b.bottom < T.y0 || b.top > T.y1));
    if (!near.length) continue;
    const m = e.getScreenCTM(); let L;
    try { L = e.getTotalLength(); } catch (_) { continue; }
    const scale = Math.hypot(m.a, m.b) || 1, n = Math.max(2, Math.ceil(L * scale / 1.5));
    const seen = new Set();
    for (let i = 0; i <= n; i++) {
      const p = e.getPointAtLength(L * i / n).matrixTransform(m);
      for (const T of near) {
        if (seen.has(T) || p.x < T.x0 || p.x > T.x1 || p.y < T.y0 || p.y > T.y1) continue;
        // covered here by an opaque shape painted after (so above) the line?
        const above = [...covers].some(x => x !== e && (e.compareDocumentPosition(x) & Node.DOCUMENT_POSITION_FOLLOWING)
          && !(e.compareDocumentPosition(x) & Node.DOCUMENT_POSITION_CONTAINED_BY) && relEff(x, e) > .8
          && x.isPointInFill(new DOMPoint(p.x, p.y).matrixTransform(x.getScreenCTM().inverse())));
        if (above) continue;
        seen.add(T);
        const d = e.tagName + (e.getAttribute('d') ? ' ' + e.getAttribute('d').slice(0, 28) : '') + (e.getAttribute('stroke') ? ' ' + e.getAttribute('stroke') : '');
        hits.push(`"${T.s.slice(0, 40)}" x ${d}`);
      }
    }
  }
  return hits;
};

(async () => {
  const b = await chromium.launch({ proxy: { server: process.env.HTTPS_PROXY } });
  const report = {};
  // MCB_PASSES=rec (or raf,col...) runs only those passes
  const want = (process.env.MCB_PASSES || 'raf,rec,col').split(',');
  for (const [mode, W] of [['raf', 1100], ['rec', 1100], ['col', 1100], ['col', 390]].filter(([m]) => want.includes(m))) {
    const ctx = await b.newContext({ viewport: { width: W, height: W > 700 ? 1250 : 844 }, deviceScaleFactor: 1 });
    const p = await ctx.newPage();
    p.on('pageerror', e => console.log('PAGE ERROR', e.message));
    await p.goto('file://' + file, { waitUntil: 'load' });
    await sleep(1200);
    let ids = await p.$$eval('div[id^=mcb]', els => els.map(e => e.id));
    if (only) ids = ids.filter(i => only.split(',').includes(i));
    for (const id of ids) {
      const R = report[id] = report[id] || { collisions: {}, heights: [] };
      const el = await p.$('#' + id);
      await el.evaluate(e => e.scrollIntoView({ block: 'center' }));
      await sleep(400);
      const btn = s => p.$(`#${id} .${id}-${s}`);
      const play = await btn('play');
      if ((await play.textContent()) === 'Pause') await play.click();
      const back = await btn('back'), next = await btn('next');
      while (!(await back.isDisabled())) await back.click();
      await sleep(900);
      const scen = await p.$$(`#${id} .${id}-scen button`);
      let cdp = null; const frames = [], clicks = [], dir = `${out}/${id}`;
      if (mode === 'rec') {
        fs.mkdirSync(dir + '/frames', { recursive: true });
        cdp = await ctx.newCDPSession(p);
        cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp);
          fs.writeFileSync(`${dir}/frames/${String(frames.length).padStart(5, '0')}.png`, Buffer.from(f.data, 'base64'));
          cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
        await cdp.send('Page.startScreencast', { format: 'png', everyNthFrame: 1 });
        await sleep(500);
      }
      const sample = async (label) => {
        if (mode === 'raf') return;
        if (mode === 'rec') { await sleep(1600); R.heights.push(Math.round((await el.boundingBox()).height)); return; }
        for (let t = 0; t <= 1600; t += 80) {
          const h = await p.evaluate(COLLIDE, id);
          for (const x of h) R.collisions[`${W}px ${x}`] = (R.collisions[`${W}px ${x}`] || label);
          await sleep(Math.max(0, 80 - 25));
        }
      };
      // the click's time as the page saw it (same clock as the screencast's timestamps), not when the driver began
      await p.evaluate(() => { if (!window.__mcbclk) { window.__mcbclk = []; document.addEventListener('click', () => window.__mcbclk.push(Date.now() / 1000), true); } });
      const press = async (h, label) => {
        if (mode === 'raf') {
          // the page's own frame clock, with nothing recording and the click made from inside the page: the
          // longest gap between requestAnimationFrame callbacks over the 1.6 s after the click
          await h.evaluate(btn => { window.__btn = btn; });
          const g = await p.evaluate(() => new Promise(res => { const r = [], t0 = performance.now();
            const f = now => { r.push(now); if (now - t0 < 1600) requestAnimationFrame(f);
              else { let g = 0; for (let i = 1; i < r.length; i++) g = Math.max(g, r[i] - r[i - 1]); res(Math.round(g)); } };
            requestAnimationFrame(f); setTimeout(() => window.__btn.click(), 50); }));
          R.raf = Math.max(R.raf || 0, g); return;
        }
        const before = Date.now() / 1000; await h.click();
        const t = await p.evaluate(() => window.__mcbclk[window.__mcbclk.length - 1]);
        clicks.push([t && t >= before - .5 ? t : before, label]); await sample(label); };
      for (let s = 0; s < Math.max(1, scen.length); s++) {
        if (scen.length) { if (s) await press(scen[s], `scene ${s}`); else { await scen[0].click(); await sleep(900); } }
        await sample(`scene ${s} step 0`);
        let k = 0;
        while (!(await next.isDisabled())) { k++; await press(next, `scene ${s} step ${k}`); }
        while (!(await back.isDisabled())) { k--; await press(back, `scene ${s} back to ${k}`); }
      }
      if (cdp) {
        await cdp.send('Page.stopScreencast'); await sleep(200);
        const box = await el.boundingBox();
        fs.writeFileSync(`${dir}/meta.json`, JSON.stringify({ frames, clicks, box, dpr: 1 }));
      }
    }
    await ctx.close();
  }
  await b.close();
  for (const [id, R] of Object.entries(report)) {
    const c = Object.entries(R.collisions);
    const hs = [...new Set(R.heights)];
    console.log(`${id}: ${c.length} collision(s); heights ${hs.join('/')}; longest page frame ${R.raf} ms`);
    for (const [k, v] of c) console.log(`   ${k}   [${v}]`);
  }
})();
