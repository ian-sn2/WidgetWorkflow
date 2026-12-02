"""GEB3373 Case Studies: the three timelines drawn as stepped sd-graph charts (Ian, 2026-12-02: "see if you can
put some of those timeline things in something graphical and interactive").

    python scripts/geb3373/case_studies_charts.py PAGE OUT

Each chart goes directly after the table it draws, so the page keeps its numbers either way:
  1. Airbnb listings in Japan, Nov 2015 to Oct 2026 (the shock and the recovery)
  2. McDonald's India: the eight milestones from supply chain to 100% local fries
  3. P&G Mexico revenue, nominal against real (2025 pesos)
Every value comes from the page's own tables and prose. Dates inside a year are placed by month
(Mar = .2, early Jun = .42, Jun = .45, Oct = .8, Nov = .9, "late 2025" = .85) only to set the points apart;
the chart prints no decimal year anywhere.
"""
import json, re, sys

L = {"showP": False, "showQ": False, "guides": False}


def pt(q, p, **kw):
    d = dict(q=q, p=p, **L)
    d.update(kw)
    return d


def seg(i, pts, color=None, **kw):
    d = {"id": "s%d" % i, "label": "", "pts": pts}
    if color:
        d["color"] = color
    d.update(kw)
    return d


def clean(d):
    """Leave the engine's defaults out (at 0, colour ink)."""
    if d.get("at") == 0:
        del d["at"]
    if d.get("color") == "ink":
        del d["color"]
    return d


# 1. Airbnb listings (thousands). Each value's label shows on its own step; the dots stay.
AIR = [(2015.9, 21, "≈21,000", 0, dict(dx=4, dy=16)),
       (2018.2, 62, "62,000+", 0, dict(dx=-22, dy=-10)),
       (2018.42, 13.8, "13,800", 1, dict(dx=8, dy=16)),
       (2019.45, 50, "≈50,000", 2, dict(dx=8, dy=16)),
       (2025.85, 70.381, "70,381", 3, dict(dx=-48, dy=-10)),
       (2026.8, 77.2, "77,200", 3, dict(dx=8, dy=4))]
air_pts = []
for i, (q, p, lab, a, off) in enumerate(AIR):
    c = "red" if i == 2 else None
    air_pts.append(clean(pt(q, p, at=a, **({"color": c} if c else {}))))
    air_pts.append(clean(pt(q, p, label=lab, at=a, until=a + 1, dot=False, **off)))
xy = lambda i: [AIR[i][0], AIR[i][1]]
airbnb = {
    "title": "Airbnb Listings in Japan",
    "lede": "Listings before the Minpaku Law, the June 2018 shock, and the recovery.",
    "axes": {"x": "Year", "y": "Listings (thousands)", "xmin": 2015, "xmax": 2028.8, "ymax": 88,
             "xticks": [2016, 2018, 2020, 2022, 2024, 2026], "yticks": [20, 40, 60, 80], "years": True},
    "curves": [seg(0, [xy(0), xy(1)]),
               seg(1, [xy(1), xy(2)], "red", at=1),
               seg(2, [xy(2), xy(3)], at=2),
               seg(3, [xy(3), xy(4), xy(5)], at=3)],
    "hlines": [{"p": 62, "label": "", "showP": False, "tag": "Pre-law level", "tagq": 2021.5, "at": 1, "color": "grey"}],
    "points": air_pts,
    "steps": ["Listings tripled in under three years, from about 21,000 in November 2015 to more than 62,000 by March 2018.",
              "When the Minpaku Law took effect in June 2018, unregistered homes came down and listings fell to about 13,800, roughly 78% fewer.",
              "Registered hosts came back: about 50,000 listings by June 2019, not counting 23,000 rooms in hotels and ryokan.",
              "The count passed the pre-law level, at 70,381 in late 2025 and about 77,200 by October 2026, some 25% higher."],
}

# 2. McDonald's India: share of fry sales made in India. The year is part of each milestone's name, shown on
# its own step; the axis carries a plain decade scale, so no year waits on the axis for its step.
EVENTS = [(1990, 0, "1990\nSupply chain begins", dict(dx=-6, dy=-30)),
          (1996, 0, "1996\nFirst restaurants", dict(dx=-6, dy=-30)),
          (1998, 0, "1998\nMcCain trials", dict(dx=-6, dy=-30)),
          (2001, 0, "2001\nGujarat growers", dict(dx=-6, dy=-30)),
          (2005, 0, "2005\nPlant built", dict(dx=-6, dy=-30)),
          (2007, 0, "2007\nLocal fries on sale", dict(dx=-40, dy=-30)),
          (2011, 75, "2011", dict(dx=-38, dy=-6)),
          (2013, 100, "2013", dict(dx=-38, dy=-6))]
