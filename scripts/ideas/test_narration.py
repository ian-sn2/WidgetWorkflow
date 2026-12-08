"""Tests for what the narrator is given to say. Run after changing narrate.py, pronounce.py, hear.py or narration/say.json:

    python scripts/ideas/test_narration.py

The first five cases are Ian's text-to-speech test sheet (2026-11-18): each "should say" item that is decided before the
voice is involved is checked here. What only an ear can judge (pacing, a science word's sound) is not.
"""
import sys

import hear
import narrate
import pronounce

FAILED = []


def check(name, got, *wanted, absent=()):
    for w in wanted:
        if w not in got:
            FAILED.append('%s: expected %r in %r' % (name, w, got))
    for w in absent:
        if w in got:
            FAILED.append('%s: did not expect %r in %r' % (name, w, got))


say = narrate.say
# 1. Roman numerals and subscripts
t = say('Trigeminal nerve (CN V) – It has three divisions—ophthalmic (V₁), maxillary (V₂), and mandibular (V₃)—that divide the face. '
        'CN VII covers the front two-thirds of the tongue, CN IX covers the back third, and CN X covers the epiglottis. The accessory nerves (CN XI).')
check('roman', t, 'CN 5', 'CN 7', 'CN 9', 'CN 10', 'CN 11', 'V 1', 'V 2', 'V 3', 'two-thirds', absent=('CN V', 'CN X', '₁', '—', '–'))
check('roman list', say('CN IX, X and XI; types I and II; phase III'), 'CN 9, 10 and 11', 'types 1 and 2', 'phase 3')
check('letters stay letters', say('vitamin D, plan X, Activity V and hepatitis C'), 'vitamin D', 'plan X', 'Activity V')
# 2. Greek letters and biology abbreviations
t = say('β-galactosidase transfers an acetyl group from acetyl-CoA. E. coli produce cyclic AMP (cAMP), a derivative of ATP, in the lac operon (CRP).')
check('greek', t, 'beta-galactosidase', 'acetyl co-A', 'E. coli', 'cyclic AMP (cyclic A M P)', 'ATP', 'lack operon', 'CRP', absent=('β', 'cAMP'))
check('sentences', ' | '.join(narrate.sentences('Dr. Gillooly said so. E. coli grows fast. See Fig. 3 here. Done.')),
      'Dr. Gillooly said so. | E. coli grows fast. | See Fig. 3 here. | Done.')
# 3. A formula with money and percentages
t = say('If the commission is 6%: Gross Price = Target Net Price ÷ (1 − Commission Rate) = $200,000 ÷ (1 − 0.06) = $212,766. As low as 1% to 1.5%. (FSBO) outside the MLS (CCIM).')
check('formula', t, '6 percent', 'Gross Price equals Target Net Price divided by (1 minus Commission Rate) equals two hundred thousand dollars divided by (1 minus point zero six) equals '
      'two hundred twelve thousand seven hundred sixty-six dollars',
      '1 percent to 1.5 percent', 'fizz-bo', 'MLS', 'CCIM', absent=('=', '÷', '%', '$', 'FSBO'))
# 4. Table rows
t = say('Truckload (TL): Average haul of 274 miles; capacity of 42,000–50,000 lb. (about 20–25 tons). Less-than-truckload (LTL). A 2016 figure was about $1.59 per mile, around $2.25 per mile.')
check('rows', t, 'TL', 'LTL', '274 miles', 'forty-two thousand to fifty thousand pounds (about 20 to 25 tons)', '2016', '$1.59 per mile', '$2.25 per mile', absent=('lb', '–'))
# 5. Long paragraph
t = say('Hypoglossal nerve (CN XII) – the visible part of the tongue—the portion you use for chewing—whereas CN IX and CN X handle the rest: if it veers off-center.')
check('long', t, 'CN 12', 'CN 9 and CN 10', 'tongue, the portion you use for chewing, whereas', 'rest: if', absent=('—',))
# tables and arithmetic, from the MAN4504 chapter
check('arithmetic', say('Total Cost = 100(0)+700(40)+50(52)'), 'equals 100 times 0 plus 700 times 40 plus 50 times 52')
check('money sum', say('Total Cost = $0+$28,000+$2,600'), '0 dollars plus twenty-eight thousand dollars plus two thousand six hundred dollars')
# a number with a thousands separator goes to the voice in words: in digits, "4,712 units" was said "four, seven twelve"
check('grouped', say('or 4,712 units, the remaining 1,488; 1,000,000 in all; 1,234.50; a 2016 figure; items 1,2 and 3'), 'four thousand seven hundred twelve units',
      'one thousand four hundred eighty-eight;', 'one million in all', 'one thousand two hundred thirty-four point five zero', 'a 2016 figure', '1,2 and 3')
