/* sn-timeline v1.2 -- an interactive timeline for Smokin' Notes pages (Ian, 2026-12-02).

   Markup:  a div of class "sntl" holding one JSON script block (type application/json) with the config.
   Config:
     kicker, title, lede            heading text (divs, not headings, so the page's contents box ignores them)
     start, end                     the track's span in decimal years (2007.85 = Nov 2007)
     scale: [[year, frac], ...]     optional piecewise scale (a long quiet stretch takes little room)
     ticks: [year, ...]             the years printed under the track
     breaks: [year, ...]            where to draw a zigzag (inside a compressed stretch of the scale)
     eras: [{from, to, label, tone}]  tone: grey | blue | teal | gold | orange | red
     stats: [{key, label, max}]     the running panel; each event may set stats: {key: {v, text, note}}
     events: [{t, date, title, text, icon, fig, stats}]
   The track is horizontal at every width; where the box cannot hold every marker it scrolls sideways
   inside the box and keeps the chosen event in view. Date names are placed only where a measured test
   shows they clear every marker, stem, era band and other name.
   Markers are spread so none overlap, each joined by a dashed stem to its true date on the track. */
(function () {
  "use strict";
  var ICON = {
    flag: "M5 21V4M5 4h11l-2 4 2 4H5",
    store: "M3 10l2-6h14l2 6M4 10h16M5 10v10h14V10M10 20v-5h4v5",
    down: "M3 7l6 6 4-4 8 8M21 11v6h-6",
    up: "M3 17l6-6 4 4 8-8M21 13V7h-6",
    law: "M12 4v16M7 20h10M5 8h14M5 8l-3 6h6zM19 8l-3 6h6z",
    factory: "M3 21V10l6 4V10l6 4V6h6v15z",
    search: "M10 17a7 7 0 1 1 0-14 7 7 0 0 1 0 14zM15 15l6 6",
    money: "M12 3v18M17 7H9.5a3 3 0 0 0 0 6h5a3 3 0 0 1 0 6H6",
    home: "M3 11l9-7 9 7M5 10v10h14V10M10 20v-6h4v6",
    globe: "M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18zM3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18",
    alert: "M12 3l10 18H2zM12 10v5M12 18v.5",
    check: "M4 12l5 5L20 6",
    people: "M8 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM16 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM2 20c0-3 3-5 6-5s6 2 6 5M14 15c3 0 8 1 8 5",
    leaf: "M12 21V11M12 11C12 6 8 3 3 3c0 5 4 8 9 8zM12 14c0-4 3-7 9-7 0 5-4 7-9 7z",
    bolt: "M13 2L4 14h7l-1 8 9-12h-7z",
    tag: "M3 12V3h9l9 9-9 9zM7.5 7.5h.01",
    box: "M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10",
    exit: "M14 4h5v16h-5M10 8l-4 4 4 4M6 12h10",
    star: "M12 3l2.7 5.6 6.3.9-4.5 4.4 1 6.1-5.5-2.9-5.5 2.9 1-6.1L3 9.5l6.3-.9z",
    pack: "M7 3h10l2 5v13H5V8zM5 8h14M10 12h4"
  };
  var TONE = { grey: ["#e5e7eb", "#374151"], blue: ["#dbeafe", "#1e3a8a"], teal: ["#ccfbf1", "#115e59"],
               gold: ["#fef3c7", "#854d0e"], orange: ["#ffedd5", "#9a3412"], red: ["#fee2e2", "#991b1b"],
               purple: ["#ede9fe", "#5b21b6"] };
  var ACC = { grey: "#64748b", blue: "#1d4ed8", teal: "#0f766e", gold: "#b45309", orange: "#c2410c", red: "#dc2626", purple: "#6d28d9" };
  var SVGNS = "http://www.w3.org/2000/svg";

  function h(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function s(tag, attrs) { var e = document.createElementNS(SVGNS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); return e; }
  function icon(name) {
    var svg = s("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" });
    svg.appendChild(s("path", { d: ICON[name] || ICON.star }));
    return svg;
  }

  function Timeline(root) {
    var cfg = JSON.parse(root.querySelector('script[type="application/json"]').textContent);
    this.root = root; this.cfg = cfg; this.ev = cfg.events.slice().sort(function (a, b) { return a.t - b.t; });
    this.cur = 0; this.timer = null; this.dwell = cfg.dwell || 4200; this.mode = null;
    root.style.setProperty("--tl-dwell", this.dwell + "ms");
    var self = this;
    // heading: the title, then one line carrying the kicker and the lede
    var head = h("div", "sntl-head");
    head.appendChild(h("div", "sntl-title", cfg.title || ""));
    var sub = h("div", "sntl-lede");
    if (cfg.kicker) sub.appendChild(h("span", "sntl-kicker", cfg.kicker));
    if (cfg.lede) sub.appendChild(document.createTextNode(cfg.lede));
    head.appendChild(sub);
    root.appendChild(head);
    this.body = h("div", "sntl-body"); root.appendChild(this.body);
    // the foot: the card beside a side column of running stats and controls
    this.foot = h("div", "sntl-foot");
    this.card = h("div", "sntl-card"); this.card.setAttribute("aria-live", "polite");
    this.side = h("div", "sntl-side");
    this.statsBox = h("div", "sntl-stats"); this.statEls = {};
    (cfg.stats || []).forEach(function (st) {
      var row = h("div", "sntl-stat"), top = h("div", "sntl-stat-top"), lab = h("span", "sntl-stat-label", st.label), val = h("span", "sntl-stat-val", "—");
      var bar = h("div", "sntl-stat-bar"), fill = h("div", "sntl-stat-fill"), note = h("div", "sntl-stat-note", "");
      if (st.color) fill.style.background = st.color;
      top.appendChild(lab); top.appendChild(val); bar.appendChild(fill); row.appendChild(top); row.appendChild(bar); row.appendChild(note);
      self.statsBox.appendChild(row); self.statEls[st.key] = { val: val, fill: fill, note: note, max: st.max };
    });
    var ctrl = h("div", "sntl-ctrl");
    this.prevB = h("button", "", "◀"); this.playB = h("button", "sntl-play", "▶ Play"); this.nextB = h("button", "", "▶");
    this.prevB.setAttribute("aria-label", "Previous event"); this.nextB.setAttribute("aria-label", "Next event");
    [this.prevB, this.playB, this.nextB].forEach(function (b) { b.type = "button"; });
    this.prevB.onclick = function () { self.stop(); self.go(self.cur - 1); };
    this.nextB.onclick = function () { self.stop(); self.go(self.cur + 1); };
    this.playB.onclick = function () { self.timer ? self.stop() : self.play(); };
    ctrl.appendChild(this.prevB); ctrl.appendChild(this.playB); ctrl.appendChild(this.nextB);
    if (cfg.stats && cfg.stats.length) this.side.appendChild(this.statsBox);
    this.side.appendChild(ctrl);
    this.pbar = h("div", "sntl-pbar"); this.pbar.appendChild(h("i"));
    this.layout();
    if (window.ResizeObserver) new ResizeObserver(function () { self.layout(); }).observe(root);
    else window.addEventListener("resize", function () { self.layout(); });
    // names are measured, so measure again once the web font has arrived
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { self.mode = null; self.layout(); });
  }

  Timeline.prototype.frac = function (t) {
    var c = this.cfg, sc = c.scale || [[c.start, 0], [c.end, 1]];
    if (t <= sc[0][0]) return sc[0][1];
    for (var i = 0; i < sc.length - 1; i++)
      if (t <= sc[i + 1][0]) return sc[i][1] + (t - sc[i][0]) / (sc[i + 1][0] - sc[i][0]) * (sc[i + 1][1] - sc[i][1]);
    return sc[sc.length - 1][1];
  };
  Timeline.prototype.eraOf = function (t) {
    var e = this.cfg.eras || [];
    for (var i = e.length - 1; i >= 0; i--) if (t >= e[i].from && t <= e[i].to) return e[i];
    return null;
  };

  Timeline.prototype.layout = function () {
    var w = this.root.clientWidth;
    if (!w) return;
    if (this.mode && Math.abs(w - this.lastW) < 4) return;
    this.mode = "track"; this.lastW = w;
    this.body.innerHTML = ""; this.foot.innerHTML = "";
    this.root.classList.toggle("sntl-narrow", w < 600);
    this.buildTrack();
    this.foot.appendChild(this.card); this.foot.appendChild(this.side); this.root.appendChild(this.foot);
    this.go(this.cur, true);
  };

  // geometry helpers for the collision tests
  function boxHit(a, b, pad) { return !(a.r + pad <= b.l || a.l - pad >= b.r || a.b + pad <= b.t || a.t - pad >= b.b); }
  function circBox(c, b, pad) {
    var dx = Math.max(b.l - c.x, 0, c.x - b.r), dy = Math.max(b.t - c.y, 0, c.y - b.b);
    return dx * dx + dy * dy < (c.r + pad) * (c.r + pad);
  }
  function segBox(s, b, pad) {             // does a segment pass through a padded box (sampled every 2px)
    var n = Math.max(2, Math.ceil(Math.hypot(s.x2 - s.x1, s.y2 - s.y1) / 2));
    for (var i = 0; i <= n; i++) {
      var x = s.x1 + (s.x2 - s.x1) * i / n, y = s.y1 + (s.y2 - s.y1) * i / n;
      if (x > b.l - pad && x < b.r + pad && y > b.t - pad && y < b.b + pad) return true;
    }
    return false;
  }
  // a stem is an elbow: down from its marker to just above the track, then to its true date
  var KNEE = 7;
  function elbow(x0, y0, tx, axy) { return [{ x1: x0, y1: y0, x2: x0, y2: axy - KNEE }, { x1: x0, y1: axy - KNEE, x2: tx, y2: axy - 2 }]; }
  function anyHit(segs, f) { for (var i = 0; i < segs.length; i++) if (f(segs[i])) return true; return false; }
  function segCirc(s, c, pad) {
    var vx = s.x2 - s.x1, vy = s.y2 - s.y1, L2 = vx * vx + vy * vy || 1;
    var u = Math.max(0, Math.min(1, ((c.x - s.x1) * vx + (c.y - s.y1) * vy) / L2));
    return Math.hypot(s.x1 + u * vx - c.x, s.y1 + u * vy - c.y) < c.r + pad;
  }

  var G = { ERA: 22, NODE_R: 16, CUR_R: 20, LBL_H: 14, UP: 62, LOW: 104, AXY: 148 };

  Timeline.prototype.buildTrack = function () {
    var self = this, cfg = this.cfg, ev = this.ev;
    // the track is always horizontal; where the box is too narrow for every marker, it scrolls sideways inside it
    var wrap = h("div", "sntl-scroll"), stage = h("div", "sntl-stage"); stage.tabIndex = 0;
    stage.setAttribute("role", "group"); stage.setAttribute("aria-label", (cfg.title || "Timeline") + ": use the arrow keys to move between events");
    wrap.appendChild(stage); this.body.appendChild(wrap); this.wrap = wrap;
    // markers: two lanes, spread so no two overlap and no stem passes behind another marker. Try wider
    // spacing and the other lane order until that holds; a narrow box widens the track (it scrolls) instead.
    var n = ev.length, GAP2 = 2 * G.CUR_R + 6, best = null, AXY = G.AXY, PAD = 22, narrow = wrap.clientWidth < 600;
    for (var GAP1 = 24; GAP1 <= 48 && !(best && best.bad === 0); GAP1 += 4) {
      var Wt = Math.max(wrap.clientWidth, narrow ? Math.ceil(n * Math.max(GAP1, GAP2 / 1.6)) + 2 * PAD : 0);
      if (!narrow && n * GAP1 > Wt - 2 * PAD + 10) break;
      for (var par = 0; par < 2; par++) {
        var Lt = PAD, Rt = Wt - PAD, Xt = function (t) { return Lt + self.frac(t) * (Rt - Lt); };
        var x = ev.map(function (e) { return Xt(e.t); });
        for (var i = 1; i < n; i++) {
          x[i] = Math.max(x[i], x[i - 1] + GAP1);
          if (i > 1) x[i] = Math.max(x[i], x[i - 2] + GAP2);
        }
        for (i = n - 1; i >= 0; i--) {
          var lim = Rt - 2;
          if (i < n - 1) lim = Math.min(lim, x[i + 1] - GAP1);
          if (i < n - 2) lim = Math.min(lim, x[i + 2] - GAP2);
          x[i] = Math.min(x[i], lim);
        }
        for (i = 0; i < n; i++) x[i] = Math.max(x[i], Lt - 2);
        var ny = ev.map(function (e, k) { return (k + par) % 2 ? G.UP : G.LOW; }), bad = 0;
        ev.forEach(function (e, k) {
          var st = elbow(x[k], ny[k] + G.NODE_R, Xt(e.t), AXY);
          for (var j = 0; j < n; j++) if (j !== k && anyHit(st, function (g) { return segCirc(g, { x: x[j], y: ny[j], r: G.CUR_R }, 1); })) bad++;
        });
        if (!best || bad < best.bad) best = { bad: bad, x: x, ny: ny, W: Wt, par: par };
        if (bad === 0) break;
      }
    }
    var x = best.x, ny = best.ny, UPPER = function (k) { return ny[k] === G.UP; };
    if (best.W > wrap.clientWidth) stage.style.width = best.W + "px";
    var W = stage.offsetWidth, L = PAD, R = W - PAD;
    var X = function (t) { return L + self.frac(t) * (R - L); };
    // eras: a legend of equal segments across the top, so every name can be read; the current one is
    // highlighted, and its stretch of the track is shaded so the legend still points at the dates
    var eras = cfg.eras || [], EG = 4, ew = eras.length ? (R - L - EG * (eras.length - 1)) / eras.length : 0;
    eras.forEach(function (e, i) {
      var d = h("div", "sntl-era"), sp = h("span", "", e.label);
      d.style.left = (L + i * (ew + EG)) + "px"; d.style.width = ew + "px";
      d.title = e.label; d.appendChild(sp); stage.appendChild(d); e._el = d;
      if (sp.offsetWidth > ew - 8) sp.style.visibility = "hidden";
    });
    var svg = s("svg", { "class": "sntl-lines" });
    svg.appendChild(s("line", { "class": "sntl-axis", x1: L, y1: AXY, x2: R, y2: AXY }));
    this.prog = s("line", { "class": "sntl-prog", x1: L, y1: AXY, x2: L, y2: AXY });
    eras.forEach(function (e) {
      var r = s("rect", { "class": "sntl-espan", x: X(e.from), y: AXY - 7, width: Math.max(2, X(e.to) - X(e.from)), height: 14, rx: 7 });
      svg.insertBefore(r, svg.firstChild); e._span = r;
    });
    svg.appendChild(this.prog);
    (cfg.breaks || []).forEach(function (yr) {
      var bx = X(yr);
      svg.appendChild(s("line", { "class": "sntl-brk", x1: bx - 6, y1: AXY, x2: bx + 6, y2: AXY }));
      svg.appendChild(s("path", { "class": "sntl-brk2", d: "M" + (bx - 7) + " " + (AXY + 7) + "l4 -14M" + (bx + 1) + " " + (AXY + 7) + "l4 -14" }));
    });
    // year ticks: each printed only where it clears the one before
    var lastR = -1e9;
    (cfg.ticks || []).forEach(function (t) {
      var tx = X(t);
      svg.appendChild(s("line", { "class": "sntl-tick", x1: tx, y1: AXY + 4, x2: tx, y2: AXY + 9 }));
      var lab = h("div", "sntl-year", String(t)); lab.style.left = tx + "px"; stage.appendChild(lab);
      var w = lab.offsetWidth;
      if (tx - w / 2 < lastR + 6) lab.style.visibility = "hidden"; else lastR = tx + w / 2;
    });
    // date names: measured, then shown only where they clear every marker, stem, band and other name
    var circ = ev.map(function (e, k) { return { x: x[k], y: ny[k], r: G.CUR_R }; });
    var labs = ev.map(function (e, k) {
      var nl = h("div", "sntl-nlabel", e.short || e.date); stage.appendChild(nl);
      var w = nl.offsetWidth, top = UPPER(k) ? ny[k] - G.CUR_R - 2 - G.LBL_H : ny[k] + G.CUR_R + 2;
      nl.style.left = x[k] + "px"; nl.style.top = top + "px";
      return { el: nl, box: { l: x[k] - w / 2, r: x[k] + w / 2, t: top, b: top + G.LBL_H }, on: false };
    });
    // each stem leaves from under its own name when the name sits below the marker
    var stems = ev.map(function (e, k) { return elbow(x[k], ny[k] + G.NODE_R, X(e.t), AXY); });
    // order: first, last, then the rest in turn, so the two ends are always named
    var order = [0, n - 1]; for (i = 1; i < n - 1; i++) order.push(i);
    var placed = [];
    order.forEach(function (k) {
      var b = labs[k].box, ok = b.l >= 0 && b.r <= W && b.t >= G.ERA + 2 && b.b <= AXY - 4;
      for (var j = 0; ok && j < n; j++) {
        if (j !== k && circBox(circ[j], b, 2)) ok = false;
        if (ok && j !== k && anyHit(stems[j], function (g) { return segBox(g, b, 2); })) ok = false;
      }
      placed.forEach(function (p) { if (ok && boxHit(p, b, 4)) ok = false; });
      if (ok) { placed.push(b); labs[k].on = true; } else labs[k].el.style.display = "none";
    });
    // a name below its marker: start the stem under the name, so the line never runs through it
    ev.forEach(function (e, k) { if (labs[k].on && !UPPER(k)) stems[k][0].y1 = labs[k].box.b + 1; });
    // stems must not cross another marker; report it so a builder can catch it
    stems.forEach(function (st, k) {
      for (var j = 0; j < n; j++) if (j !== k && anyHit(st, function (g) { return segCirc(g, circ[j], 1); })) console.warn("sn-timeline: stem " + ev[k].date + " crosses " + ev[j].date);
    });
    this.nodes = []; this.stems = []; this.dots = []; this.nlabs = labs.map(function (l) { return l.el; });
    ev.forEach(function (e, k) {
      var st = stems[k];
      var stem = s("polyline", { "class": "sntl-stem", points: [st[0].x1, st[0].y1, st[0].x2, st[0].y2, st[1].x2, AXY].join(" ") });
      var dot = s("circle", { "class": "sntl-dot", cx: st[1].x2, cy: AXY, r: 4 });
      svg.appendChild(stem); svg.appendChild(dot); self.stems.push(stem); self.dots.push(dot);
      var b = h("button", "sntl-node"); b.type = "button"; b.style.left = x[k] + "px"; b.style.top = ny[k] + "px";
      b.setAttribute("aria-label", e.date + ": " + e.title); b.title = e.date + " · " + e.title;
      b.appendChild(icon(e.icon)); b.onclick = function () { self.stop(); self.go(k); };
      stage.appendChild(b); self.nodes.push(b);
    });
    stage.insertBefore(svg, stage.firstChild);
    this.X = X; this.nodeX = x;
    this.geom = { labels: labs.map(function (l) { return l.on ? l.box : null; }), circles: circ, stems: stems };
    stage.onkeydown = function (k) {
      if (k.key === "ArrowRight") { self.stop(); self.go(self.cur + 1); k.preventDefault(); }
      if (k.key === "ArrowLeft") { self.stop(); self.go(self.cur - 1); k.preventDefault(); }
    };
  };

  Timeline.prototype.go = function (k, quiet) {
    var self = this, n = this.ev.length;
    k = Math.max(0, Math.min(n - 1, k)); var moved = k !== this.cur; this.cur = k;
    var e = this.ev[k], era = this.eraOf(e.t), acc = era ? ACC[era.tone] : "#1d4ed8";
    this.root.style.setProperty("--tl-acc", acc);
    this.card.innerHTML = "";
    var inner = h("div", quiet ? "" : "sntl-card-in"), top = h("div", "sntl-card-top");
    top.appendChild(h("span", "sntl-date", e.date));
    if (era) { var tn = TONE[era.tone] || TONE.grey, chip = h("span", "sntl-chip", era.label); chip.style.background = tn[0]; chip.style.color = tn[1]; top.appendChild(chip); }
    top.appendChild(h("span", "sntl-count", (k + 1) + " / " + n));
    inner.appendChild(top); inner.appendChild(h("div", "sntl-etitle", e.title));
    var p = h("p", "sntl-etext", e.text);
    if (e.fig) { p.appendChild(document.createTextNode(" ")); p.appendChild(h("span", "sntl-fig", e.fig)); }
    inner.appendChild(p);
    this.card.appendChild(inner); this.card.appendChild(this.pbar);
    {
      this.nodes.forEach(function (b, i) { b.classList.toggle("cur", i === k); b.classList.toggle("past", i < k); b.setAttribute("aria-pressed", i === k ? "true" : "false"); });
      this.nlabs.forEach(function (l, i) { l.classList.toggle("cur", i === k); });
      this.stems.forEach(function (st, i) { st.setAttribute("class", "sntl-stem" + (i === k ? " cur" : i < k ? " past" : "")); });
      this.dots.forEach(function (d, i) { d.setAttribute("class", "sntl-dot" + (i <= k ? " past" : "")); });
      this.prog.setAttribute("x2", this.X(e.t));
      (this.cfg.eras || []).forEach(function (er) {
        if (er._el) er._el.classList.toggle("on", er === era);
        if (er._span) er._span.setAttribute("class", "sntl-espan" + (er === era ? " on" : ""));
      });
      var wr = this.wrap;
      if (wr.scrollWidth > wr.clientWidth + 1) {
        var target = Math.max(0, this.nodeX[k] - wr.clientWidth / 2);
        if (wr.scrollTo) wr.scrollTo({ left: target, behavior: quiet ? "auto" : "smooth" }); else wr.scrollLeft = target;
      }
    }
    Object.keys(this.statEls).forEach(function (key) {
      var se = self.statEls[key], val = null;
      for (var i = k; i >= 0; i--) if (self.ev[i].stats && self.ev[i].stats[key]) { val = self.ev[i].stats[key]; break; }
      var text = val ? val.text : "—";
      if (se.val.textContent !== text) {
        se.val.textContent = text;
        if (!quiet) { se.val.classList.add("bump"); setTimeout(function () { se.val.classList.remove("bump"); }, 600); }
      }
      se.fill.style.width = val && se.max && val.v != null ? Math.max(2, Math.min(100, val.v / se.max * 100)) + "%" : "0";
      se.note.textContent = val && val.note ? val.note : "";
    });
    this.prevB.disabled = k === 0; this.nextB.disabled = k === n - 1;
  };

  Timeline.prototype.play = function () {
    var self = this;
    if (this.cur >= this.ev.length - 1) this.go(0);
    this.root.classList.add("playing"); this.playB.textContent = "❚❚ Pause";
    var step = function () {
      var bar = self.pbar.firstChild; bar.style.animation = "none"; void bar.offsetWidth; bar.style.animation = "";
      self.timer = setTimeout(function () {
        if (self.cur >= self.ev.length - 1) { self.stop(); return; }
        self.go(self.cur + 1); step();
      }, self.dwell);
    };
    step();
  };
  Timeline.prototype.stop = function () {
    if (this.timer) clearTimeout(this.timer);
    this.timer = null; this.root.classList.remove("playing"); this.playB.textContent = "▶ Play";
  };

  function init() {
    document.querySelectorAll(".sntl:not([data-tl-ready])").forEach(function (el) {
      el.setAttribute("data-tl-ready", "1");
      try { el._tl = new Timeline(el); } catch (e) { console.error("sn-timeline", e); }
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  window.SNTimeline = { init: init };
})();
