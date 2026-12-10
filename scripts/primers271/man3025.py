"""MAN3025 Spring '27 primer (Full): two figures redrawn, one added from the prose (2026-12-10).

  01  Carroll's CSR pyramid           -> built level by level from the base, as the page says companies climb it:
                                          economic, legal, ethical, philanthropic, each with the page's own wording
                                          (be profitable / obey the law / be ethical / be a good global corporate
                                          citizen; required, required, expected, desired), then the climb.
  02  risk / investment arrow         -> a stepped scale: the arrow first, then the five expansion techniques rise
                                          one step at a time, numbered as in the page's list.
  added: the stakeholder environment  -> after the internal / external stakeholder list, nested boxes built from the
                                          inside out: the organization and its internal stakeholders, the task
                                          environment around it, the general environment around that, and the general
                                          forces pressing in on the task environment. Every name is the list's own.

    python scripts/primers271/man3025.py SRC_FULL.html OUT_FULL.html
"""
import sys, os, re, json, html as HT
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from biz_common import film, apply

# ---------------------------------------------------------------- 1. CSR pyramid
CSR_PARTS = [
    ("Economic", 1.2, 2.6, "The base: a company has to make money first, or nothing above it can be paid for."),
    ("Legal", 1.2, 2.6, "Profit has to be earned within the law. Like the base, this level is required, not optional."),
    ("Ethical", 1.2, 2.6, "Above the law sits doing what is right and fair, which stakeholders expect even where no law demands it."),
    ("Philanthropic", 1.2, 2.6, "At the top, giving back as a good corporate citizen: desired by stakeholders, but the least binding level."),
    ("Climbing the pyramid", 1.6, 3.6, "The pull runs from required, through expected, to desired: each level rests on the ones beneath it."),
]
CSR = [("Economic", "Be profitable", "required by global capitalism", "#003366"),
       ("Legal", "Obey the law", "required by global stakeholders", "#1d5a96"),
       ("Ethical", "Be ethical", "expected by global stakeholders", "#4b86c2"),
       ("Philanthropic", "Be a good global\ncorporate citizen", "desired by global stakeholders", "#8fb8e3")]
CSR_JS = r"""
  var LV = @LV;
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, px = nar ? 22 : 40, pw = nar ? 150 : 300, top = nar ? 22 : 44, bot = L.H - (nar ? 18 : 22), h = (bot - top) / 4;
    var cx = px + pw / 2, tx = px + pw + (nar ? 10 : 34);
    function xAt(y, side) { var u = (y - top) / (bot - top); return cx + side * u * pw / 2; }
    for (var i = 0; i < 4; i++) { var a = S(i); if (a <= 0) continue;
      var yb = bot - i * h, yt = yb - h, drop = (1 - seg(a, 0, .7)) * -40;
      ctx.save(); ctx.globalAlpha *= seg(a, 0, .5); ctx.translate(0, drop);
      ctx.beginPath(); ctx.moveTo(xAt(yb, -1), yb); ctx.lineTo(xAt(yb, 1), yb); ctx.lineTo(xAt(yt, 1), yt); ctx.lineTo(xAt(yt, -1), yt); ctx.closePath();
      ctx.fillStyle = LV[i][3]; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.stroke(); ctx.restore();
      var ym = yb - h / 2 + drop, la = seg(a, .4, 1);
      var base = nar ? 13.5 : 17, sz = base, lyy = ym + (i === 3 ? h * .2 : 0);
      ctx.save(); ctx.font = '900 ' + base + 'px ' + FONT; var tw0 = ctx.measureText(LV[i][0]).width; ctx.restore();
      var room = 2 * (xAt(lyy - base * .55, 1) - cx) - 10; if (tw0 > room) sz = base * room / tw0;
      if (sz >= 11) text(ctx, LV[i][0], cx, lyy, { size: sz, weight: 900, align: 'center', color: i === 3 ? '#003366' : '#fff', halo: false, a: la });
      else if (!nar) text(ctx, LV[i][0], cx, top - 16 + drop, { size: 15, weight: 900, align: 'center', color: '#003366', a: la });   // above the apex
      // the description, right of the pyramid, with a leader into the level
      var ly = ym;
      ctx.save(); ctx.globalAlpha *= la; ctx.strokeStyle = '#9aa6b8'; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
      if (!nar) { ctx.beginPath(); ctx.moveTo(xAt(ym, 1) - (i === 3 ? 4 : 8), ly); ctx.lineTo(tx - 6, ly); ctx.stroke(); } ctx.restore();
      text(ctx, (nar && i === 3 ? 'Philanthropic:\n' : '') + LV[i][1].replace('\n', nar ? '\n' : ' '), tx, ly - (nar ? (i === 3 ? 14 : 8) : 10), { size: nar ? 13 : 16, weight: 800, color: '#003366', a: la });
      text(ctx, nar ? LV[i][2].replace(' global ', ' global\n') : LV[i][2], tx, ly + (nar ? (i === 3 ? 16 : 4) : 13), { size: nar ? 11.5 : 14, weight: 600, color: '#5b6474', a: la, italic: true, base: nar ? 'top' : 'middle' });
    }
    var s4 = S(4);
    if (s4 > 0) { var ax = px - (nar ? 0 : 14) + (nar ? 4 : 0);
      if (!nar) { arrow(ctx, px - 6, bot - 4, lerp(px - 6, cx - 20, 0) , lerp(bot - 4, top + 10, seg(s4, 0, .8)), { head: 11, w: 3 });
        ctx.save(); ctx.translate(px - 20, (top + bot) / 2); ctx.rotate(-Math.PI / 2); text(ctx, 'start at the base, work up', 0, 0, { size: 13, weight: 800, align: 'center', color: '#c62828', a: seg(s4, .5, 1) }); ctx.restore(); }
      else { arrow(ctx, 9, bot - 2, 9, lerp(bot - 2, top + 6, seg(s4, 0, .8)), { head: 10, w: 2.6 }); }
    }
  } };
""".replace("@LV", json.dumps(CSR))

