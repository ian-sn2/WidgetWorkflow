"""GEB3373 Case Studies: one interactive timeline per case (Ian, 2026-12-02: "i want an actual timeline thats
interactive ... unique, novel"), in all three editions (Ian, same day: "create balanced and concise versions too").

    python scripts/geb3373/case_studies_timelines.py PAGE OUT     # PAGE: the Full, Balanced or Concise

Uses engine/sn-timeline.css + .js, inlined once into the head. Each timeline goes after the passage or table it
tells as a story, so the page keeps its own text either way. Every date and number comes from the page itself;
a date inside a year (Nov = .9, early Jun = .42) only places a marker, and the card prints the date as written.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def ev(t, date, title, text, icon, fig=None, short=None, **stats):
    d = dict(t=t, date=date, title=title, text=text, icon=icon)
    if fig:
        d["fig"] = fig
    if short:
        d["short"] = short
    if stats:
        d["stats"] = stats
    return d


def st(v, text, note=None):
    d = {"v": v, "text": text}
    if note:
        d["note"] = note
    return d


TESCO = {
    "kicker": "Cultural distance",
    "title": "Fresh & Easy: Tesco's U.S. Venture",
    "lede": "From the research to the exit, one decision at a time.",
    "start": 2003.6, "end": 2015.6,
    "ticks": [2004, 2006, 2008, 2010, 2012, 2014],
    "eras": [dict(**{"from": 2003.6, "to": 2006}, label="Rivals retreat", tone="grey"),
             dict(**{"from": 2006, "to": 2007.85}, label="Research", tone="blue"),
             dict(**{"from": 2007.85, "to": 2008.7}, label="Launch", tone="teal"),
             dict(**{"from": 2008.7, "to": 2012.9}, label="Recession and repair", tone="orange"),
             dict(**{"from": 2012.9, "to": 2015.6}, label="Exit", tone="red")],
    "stats": [{"key": "stores", "label": "Stores", "max": 208, "color": "#5eead4"},
              {"key": "loss", "label": "Reported losses", "max": 1200, "color": "#f87171"}],
    "events": [
        ev(2004, "2004", "Sainsbury's leaves the U.S.",
           "Another British grocer pulls out of America, as Marks & Spencer will in 2006. Tesco is not the first to try.",
           "exit"),
        ev(2006, "2006", "Tesco announces its entry",
           "About 40 executives and anthropologists live with American families, and a secret mock store goes up in "
           "a Los Angeles warehouse. The verdict: fresh, convenient, good value.",
           "search", fig="≈40 researchers in U.S. homes"),
        ev(2007.9, "November 2007", "The first six stores open",
           "Fresh & Easy opens in Los Angeles and Orange County: about 10,000 sq ft, prepared meals, own brands and "
           "checkout that is entirely self-service.", "store", fig="≈10,000 sq ft, ⅕ a typical supermarket",
           stores=st(6, "6", "Plan: 200 by end-2008; peak 208")),
        ev(2008.7, "September 2008", "The financial crisis hits",
           "Sales drop more than 10% in a single week. Arizona, Nevada and California, where the stores are, are "
           "among the hardest hit.", "down", fig="Sales −10%+ in one week"),
        ev(2008.95, "2008–09", "Promotions and slower openings",
           "Tesco cuts prices and slows to about one opening a week. Budget shoppers have gone back to the "
           "lowest-price chains, and the niche is shrinking.", "tag", short="2008–09"),
        ev(2010, "2010", "Tesco buys its kitchen",
           "It takes over the U.S. arms of its two British suppliers, giving it a central kitchen no rival can copy.",
           "factory"),
        ev(2012.95, "December 2012", "A strategic review",
           "Tesco reopens the question that matters: does the money still to be spent have a return worth the risk?",
           "search"),
        ev(2013.15, "Year to Feb 2013", "A £169 million trading loss",
           "One year's U.S. trading loss. It is part of the exit's total impact, not an extra amount on top.",
           "money", short="FY 2013", loss=st(169, "£169m", "U.S. trading loss, one year")),
        ev(2013.3, "April 2013", "The exit",
           "Tesco confirms it is leaving, having once expected to break even in 2014. About 150 stores go to Yucaipa, "
           "helped by a $120 million loan from Tesco; the rest close.", "flag", fig="£1.2bn total impact",
           stores=st(150, "≈150 sold", "To Yucaipa, with a $120m loan from Tesco"),
           loss=st(1200, "£1.2bn", "Total impact, the £169m included")),
        ev(2015, "2015", "Bankruptcy",
           "Yucaipa has been closing stores for two years, and the chain enters bankruptcy.", "alert"),
    ],
}

AIRBNB = {
    "kicker": "Administrative distance",
    "title": "Airbnb in Japan: Old Custom, New Law",
    "lede": "Nine decades of home hosting, and the year a law redrew the market.",
    "start": 1935, "end": 2027.2,
    "scale": [[1935, 0], [1966, 0.2], [2012, 0.245], [2027.2, 1]], "breaks": [1989],
    "ticks": [1940, 1950, 1960, 2014, 2016, 2018, 2020, 2022, 2024, 2026],
    "eras": [dict(**{"from": 1935, "to": 1966}, label="Hosting tradition", tone="gold"),
             dict(**{"from": 2012.6, "to": 2018.4}, label="Platform boom", tone="blue"),
             dict(**{"from": 2018.4, "to": 2019.45}, label="Shock", tone="red"),
             dict(**{"from": 2019.45, "to": 2027.2}, label="Recovery", tone="teal")],
    "stats": [{"key": "list", "label": "Airbnb listings in Japan", "max": 77200}],
    "events": [
        ev(1937, "1937", "Hakuba opens its homes",
           "Sixteen households in a mountain resort are licensed to take in visitors.", "home", fig="16 households"),
        ev(1948, "1948", "The Inns and Hotels Act",
           "Commercial lodging now needs a license and must meet sanitation and safety rules. The act still governs "
           "much of the industry.", "law"),
        ev(1964, "1964", "The Tokyo Olympics",
           "As for the 1958 sports festival, private homes add rooms when hotels run short.", "people",
           fig="229 homes host visitors"),
        ev(2013.5, "2013–14", "Airbnb arrives",
           "Japanese users are already there. A Japanese-language site comes in 2013, then a subsidiary and a formal "
           "launch in 2014.", "globe", short="2013–14"),
        ev(2015.9, "November 2015", "About 21,000 listings",
           "Licensed minshuku and unlicensed residents both list, and the market outgrows its rules.", "up",
           list=st(21000, "≈21,000")),
        ev(2016.4, "2016", "Ota City goes first",
           "A Tokyo ward uses the special-zone system to allow minpaku under conditions. One ward cannot settle a "
           "national problem.", "law", short="2016"),
        ev(2017.5, "2017", "The Minpaku Law is enacted",
           "Asia's first national home-sharing framework passes, for every host and platform, not Airbnb alone.",
           "law"),
        ev(2018.2, "March 2018", "Over 62,000 listings",
           "The tourism boom ahead of the planned 2020 Olympics nearly triples the count in under three years.",
           "up", short="Mar 2018", list=st(62000, "62,000+")),
        ev(2018.42, "Early June 2018", "Unregistered stays come down",
           "The Japan Tourism Agency orders bookings at unregistered homes cancelled, and Airbnb removes every listing "
           "without proof of permission.", "down", fig="−78% almost overnight", short="Jun 2018",
           list=st(13800, "13,800", "About 78% fewer than in March")),
        ev(2018.46, "June 15, 2018", "The law takes effect",
           "Hosts register, stay under 180 nights a year, keep guest records and hire a manager if absent; platforms "
           "must confirm each listing is legal. Airbnb funds $10 million for stranded guests.", "check",
           fig="180-night cap"),
        ev(2018.7, "September 2018", "Winning back the public",
           "The Wagaya (\"our home\") campaign speaks to Japanese consumers, and the Good Guest Guide teaches visitors "
           "the manners that keep neighbors from complaining.", "star", short="Sep 2018"),
        ev(2019.45, "June 2019", "About 50,000 listings",
           "Registered hosts return. Another 23,000 rooms in hotels and ryokan are counted separately.", "up",
           list=st(50000, "≈50,000", "Plus 23,000 hotel and ryokan rooms")),
        ev(2025.85, "Late 2025", "70,381 listings",
           "The count is now above where it stood before the law.", "up", short="2025",
           list=st(70381, "70,381")),
        ev(2026.8, "October 2026", "About 77,200 listings",
           "Roughly 25% above the pre-law level and 5.6 times the 2018 low. Sources count differently, so read "
           "the trend.", "check", short="2026",
           list=st(77200, "≈77,200", "≈25% above pre-law; 5.6× the low")),
    ],
}

MCD = {
    "kicker": "Geographic distance",
    "title": "McDonald's India: The Long Road to Local Fries",
    "lede": "Twenty-three years from the first supplier to a fry grown, cut and frozen in India.",
    "start": 1989, "end": 2022.6,
    "scale": [[1989, 0], [2014, 0.8], [2021, 0.84], [2022.6, 1]], "breaks": [2017.5],
    "ticks": [1990, 1995, 2000, 2005, 2010, 2022],
    "eras": [dict(**{"from": 1989, "to": 1996}, label="Building the chain", tone="blue"),
             dict(**{"from": 1996, "to": 2007}, label="Imported fries", tone="orange"),
             dict(**{"from": 2007, "to": 2013}, label="Localizing", tone="gold"),
             dict(**{"from": 2013, "to": 2021}, label="Local", tone="teal"),
             dict(**{"from": 2021.8, "to": 2022.6}, label="Stress test", tone="red")],
    "stats": [{"key": "local", "label": "Fries made in India", "max": 100, "color": "#fbbf24"}],
    "events": [
        ev(1990, "1990", "The supply chain comes first",
           "McDonald's starts building suppliers and a cold chain six years before it sells a meal.", "box",
           local=st(0, "0%", "No restaurants yet")),
        ev(1996, "1996", "The first restaurants open",
           "Every menu item can be sourced except the signature one: every fry is imported.", "store",
           local=st(0, "0%", "All imported")),
        ev(1998, "1998", "McCain starts trials",
           "The Canadian frozen-food maker begins in India and tests potato varieties.", "search"),
        ev(2001, "2001", "Growers in Gujarat",
           "McCain works with farmers on varieties, drip irrigation, planting and storage.", "leaf"),
        ev(2005, "2005", "Building the plant",
           "Construction begins on McCain's processing plant.", "factory"),
        ev(2007, "2007", "Local fries go on sale",
           "Eleven years after opening, the first fries made in India reach the restaurants.", "check",
           local=st(None, "Some", "Share not stated")),
        ev(2011, "2011", "Three in four",
           "Indian-made fries cover 75% of fry sales; the rest still come from abroad.", "up",
           local=st(75, "75%", "25% still imported")),
        ev(2012, "2012", "A blackout",
           "Power fails for about 700 million people, a reminder of the risks inside the country.", "bolt",
           fig="≈700 million people"),
        ev(2013, "2013", "Fully local",
           "Grown in Gujarat, processed by McCain, moved cold and fried in the restaurant: the whole path is in India.",
           "flag", local=st(100, "100%", "Entirely local")),
        ev(2021.95, "December 2021", "Japan runs short",
           "Freight snarls abroad: about 2,900 restaurants in Japan stop selling medium and large fries, and do so "
           "again in January.", "alert", short="Dec 2021"),
        ev(2022.2, "January–April 2022", "Asia rations; India does not",
           "Malaysia rations fries, Taiwan runs short, and Indonesia and the Philippines drop larger sizes. India's "
           "local supply carries on.", "globe", short="2022"),
    ],
}

PG = {
    "kicker": "Economic distance",
    "title": "P&G in Mexico: Selling to 2 Pesos",
    "lede": "The sachet strategy and what revenue did in each year's pesos and in 2025 pesos.",
    "start": 1999.4, "end": 2026.6,
    "ticks": [2000, 2005, 2010, 2015, 2020, 2025],
    "eras": [dict(**{"from": 1999.4, "to": 2015}, label="Large real gains", tone="teal"),
             dict(**{"from": 2015, "to": 2026.6}, label="Flat in real terms", tone="grey")],
    "stats": [{"key": "nom", "label": "Revenue, each year's pesos", "max": 66, "color": "#93c5fd"},
              {"key": "real", "label": "Revenue, 2025 pesos", "max": 66, "color": "#fca5a5"}],
    "events": [
        ev(2000, "Around 2000", "The 2-peso question",
           "How do you sell shampoo to someone holding 2 pesos? A 40-peso bottle is out of reach; a 2-peso sachet "
           "is not, even at about 3.3 times the price per mL.", "money", fig="2-peso sachet vs. 40-peso bottle",
           short="c. 2000"),
        ev(2001, "2001", "Revenue: 15.4 billion pesos",
           "Restated in 2025 pesos, the same year is worth 43.8 billion.", "tag",
           nom=st(15.4, "15.4bn"), real=st(43.8, "43.8bn")),
        ev(2002, "2002", "Always Básico in Brazil",
           "A basic tier of a premium brand for low-income buyers: the logic is reused, the answer differs.",
           "globe"),
        ev(2003, "2003", "Pampers Básica",
           "A second basic tier in Brazil, sold separately from the premium brand.", "pack"),
        ev(2008, "2008", "Revenue: 27.9 billion",
           "In 2025 pesos, 58.6 billion: most of the real growth has already happened.", "up",
           nom=st(27.9, "27.9bn"), real=st(58.6, "58.6bn")),
        ev(2015, "2015", "Revenue: 37 billion",
           "In 2025 pesos, 59.3 billion, barely above 2008.", "tag",
           nom=st(37, "37bn"), real=st(59.3, "59.3bn")),
        ev(2017, "2017", "Revenue: 44.5 billion",
           "In 2025 pesos, 65.4 billion, the highest real figure in the series.", "up",
           nom=st(44.5, "44.5bn"), real=st(65.4, "65.4bn")),
        ev(2025, "2025", "Revenue: 60 billion",
           "The two series meet in their base year. Since 2001 nominal revenue is up about 290%, real revenue about "
           "37%.", "check", fig="+≈290% nominal, +≈37% real",
           nom=st(60, "60bn", "+≈290% since 2001"), real=st(60, "60bn", "+≈37% since 2001")),
        ev(2026, "2026", "Mexico as an export hub",
           "About 40% of P&G's Mexican output goes to more than 40 countries: arbitrage on the supply side.",
           "box", fig="≈40% exported"),
    ],
}

TL = [
    # (candidate anchors: Full, Balanced, Concise wording; what the passage ends with; config)
    (["<h4>EXAM TIP</h4>\n\n  <p>Do not add the £169 million", "<h4>EXAM TIP</h4>\n  <p>Do not add the £169 million",
      "<h4>EXAM TIP</h4>\n  <p>Do <b>not</b> add the £169M"], "</div>", TESCO),
    (["<th>Airbnb listings in Japan</th>", "<tr><th>Date</th><th>Listings</th>"], "</table>", AIRBNB),
    (["<th>Milestone</th>"], "</table>", MCD),
    (["<th>Nominal revenue (billions of pesos)</th>", "<th>Nominal (B pesos)</th>"], "</table>", PG),
]


def block(cfg):
    return '<div class="sntl"><script type="application/json">%s</script></div>' % json.dumps(cfg, ensure_ascii=False)


def main(page, out):
    t = open(page, encoding="utf-8").read()
    css = open(os.path.join(ROOT, "engine/sn-timeline.css"), encoding="utf-8").read()
    js = open(os.path.join(ROOT, "engine/sn-timeline.js"), encoding="utf-8").read()
    assert t.count("</head>") == 1
    t = t.replace("</head>", "<style>\n%s</style>\n<script>\n%s</script>\n</head>" % (css, js), 1)
    for anchors, end, cfg in TL:
        found = [a for a in anchors if t.count(a) == 1]
        assert len(found) == 1, (cfg["title"], [t.count(a) for a in anchors])
        anchor = found[0]
        for e in cfg["events"]:
            assert cfg["start"] <= e["t"] <= cfg["end"], (cfg["title"], e["date"])
        i = t.index(anchor)
        j = t.index(end, i) + len(end)
        t = t[:j] + "\n\n" + block(cfg) + t[j:]
    assert t.count('<div class="sntl"><script') == 4 and "</script" not in js
    # never two figures back to back: what follows each timeline is text, a tip or a heading
    for m in re.finditer(r'<div class="sntl"><script.*?</script></div>\s*(<[a-z0-9]+[^>]*>)', t, re.S):
        assert not m.group(1).startswith(('<div class="sntl"', '<div class="sdg"', '<table', '<img')), m.group(1)
    open(out, "w", encoding="utf-8").write(t)


if __name__ == "__main__":
    main(*sys.argv[1:3])
