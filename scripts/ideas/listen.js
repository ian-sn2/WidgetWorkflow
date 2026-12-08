/* Listen: any notes page spoken aloud, section by section, from a bar pinned to the bottom of the screen.
   While it talks, the bullet, table row or paragraph it is talking about is highlighted, and the page scrolls to keep
   it in view. Tapping a block that has narration jumps the audio to it. Headings are never restyled.
   The clips and their timings come from narrate.py: [{s: audio, d: seconds, h: heading index, t: title,
   seg: [[start second, block numbers], ...]}], and each block carries data-ls="<number>". A passage whose words can be
   followed adds [[start second, first character, last character, second the voice stops saying it (where known)], ...],
   one per sentence, and the length of the text those index. The bar has a list of the
   sections to jump between, and a list of speeds from 0.85x to 2x; the speed chosen is remembered.
   A page with more than one recording carries {tracks: [{style, styleLabel, voice, note, clips}]} instead of one list of
   clips: a version (a summary, or the page read in full) in a voice. The bar then has a reader button beside the skip
   buttons, with the versions and the voices to choose from. Changing either keeps the listener's place: the same
   sentence or passage in another voice, the same paragraph or section in another version. The voice is remembered from
   visit to visit; the version only while the tab stays open, so a page always opens on its first version.
   The listener's place is kept too: the version, the section and how far through the passage being said. A page with
   a place says "Continue" on its button and takes up from there, a few seconds back. The place is kept in this
   browser, and, where the site the page sits in defines window.ListenSync, with the site as well, so that a listener
   who is logged in can go on from another device:
     ListenSync.load(key)        -> the place last saved for this page (or a promise of it), or null
     ListenSync.save(key, place) -> keep it; called on pause, on a new section, on leaving, and every 15 s of playing
   key is the page's own name (data-key on the audio list). A place is a small object the site stores and gives back
   unread; its `at` is when it was made, and the newer of the browser's and the site's wins. A site script that
   arrives after this one says so with window.dispatchEvent(new Event('listensync')). */