# ---------------------------------------------------------------- 2. expansion modes
MODES = ["Global\nOutsourcing", "Importing, Exporting,\nand Countertrading", "Licensing and\nFranchising", "Joint\nVentures", "Wholly-Owned\nSubsidiaries"]
RISK_PARTS = [
    ("The scale", 1.2, 2.4, "The five ways into a foreign market line up on one scale: the more a firm commits abroad, the more it puts at risk."),
    ("1 Global Outsourcing", 1.0, 2.4, "Buying labor, goods or services from foreign suppliers asks the least: the firm owns nothing abroad."),
    ("2 Importing, Exporting, Countertrading", 1.0, 2.4, "Trading goods across the border is a step up: the firm now depends on foreign buyers and sellers."),
    ("3 Licensing and Franchising", 1.0, 2.4, "A foreign company uses the firm's product or brand for a fee, so its reputation now rides on someone else."),
    ("4 Joint Ventures", 1.0, 2.4, "Starting a new enterprise abroad with a partner means sharing the investment, the control and the risk."),
    ("5 Wholly-Owned Subsidiaries", 1.2, 3.6, "Owning the foreign operation outright, by buying it or building a greenfield venture, is the biggest commitment of all."),
]
RISK_JS = r"""
  var M = @M;
  var FIG = { draw: function (ctx, S, k, f, L) {
    var nar = L.nar, red = '#c62828', navy = '#003366';
    var cols = ['#c9dbef', '#9cc0e6', '#6b9fd6', '#3c78bb', '#003366'];
    var s0 = S(0);
    if (!nar) {
      var x0 = 40, x1 = L.W - 40, ay = L.H - 46, bw = (x1 - x0) / 5, base = ay - 16;
      arrow(ctx, x0, ay, lerp(x0, x1, seg(s0, 0, .8)), ay, { head: 14, w: 5 });
      text(ctx, 'Lower risk & investment', x0, ay + 22, { size: 13.5, weight: 800, color: '#5b6474', a: seg(s0, .5, 1) });
      text(ctx, 'Higher risk & investment', x1, ay + 22, { size: 13.5, weight: 800, align: 'right', color: red, a: seg(s0, .5, 1) });
      for (var i = 0; i < 5; i++) { var a = S(i + 1); if (a <= 0) continue;
        var hgt = 34 + i * 40, hh = hgt * seg(a, 0, .7), x = x0 + i * bw + 3;
        ctx.save(); ctx.fillStyle = cols[i]; rr(ctx, x, base - hh, bw - 6, hh, 6); ctx.fill(); ctx.restore();
        text(ctx, String(i + 1), x + (bw - 6) / 2, base - hh + 16, { size: 15, weight: 900, align: 'center', color: i < 2 ? navy : '#fff', halo: false, a: seg(a, .5, 1) });
        var em = L.E(i + 1);   // the step's own label darkens as it arrives and greys as the next one comes
        text(ctx, M[i], x + (bw - 6) / 2, base - hgt - 10, { size: 14, weight: 800, align: 'center', base: 'bottom', color: '#33415c', a: seg(a, .4, 1) * (1 - em) });
        if (em > 0) text(ctx, M[i], x + (bw - 6) / 2, base - hgt - 10, { size: 14, weight: 800, align: 'center', base: 'bottom', color: navy, a: seg(a, .4, 1) * em, halo: false });
      }
    } else {
      var x0 = 14, x1 = L.W - 14, ay = L.H - 40, top = 16, rh = (ay - 30 - top) / 5;
      arrow(ctx, x0, ay, lerp(x0, x1, seg(s0, 0, .8)), ay, { head: 12, w: 4 });
      text(ctx, 'Lower risk', x0, ay + 18, { size: 12.5, weight: 800, color: '#5b6474', a: seg(s0, .5, 1) });
      text(ctx, 'Higher risk', x1, ay + 18, { size: 12.5, weight: 800, align: 'right', color: red, a: seg(s0, .5, 1) });
      for (var i = 0; i < 5; i++) { var a = S(i + 1); if (a <= 0) continue;
        var y = ay - 26 - (i + 1) * rh, len = (x1 - x0) * (.2 + .2 * i) * seg(a, 0, .7);
        ctx.save(); ctx.fillStyle = cols[i]; rr(ctx, x0, y + rh * .5, len, rh * .42, 5); ctx.fill(); ctx.restore();
        var em = L.E(i + 1);
        text(ctx, (i + 1) + '  ' + M[i].replace(/\n/g, ' '), x0, y + rh * .3, { size: 13, weight: 800, color: '#33415c', a: seg(a, .4, 1) * (1 - em) });
        if (em > 0) text(ctx, (i + 1) + '  ' + M[i].replace(/\n/g, ' '), x0, y + rh * .3, { size: 13, weight: 800, color: navy, a: seg(a, .4, 1) * em, halo: false });
      }
    }
  } };
""".replace("@M", json.dumps(MODES))

