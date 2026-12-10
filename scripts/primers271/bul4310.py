"""BUL4310 Spring '27 (271) primer, FULL edition: three figures added from the prose (2026-12-10).

    python scripts/primers271/bul4310.py SRC_FULL.html OUT_FULL.html

The page has no images. Three passages describe something a reader has to hold in their head as a picture, so each
gets a figure right after the text that describes it:

1. Agency Law, after the contract-liability rules: "Who is liable on the contract?" A principal, an agent and a third
   party; four buttons (agent had authority, no authority, partially disclosed principal, undisclosed principal) light
   up who is liable, and the line from principal to third party shows whether the contract binds the principal.
2. Corporations & Business Organization, after the LLC paragraph: "Whose assets can creditors reach?" Seven business
   forms; each shows its owners, which of them sit behind a liability shield, and how profits are taxed where the page
   says. The corporation adds a "pierce the veil" switch.
3. Corporations & Business Organization, after the Sarbanes-Oxley paragraph: "Reporting up the ladder", a stepper from
   the in-house attorney spotting wrongdoing, up through higher authority to the board, to the noisy withdrawal.

Every fact on the figures is the page's own; nothing else in the page changes.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bsc_common import Page, build_main, check_caption  # noqa: E402

BASE_CSS = r"""
.@P { --ink:#1c2a44; --muted:#5b6474; --rule:#d6e2f0; --navy:#003366; --sky:#e6f2ff; --red:#c62828; --amber:#a15c00; --blue:#1565c0;
  max-width:860px; margin:20px auto; padding:14px 14px 12px; background:#fff; border:1px solid var(--rule); border-radius:12px; box-sizing:border-box;
  font-family:"Red Hat Display", system-ui, sans-serif; color:var(--ink); clear:both; box-shadow:0 4px 18px rgba(0,51,102,.08); }
.@P * { box-sizing:border-box; }
.@P .@P-title { font-weight:800; font-size:1.04rem; margin:0 0 2px; color:var(--navy); }
.@P .@P-lede { font-size:.9rem; color:var(--muted); margin:0 0 10px; }
.@P .@P-tabs { display:flex; flex-wrap:wrap; gap:6px; margin:0 0 10px; }
.@P .@P-tabs button, .@P .@P-bar button { font:inherit; font-size:.9rem; font-weight:800; min-height:44px; min-width:44px; padding:6px 12px; border-radius:9px;
  cursor:pointer; border:1.5px solid #c5d2e4; background:#fff; color:var(--navy); line-height:1.15; -webkit-tap-highlight-color:transparent; flex:1 1 auto;
  transition:background .25s, color .25s, border-color .25s, opacity .25s; }