fries_pts = []
for i, (yr, p, lab, off) in enumerate(EVENTS):
    fries_pts.append(clean(pt(yr, p, at=i, showP=p > 0)))
    fries_pts.append(clean(pt(yr, p, label=lab, at=i, until=i + 1, dot=False, **off)))
fries = {
    "title": "From Imported to Local Fries",
    "lede": "The share of McDonald's India fry sales made in India, milestone by milestone.",
    "axes": {"x": "Year", "y": "Made in India", "xmin": 1988, "xmax": 2015, "ymax": 112,
             "xticks": [2000, 2010], "yticks": [25, 50], "pct": "y", "years": True},
    "curves": [seg(1, [[2007, 0], [2011, 75]], "red", at=6),
               seg(2, [[2011, 75], [2013, 100]], "red", at=7)],
    "points": fries_pts,
    "steps": ["Around 1990 McDonald's starts building an Indian supply chain, six years before it sells a single meal.",
              "The first restaurants open in 1996, and every fry they serve is imported.",
              "McCain begins operating in India in 1998 and starts potato trials.",
              "By 2001 McCain is working with growers in Gujarat.",
              "Work on McCain's processing plant begins in 2005.",
              "Fries made in India go on sale in 2007, eleven years after the first restaurants opened.",
              "By 2011 Indian-made fries cover 75% of fry sales; the other 25% is still imported.",
              "By 2013 the supply is entirely local."],
}

# 3. P&G Mexico revenue, billions of pesos. The nominal points print their years on the axis from the start.
YRS = [2001, 2008, 2015, 2017, 2025]
NOM = [15.4, 27.9, 37, 44.5, 60]
REAL = [43.8, 58.6, 59.3, 65.4, 60]
NOM_OFF = [dict(dx=6, dy=14), dict(dx=6, dy=16), dict(dx=-18, dy=16), dict(dx=6, dy=16), dict(dx=8, dy=16)]
REAL_OFF = [dict(dx=4, dy=16), dict(dx=-14, dy=-10), dict(dx=-12, dy=16), dict(dx=-12, dy=-10)]
# 2015 and 2017 are too close to print both on the axis: 2017 names its year in its own label
rev_pts = [clean(pt(y, v, label=("2017: %g" if y == 2017 else "%g") % v, showQ=y != 2017, **o))
           for y, v, o in zip(YRS, NOM, NOM_OFF)]
rev_pts[-1]["hiAt"] = 2                                     # the last step rings the year the two series meet
rev_pts += [pt(y, v, label="%g" % v, at=1, color="red", **o) for y, v, o in zip(YRS, REAL, REAL_OFF)]
rev_pts.append(pt(2025, 60, label="Equal in 2025", at=2, dot=False, dx=-30, dy=-14))
revenue = {
    "title": "P&G Mexico Revenue: Nominal vs. Real",
    "lede": "Billions of pesos: black in each year's prices, red restated in 2025 pesos.",
    "axes": {"x": "Year", "y": "Billions of pesos", "xmin": 2000, "xmax": 2027.5, "ymax": 75,
             "yticks": [20, 40], "years": True},
    "curves": [{"id": "nom", "label": "", "pts": [list(a) for a in zip(YRS, NOM)]},
               {"id": "real", "label": "", "pts": [list(a) for a in zip(YRS, REAL)], "color": "red", "at": 1}],
    "points": rev_pts,
    "steps": ["In each year's prices the series looks slow at first and then takes off after 2014.",
              "Restated in 2025 pesos, the large gains come early and the line hardly moves after 2015.",
              "Real levels sit above nominal ones because they are restated in higher 2025 prices, yet real revenue "
              "grew about 37% from 2001 to 2025 against about 290% nominal."],
}


def widget(cfg):
    return '<div class="sdg"><script type="application/json">%s</script></div>' % json.dumps(cfg, ensure_ascii=False, indent=1)


def after(t, table_start, block):
    i = t.index(table_start)
    assert t.count(table_start) == 1, table_start
    j = t.index("</table>", i) + len("</table>")
    return t[:j] + "\n\n" + block + t[j:]


def main(page, out):
    t = open(page, encoding="utf-8").read()
    if "<!--SDG-ENGINE-->" not in t:
        t = t.replace("</head>", "<!--SDG-ENGINE-->\n</head>", 1)
    t = after(t, "<th>Airbnb listings in Japan</th>", widget(airbnb))
    t = after(t, "<td>McDonald's starts building its Indian supply chain</td>", widget(fries))
    t = after(t, "<th>Nominal revenue (billions of pesos)</th>", widget(revenue))
    assert t.count('<div class="sdg">') == 3
    open(out, "w", encoding="utf-8").write(t)


if __name__ == "__main__":
    main(*sys.argv[1:3])