# ---------------------------------------------------------------- added: the environment around the organization
INTERNAL = ["Employees", "Owners", "Board of directors"]
TASK = ["Customers", "Competitors", "Suppliers", "Distributors", "Strategic allies", "Employee organizations", "Local communities",
        "Financial institutions", "Government regulators", "Special interest groups", "Mass media"]
GENERAL = ["Economic", "Technological", "Sociocultural", "Demographic", "Political-legal", "International"]
ENV_PARTS = [
    ("Inside the company", 1.0, 2.6, "At the centre: the people who work for, own and direct the company."),
    ("The task environment", 1.4, 3.0, "Around it are the outside groups it deals with day to day, from customers to regulators."),
    ("The general environment", 1.4, 3.0, "Around all of that: broad forces no single company controls, like the economy or technology."),
    ("Forces press inward", 1.4, 3.8, "General forces work inward, reshaping the task environment and, through it, the company."),
]
ENV_CSS = r"""
.@P .@P-env { padding:12px; }
.@P .@P-nar { display:none; }
.@P .@P-ring { border-radius:14px; padding:10px 10px 12px; transition:none; }
.@P .@P-g { background:#eef3f9; border:2px solid #9aa6b8; }
.@P .@P-t { background:#e6f2ff; border:2px solid #4b86c2; }
.@P .@P-o { background:#003366; border:2px solid #003366; margin-top:8px; color:#fff; }
.@P .@P-h { font-weight:900; font-size:.95rem; margin:0 2px 7px; letter-spacing:.01em; }
.@P .@P-g > .@P-h { color:#33415c; } .@P .@P-t > .@P-h { color:#003366; } .@P .@P-o > .@P-h { color:#fff; }
.@P .@P-chipz { display:flex; flex-wrap:wrap; gap:5px; }
.@P .@P-c { display:inline-block; font-size:.82rem; font-weight:700; line-height:1.2; padding:4px 9px; border-radius:12px; background:#fff; color:#1c2a44; border:1px solid #c9d6e6; }
.@P .@P-o .@P-c { background:#1d5a96; color:#fff; border-color:#1d5a96; }
.@P .@P-g > .@P-chipz .@P-c { background:#fff; border-color:#9aa6b8; }
.@P .@P-press { position:relative; }
.@P .@P-ars { display:flex; justify-content:space-around; height:22px; position:relative; }
.@P .@P-ars span { position:relative; width:0; }
.@P .@P-ars span::before { content:""; position:absolute; left:-1.5px; top:3px; width:3px; height:10px; background:#c62828; }
.@P .@P-ars span::after { content:""; position:absolute; left:-6px; top:12px; border:6px solid transparent; border-top:8px solid #c62828; border-bottom:0; }
@media (max-width:600px) { .@P .@P-wide { display:none; } .@P .@P-nar { display:inline; } .@P .@P-c { display:inline; font-size:.75rem; padding:0; border:0; background:none; border-radius:0; font-weight:600; }
  .@P .@P-c:not(:last-child)::after { content:"\00A0\00B7\0020"; color:#9aa6b8; font-weight:800; }
  .@P .@P-o .@P-c { background:none; color:#fff; } .@P .@P-g > .@P-chipz .@P-c { background:none; }
  .@P .@P-chipz { display:block; line-height:1.3; } .@P .@P-env { padding:4px; }
  .@P .@P-ring { padding:5px 6px 6px; border-radius:10px; } .@P .@P-h { font-size:.78rem; margin:0 1px 2px; line-height:1.25; } .@P .@P-ars { height:16px; }
  .@P .@P-ars span::before { top:2px; height:7px; } .@P .@P-ars span::after { top:8px; } .@P .@P-o { margin-top:5px; } }
"""