check('money in millions', say('lending the buyer $120 million, a $10 million fund, losses of $1.5 billion; £169 million in one year, roughly £1.0 billion more, £50 each'),
      '120 million dollars,', 'a 10 million dollar fund', '1.5 billion dollars;', '169 million pounds in', '1.0 billion pounds more', '50 pounds each', absent=('$', '£'))
check('a letter that is a name', narrate.prep(say('The choice of currency: A (administrative). The three As differ. The Three As')), narrate.LETTER + ' (administrative)', "three A's differ", "The Three A's")
text, for_voice, sents, marks = narrate.pauses('It cannot start until both are done. [pause] A finishes at 2. So which number do we use? The bigger one. What is different? Why does it matter? Those are two.')
check('pauses', text + ' ' + repr(marks), 'both are done. A finishes at 2. So which', '[1, 3, 6]', absent=('[pause',))
check('pauses for the voice', for_voice, 'done. [pause short] A finishes at 2. So which number do we use? [pause short] The bigger one. What is different? Why does it matter? [pause short] Those are two.')
import numpy as _np
_tone = lambda sec: (0.3 * _np.sin(_np.arange(int(sec * narrate.RATE)) * 0.05)).astype(_np.float32)
_quiet = lambda sec: _np.zeros(int(sec * narrate.RATE), dtype=_np.float32)
_three = ['One one one.', 'Two two two.', 'Six six six.']
_take = _np.concatenate([_tone(1.0), _quiet(0.9), _tone(1.0), _quiet(0.2), _tone(1.0)])
check('a pause is settled in place', repr([round(b - a, 2) for _, (a, b) in narrate.boundaries(narrate.settle(_take, _three, [1, 2]), _three)]), '[%s, %s]' % (narrate.PAUSE[1], narrate.PAUSE[0]))
# A sentence's start is checked by listening (2026-12-08). The voice here pauses for half a second at a comma, and at the
# full stop pauses 0.15 s and then breathes in for 0.3 s: louder than the 3.5% that counts as silence. Going by the
# pauses alone puts the second sentence at the comma. Listening puts it after the full stop, and past the breath.
_breath = lambda sec: (0.0155 * _np.sin(_np.arange(int(sec * narrate.RATE)) * 0.05)).astype(_np.float32)
_two = ['One one one, two two.', 'Six six six six.']
_spoken = _np.concatenate([_tone(1.0), _quiet(0.5), _tone(0.6), _quiet(0.15), _breath(0.3), _tone(1.2)])
check('the longest pause is the comma', repr([t for t, _ in narrate.boundaries(_spoken, _two)]), '[1.5]')
_real = hear._decode, hear.available
hear._decode = lambda clip: 'Six six six six.' if len(clip) <= (3.75 - 2.09) * narrate.RATE else 'two two. Six six six six.'       # what is heard from 2.1 s on, and before
_starts, _how = narrate.heard_starts(_spoken, _two)
check('a sentence start is where the sentence is heard', repr((_how, 2.45 <= _starts[0] <= 2.56)), "(['heard'], True)")
check('a sentence ends where its pause begins, breath and all', repr(2.08 <= narrate.sentence_ends(_spoken, [0.0] + _starts)[0] <= 2.12), 'True')
hear._decode = lambda clip: 'something else altogether'
check('a start nothing confirms is said to be unconfirmed', repr(narrate.heard_starts(_spoken, _two)[1]), "['pause']")
hear.available = lambda: False
_was = narrate.STARTS.get('not checked', 0)
check('no recognizer: the pauses alone, and counted as not checked', repr((narrate.sentence_starts(_spoken, _two), narrate.STARTS.get('not checked', 0) - _was)), '([0.0, 1.5], 1)')
hear._decode, hear.available = _real
for _written, _heard, _loose, _exact in [
        ('The behavior of a country exchange rate', 'at the home market price. The behavior of a country', False, False),       # the start is early: the tail of the sentence before
        ('The behavior of a country exchange rate', 'price. The behavior of a country', True, False),
        ('The behavior of a country exchange rate', 'The behavior of a country', True, True),
        ('The AAA framework, developed by the same', 'developed by the same scholar who created Cage', False, False),              # the start is late: at the comma
        ('Arbitrage in currency markets means buying', 'Arbitration currency markets means buying low', True, False),              # a name heard its own way
        ('So it starts at 3.', 'So it starts at three.', True, True)]:
    check('begins: ' + _heard[:30], repr((hear.begins(_written, _heard), hear.begins(_written, _heard, True))), repr((_loose, _exact)))