.@P .@P-tabs button[aria-pressed=true] { background:var(--navy); color:#fff; border-color:var(--navy); }
.@P button:hover:not(:disabled):not([aria-pressed=true]) { background:#f4f8fd; }
.@P button:focus { outline:none; } .@P button:focus-visible { outline:2px solid #2a78d6; outline-offset:2px; }
.@P button:disabled { opacity:.4; cursor:default; }
.@P .@P-say { display:grid; margin:10px 0 0; padding:8px 10px; border-left:4px solid var(--navy); background:#f5f9fe; border-radius:0 6px 6px 0; }
.@P .@P-say p { grid-area:1 / 1; margin:0; font-size:.94rem; line-height:1.45; visibility:hidden; opacity:0; transition:opacity .35s ease, visibility 0s linear .35s; }
.@P .@P-say p.on { visibility:visible; opacity:1; transition:opacity .35s ease .1s, visibility 0s; }
.@P.measure, .@P.measure * { transition:none !important; }
.@P .@P-say b { font-weight:900; color:var(--navy); }
.@P .@P-sr { position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; }
@media (max-width:600px) { .@P { padding:10px 8px; margin:16px 0; } .@P .@P-lede { display:none; } .@P .@P-tabs button { font-size:.84rem; padding:6px 8px; flex:1 1 calc(50% - 6px); } }
@media (prefers-reduced-motion: reduce) { .@P * { transition:none !important; animation:none !important; } }
"""


# Text that changes fades out, changes while it is invisible, and fades back in (170 ms each way), so nothing on a
# figure ever switches in a single frame. Reduced motion changes it at once.
FADE_JS = r"""
  var RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function fade(el, text, after) {
    if (el._want === text) return; el._want = text;
    if (!el._tr) { el._tr = 1; var tr = getComputedStyle(el).transitionProperty === 'all' ? '' : getComputedStyle(el).transition;
      el.style.transition = (tr && tr.indexOf('none') !== 0 ? tr + ', ' : '') + 'opacity .17s ease'; }
    if (RM || el.textContent === '' && !el._seen) { el._seen = 1; el.textContent = text; if (after) after(); return; }
    el._seen = 1; clearTimeout(el._t); el.style.opacity = 0;
    el._t = setTimeout(function () { el.textContent = el._want; if (after) after(); el.style.opacity = 1; }, 180);
  }
"""


def css(prefix, extra):
    return (BASE_CSS + extra).replace("@P", prefix)


def says(prefix, texts):
    """Every caption stacked in one grid cell, so the box never changes height between cases."""
    out = [f'<div class="{prefix}-say" aria-hidden="true">']
    for i, t in enumerate(texts):
        out.append(f'<p data-i="{i}"{" class=\"on\"" if i == 0 else ""}>{t}</p>')
    out.append("</div>")
    out.append(f'<p class="{prefix}-sr" aria-live="polite"></p>')
    return "".join(out)


# ---------------------------------------------------------------------------------------------------------------
# 1. Who is liable on the contract?
# ---------------------------------------------------------------------------------------------------------------
AGT_CASES = [  # button, principal state, agent state, principal bound to the third party, principal shown as, caption
    ("Agent had authority", "yes", "no", True, "known",
     "<b>Authority.</b> The contract binds the principal, so the principal is liable and the agent who signed it is not."),
    ("No authority", "no", "yes", False, "known",
     "<b>No authority.</b> The principal is not bound, so the third party's claim runs against the agent who made the deal."),
    ("Partially disclosed principal", "yes", "elect", True, "hidden",
     "<b>Partially disclosed.</b> The third party knows a principal exists but not who. Even with authority, the agent "
     "can be held to the contract if the third party so elects."),
    ("Undisclosed principal", "yes", "elect", True, "unknown",
     "<b>Undisclosed.</b> The third party thinks the agent is acting alone. The agent had authority, yet the third party "
     "may still elect to hold the agent liable."),
]
AGT_BADGE = {"yes": "Liable", "no": "Not liable", "elect": "Liable if the third party elects"}

AGT_CSS = r"""
.@P .@P-stage { position:relative; height:250px; margin:4px auto 0; max-width:640px; }
.@P .@P-stage svg { position:absolute; inset:0; width:100%; height:100%; overflow:visible; }
.@P .@P-stage line { stroke-width:3; vector-effect:non-scaling-stroke; transition:opacity .4s, stroke .4s; }
.@P .@P-node { position:absolute; transform:translate(-50%,-50%); width:min(34%, 190px); text-align:center; padding:8px 6px 8px; border-radius:12px;
  background:#fff; border:2px solid #9fbbe0; transition:border-color .35s, background .35s, opacity .35s;
  display:flex; flex-direction:column; align-items:center; justify-content:center; }
.@P .@P-node::after { content:""; position:absolute; inset:-2px; border:2px dashed #7b8794; border-radius:12px; opacity:0; transition:opacity .35s; pointer-events:none; }
.@P .@P-node .nm { position:relative; } .@P .@P-node .q { position:absolute; left:100%; padding-left:.2em; opacity:0; transition:opacity .35s; }
.@P .@P-node .nm { display:block; font-weight:900; font-size:1rem; color:var(--navy); line-height:1.15; }
.@P .@P-node .sub { display:block; font-size:.78rem; font-weight:700; color:var(--muted); min-height:1em; line-height:1.2; }
.@P .@P-node .bd { display:inline-block; margin-top:5px; padding:3px 9px; border-radius:99px; font-size:.78rem; font-weight:900; line-height:1.2;
  letter-spacing:.02em; transition:background .35s, color .35s; }
.@P .@P-node.yes { border-color:var(--red); background:#fdf2f1; } .@P .@P-node.yes .bd { background:var(--red); color:#fff; }
.@P .@P-node.no .bd { background:#e9edf2; color:var(--muted); }
.@P .@P-node.elect { border-color:#e0a030; background:#fff8ec; } .@P .@P-node.elect .bd { background:#f6c35b; color:#4a2c00; }
.@P .@P-node.third .bd { background:var(--sky); color:var(--navy); }
.@P .@P-node.hidden .q { opacity:1; }
.@P .@P-node.unknown { border-color:transparent; opacity:.82; } .@P .@P-node.unknown::after { opacity:1; }
.@P .@P-tag { position:absolute; transform:translate(-50%,-50%); font-size:.78rem; font-weight:800; color:var(--muted); background:#fff; padding:0 5px;
  border-radius:6px; white-space:nowrap; transition:opacity .4s, color .4s; }
.@P .@P-tag.bound { color:var(--red); }
@media (max-width:600px) { .@P .@P-stage { height:270px; } .@P .@P-node { width:40%; padding:6px 4px; } .@P .@P-node .nm { font-size:.92rem; }
  .@P .@P-tag { font-size:.72rem; } }
"""

AGT_JS = r"""
(function () {
  var root = document.getElementById('@P'); if (!root) return;
  var C = JSON.parse(root.querySelector('.@P-data').textContent), BADGE = C.badge, cases = C.cases;
  var tabs = root.querySelectorAll('.@P-tabs button'), P = root.querySelector('.@P-node.p'), A = root.querySelector('.@P-node.a');
  var bound = root.querySelector('.@P-pt'), btag = root.querySelector('.@P-tag.bound'), sr = root.querySelector('.@P-sr');
  var SUB = { known: 'acts through the agent', hidden: 'identity concealed', unknown: 'unknown to the third party' };
@FADE
  function show(i) {
    var c = cases[i];
    tabs.forEach(function (b, j) { b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
    P.className = '@P-node p ' + c[1] + ' ' + c[4]; A.className = '@P-node a ' + c[2];
    fade(P.querySelector('.bd'), BADGE[c[1]]); fade(A.querySelector('.bd'), BADGE[c[2]]);
    fade(P.querySelector('.sub'), SUB[c[4]]);
    bound.style.opacity = c[3] ? 1 : 0; btag.style.opacity = c[3] ? 1 : 0;
    root.querySelectorAll('.@P-say p').forEach(function (p) { p.classList.toggle('on', +p.dataset.i === i); });
    sr.textContent = root.querySelector('.@P-say p[data-i="' + i + '"]').textContent;
    root.setAttribute('data-case', i);
  }
  // each node is as tall as its tallest state at this width, so a longer badge never resizes it
  function fit() {
    if (!root.offsetWidth) return; root.classList.add('measure');
    [[P, 1, 4], [A, 2, -1]].forEach(function (q) { var el = q[0], bd = el.querySelector('.bd'), sub = el.querySelector('.sub'), h = 0, keep = [bd.textContent, sub.textContent];
      el.style.minHeight = ''; cases.forEach(function (c) { bd.textContent = BADGE[c[q[1]]]; if (q[2] > 0) sub.textContent = SUB[c[q[2]]]; h = Math.max(h, el.offsetHeight); });
      bd.textContent = keep[0]; sub.textContent = keep[1]; el.style.minHeight = h + 'px'; });
    void root.offsetWidth; root.classList.remove('measure');
  }
  tabs.forEach(function (b, j) { b.addEventListener('click', function () { show(j); }); });
  show(0); fit(); window.addEventListener('resize', fit); if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
})();
"""


def agency():
    pre = "bl-agt"
    for c in AGT_CASES:
        check_caption(c[5].replace("<b>", "").replace("</b>", ""))
    data = {"cases": [list(c) for c in AGT_CASES], "badge": AGT_BADGE}
    tabs = "".join(f'<button type="button" aria-pressed="false">{c[0]}</button>' for c in AGT_CASES)
    return (f'<div class="{pre}" id="{pre}" role="group" aria-label="Who is liable on the contract: principal, agent or both">\n'
            f'<style>{css(pre, AGT_CSS)}</style>\n'
            f'<p class="{pre}-title">Who Is Liable on the Contract?</p>\n'
            f'<p class="{pre}-lede">The agent signs with the third party. Pick a case to see who the third party can hold to it.</p>\n'
            f'<div class="{pre}-tabs" role="group" aria-label="Cases">{tabs}</div>\n'
            f'<div class="{pre}-stage">'
            f'<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
            f'<line x1="50" y1="16" x2="20" y2="80" stroke="#7b8794"/>'
            f'<line x1="20" y1="80" x2="80" y2="80" stroke="#003366"/>'
            f'<line class="{pre}-pt" x1="50" y1="16" x2="80" y2="80" stroke="#c62828" stroke-dasharray="7 5"/></svg>'
            f'<span class="{pre}-tag" style="left:27%;top:44%">agency</span>'
            f'<span class="{pre}-tag" style="left:50%;top:80%">contract</span>'
            f'<span class="{pre}-tag bound" style="left:73%;top:44%">bound</span>'
            f'<div class="{pre}-node p" style="left:50%;top:16%"><span class="nm">Principal<span class="q">?</span></span><span class="sub"></span><span class="bd"></span></div>'
            f'<div class="{pre}-node a" style="left:20%;top:80%"><span class="nm">Agent</span><span class="sub">signs the contract</span><span class="bd"></span></div>'
            f'<div class="{pre}-node third" style="left:80%;top:80%"><span class="nm">Third party</span><span class="sub">the other side</span><span class="bd">Holds the contract</span></div>'
            f'</div>\n'
            f'{says(pre, [c[5] for c in AGT_CASES])}\n'
            f'<script type="application/json" class="{pre}-data">{json.dumps(data)}</script>\n'
            f'<script>{AGT_JS.replace("@FADE", FADE_JS).replace("@P", pre)}</script>\n</div>')


# ---------------------------------------------------------------------------------------------------------------
# 2. Whose assets can creditors reach?
# ---------------------------------------------------------------------------------------------------------------
# owners: (name, shielded?, note). tax: None where the page does not say.
BIZ_FORMS = [
    ("Sole proprietorship", [("Sole proprietor", False, "unlimited liability")],
     "Pass-through: taxed once, as the owner's personal income",
     "<b>Sole proprietorship.</b> One owner holds every asset and every debt. Nothing stands between the business's "
     "creditors and the owner's own savings."),
    ("General partnership", [("Partner", False, "jointly and severally liable"), ("Partner", False, "jointly and severally liable")],
     "Pass-through: taxed once, as the partners' personal incomes",
     "<b>General partnership.</b> Every partner is exposed, and jointly and severally liable, so one partner can be "
     "made to answer for another's business debts."),
    ("LLP", [("Partner", True, "limited liability"), ("Partner", True, "limited liability")], None,
     "<b>Limited liability partnership.</b> A general partnership whose partners are shielded. Whether the form is "
     "available at all depends on state law."),
    ("Limited partnership", [("General partner", False, "jointly and severally liable"), ("Limited partner", True, "up to the capital invested")], None,
     "<b>Limited partnership.</b> Two kinds of partner: the general partner is fully exposed, while the limited partner "
     "risks only the capital put in."),
    ("LLLP", [("General partner", True, "limited liability"), ("Limited partner", True, "up to the capital invested")], None,
     "<b>LLLP.</b> A limited partnership whose general partners are shielded too. Only a handful of states, Florida "
     "among them, allow it."),
    ("Corporation", [("Shareholder", True, "up to the amount invested"), ("Shareholder", True, "up to the amount invested")],
     "Taxed twice: once as corporate profit, again as dividends",
     "<b>Corporation.</b> A separate legal entity, so shareholders can lose only their investment. The price is double "
     "taxation of the profits paid out as dividends."),
    ("LLC", [("Member", True, "limited liability"), ("Member", True, "limited liability")],
     "Pass-through, as in a partnership",
     "<b>LLC.</b> The hybrid: a partnership's pass-through taxation together with a corporation's limited liability."),
]
BIZ_PIERCE = ("<b>Veil pierced.</b> Where the corporation was formed to defraud creditors, a court can let them past "
              "the shield to the shareholders' own assets. It is rare.")

BIZ_CSS = r"""
.@P .@P-stage { max-width:680px; margin:0 auto; }
.@P .@P-biz { display:flex; align-items:center; justify-content:center; gap:10px; flex-wrap:wrap; padding:10px 12px; border-radius:12px; background:var(--navy); color:#fff; }
.@P .@P-biz .nm { font-weight:900; font-size:1.02rem; }
.@P .@P-biz .debt { font-weight:800; font-size:.84rem; background:#c62828; border-radius:99px; padding:3px 10px; }
.@P .@P-owners { --g:10px; display:flex; gap:var(--g); margin-top:0; }
.@P .@P-col { flex:1 1 0; min-width:0; display:flex; flex-direction:column; align-items:stretch; transition:transform .5s cubic-bezier(.45,0,.25,1), opacity .35s; }
.@P .@P-owners.one .@P-col:first-child { transform:translateX(calc(50% + var(--g) / 2)); }
.@P .@P-owners.one .@P-col:last-child { opacity:0; visibility:hidden; transition:transform .5s, opacity .35s, visibility 0s .35s; }
.@P .@P-own { flex:1 1 auto; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.@P .@P-gap { position:relative; height:64px; }
.@P .@P-arrow { position:absolute; left:50%; top:0; bottom:0; width:3px; margin-left:-1.5px; background:var(--red); transition:opacity .35s, transform .45s; transform-origin:top; }
.@P .@P-arrow::after { content:""; position:absolute; left:50%; bottom:-2px; margin-left:-7px; border:7px solid transparent; border-top:10px solid var(--red); border-bottom:0; }
.@P .@P-shield { position:absolute; left:4%; right:4%; top:22px; height:22px; border-radius:7px; background:linear-gradient(#2a78d6,#1565c0); color:#fff;
  font-size:.74rem; font-weight:900; letter-spacing:.04em; display:flex; align-items:center; justify-content:center; transition:opacity .35s, transform .35s; }
.@P .@P-col.open .@P-shield { opacity:0; transform:scaleX(.3); }
/* the shield leaves before the arrow reaches through it, and arrives after the arrow has drawn back, so the arrow never
   runs under the word SHIELD */
.@P .@P-col.shut .@P-shield { transition:opacity .3s .3s, transform .3s .3s; }
.@P .@P-col.open .@P-arrow { transition:opacity .35s, transform .45s .25s; }
.@P .@P-col.shut .@P-arrow { transform:scaleY(.32); }
.@P .@P-col.open .@P-arrow { transform:none; }
.@P .@P-own { border:2px solid #c5d2e4; border-radius:12px; padding:8px 6px; text-align:center; background:#fff; transition:border-color .35s, background .35s; }
.@P .@P-own .who { display:block; font-weight:900; font-size:.95rem; color:var(--navy); }
.@P .@P-own .assets { display:inline-block; margin:5px 0 3px; font-size:.78rem; font-weight:800; padding:3px 8px; border-radius:99px; background:#eef3f9; color:var(--ink); }
.@P .@P-own .note { display:block; font-size:.78rem; font-weight:700; color:var(--muted); line-height:1.2; }
.@P .@P-col.open .@P-own { border-color:var(--red); background:#fdf2f1; }
.@P .@P-col.open .@P-own .assets { background:var(--red); color:#fff; }
.@P .@P-col.shut .@P-own { border-color:#7fb0e8; }
.@P .@P-tax { margin:10px 0 0; display:flex; align-items:center; justify-content:center; text-align:center; font-size:.88rem; font-weight:800; color:var(--navy); min-height:1.3em; }
.@P .@P-tax span { display:inline-block; padding:4px 10px; border-radius:8px; background:var(--sky); }
.@P .@P-tax.none span { visibility:hidden; }
.@P .@P-pierce { transition:opacity .3s; } .@P .@P-pierce.off { opacity:0; transition:opacity .3s, visibility 0s .3s; }
.@P .@P-pierce button { transition:background .25s, color .25s, border-color .25s; }
.@P .@P-pierce { display:flex; justify-content:center; margin-top:8px; min-height:44px; }
.@P .@P-pierce button { font:inherit; font-size:.88rem; font-weight:800; min-height:44px; padding:6px 14px; border-radius:9px; cursor:pointer;
  border:1.5px dashed var(--red); background:#fff; color:var(--red); }
.@P .@P-pierce button[aria-pressed=true] { background:var(--red); color:#fff; border-style:solid; }
.@P .@P-pierce.off { visibility:hidden; }
@media (max-width:600px) { .@P .@P-owners { --g:6px; } .@P .@P-own .who { font-size:.86rem; } .@P .@P-gap { height:56px; } }
"""

BIZ_JS = r"""
(function () {
  var root = document.getElementById('@P'); if (!root) return;
  var D = JSON.parse(root.querySelector('.@P-data').textContent), F = D.forms;
  var tabs = root.querySelectorAll('.@P-tabs button'), owners = root.querySelector('.@P-owners'), tax = root.querySelector('.@P-tax');
  var pw = root.querySelector('.@P-pierce'), pb = pw.querySelector('button'), sr = root.querySelector('.@P-sr'), cur = 0, pierced = false;
@FADE
  // two owner columns built once: a form's owners change by fading their words, the shields and arrows by transition,
  // and a one-owner form slides its owner to the middle while the second column fades away
  var tpl = '<div class="@P-col shut"><div class="@P-gap"><span class="@P-arrow"></span><span class="@P-shield">SHIELD</span></div>' +
    '<div class="@P-own"><span class="who"></span><span class="assets"></span><span class="note"></span></div></div>';
  owners.innerHTML = tpl + tpl; var cols = owners.querySelectorAll('.@P-col');
  function paint(i, now) {
    var f = F[i], set = now ? function (el, x) { el.textContent = x; el._want = x; } : fade;
    owners.classList.toggle('one', f[1].length === 1);
    f[1].forEach(function (o, j) { var open = !o[1] || pierced, c = cols[j];
      c.className = '@P-col ' + (open ? 'open' : 'shut');
      set(c.querySelector('.who'), o[0]); set(c.querySelector('.assets'), open ? 'Personal assets at risk' : 'Personal assets safe');
      set(c.querySelector('.note'), pierced ? 'veil pierced' : o[2]); });
    if (now) { set(tax.querySelector('span'), f[2] || '-'); tax.className = '@P-tax' + (f[2] ? '' : ' none'); }
  }
  // the owners' boxes are as tall as the tallest form's at this width
  function fit() {
    if (!root.offsetWidth) return; root.classList.add('measure'); var h = 0, h2 = 0, keep = pierced;
    owners.style.minHeight = ''; tax.style.minHeight = '';
    F.forEach(function (f, i) { [false, true].forEach(function (pz) { pierced = pz; paint(i, true); h = Math.max(h, owners.offsetHeight); h2 = Math.max(h2, tax.offsetHeight); }); });
    pierced = keep; paint(cur, true); owners.style.minHeight = h + 'px'; tax.style.minHeight = h2 + 'px'; void root.offsetWidth; root.classList.remove('measure');
  }
  function say(i) { root.querySelectorAll('.@P-say p').forEach(function (p) { p.classList.toggle('on', +p.dataset.i === i); });
    sr.textContent = root.querySelector('.@P-say p[data-i="' + i + '"]').textContent; }
  function show(i, keep) {
    cur = i; if (!keep) pierced = false; var f = F[i], corp = f[0] === 'Corporation';
    tabs.forEach(function (b, j) { b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
    paint(i, false);
    var ts = tax.querySelector('span'); fade(ts, f[2] || '-', function () { tax.className = '@P-tax' + (f[2] ? '' : ' none'); });
    pw.classList.toggle('off', !corp); pb.setAttribute('aria-pressed', pierced ? 'true' : 'false'); pb.disabled = !corp;
    say(pierced ? F.length : i); root.setAttribute('data-form', i); root.setAttribute('data-pierced', pierced ? 1 : 0);
  }
  tabs.forEach(function (b, j) { b.addEventListener('click', function () { show(j); }); });
  pb.addEventListener('click', function () { pierced = !pierced; show(cur, true); });
  paint(0, true); show(0); fit(); window.addEventListener('resize', fit); if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
})();
"""


def business():
    pre = "bl-biz"
    for f in BIZ_FORMS:
        check_caption(f[3].replace("<b>", "").replace("</b>", ""))
    check_caption(BIZ_PIERCE.replace("<b>", "").replace("</b>", ""))
    data = {"forms": [[f[0], [list(o) for o in f[1]], f[2]] for f in BIZ_FORMS]}
    tabs = "".join(f'<button type="button" aria-pressed="false">{f[0]}</button>' for f in BIZ_FORMS)
    return (f'<div class="{pre}" id="{pre}" role="group" aria-label="Which owners each business form shields from its debts">\n'
            f'<style>{css(pre, BIZ_CSS)}</style>\n'
            f'<p class="{pre}-title">Whose Assets Can Creditors Reach?</p>\n'
            f'<p class="{pre}-lede">Pick a business form. A red arrow reaches an owner with no liability shield; a blue shield stops it.</p>\n'
            f'<div class="{pre}-tabs" role="group" aria-label="Business forms">{tabs}</div>\n'
            f'<div class="{pre}-stage"><div class="{pre}-biz"><span class="nm">The business</span><span class="debt">Debts owed to creditors</span></div>'
            f'<div class="{pre}-owners"></div></div>\n'
            f'<p class="{pre}-tax"><span></span></p>\n'
            f'<div class="{pre}-pierce off"><button type="button" aria-pressed="false">Fraud: pierce the corporate veil</button></div>\n'
            f'{says(pre, [f[3] for f in BIZ_FORMS] + [BIZ_PIERCE])}\n'
            f'<script type="application/json" class="{pre}-data">{json.dumps(data)}</script>\n'
            f'<script>{BIZ_JS.replace("@FADE", FADE_JS).replace("@P", pre)}</script>\n</div>')


# ---------------------------------------------------------------------------------------------------------------
# 3. Reporting up the ladder (Sarbanes-Oxley)
# ---------------------------------------------------------------------------------------------------------------
SOX_RUNGS = ["Board of directors", "Higher authority in the company", "In-house attorney"]
SOX_STEPS = [
    ("Wrongdoing spotted",
     "<b>Wrongdoing spotted.</b> An in-house attorney finds wrongdoing inside the company. Under SOX, keeping quiet is "
     "not an option."),
    ("Report up",
     "<b>Report up.</b> The attorney must take it to a higher authority within the company. Some argue this duty "
     "cuts against the long-standing attorney-client privilege."),
    ("To the board",
     "<b>To the board.</b> If that does not settle it, the report keeps climbing, all the way to the board of directors."),
    ("No corrective action",
     "<b>No corrective action.</b> The board has heard it and does nothing to fix the problem."),
    ("Noisy withdrawal",
     "<b>Noisy withdrawal.</b> With every rung tried and nothing fixed, SOX forces the lawyer out, and the exit has to be "
     "noisy rather than silent."),
]

SOX_CSS = r"""
.@P .@P-stage { position:relative; max-width:520px; margin:0 auto; padding:6px 0 4px; }
.@P .@P-rail { position:absolute; top:22px; bottom:40px; left:calc(50% - 132px); width:8px; border-radius:4px; background:#d9e3ef; }
.@P .@P-rail.r { left:auto; right:calc(50% - 132px); }
.@P .@P-rung { position:relative; display:flex; align-items:center; justify-content:center; height:70px; }
.@P .@P-rung .box { position:relative; z-index:1; width:240px; max-width:76%; padding:9px 10px; border-radius:11px; text-align:center; font-weight:900;
  font-size:.96rem; color:var(--navy); background:#fff; border:2px solid #c5d2e4; transition:border-color .35s, background .35s, color .35s, transform .35s; }
.@P .@P-rung .box small { display:block; font-weight:800; font-size:.76rem; color:var(--muted); min-height:1.1em; }
.@P .@P-rung.lit .box { border-color:var(--red); background:#fdf2f1; }
.@P .@P-rung.fail .box { border-color:#7b8794; background:#eef1f5; color:#5b6474; }
.@P .@P-rung.fail .box small { color:var(--red); }
.@P .@P-up { position:absolute; z-index:2; right:calc(50% - 168px); width:34px; height:58px; top:41px; opacity:0; transition:opacity .35s; }
.@P .@P-up.on { opacity:1; }
.@P .@P-up svg { width:100%; height:100%; }
.@P .@P-out { position:absolute; z-index:2; left:calc(50% + 128px); bottom:4px; display:flex; align-items:center; gap:6px; opacity:0; transform:translateX(-12px);
  transition:opacity .4s, transform .4s; font-weight:900; color:var(--red); font-size:.9rem; }
.@P .@P-out.on { opacity:1; transform:none; }
.@P .@P-bar { display:flex; align-items:center; gap:8px; margin-top:10px; }
.@P .@P-bar button { flex:0 0 auto; }
.@P .@P-dots { flex:1 1 auto; display:flex; gap:5px; justify-content:center; }
.@P .@P-dots i { width:9px; height:9px; border-radius:50%; background:#c5d2e4; transition:background .3s; }
.@P .@P-dots i.on { background:var(--navy); }
.@P .@P-n { font-size:.86rem; font-weight:800; color:var(--muted); min-width:3.2em; text-align:right; }
@media (max-width:600px) {
  .@P .@P-rail { left:6%; } .@P .@P-rail.r { right:6%; left:auto; }
  .@P .@P-rung .box { width:60%; max-width:none; font-size:.88rem; margin-right:20%; }
  .@P .@P-up { right:20%; } .@P .@P-out { left:auto; right:2%; bottom:auto; top:160px; flex-direction:column; gap:0; font-size:.8rem; text-align:center; }
}
"""

SOX_JS = r"""
(function () {
  var root = document.getElementById('@P'); if (!root) return;
  var n = +root.dataset.n, k = 0, R = root.querySelectorAll('.@P-rung'), U = root.querySelectorAll('.@P-up'), out = root.querySelector('.@P-out');
  var prev = root.querySelector('.@P-prev'), next = root.querySelector('.@P-next'), dots = root.querySelectorAll('.@P-dots i'), num = root.querySelector('.@P-n');
  var sr = root.querySelector('.@P-sr');
@FADE
  // rungs run top to bottom: board (0), higher authority (1), attorney (2)
  function show(j) {
    k = Math.max(0, Math.min(n - 1, j));
    R[2].classList.toggle('lit', k >= 0 && k < 4); R[1].classList.toggle('lit', k >= 1 && k < 4); R[0].classList.toggle('lit', k >= 2 && k < 3);
    R[0].classList.toggle('fail', k >= 3);
    fade(R[0].querySelector('small'), k >= 3 ? 'no corrective action' : '\u00a0');
    fade(R[2].querySelector('small'), k >= 4 ? 'withdraws' : 'spots wrongdoing');
    U[1].classList.toggle('on', k >= 1); U[0].classList.toggle('on', k >= 2); out.classList.toggle('on', k >= 4);
    R[2].classList.toggle('fail', k >= 4);
    prev.disabled = k === 0; next.disabled = k === n - 1;
    dots.forEach(function (d, i) { d.classList.toggle('on', i <= k); });
    fade(num, (k + 1) + ' / ' + n);
    root.querySelectorAll('.@P-say p').forEach(function (p) { p.classList.toggle('on', +p.dataset.i === k); });
    sr.textContent = root.querySelector('.@P-say p[data-i="' + k + '"]').textContent;
    root.setAttribute('data-step', k);
  }
  prev.addEventListener('click', function () { show(k - 1); }); next.addEventListener('click', function () { show(k + 1); });
  show(0);
})();
"""

UP_SVG = ('<svg viewBox="0 0 34 58" aria-hidden="true"><path d="M8 54 C 30 44, 30 16, 12 6" fill="none" stroke="#c62828" stroke-width="3.2" '
          'stroke-linecap="round"/><path d="M5 3 L 17 3 L 13 13 Z" fill="#c62828" transform="rotate(18 11 7)"/></svg>')


def sox():
    pre = "bl-sox"
    for s in SOX_STEPS:
        check_caption(s[1].replace("<b>", "").replace("</b>", ""))
    rungs = "".join(f'<div class="{pre}-rung"><div class="box">{r}<small></small></div></div>' for r in SOX_RUNGS)
    ups = (f'<span class="{pre}-up" style="top:41px">{UP_SVG}</span><span class="{pre}-up" style="top:111px">{UP_SVG}</span>')
    exit_ = (f'<span class="{pre}-out" aria-hidden="true"><svg width="34" height="24" viewBox="0 0 34 24"><path d="M2 12 H 28" stroke="#c62828" '
             f'stroke-width="3.2" stroke-linecap="round"/><path d="M22 4 L 32 12 L 22 20 Z" fill="#c62828"/></svg>NOISY<br>WITHDRAWAL</span>')
    dots = "".join("<i></i>" for _ in SOX_STEPS)
    return (f'<div class="{pre}" id="{pre}" data-n="{len(SOX_STEPS)}" role="group" aria-label="Sarbanes-Oxley: reporting wrongdoing up the ladder">\n'
            f'<style>{css(pre, SOX_CSS)}</style>\n'
            f'<p class="{pre}-title">Reporting Up the Ladder</p>\n'
            f'<p class="{pre}-lede">Step through what SOX asks of an in-house attorney who finds wrongdoing.</p>\n'
            f'<div class="{pre}-stage" aria-hidden="true"><span class="{pre}-rail"></span><span class="{pre}-rail r"></span>{rungs}{ups}{exit_}</div>\n'
            f'{says(pre, [s[1] for s in SOX_STEPS])}\n'
            f'<div class="{pre}-bar"><button type="button" class="{pre}-prev" aria-label="Previous step">&#9664;</button>'
            f'<span class="{pre}-dots">{dots}</span><span class="{pre}-n"></span>'
            f'<button type="button" class="{pre}-next" aria-label="Next step">&#9654;</button></div>\n'
            f'<script>{SOX_JS.replace("@FADE", FADE_JS).replace("@P", pre)}</script>\n</div>')


AGT_ANCHOR = ("<p>In these cases, the authorized agent may be liable on the contract, at the election of the third party, "
              "even if he or she had authority to enter into the contract.</p>")
BIZ_ANCHOR = ("<p>A <strong>limited liability company (LLC)</strong> is a hybrid of a partnership and a corporation. It has "
              "the pass-through tax advantages of a partnership and the limited liability of a corporation.</p>")
SOX_ANCHOR = "SOX forces him to make a <strong>noisy withdrawal</strong>.</p>"


# Ian, round 2 (2026-12-10): spelling only, never content. Each must match exactly once.
FIXES = [
    ("law comes from values of mortality and right and wrong", "law comes from values of morality and right and wrong", 1),
    ("<strong>avocet</strong>, and <strong>juriste</strong>", "<strong>avocat</strong>, and <strong>juriste</strong>", 1),
    ("<strong>Codes</strong> are systemic collections of the law", "<strong>Codes</strong> are systematic collections of the law", 1),
]


def build(src):
    p = Page(src)
    p.insert_after(AGT_ANCHOR, agency())
    p.insert_after(BIZ_ANCHOR, business())
    p.insert_after(SOX_ANCHOR, sox())
    p.fix(FIXES)
    return p


if __name__ == "__main__":
    build_main(build)