def env_stage(p):
    chips = lambda xs: "".join('<span class="%s-c">%s</span>' % (p, HT.escape(x)) for x in xs)
    return ('<div class="%s-env" role="img" aria-label="Nested boxes: the general environment contains the task environment, which contains the organization and its internal stakeholders.">'
            '<div class="%s-ring %s-g"><div class="%s-h">General environment<span class="%s-wide"> (macroenvironment)</span>: forces</div><div class="%s-chipz">%s</div>'
            '<div class="%s-ars" aria-hidden="true"><span></span><span></span><span></span></div>'
            '<div class="%s-ring %s-t"><div class="%s-h">Task environment</div><div class="%s-chipz">%s</div>'
            '<div class="%s-ring %s-o"><div class="%s-h"><span class="%s-wide">The organization: i</span><span class="%s-nar">I</span>nternal stakeholders</div><div class="%s-chipz">%s</div></div>'
            '</div></div></div>' % (p, p, p, p, p, p, chips(GENERAL), p, p, p, p, p, chips(TASK), p, p, p, p, p, p, chips(INTERNAL)))


ENV_JS = r"""
  var FIG = { draw: function (ctx, S, k, f, L) {
    var r = L.root, g = r.querySelector('.@P-g'), t = r.querySelector('.@P-t'), o = r.querySelector('.@P-o'), ars = r.querySelector('.@P-ars');
    function mix(c1, c2, u) { var p = function (c) { return [parseInt(c.substr(1, 2), 16), parseInt(c.substr(3, 2), 16), parseInt(c.substr(5, 2), 16)]; }, x = p(c1), y = p(c2);
      return 'rgb(' + [0, 1, 2].map(function (i) { return Math.round(x[i] + (y[i] - x[i]) * u); }).join(',') + ')'; }
    function show(el, a, bg, bd) {   // a ring fades in: its fill, its border (from the pale outline it starts as) and its words together
      el.style.background = 'rgba(' + [parseInt(bg.substr(1, 2), 16), parseInt(bg.substr(3, 2), 16), parseInt(bg.substr(5, 2), 16), a.toFixed(3)].join(',') + ')';
      el.style.borderColor = mix('#d7e0ec', bd, a); el.style.borderStyle = 'solid';
      var kids = el.children; for (var i = 0; i < kids.length; i++) if (!kids[i].classList.contains('@P-ring') && !kids[i].classList.contains('@P-ars')) kids[i].style.opacity = (.18 + .82 * a).toFixed(3);
      el.style.boxShadow = a > 0 && a < 1 ? '0 0 0 ' + (3 * (1 - a)).toFixed(1) + 'px rgba(198,40,40,' + (.35 * Math.sin(Math.PI * a)).toFixed(3) + ')' : '';
    }
    show(o, seg(S(0), 0, .8), '#003366', '#003366'); show(t, seg(S(1), 0, .8), '#e6f2ff', '#4b86c2'); show(g, seg(S(2), 0, .8), '#eef3f9', '#9aa6b8');
    var chipsT = t.querySelector('.@P-chipz').children; for (var i = 0; i < chipsT.length; i++) chipsT[i].style.opacity = seg(S(1), i / chipsT.length * .6, i / chipsT.length * .6 + .4);
    var chipsG = g.querySelector('.@P-chipz').children; for (var i = 0; i < chipsG.length; i++) chipsG[i].style.opacity = seg(S(2), i / chipsG.length * .6, i / chipsG.length * .6 + .4);
    ars.style.opacity = seg(S(3), 0, .6); ars.style.transform = 'translateY(' + (-8 * (1 - seg(S(3), 0, .8))).toFixed(1) + 'px)';
    t.style.outline = S(3) > 0 ? '2px solid rgba(198,40,40,' + (.7 * seg(S(3), .3, .9)).toFixed(2) + ')' : ''; t.style.outlineOffset = '2px';
  } };
"""