check('terse notes', say('~10,000 sq ft; ~1/5 the size; ≈150 stores; lent buyer $120M; £1.2B in all; Max 180 days/year; supported hosts/guests; no beef/pork; and/or; N/A; 24/7; service norms ≠ U.S. norms'),
      'about ten thousand sq ft', 'about 1/5', 'about 150 stores', '120 million dollars;', '1.2 billion pounds in', '180 days per year', 'hosts and guests', 'beef and pork', 'and/or', 'N/A', '24/7', 'norms is not the same as U.S.', absent=('~', '≈', '≠', '$', '£'))
check('signed', say('Monthly Inventory Change: +200, then −150'), 'plus 200', 'minus 150')
check('cell', say('Layoff Cost: $ 600; # of Workers = 10; Hiring / Layoffs; and/or'), '600 dollars', 'Number of Workers equals 10', 'Hiring or Layoffs', 'and/or')
# a figure is never read out part by part: one passage, from its note, or just its name
PAGE = ('<body><p>Before.</p><table><tr><th>Month</th><th>Demand</th></tr><tr><td>January</td><td>900</td></tr></table>'
        '<table><tr><th>Option</th><th>Cost</th><th>Risk</th></tr><tr><td>Hire</td><td>300</td><td>low</td></tr></table>'
        '<p><img src="a-graph.png" alt="x"/></p><p><img src="a-photo.png" alt="y"></p><img src="untold.png">'
        '<div class="tpw"><div class="tp-title">Step by Step</div><table><tr><td>inside</td></tr></table><img src="fallback.png"></div><p>After.</p></body>')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    figs = narrate.figures_in(PAGE, [['Month | Demand', 'Below is a table of demand by month. It peaks in May.'], ['a-graph', 'Below is a graph.'], ['a-photo', '']])
check('figures', ' / '.join(str(f[2]) for f in figs), 'Below is a table of demand by month. It peaks in May. / Below is a table of Option, Cost and Risk. / Below is a graph. / None / None / '
      'Below is an interactive figure: Step by Step.')
if len(figs) != 6:
    FAILED.append('figures: a table or picture inside a widget was counted, or one outside it was missed: %d' % len(figs))
try:
    with contextlib.redirect_stdout(io.StringIO()):
        narrate.figures_in(PAGE, [['no such figure', 'x']])
    FAILED.append('figures: a note that matches nothing was accepted')
except AssertionError:
    pass
import numpy
real = narrate._voice, narrate.encode
narrate._voice = lambda sentence, speed: numpy.zeros(2400, dtype=numpy.float32)
narrate.encode = lambda samples: {'s': '', 'd': 1}
with contextlib.redirect_stdout(io.StringIO()):
    data, tags = narrate.listen_read(PAGE.replace('<body>', '<body><h1>Title</h1>'), ('h1',), figures=[['Month | Demand', 'Below is a table of demand by month.']])
narrate._voice, narrate.encode = real
spoken = ' / '.join(t[1] for t in narrate.TAKES); narrate.TAKES.clear()
check('read mode', spoken, 'Title. / Before. / Below is a table of demand by month. / Below is a table of Option, Cost and Risk. / Below is an interactive figure: Step by Step. / After.',
      absent=('January', '900', 'Hire', 'inside'))

# a chapter's own hand-built figure: declared by a note, then summed up like any other, never read line by line
OWN = ('<body><h1>Title</h1><p>Before.</p><div id="q" class="cg"><h4>Sort it</h4><p class="cg-lede">Pick a letter.</p><div class="cg-nav"><p>Score</p></div></div>'
       '<div class="sf-fig"><div class="sf-svgwrap"><svg><text>Step one</text></svg></div></div><div class="sf-fig"><svg><text>Triangle</text></svg></div><p>After.</p></body>')
narrate._voice = lambda sentence, speed: numpy.zeros(2400, dtype=numpy.float32)
narrate.encode = lambda samples: {'s': '', 'd': 1}
with contextlib.redirect_stdout(io.StringIO()):
    narrate.listen_read(OWN, ('h1',), figures=[['@cg', 'Below is a sorting exercise.'], ['@sf-fig', 'Below is a diagram of the steps.'], ['@sf-fig', 'Below is a triangle.']])
spoken = ' / '.join(t[1] for t in narrate.TAKES); narrate.TAKES.clear()
check('own figures', spoken, 'Title. / Before. / Below is a sorting exercise. / Below is a diagram of the steps. / Below is a triangle. / After.', absent=('Sort it', 'Pick a letter', 'Score'))
with contextlib.redirect_stdout(io.StringIO()):
    narrate.listen_read(OWN, ('h1',))