(function () {
  var src = document.getElementById('ls-audio'), clips, TRACKS = null, ti = 0;
  try { clips = JSON.parse(src.textContent); } catch (e) { return; }
  if (clips && clips.tracks) { TRACKS = clips.tracks; clips = TRACKS[0].clips; }
  if (!clips || !clips.length) return;
  function trackOf(style, voice) {        /* the recording of this version in this voice, or in the first voice it has */
    var hit = -1, any = -1;
    TRACKS.forEach(function (t, j) { if (t.style === style) { if (any < 0) any = j; if (t.voice === voice) hit = j; } });
    return hit >= 0 ? hit : any;
  }
  /* What is remembered. The voice, from visit to visit: it is a preference about who reads. The version, only while this tab
     stays open: a page opens on its first version (the full read), and a Summary picked last week must not hide that
     (it did, for Ian, 2026-11-20). */
  var wantVoice = TRACKS ? TRACKS[0].voice : '', VKEY = 'ls-version:' + location.pathname;
  try { wantVoice = (TRACKS && localStorage.getItem('ls-reader')) || wantVoice; } catch (e) {}
  try { if (TRACKS) { var kept = trackOf(sessionStorage.getItem(VKEY) || TRACKS[0].style, wantVoice); if (kept >= 0) { ti = kept; clips = TRACKS[ti].clips; } } } catch (e) {}
  var HSEL = src.getAttribute('data-heads') || 'h1, h2';     /* which headings the audio is divided at */
  var RATES = [0.85, 1, 1.25, 1.5, 1.75, 2], rate = 1, i = 0, aud = new Audio(), open = false, lit = null, cur = -2, userAt = 0, where = {};
  function ids(s) { return [].concat(s[1]).filter(function (b) { return b >= 0; }); }   /* a passage speaks for no block, one, or several */
  function index() { where = {}; clips.forEach(function (c, ci) { (c.seg || []).forEach(function (s, si) { ids(s).forEach(function (b) { if (!(b in where)) where[b] = [ci, si]; }); }); }); }
  index();
  var chose = false; try { chose = !!(TRACKS && localStorage.getItem('ls-reader')); } catch (e) {}     /* has this browser's listener picked a voice */
  var KEY = src.getAttribute('data-key') || location.pathname, PKEY = 'ls-place:' + KEY, place = null, keptAt = 0, sentAt = 0, asked = false;
  try { place = JSON.parse(localStorage.getItem(PKEY)); } catch (e) {}
  try { var saved = RATES.indexOf(+localStorage.getItem('ls-rate')); if (saved >= 0) rate = saved; } catch (e) {}
  function heads() { return Array.prototype.filter.call(document.querySelectorAll(HSEL), function (h) { return !h.closest('.toc-box, .ls-bar'); }); }
  function el(tag, cls, html, parent) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (parent) parent.appendChild(e); return e; }
  function btn(cls, html, label, parent) { var b = el('button', cls, html, parent); b.type = 'button'; b.setAttribute('aria-label', label); return b; }

  var pill = btn('ls-pill', '&#127911; Listen', 'Listen to this chapter', document.body);
  var bar = el('div', 'ls-bar', null, document.body); bar.hidden = true; bar.setAttribute('role', 'region'); bar.setAttribute('aria-label', 'Chapter audio');
  var list = btn('ls-list', '&#9776;', 'Choose a section', bar);
  var prev = btn('ls-skip', '&#9198;', 'Previous section', bar), play = btn('ls-play', '&#9654;', 'Play', bar), next = btn('ls-skip', '&#9197;', 'Next section', bar);
  var PERSON = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="9" cy="8" r="3.6" fill="currentColor"/><path d="M2.5 20c0-3.9 2.9-6.4 6.5-6.4s6.5 2.5 6.5 6.4z" fill="currentColor"/>'
    + '<path d="M16.5 6.2a4.6 4.6 0 0 1 0 5.6M19.3 3.9a8.2 8.2 0 0 1 0 10.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
  var voice = TRACKS && TRACKS.length > 1 ? btn('ls-voice', PERSON, 'Choose the version and the voice', bar) : null;
  if (voice) bar.classList.add('ls-many');
  function measure() { if (open) document.documentElement.style.setProperty('--ls-bar', bar.offsetHeight + 'px'); }      /* the page and the pop-up keep clear of the bar, however tall */
  window.addEventListener('resize', measure);
  var mid = el('div', 'ls-mid', null, bar), title = el('div', 'ls-title', '', mid), track = el('div', 'ls-track', '<i></i>', mid);
  var name = el('span', 'ls-name', '', title), clock = el('span', 'ls-time', '', title);      /* which section, and how far through it and the chapter */
  var speed = btn('ls-speed', RATES[rate] + '×', 'Playback speed', bar), close = btn('', '&#10005;', 'Close the audio bar', bar);
  var menu = el('div', 'ls-menu', null, document.body); menu.hidden = true; menu.setAttribute('role', 'menu');
  var total = clips.reduce(function (a, c) { return a + c.d; }, 0);

  function fmt(s) { s = Math.round(s); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
  function calm() { return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches; }
  /* follow along: bring el into the middle of the screen, unless the reader has just scrolled somewhere themselves */
  function follow(e) {            /* e: an element, or a range of text */
    if (!e || Date.now() - userAt < 4000) return;
    var r = e.getBoundingClientRect(), top = 70, bottom = window.innerHeight - (bar.offsetHeight || 60) - 50;
    if (!r.height) {               /* a picture not loaded yet has no height: go to where it sits, and settle on it once it has loaded */
      if (!r.top && !r.left && !r.width) return;                       /* not on the page at all */
      if (e.tagName === 'IMG' && !e.complete) e.addEventListener('load', function () { if (lit && lit[0] === e) follow(e); }, { once: true });
      window.scrollBy({ top: r.top - top, behavior: calm() ? 'auto' : 'smooth' }); return;
    }
    if (r.top >= top && r.bottom <= bottom) return;
    var to = r.height > bottom - top ? r.top - top : (r.top + r.bottom) / 2 - (top + bottom) / 2;
    window.scrollBy({ top: to, behavior: calm() ? 'auto' : 'smooth' });
  }
  ['wheel', 'touchmove', 'keydown'].forEach(function (ev) {
    window.addEventListener(ev, function (e) { if (!e.target.closest || !e.target.closest('.ls-bar')) userAt = Date.now(); }, { passive: true });
  });
  function light(blocks) {
    (lit || []).forEach(function (b) { b.classList.remove('ls-hi'); });
    lit = blocks && blocks.length ? blocks : null;
    (lit || []).forEach(function (b) { b.classList.add('ls-hi'); });
  }

  /* ---- following the words: the sentence being spoken is marked, and a marker moves through it word by word ----
     Marks are drawn with the browser's highlight ranges, so the page's own markup is never touched. Where the browser
     has no such ranges, or a paragraph's text is not what was recorded (a formula redrawn by MathJax), the paragraph
     highlight alone is shown. */
  var HL = (window.CSS && CSS.highlights && window.Highlight) ? { sent: new Highlight(), word: new Highlight() } : null, maps = {}, fine = null, raf = 0;
  if (HL) { CSS.highlights.set('ls-sent', HL.sent); CSS.highlights.set('ls-word', HL.word); document.documentElement.classList.add('ls-fine'); }
  function charmap(id, block) {       /* the block's text as the recorder saw it: spaces collapsed, nested lists left out */
    if (id in maps) return maps[id];
    var w = document.createTreeWalker(block, NodeFilter.SHOW_TEXT), n, nodes = [], offs = [], text = '', space = false;
    while ((n = w.nextNode())) {
      var inner = n.parentNode.closest('ul, ol');
      if (inner && inner !== block && block.contains(inner)) continue;
      for (var k = 0, v = n.nodeValue; k < v.length; k++) {
        if (/\s/.test(v[k])) { space = text.length > 0; continue; }
        if (space) { text += ' '; nodes.push(n); offs.push(k - 1 >= 0 ? k - 1 : 0); space = false; }
        text += v[k]; nodes.push(n); offs.push(k);
      }
    }
    return (maps[id] = { text: text, nodes: nodes, offs: offs });
  }
  function span(m, a, b) {
    a = Math.max(0, Math.min(a, m.text.length - 1)); b = Math.max(a + 1, Math.min(b, m.text.length));
    var r = document.createRange(); r.setStart(m.nodes[a], m.offs[a]); r.setEnd(m.nodes[b - 1], m.offs[b - 1] + 1); return r;
  }
  function unmark() { if (HL) { HL.sent.clear(); HL.word.clear(); } }
  function words(m, c0, c1) {         /* each word of the sentence with a weight for how long it takes to say */
    var out = [], re = /[^\s\u2014]+\u2014?/g, x, t = m.text.slice(c0, c1), sum = 0;
    while ((x = re.exec(t))) {
      var wd = x[0], wt = wd.replace(/[^A-Za-z]/g, '').length + 2.5 * wd.replace(/\D/g, '').length + (/[,;:)]$/.test(wd) ? 2.5 : 0) + 1;
      sum += wt; out.push([c0 + x.index, c0 + x.index + wd.length, sum]);
    }
    return out;
  }
  function mark() {                   /* the sentence and the word being said now, inside the passage that is lit */
    if (!fine) return;
    var t = aud.currentTime || 0, S = fine.sents, j = 0;
    for (var q = 0; q < S.length; q++) if (S[q][0] <= t + 0.02) j = q;
    if (j !== fine.j) {
      fine.j = j; fine.w = -1; fine.words = words(fine.m, S[j][1], S[j][2]);
      HL.sent.clear(); var r = span(fine.m, S[j][1], S[j][2]); HL.sent.add(r); follow(r);
    }
    var W = fine.words, end = S[j][3] || (j + 1 < S.length ? S[j + 1][0] : fine.end) - 0.25, len = Math.max(end - S[j][0], 0.4);       /* S[j][3]: when the voice stops saying it, where the page knows */
    if (W.length) {
      var at = Math.min(Math.max((t - S[j][0]) / len, 0), 0.999) * W[W.length - 1][2], k = 0;
      while (k < W.length - 1 && W[k][2] <= at) k++;
      if (k !== fine.w) { fine.w = k; HL.word.clear(); HL.word.add(span(fine.m, W[k][0], W[k][1])); }
    }
  }
  /* While it plays, everything that is lit is set again on every frame the screen draws, from where the recording is
     at that moment. The paragraph used to change only when the browser reported the time, about four times a second
     whatever the speed: at 2x that is up to half a second of speech with the last paragraph still lit and the marker
     parked on its last word ("when I put it on 2x speed the highlighted part does not follow along", Ian, 2026-12-08). */
  function tick() { raf = 0; passage(false); if (!aud.paused && !raf) raf = requestAnimationFrame(tick); }
  function passage(force) {            /* which passage of this section is being spoken, and what it is about */
    var seg = clips[i].seg; if (!seg) return;
    var t = aud.currentTime || 0, k = 0;
    for (var j = 0; j < seg.length; j++) if (seg[j][0] <= t + 0.05) k = j;
    if (k === cur && !force) { mark(); return; }
    cur = k;
    var blocks = ids(seg[k]).map(function (b) { return document.querySelector('[data-ls="' + b + '"]'); }).filter(Boolean);
    light(blocks); unmark(); fine = null;
    if (HL && seg[k][2] && blocks.length === 1) {
      var m = charmap(ids(seg[k])[0], blocks[0]);
      if (m.text.length === seg[k][3]) fine = { m: m, sents: seg[k][2], end: k + 1 < seg.length ? seg[k + 1][0] : clips[i].d, j: -1, w: -1, words: [] };
    }
    if (!fine && HL && blocks.length === 1 && /^H[1-4]$/.test(blocks[0].tagName)) {      /* a heading is always marked while it is read: its words, never its box */
      var all = document.createRange(); all.selectNodeContents(blocks[0]); HL.sent.add(all);
    }
    if (fine) mark(); else follow(blocks[0] || (k === 0 ? heads()[clips[i].h] : null));
  }
  /* ---- the listener's place ---- */
  function spot(t) {             /* which passage of this section is being said at t, and how far through it */
    var seg = clips[i].seg || [], k = 0; if (!seg.length) return null;
    for (var j = 0; j < seg.length; j++) if (seg[j][0] <= t + 0.05) k = j;
    var a = seg[k][0], b = k + 1 < seg.length ? seg[k + 1][0] : clips[i].d;
    return [k, Math.min(Math.max((t - a) / Math.max(b - a, 0.1), 0), 0.98)];
  }
  function stow(now) {
    try { localStorage.setItem(PKEY, JSON.stringify(place)); } catch (e) {}
    var s = window.ListenSync;
    if (s && s.save && (now || place.at - sentAt > 15000)) { sentAt = place.at; try { var r = s.save(KEY, place); if (r && r.catch) r.catch(function () {}); } catch (e) {} }
  }
  function keep(now, t) {        /* now: tell the site at once, not at its next turn */
    if (!open) return;
    var at = Date.now(); if (!now && at - keptAt < 5000) return;
    t = Math.round(t == null ? (aud.currentTime || 0) : t);
    var st = TRACKS ? TRACKS[ti].style : '', vo = TRACKS ? TRACKS[ti].voice : '', sp = spot(t);
    if (place && !place.done && place.i === i && place.t === t && place.style === st && place.voice === vo) return;      /* nothing has moved: an old place must not pass for a new one */
    keptAt = at; place = { v: 1, style: st, voice: vo, i: i, t: t, k: sp ? sp[0] : -1, f: sp ? +sp[1].toFixed(3) : 0, title: clips[i].t, n: clips.length, at: at };
    stow(now);
  }
  function forget() { place = { v: 1, done: true, at: Date.now() }; stow(true); }       /* heard to the end */
  function resumable() {         /* where "Continue" would start: the recording, the section and the second */
    var p = place; if (!p || p.done || !(p.i >= 0) || (p.i === 0 && !(p.t >= 10))) return null;
    var j = TRACKS ? trackOf(p.style, chose ? wantVoice : p.voice) : 0; if (j < 0) return null;
    var c = (TRACKS ? TRACKS[j].clips : clips)[p.i]; if (!c) return null;
    var seg = c.seg || [], t = p.t || 0, from = 0;
    /* by what was being said, not by the clock: every voice has its own timings, and a passage recorded again has new ones */
    if (seg[p.k]) { from = seg[p.k][0]; t = from + (p.f || 0) * ((p.k + 1 < seg.length ? seg[p.k + 1][0] : c.d) - from); }
    else if (TRACKS && TRACKS[j].voice !== p.voice) t = 0;
    return { j: j, i: p.i, t: Math.max(from, Math.min(t, c.d - 1) - 3) };
  }
  function offer() {             /* the button says what pressing it will do */
    var r = resumable(), other = r && TRACKS && TRACKS[r.j].style !== TRACKS[0].style;
    pill.innerHTML = r ? '&#127911; Continue &middot; ' + (other ? TRACKS[r.j].styleLabel + ', ' : '') + 'Section ' + (r.i + 1) + ' of ' + (TRACKS ? TRACKS[r.j].clips : clips).length
      : '&#127911; Listen &middot; Whole Chapter ' + Math.max(1, Math.round(total / 60 / RATES[rate])) + ' min';     /* how long, and of what, before anyone presses it */
    pill.setAttribute('aria-label', r ? 'Continue listening where you left off' : 'Listen to this chapter');
  }
  function remote() {            /* the place the site holds, if it is newer than this browser's */
    var s = window.ListenSync; if (asked || !s || !s.load) return; asked = true;
    try {
      Promise.resolve(s.load(KEY)).then(function (p) {
        if (!p || !p.at || open || (place && place.at >= p.at)) return;
        place = p; try { localStorage.setItem(PKEY, JSON.stringify(p)); } catch (e) {}
        offer();
      }, function () {});
    } catch (e) {}
  }
  window.addEventListener('listensync', remote);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') keep(true); });
  window.addEventListener('pagehide', function () { keep(true); });
  function status() {
    var left = clips.slice(i).reduce(function (a, c) { return a + c.d; }, 0) - (aud.currentTime || 0);
    /* Two clocks, each saying what it measures. "34:52 left" alone, after a section's name, was read as the time left in
       that section, which made a 35-minute chapter look like two hours (Ian, 2026-11-20). */
    name.textContent = (styles().length > 1 ? TRACKS[ti].styleLabel + ' · ' : '') + 'Section ' + (i + 1) + ' of ' + clips.length + ' · ' + clips[i].t;
    clock.innerHTML = fmt((aud.currentTime || 0) / RATES[rate]) + ' / ' + fmt((aud.duration || clips[i].d) / RATES[rate])
      + '<span class="ls-all"> &middot; Whole Chapter: ' + fmt(Math.max(left, 0) / RATES[rate]) + ' left</span>';
    prev.disabled = i === 0; next.disabled = i === clips.length - 1;
  }
  function load(j, go, at) {
    i = j; cur = -2; aud.preload = 'metadata'; aud.src = clips[i].s; aud.defaultPlaybackRate = aud.playbackRate = RATES[rate];
    if (at) {            /* audio fetched from a server is not there yet: ask now, and ask again once its length is known */
      var want = at, again = function () { aud.removeEventListener('loadedmetadata', again); if (Math.abs(aud.currentTime - want) > 1) aud.currentTime = want; };
      try { aud.currentTime = at; } catch (e) {}
      aud.addEventListener('loadedmetadata', again);
    }
    status(); measure(); if (!clips[i].seg) follow(heads()[clips[i].h]);
    keep(true, at || 0);
    if (go) { var p = aud.play(); if (p && p.catch) p.catch(function () {}); }
  }
  function label() { var on = !aud.paused; play.innerHTML = on ? '&#10074;&#10074;' : '&#9654;'; play.setAttribute('aria-label', on ? 'Pause' : 'Play'); }
  aud.addEventListener('play', function () { label(); if (!raf) tick(); }); aud.addEventListener('pause', function () { label(); keep(true); });
  aud.addEventListener('error', function () { name.textContent = 'The audio could not be loaded. Check the connection and press play again.'; clock.textContent = ''; });
  aud.addEventListener('timeupdate', function () { track.firstChild.style.width = (aud.currentTime / (aud.duration || clips[i].d) * 100) + '%'; status(); passage(false); keep(false); });
  aud.addEventListener('ended', function () { if (i < clips.length - 1) load(i + 1, true); else { label(); light(null); unmark(); fine = null; forget(); } });
  play.onclick = function () { if (aud.paused) { var p = aud.play(); if (p && p.catch) p.catch(function () {}); } else aud.pause(); };
  prev.onclick = function () { userAt = 0; load(Math.max(i - 1, 0), !aud.paused); };
  next.onclick = function () { userAt = 0; load(Math.min(i + 1, clips.length - 1), !aud.paused); };
  /* one pop-up above the bar, used for both lists: the sections of the chapter, and the playback speeds */
  function shut() { menu.hidden = true; menu.dataset.kind = ''; [list, speed, voice].forEach(function (b) { if (b) b.setAttribute('aria-expanded', 'false'); }); }
  function pop(kind, opener, groups) {           /* groups: [[heading, [row html], which row is chosen, what choosing one does]] */
    if (!menu.hidden && menu.dataset.kind === kind) { shut(); return; }
    shut(); menu.textContent = ''; menu.dataset.kind = kind; menu.className = 'ls-menu ls-' + kind;
    groups.forEach(function (g) {
      el('div', 'ls-menu-h', g[0], menu);
      g[1].forEach(function (r, j) {
        var b = btn('', r, '', menu); b.removeAttribute('aria-label'); b.setAttribute('role', 'menuitemradio'); b.setAttribute('aria-checked', j === g[2] ? 'true' : 'false');
        b.onclick = function () { shut(); g[3](j); };
      });
    });
    measure(); menu.hidden = false; opener.setAttribute('aria-expanded', 'true');
  }
  function setRate(j) { rate = j; aud.defaultPlaybackRate = aud.playbackRate = RATES[rate]; speed.textContent = RATES[rate] + '×'; status(); try { localStorage.setItem('ls-rate', RATES[rate]); } catch (e) {} }
  speed.onclick = function () {
    pop('speed', speed, [['Speed', RATES.map(function (r) { return '<b>' + r + '×</b><span>' + (r === 1 ? 'normal' : fmt(total / r) + ' in all') + '</span>'; }), rate, setRate]]);
  };
  list.onclick = function () {
    pop('sections', list, [['Sections &middot; Whole Chapter ' + fmt(total / RATES[rate]), clips.map(function (c, j) { return '<b>' + (j + 1) + '. ' + c.t.replace(/</g, '&lt;') + '</b><span>' + fmt(c.d / RATES[rate]) + '</span>'; }), i,
      function (j) { userAt = 0; load(j, true); }]]);
  };
  /* another recording of the same page. Every recording has its own timings, so the place is carried over by what is
     being said: in another voice, the same sentence (or as far through the same passage); in another version, the
     paragraph on screen if that version speaks about it, and otherwise the start of the same section. */
  function styles() { var out = []; (TRACKS || []).forEach(function (t) { if (out.indexOf(t.style) < 0) out.push(t.style); }); return out; }
  function voicesOf(style) { return (TRACKS || []).filter(function (t) { return t.style === style; }); }
  function minutes(t) { return Math.max(1, Math.round(t.clips.reduce(function (a, c) { return a + c.d; }, 0) / 60)) + ' min'; }
  function setTrack(j) {
    if (j < 0 || j === ti) return;
    var was = !aud.paused, t = aud.currentTime || 0, seg = clips[i].seg || [], k = Math.max(cur, 0), old = TRACKS[ti], to = TRACKS[j], ni = i, at = 0;
    if (to.style === old.style) {
      var nseg = (to.clips[i] || {}).seg || [];
      if (seg[k] && nseg[k]) {
        var a0 = seg[k][0], a1 = k + 1 < seg.length ? seg[k + 1][0] : clips[i].d, b0 = nseg[k][0], b1 = k + 1 < nseg.length ? nseg[k + 1][0] : to.clips[i].d;
        at = b0 + Math.min(Math.max((t - a0) / Math.max(a1 - a0, 0.1), 0), 0.98) * (b1 - b0);
        if (fine && fine.j >= 0 && nseg[k][2] && nseg[k][2][fine.j]) at = nseg[k][2][fine.j][0];
      }
    } else {
      var here = seg[k] ? ids(seg[k]) : [], found = null;
      to.clips.forEach(function (c, ci) { (c.seg || []).forEach(function (sg, si) { if (!found && ids(sg).some(function (b) { return here.indexOf(b) >= 0; })) found = [ci, sg[0]]; }); });
      if (found) { ni = found[0]; at = found[1]; } else ni = Math.min(i, to.clips.length - 1);
    }
    ti = j; clips = to.clips; index(); total = clips.reduce(function (a, c) { return a + c.d; }, 0);
    if (to.style === old.style) { wantVoice = to.voice; try { localStorage.setItem('ls-reader', to.voice); } catch (e) {} }      /* a voice was chosen */
    try { sessionStorage.setItem(VKEY, to.style); } catch (e) {}
    userAt = 0; load(ni, was, at); if (!was) passage(true);
  }
  if (voice) voice.onclick = function () {
    var st = styles(), now = TRACKS[ti], vs = voicesOf(now.style), groups = [];
    if (st.length > 1) groups.push(['Version', st.map(function (x) { var tr = TRACKS[trackOf(x, now.voice)]; return '<b>' + tr.styleLabel + '</b><span>' + minutes(tr) + '</span>'; }),
      st.indexOf(now.style), function (n) { setTrack(trackOf(st[n], wantVoice)); }]);
    if (vs.length > 1) groups.push(['Voice', vs.map(function (v) { return '<b>' + v.voice + '</b><span>' + (v.note || '') + '</span>'; }),
      vs.indexOf(now), function (n) { setTrack(TRACKS.indexOf(vs[n])); }]);
    else if (st.length > 1) groups.push(['Voice', ['<b>' + now.voice + '</b><span>the only voice for this version</span>'], 0, function () {}]);
    pop('voice', voice, groups);
  };
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') shut(); });
  document.addEventListener('click', function (ev) { if (!menu.hidden && ev.target.closest && !ev.target.closest('.ls-menu, .ls-list, .ls-speed, .ls-voice')) shut(); }, true);
  track.onclick = function (ev) { var r = track.getBoundingClientRect(); userAt = 0; aud.currentTime = (ev.clientX - r.left) / r.width * (aud.duration || clips[i].d); };
  /* tap a narrated block to hear it from there */
  document.addEventListener('click', function (ev) {
    if (!open || !ev.target.closest) return;
    if (ev.target.closest('a, button, summary, input, .df-term, .ls-bar, .ls-menu, .pmw, .tpw, .sdg, .pertw')) return;
    var b = ev.target.closest('[data-ls]'); if (!b) return;
    var w = where[b.getAttribute('data-ls')]; if (!w) return;
    userAt = 0;
    if (w[0] === i) { aud.currentTime = clips[i].seg[w[1]][0]; if (aud.paused) play.onclick(); passage(true); }
    else load(w[0], true, clips[w[0]].seg[w[1]][0]);
  });
  pill.onclick = function () {
    open = true; bar.hidden = false; pill.hidden = true; document.body.classList.add('ls-open'); measure();
    var r = resumable();
    if (r) {                     /* take up where the listener left off, in the version they were hearing */
      if (TRACKS && r.j !== ti) { ti = r.j; clips = TRACKS[ti].clips; index(); total = clips.reduce(function (a, c) { return a + c.d; }, 0); try { sessionStorage.setItem(VKEY, TRACKS[ti].style); } catch (e) {} }
      userAt = 0; load(r.i, true, r.t); return;
    }
    /* start from the section on screen, not from the top */
    var hs = heads(), best = i, y = 1e9;
    clips.forEach(function (c, j) { var h = hs[c.h]; if (!h) return; var t = h.getBoundingClientRect().top; if (t > -40 && t < y) { y = t; best = j; } });
    if (y < window.innerHeight) i = best;
    userAt = 0; load(i, true);
  };
  close.onclick = function () { shut(); keep(true); aud.pause(); open = false; bar.hidden = true; pill.hidden = false; document.body.classList.remove('ls-open'); light(null); unmark(); fine = null; offer(); };
  offer(); remote();
  window.__ls = { get clips() { return clips; }, place: function () { return place; }, tracks: TRACKS, track: function () { return ti; }, audio: aud, lit: function () { return lit && lit[0]; }, fine: function () { return fine; }, marks: function () { return HL ? [HL.sent.size, HL.word.size] : null; } };
})();