# mechanical prose fixes (BRIEF2.md 1)
FIXES = [
    ("<strong>Laurence Kohlberg's model of personal moral development</strong>", "<strong>Lawrence Kohlberg's model of personal moral development</strong>", 1),
    ("of management—which expanding beyond the task orientation", "of management—which expanded beyond the task orientation", 1),
]

def build(src, out):
    t = open(src, encoding="utf-8").read()
    imgs = re.findall(r"<img\b[^>]*>", t, re.S)
    assert len(imgs) == 2, len(imgs)

    def img(name):
        hits = [i for i in imgs if name in i]
        assert len(hits) == 1, name
        return hits[0]

    env_anchor = "        </ul>\n    </li>\n    </ul>\n</li>\n</ul>"
    assert "Mass media" in t[t.index(env_anchor) - 400:t.index(env_anchor)]
    items = [
        ("m30-csr", img("01-CSR-Pyramid"), film(
            "p271csr", "Carroll's Global CSR Pyramid", CSR_PARTS,
            "A four-level pyramid, from the base up: economic (be profitable), legal (obey the law), ethical (be ethical), philanthropic (be a good global corporate citizen).",
            img("01-CSR-Pyramid"), CSR_JS, W=720, H=360, nW=340, nH=330), None),
        ("m30-risk", img("02-Risk-Investment-Arrow"), film(
            "p271risk", "Going Global: Risk and Investment", RISK_PARTS,
            "Five expansion techniques on a rising scale of risk and investment: global outsourcing; importing, exporting and countertrading; licensing and franchising; joint ventures; wholly-owned subsidiaries.",
            img("02-Risk-Investment-Arrow"), RISK_JS, W=720, H=340, nW=340, nH=330), None),
        ("m30-env", None, film(
            "p271env", "A Company and Its Environments", ENV_PARTS, "", "<p>The general environment contains the task environment, which contains the organization and its internal stakeholders.</p>",
            ENV_JS, canvas=False, stage_html=env_stage("p271env"), extra_css=ENV_CSS), env_anchor),
    ]
    apply(src, out, items, FIXES)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
