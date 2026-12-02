/* sn-timeline v1.0 -- an interactive timeline for Smokin' Notes pages (Ian, 2026-12-02).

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
   Wide containers get the horizontal track; under 600px the same events run down a vertical rail.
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
    // heading and stats
    var head = h("div", "sntl-head"), titles = h("div", "sntl-titles");
    if (cfg.kicker) titles.appendChild(h("div", "sntl-kicker", cfg.kicker));
    titles.appendChild(h("div", "sntl-title", cfg.title || ""));
    if (cfg.lede) titles.appendChild(h("div", "sntl-lede", cfg.lede));
    head.appendChild(titles);
    this.statsBox = h("div", "sntl-stats"); this.statEls = {};
    (cfg.stats || []).forEach(function (st) {
      var row = h("div"), top = h("div", "sntl-stat-top"), lab = h("span", "sntl-stat-label", st.label), val = h("span", "sntl-stat-val", "—");
      var bar = h("div", "sntl-stat-bar"), fill = h("div", "sntl-stat-fill"), note = h("div", "sntl-stat-note", "");
      if (st.color) fill.style.background = st.color;
      top.appendChild(lab); top.appendChild(val); bar.appendChild(fill); row.appendChild(top); row.appendChild(bar); row.appendChild(note);
      self.statsBox.appendChild(row); self.statEls[st.key] = { val: val, fill: fill, note: note, max: st.max, last: null };
    });
    head.appendChild(this.statsBox);
    root.appendChild(head);
    this.body = h("div"); root.appendChild(this.body);
    // card
    this.card = h("div", "sntl-card"); this.card.setAttribute("aria-live", "polite");
    // controls
    var ctrl = h("div", "sntl-ctrl");
    this.prevB = h("button", "", "◀ Back"); this.playB = h("button", "sntl-play", "▶ Play"); this.nextB = h("button", "", "Next ▶");
    this.count = h("span", "sntl-count", "");
    [this.prevB, this.playB, this.nextB].forEach(function (b) { b.type = "button"; });
    this.prevB.onclick = function () { self.stop(); self.go(self.cur - 1); };
    this.nextB.onclick = function () { self.stop(); self.go(self.cur + 1); };
    this.playB.onclick = function () { self.timer ? self.stop() : self.play(); };
    ctrl.appendChild(this.prevB); ctrl.appendChild(this.count); ctrl.appendChild(this.playB); ctrl.appendChild(this.nextB);
    root.appendChild(ctrl);
    this.pbar = h("div", "sntl-pbar"); this.pbar.appendChild(h("i")); root.appendChild(this.pbar);
    this.layout();
    if (window.ResizeObserver) new ResizeObserver(function () { self.layout(); }).observe(root);
    else window.addEventListener("resize", function () { self.layout(); });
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
    var mode = w < 600 ? "list" : "track";
    if (mode === this.mode && mode === "list") return;          // the rail does not depend on width
    if (mode === this.mode && Math.abs(w - this.lastW) < 4) return;
    this.mode = mode; this.lastW = w;
    this.body.innerHTML = "";
    if (mode === "track") this.buildTrack(); else this.buildList();
    this.go(this.cur, true);
  };

  Timeline.prototype.buildTrack = function () {
    var self = this, cfg = this.cfg, ev = this.ev;
    var stage = h("div", "sntl-stage"); stage.tabIndex = 0;
    stage.setAttribute("role", "group"); stage.setAttribute("aria-label", (cfg.title || "Timeline") + ": use the arrow keys to move between events");
    this.body.appendChild(stage); this.body.appendChild(this.card);
    var W = stage.clientWidth, PAD = 24, L = PAD, R = W - PAD, AXY = 184;
    var X = function (t) { return L + self.frac(t) * (R - L); };
    // eras
    (cfg.eras || []).forEach(function (e) {
      var x0 = X(e.from), x1 = X(e.to), d = h("div", "sntl-era"), tn = TONE[e.tone] || TONE.grey;
      d.style.left = (x0 + 1) + "px"; d.style.width = Math.max(4, x1 - x0 - 2) + "px"; d.style.background = tn[0]; d.style.color = tn[1];
      var sp = h("span", "", e.label); d.title = e.label; d.appendChild(sp); stage.appendChild(d); e._el = d;
    });
    // markers: two lanes, spread so that none overlap, then pulled back inside the track
    var n = ev.length, x = ev.map(function (e) { return X(e.t); }), GAP1 = 30, GAP2 = 46;
    for (var i = 1; i < n; i++) {
      x[i] = Math.max(x[i], x[i - 1] + GAP1);
      if (i > 1) x[i] = Math.max(x[i], x[i - 2] + GAP2);
    }
    var hi = R - 4;
    for (i = n - 1; i >= 0; i--) {
      var lim = hi;
      if (i < n - 1) lim = Math.min(lim, x[i + 1] - GAP1);
      if (i < n - 2) lim = Math.min(lim, x[i + 2] - GAP2);
      x[i] = Math.min(x[i], lim);
    }
    for (i = 0; i < n; i++) x[i] = Math.max(x[i], L + 4 + (i ? 0 : 0));
    var LANE = [122, 72];
    var svg = s("svg", { "class": "sntl-lines" });
    svg.appendChild(s("line", { "class": "sntl-axis", x1: L, y1: AXY, x2: R, y2: AXY }));
    this.prog = s("line", { "class": "sntl-prog", x1: L, y1: AXY, x2: L, y2: AXY });
    svg.appendChild(this.prog);
    // a zigzag where the scale skips a quiet stretch
    (cfg.breaks || []).forEach(function (yr) {
      var bx = X(yr);
      svg.appendChild(s("line", { "class": "sntl-brk", x1: bx - 6, y1: AXY, x2: bx + 6, y2: AXY }));
      svg.appendChild(s("path", { "class": "sntl-brk2", d: "M" + (bx - 7) + " " + (AXY + 7) + "l4 -14M" + (bx + 1) + " " + (AXY + 7) + "l4 -14" }));
    });
    (cfg.ticks || []).forEach(function (t) {
      var tx = X(t);
      svg.appendChild(s("line", { "class": "sntl-tick", x1: tx, y1: AXY + 4, x2: tx, y2: AXY + 10 }));
      var lab = h("div", "sntl-year", String(t)); lab.style.left = tx + "px"; stage.appendChild(lab);
    });
    this.nodes = []; this.stems = []; this.dots = []; this.nlabs = [];
    ev.forEach(function (e, k) {
      var ny = LANE[k % 2], tx = X(e.t);
      var stem = s("line", { "class": "sntl-stem", x1: x[k], y1: ny + 19, x2: tx, y2: AXY });
      var dot = s("circle", { "class": "sntl-dot", cx: tx, cy: AXY, r: 4.5 });
      svg.appendChild(stem); svg.appendChild(dot); self.stems.push(stem); self.dots.push(dot);
      var b = h("button", "sntl-node"); b.type = "button"; b.style.left = x[k] + "px"; b.style.top = ny + "px";
      b.setAttribute("aria-label", e.date + ": " + e.title); b.title = e.date + " · " + e.title;
      b.appendChild(icon(e.icon)); b.onclick = function () { self.stop(); self.go(k); };
      stage.appendChild(b); self.nodes.push(b);
      // upper lane: date above the marker; lower lane: under it, above the track
      var nl = h("div", "sntl-nlabel", e.short || e.date); nl.style.left = x[k] + "px";
      nl.style.top = (k % 2 ? ny - 40 : ny + 24) + "px";
      stage.appendChild(nl); self.nlabs.push(nl);
    });
    // a name is shown only where it has room, so a crowded stretch shows its dates on the card instead
    var placed = [];
    this.nlabs.forEach(function (nl, k) {
      var wd = nl.offsetWidth, l = x[k] - wd / 2, r = x[k] + wd / 2, top = nl.style.top, ok = l >= 0 && r <= W;
      placed.forEach(function (p) { if (p.top === top && !(r + 6 < p.l || l - 6 > p.r)) ok = false; });
      if (ok) placed.push({ l: l, r: r, top: top }); else nl.style.visibility = "hidden";
    });
    stage.insertBefore(svg, stage.firstChild);
    this.X = X;
    stage.onkeydown = function (k) {
      if (k.key === "ArrowRight") { self.stop(); self.go(self.cur + 1); k.preventDefault(); }
      if (k.key === "ArrowLeft") { self.stop(); self.go(self.cur - 1); k.preventDefault(); }
    };
  };

  Timeline.prototype.buildList = function () {
    var self = this, cfg = this.cfg;
    var ul = h("ul", "sntl-list"), rail = h("div", "sntl-rail"); this.railFill = h("i"); rail.appendChild(this.railFill);
    ul.appendChild(rail); this.body.appendChild(ul); this.list = ul;
    this.rows = [];
    this.ev.forEach(function (e, k) {
      var li = h("li"), b = h("button", "sntl-row"); b.type = "button";
      var nd = h("span", "sntl-rnode"); nd.appendChild(icon(e.icon));
      var tx = h("span", "sntl-rtext"); tx.appendChild(h("span", "sntl-rdate", e.date)); tx.appendChild(h("span", "sntl-rtitle", e.title));
      b.appendChild(nd); b.appendChild(tx); b.onclick = function () { self.stop(); self.go(k); };
      li.appendChild(b); ul.appendChild(li); self.rows.push(li);
      var era = self.eraOf(e.t);
      if (era) { var bar = h("span", "sntl-rera"); bar.style.background = ACC[era.tone] || ACC.grey; bar.style.top = "14px"; bar.style.height = "34px"; li.appendChild(bar); }
    });
  };

  Timeline.prototype.go = function (k, quiet) {
    var self = this, n = this.ev.length;
    k = Math.max(0, Math.min(n - 1, k)); var moved = k !== this.cur; this.cur = k;
    var e = this.ev[k], era = this.eraOf(e.t), acc = era ? ACC[era.tone] : "#1d4ed8";
    this.root.style.setProperty("--tl-acc", acc);
    // card
    this.card.innerHTML = "";
    var inner = h("div", quiet ? "" : "sntl-card-in"), top = h("div", "sntl-card-top");
    top.appendChild(h("span", "sntl-date", e.date));
    if (era) { var tn = TONE[era.tone] || TONE.grey, chip = h("span", "sntl-chip", era.label); chip.style.background = tn[0]; chip.style.color = tn[1]; top.appendChild(chip); }
    inner.appendChild(top); inner.appendChild(h("div", "sntl-etitle", e.title)); inner.appendChild(h("p", "sntl-etext", e.text));
    if (e.fig) inner.appendChild(h("span", "sntl-fig", e.fig));
    this.card.appendChild(inner);
    // track or rail
    if (this.mode === "track") {
      this.nodes.forEach(function (b, i) { b.classList.toggle("cur", i === k); b.classList.toggle("past", i < k); b.setAttribute("aria-pressed", i === k ? "true" : "false"); });
      this.nlabs.forEach(function (l, i) { l.classList.toggle("cur", i === k); });
      this.stems.forEach(function (st, i) { st.setAttribute("class", "sntl-stem" + (i === k ? " cur" : i < k ? " past" : "")); });
      this.dots.forEach(function (d, i) { d.setAttribute("class", "sntl-dot" + (i <= k ? " past" : "")); });
      this.prog.setAttribute("x2", this.X(e.t));
      (this.cfg.eras || []).forEach(function (er) { if (er._el) er._el.classList.toggle("on", er === era); });
    } else {
      this.rows.forEach(function (li, i) { var b = li.firstChild; b.classList.toggle("cur", i === k); b.classList.toggle("past", i < k); b.setAttribute("aria-expanded", i === k ? "true" : "false"); });
      this.rows[k].appendChild(this.card);
      var row = this.rows[k], ul = this.list;
      this.railFill.style.height = Math.max(0, row.offsetTop + 26 - 8) + "px";
      if (moved && !quiet && this.timer == null && row.getBoundingClientRect) {
        var r = row.getBoundingClientRect();
        if (r.top < 0 || r.bottom > window.innerHeight) row.scrollIntoView({ block: "nearest", behavior: "smooth" });
      }
    }
    // running stats: each shows its latest value at or before this event
    var keys = Object.keys(this.statEls);
    keys.forEach(function (key) {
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
    this.count.textContent = (k + 1) + " / " + n;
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
      try { new Timeline(el); } catch (e) { console.error("sn-timeline", e); }
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  window.SNTimeline = { init: init };
})();