spoken = ' / '.join(t[1] for t in narrate.TAKES); narrate.TAKES.clear()
check('undeclared figure is read', spoken, 'Sort it', 'Pick a letter')

# one summary for every edition: the Full's script on a page worded differently, with a heading of its own
SUMMARY = {'Title': [['Before', 'It opens with 3 ideas.'], ['words only the Full has', 'A point the other edition words differently.']], 'Part Two': [['', 'The second part.']]}
EDITION = '<body><h1>Title</h1><p>Before, briefly.</p><h2>Part Two</h2><p>Shorter.</p><h2>Glossary</h2><p>Term.</p></body>'
with contextlib.redirect_stdout(io.StringIO()):
    data, thin, tags = narrate.listen_scripted(EDITION, SUMMARY, summary=True, group=('h1',), loose=True)
spoken = ' / '.join(t[1] for t in narrate.TAKES); narrate.TAKES.clear()
check('shared summary', spoken, 'Title.', 'It opens with 3 ideas.', 'A point the other edition words differently.', 'Part Two.', 'The second part.', absent=('Glossary', 'Term'))
if len(data) != 1 or len(data[0]['seg']) != 5:
    FAILED.append('shared summary: expected one clip of five passages, got %r' % [len(d['seg']) for d in data])
try:
    with contextlib.redirect_stdout(io.StringIO()):
        narrate.listen_scripted(EDITION, SUMMARY, summary=True, group=('h1',))
    FAILED.append('shared summary: without loose, a script whose anchors and headings do not match the page was accepted')
except AssertionError:
    pass
narrate.TAKES.clear()
try:
    with contextlib.redirect_stdout(io.StringIO()):
        narrate.listen_scripted(EDITION, dict(SUMMARY, Elsewhere=[['', 'x']]), summary=True, group=('h1',), loose=True)
    FAILED.append('shared summary: a heading this edition does not have was accepted')
except AssertionError:
    pass
narrate.TAKES.clear()
narrate._voice, narrate.encode = real

# the listener's idea of "the same words"
for written, heard in (('1 minus point zero six equals 212,766 dollars', '1 minus .06 equals $212,766'), ('fifty plus one hundred fifty equals two hundred', '50 + 150 = 200'),
                       ('four thousand seven hundred twelve units and nine hundred and five', '4,712 units and 905'), ('the remaining one thousand four hundred eighty-eight', 'the remaining 1,488'), ('two weeks and 0.50', '2 weeks and 0.5'),
                       ('It costs 105,152 dollars', 'It costs $105,152.')):
    score, diffs = hear.compare(written, heard)
    if diffs:
        FAILED.append('listener: %r against %r reported %r' % (written, heard, diffs))
score, diffs = hear.compare('or four thousand seven hundred twelve units', 'or for 712 units')
if not any(hear.serious(d) for d in diffs):
    FAILED.append('listener: "for 712" passed as 4,712')
score, diffs = hear.compare('It finishes in week 12', 'It finishes in week 20')
if not any(hear.serious(d) for d in diffs):
    FAILED.append('listener: a wrong number was not reported')
if not hear.is_term(('gillooly', 'galloulli')):
    FAILED.append('listener: a misspelled name was not treated as a term')
# hard words
check('respell', pronounce.respell('ɡɪˈluli'), 'gih-LOO-lee')
check('respell two words', pronounce.respell('væn ˈveɪlən'), 'van VAY-luhn')
got = pronounce.lookup('gillooly')
check('by hand', got['ipa'] if got else '', 'ɡɪˈluli')
if pronounce._dictionary('cichlid'):                 # the installed dictionary is optional; these need it
    for word, ending in (('cichlids', 'dz'), ('hybridized', 'zd'), ('nectaries', 'iz'), ('coevolving', 'ɪŋ')):
        got = pronounce.lookup(word)
        if not got or not got['ipa'].endswith(ending):
            FAILED.append('ending: %s gave %r' % (word, got))
    got = pronounce.lookup('prezygotic')
    check('prefix', got['from'] if got else '', 'pre- + zygotic')
taught, unknown = pronounce.for_text('Leigh Van Valen and Dr. Gillooly\'s notes.')
check('phrases', ' '.join(p for p, _, _ in taught), 'Van Valen', 'Gillooly')

print('%d failing' % len(FAILED))
for f in FAILED:
    print('  FAIL', f)
sys.exit(1 if FAILED else 0)
