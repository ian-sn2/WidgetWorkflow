"""Recorded narration for a page.

    python scripts/ideas/narrate.py steps   <page with the Play add-on> [--report DIR]    one clip per step of every stepper
    python scripts/ideas/narrate.py listen  <any notes page> <out page> [--report DIR] [--read] [--sections h1]
                                            one clip per section + the Listen bar; --sections h1 divides the audio at h1 only

WHAT IS SAID. The voice does not read the page. It speaks a script written for the ear, kept in
scripts/ideas/narration/<page name>.json (see narration/README.md for how one is written):
    {"steps":    {"<widget title>": ["what to say on step 1", ...]},
     "sections": {"<h1/h2 text>":   [["<words found in the bullet, row or paragraph this is about>", "what to say"], ...]}}
Each section passage names the block it talks about, so the Listen bar can highlight that block and scroll to it.
A page with no script file, or any page given --read, is read as written: the whole text, paragraph by paragraph, each
highlighted as it is spoken. That suits a Full edition, whose text is already in sentences, and needs no writing at all.
These checks stop the build, so a script can be trusted without being listened to:
  * every number spoken is a number printed in that step or section of the page, and no script mentions a source;
  * every bullet, paragraph and table row of a section has a passage, and every number in it is spoken;
  * every table is introduced by a passage on its header row that names each of its columns;
  * the script is no more than 120% of the words of the text it speaks for, so listening is not longer than reading.
A section whose script is an empty list ("Glossary": []) is declared as not narrated.
With --report DIR the recording is also transcribed by hear.py and compared with the script; the paragraphs that do
not match are written to a report and joined into one short clip to listen to.

HOW IT IS SAID. Each paragraph is recorded as one continuous take at one speed, so the voice carries its own rhythm
from sentence to sentence. (Recording a sentence at a time, each at its own speed, sounded choppy.)

THE VOICE is one function, _voice(). It uses Kokoro, an open-source neural voice that runs offline at no cost per use:
    pip install kokoro-onnx soundfile
    put kokoro-v1.0.onnx and voices-v1.0.bin (kokoro-onnx GitHub releases, "model-files-v1.0") in ~/.cache/kokoro
    pip install --only-binary=:all: misaki num2words spacy && python -m spacy download en_core_web_sm
The last line is Kokoro's own dictionary-based pronunciation (misaki). Without it the voice still works, through a
generic pronouncer that gets the stress of some words wrong ("subcontract").
HARD WORDS are looked up before they are recorded and the voice is told how to say them: pronounce.py. A word still
said wrong, or a name no dictionary has, goes in narration/pronounce.json and is right in every chapter after that.
NARRATE_VOICE picks the voice (default af_heart).
NARRATE_ENGINE=google records with Google Cloud's Chirp 3: HD voices instead (voice_google.py, GOOGLE-VOICE-SETUP.md).
Either way every take is kept in ~/.cache/narrate, so a rebuild sends only the paragraphs whose script changed.
A page can carry several recordings (`--voices`, `--also-read`): a summary and a full read, each in one or more
voices, chosen from the bar. Clips are embedded in the page as data URIs so a demo is one file. For a real page, `listen ... --audio-dir FOLDER
--audio-url ADDRESS` writes them as files to be served from a bucket instead (GOOGLE-VOICE-SETUP.md).
"""
import base64
import hashlib
import html
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

import numpy as np

HERE = pathlib.Path(__file__).parent
CACHE = pathlib.Path(os.environ.get('NARRATE_CACHE', '~/.cache/narrate')).expanduser()     # every take, kept: a rebuild re-records only what changed
KOKORO = pathlib.Path(os.environ.get('KOKORO_DIR', '~/.cache/kokoro')).expanduser()
ENGINE = os.environ.get('NARRATE_ENGINE', 'kokoro')          # kokoro: offline and free.  google: Chirp 3: HD, see voice_google.py
VOICE = os.environ.get('NARRATE_VOICE', 'af_heart' if ENGINE == 'kokoro' else 'en-US-Chirp3-HD-Aoede')
RATE = 24000
LISTEN_SPEED = 1.1          # a little faster than the voice's own pace: chapters always were, steps and samples since 2026-11-30 (Ian: "make it speak slightly faster")
_kokoro = None

# ---------------------------------------------------------------- text
# reading a page as written (no script): symbols into words
SAY = [(r'\bES\b', 'early start'), (r'\bEF\b', 'early finish'), (r'\bLS\b', 'late start'), (r'\bLF\b', 'late finish'),
       ('→', ' to '), ('≠', ' is not the same as '), ('−', ' minus '), ('÷', ' divided by '), ('×', ' times '), ('=', ' equals '), ('≤', ' at most '),
       (r'£(\d[\d,.]*\d|\d)', r'\1 pounds'),
       (r'\$(\d[\d,]*\d|\d)(?!\.\d|\d)', r'\1 dollars'), (r' \+ ', ' plus '), ('σ', ' sigma '), ('μ', ' mu '), (r'\)\(', ' times '), ('>', ' over '),
       (r'\bwk\b', 'week'), ('--', ' none '), ('&', ' and '), (r'\bvs\.', 'versus'),
       (r'\be\.g\.,?', 'for example,'), (r'\bi\.e\.,?', 'that is,'), ('—', ', '), (r'(?<=\d)–(?=\d)', ' to '), (r'\s–\s', ': '), ('–', ', '),
       ('%', ' percent'), ('°C', ' degrees Celsius'), ('°F', ' degrees Fahrenheit'), ('…', '.'), ('[“”"]', '')]
# A neural voice reads a lone capital A as the word "a". Where it is a name (Activity A, "A finishes at 2"), spell it
# the way the voice says the letter. A sentence that opens with A followed by an ordinary word keeps the article.
AFTER_LETTER = ('finishes|has|is|and|to|now|cannot|can|was|starts|takes|by|at|crashed|runs|had|or|equals|minus|plus|will|must|'
                'needs|could|would|does|did|were|are|comes|goes|gets|then|with|only|still|also|itself|alone|first|again|\\d')
LETTER_A = [re.compile(r'(?<![.!?:]\s)(?<!^)\bA\b(?!\'s)(?![a-z])'), re.compile(r'\bA\b(?=[,.;:)]|\s\(|\s+(?:%s)\b)' % AFTER_LETTER)]
BANNED = ('the transcript', 'the lecture', 'the recording', 'on the board', 'the slides', 'his slide', 'the file')


LETTER = 'Aeigh'                        # stands in for a capital A that is a name; phonemes() gives it the letter's sound
_g2p = None


def prep(text):
    """a written script, ready for the voice: a capital A that is a name is marked as the letter"""
    text = re.sub(r'[ \t]+', ' ', text).strip()
    for pat in LETTER_A:
        text = pat.sub(LETTER, text)
    return GROUPED.sub(grouped, text)       # 12,000 goes to the voice in words, in a script as well as in page text


def phonemes(text, say_with):
    """text -> Kokoro phonemes, word by word, so one word's sound can be set without disturbing its neighbours.
    (misaki's inline [word](/phonemes/) syntax dropped the word after it: the listening check caught a missing 'finish'.)"""
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        _, tokens = say_with(text)
    import pronounce
    out = []
    for t in tokens:
        p = t.phonemes or ''
        if t.text == LETTER:
            p = 'ˈA'
        elif pronounce.fixed(t.text):
            p = pronounce.fixed(t.text)
        if re.fullmatch(r'[A-Za-z]\.', t.text) and not p.endswith('.'):
            p += '.'                    # "Now C. C has to wait": the full stop after a single letter is a pause, not an abbreviation
        out.append(p + t.whitespace)
    return ''.join(out)


def g2p():
    """Kokoro's own pronouncer, or None if it is not installed"""
    global _g2p
    if _g2p is None:
        try:
            import espeakng_loader
            from phonemizer.backend.espeak.wrapper import EspeakWrapper
            EspeakWrapper.set_library(espeakng_loader.get_library_path())
            EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
            from misaki import en, espeak
            _g2p = en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))
        except Exception as e:          # the build still records, with the generic pronouncer
            print('          dictionary pronunciation unavailable (%s): using the generic pronouncer' % type(e).__name__)
            _g2p = False
    return _g2p or None


GREEK = {'α': 'alpha', 'β': 'beta', 'γ': 'gamma', 'δ': 'delta', 'Δ': 'delta ', 'ε': 'epsilon', 'θ': 'theta', 'κ': 'kappa', 'λ': 'lambda', 'π': 'pi',
         'ρ': 'rho', 'τ': 'tau', 'φ': 'phi', 'χ': 'chi', 'ψ': 'psi', 'ω': 'omega', 'Ω': 'omega'}
# a Roman numeral is a number only after a word that numbers things: CN V is "C N five", vitamin D and plan X are letters
NUMBERED = (r'CN|cranial nerves?|types?|class(?:es)?|phases?|stages?|grades?|factors?|complex(?:es)?|photosystems?|chapters?|parts?|sections?|'
            r'units?|modules?|world war|steps?|groups?|levels?|categor(?:y|ies)|tiers?|titles?|articles?|appendix|exams?|tables?|figures?')
ROMAN = re.compile(r'\b(%s)(\s+)([IVX]+)\b' % NUMBERED, re.I)
ROMAN_NEXT = re.compile(r'(\b(?:%s)\s+\d+(?:(?:,|,?\s+and|,?\s+or|\s+to|\s+through)\s+\d+)*(?:,|,?\s+and|,?\s+or|\s+to|\s+through)\s+)([IVX]+)\b' % NUMBERED, re.I)
DIGITS = 'zero one two three four five six seven eight nine'.split()


def roman(letters):
    """'XII' -> 12, or None if the letters are not a Roman numeral written the usual way"""
    vals, total = {'I': 1, 'V': 5, 'X': 10}, 0
    for k, ch in enumerate(letters):
        v = vals[ch]
        total += -v if k + 1 < len(letters) and vals[letters[k + 1]] > v else v
    back = ''.join(n * ch for n, ch in zip(divmod(total, 10), ('X', ''))) if total < 40 else None
    units = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX'][total % 10] if total < 40 else ''
    return total if back is not None and 'X' * (total // 10) + units == letters else None


SMALL = ('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen').split()
TENS = 'twenty thirty forty fifty sixty seventy eighty ninety'.split()


def in_words(n):
    """4712 -> 'four thousand seven hundred twelve' (American: no "and")"""
    if n < 20:
        return SMALL[n]
    if n < 100:
        return TENS[n // 10 - 2] + ('-' + SMALL[n % 10] if n % 10 else '')
    if n < 1000:
        return SMALL[n // 100] + ' hundred' + (' ' + in_words(n % 100) if n % 100 else '')
    for size, name in ((10 ** 12, 'trillion'), (10 ** 9, 'billion'), (10 ** 6, 'million'), (1000, 'thousand')):
        if n >= size:
            return in_words(n // size) + ' ' + name + (' ' + in_words(n % size) if n % size else '')


def grouped(m):
    """a number written with thousands separators, in words. Given "4,712 units" in digits the voice said "four, seven
    twelve" (heard as "for 712"; the same sentence in words came back right), and a wrong number is the worst error
    a study guide can make aloud. A year has no comma and is left to the voice."""
    words = in_words(int(m.group(1).replace(',', '')))
    return words + (' point ' + ' '.join(DIGITS[int(c)] for c in m.group(2)) if m.group(2) else '')


GROUPED = re.compile(r'(?<![\d.,])(\d{1,3}(?:,\d{3})+)(?:\.(\d+))?(?![\d,]*\d)')


# $120 million is "120 million dollars", and before the thing it prices, "a 10 million dollar fund"
MONEY = re.compile(r'([$£])(\d[\d,.]*\d|\d)\s+(thousand|million|billion|trillion)\b(?=(\s+(?:%s)\b)?)' % (
    'fund|loan|budget|investment|deal|contract|project|grant|settlement|stake|program|payment|loss|gain|package|facility|campaign|'
    'purchase|acquisition|bond|bailout|penalty|write-down|valuation|market|industry|business|company'))


def money(m):
    return '%s %s %s%s' % (m.group(2), m.group(3), {'$': 'dollar', '£': 'pound'}[m.group(1)], '' if m.group(4) else 's')


def swaps():
    f = HERE / 'narration' / 'say.json'
    return [(k, v) for k, v in json.loads(f.read_text(encoding='utf8')).items() if not k.startswith('_')] if f.exists() else []


def say(text):
    """page text read as written: symbols, abbreviations and numerals turned into the words a person would say"""
    for k, v in sorted(swaps(), key=lambda kv: -len(kv[0])):
        text = re.sub(r'(?<![A-Za-z])' + re.escape(k) + r'(?![A-Za-z])', v, text)
    text = ROMAN.sub(lambda m: m.group(0) if roman(m.group(3)) is None else m.group(1) + m.group(2) + str(roman(m.group(3))), text)
    while True:                                 # "CN IX and X": the numerals after the first are numbers too
        new = ROMAN_NEXT.sub(lambda m: m.group(0) if roman(m.group(2)) is None else m.group(1) + str(roman(m.group(2))), text)
        if new == text:
            break
        text = new
    text = re.sub(r'[₀-₉]+', lambda m: ' ' + ' '.join(str(ord(c) - 0x2080) for c in m.group(0)) + ' ', text)       # V₁ is "V one", CO₂ "C O two"
    text = re.sub(r'[%s]' % ''.join(GREEK), lambda m: GREEK[m.group(0)], text)
    text = re.sub(r'(?<![\d.,])0\.(\d+)(?![\d])', lambda m: 'point ' + ' '.join(DIGITS[int(c)] for c in m.group(1)), text)   # 0.06 is "point zero six"
    text = re.sub(r'\$\s+(?=\d)', '$', text)                                    # "$ 600" in a table cell
    text = re.sub(r'(?<=\d)\((\d[\d,.]*)\)', r' times \1', text)                # 700(40) is "700 times 40"
    text = re.sub(r'(?<=[\d)a-z])\s*\+\s*(?=[\d($])', ' plus ', text)            # 28,000+2,600
    text = re.sub(r'(?<![\w)])\+(?=\d)', 'plus ', text)                          # +200 in a table
    text = re.sub(r'#\s*of\b', 'Number of', text)
    text = re.sub(r'#(?=\d)', 'number ', text)
    text = re.sub(r'(?<=[A-Za-z])\s/\s(?=[A-Za-z])', ' or ', text)                # Hiring / Layoffs
    text = re.sub(r'(?<=\d)\s*lbs?\.(?=\s+[A-Z])', ' pounds.', text)
    text = re.sub(r'(?<=\d)\s*lbs?\b\.?', ' pounds', text)
    text = re.sub(r'([$£]\d[\d,.]*)\s?([MB])\b', lambda m: m.group(1) + ' ' + {'M': 'million', 'B': 'billion'}[m.group(2)], text)     # $120M, as a Concise page writes it
    text = MONEY.sub(money, text)
    text = re.sub(r'[~≈]\s*(?=[\d$£])', 'about ', text)                         # ~13,800 was read "tilde thirteen thousand"
    text = re.sub(r'(?<=[a-z])/(?=(?:year|month|week|day|hour|unit|person|mile|night)\b)', ' per ', text)      # 180 days/year
    text = re.sub(r'\b(?!and/or\b)([a-z]{3,})/(?=[a-z]{3,}\b)', r'\1 and ', text)     # hosts/guests, beef/pork: the voice said "slash" or nothing
    for a, b in SAY:
        text = re.sub(a, b, text)
    text = GROUPED.sub(grouped, text)
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'\s+([,.;:)])', r'\1', text)
    return re.sub(r'\.\s*\.', '.', text)


def nums(text):
    return {n.replace(',', '').rstrip('.') for n in re.findall(r'\d[\d,]*(?:\.\d+)?', text)}


def check(script, source, where):
    """rule 3 and rule 4, mechanically: no number the page does not print here, and no mention of a source"""
    extra = nums(script) - nums(source)
    assert not extra, '%s: the script says %s, which this part of the page does not print' % (where, sorted(extra))
    low = script.lower()
    for b in BANNED:
        assert b not in low, '%s: the script mentions "%s"' % (where, b)


# ---------------------------------------------------------------- voice
def _voice(sentence, speed):
    """one sentence -> samples at RATE. The only function that knows which voice is used."""
    global _kokoro
    CACHE.mkdir(parents=True, exist_ok=True)
    if ENGINE == 'google':
        import voice_google
        import pronounce
        text = sentence.replace(LETTER, 'A')
        hard, unknown = pronounce.for_text(text)
        for phrase, ipa, entry in hard:
            TAUGHT.setdefault(phrase.lower(), (ipa, entry))
        UNKNOWN.update(unknown)
        told = ''.join('|%s=%s' % (ph.lower(), ipa) for ph, ipa, _ in sorted(hard))       # a take is re-recorded when what it is told changes
        f = CACHE / (hashlib.sha1(('google|%s|%.2f|%s%s' % (VOICE, speed, text, told)).encode()).hexdigest()[:20] + '.npy')
        if not f.exists():
            np.save(f, voice_google.synthesize(text, VOICE, speed, [(ph, ipa) for ph, ipa, _ in hard]))
        return np.load(f)
    assert ENGINE == 'kokoro', 'NARRATE_ENGINE must be kokoro or google, not %r' % ENGINE
    model = next((KOKORO / n for n in ('kokoro-v1.0.onnx', 'kokoro-v1.0.int8.onnx') if (KOKORO / n).exists()), None)
    say_with = g2p() if model else None
    f = CACHE / (hashlib.sha1(('%s|%.2f|%s|%s' % (VOICE, speed, 'misaki2' if say_with else 'espeak', sentence)).encode()).hexdigest()[:20] + '.npy')
    if f.exists():
        return np.load(f)
    if model:
        from kokoro_onnx import Kokoro
        _kokoro = _kokoro or Kokoro(str(model), str(KOKORO / 'voices-v1.0.bin'))
        if say_with:
            samples, rate = _kokoro.create(phonemes(sentence, say_with), voice=VOICE, speed=speed, is_phonemes=True)
        else:
            samples, rate = _kokoro.create(sentence.replace(LETTER, 'eigh'), voice=VOICE, speed=speed, lang='en-us')
        assert rate == RATE
    else:                                   # no model on this machine: the basic system voice, so a build still completes
        import soundfile
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['pico2wave', '-l', 'en-US', '-w', tmp + '/a.wav', sentence.replace(LETTER, 'A')], check=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp + '/a.wav', '-ar', str(RATE), tmp + '/b.wav'], check=True)
            samples, _ = soundfile.read(tmp + '/b.wav', dtype='float32')
    samples = np.asarray(samples, dtype=np.float32)
    np.save(f, samples)
    return samples


def learn(text):
    """look up, once and before anything is recorded, the hard words in what is about to be read"""
    import pronounce
    said = pronounce.prepare(re.sub(r'<(script|style)\b.*?</\1>|<[^>]+>', ' ', text, flags=re.S))
    if said:
        print('          ' + said)


def paragraphs(text):
    return [p.strip() for p in text.split('\n') if p.strip()]


TAKES = []        # every paragraph recorded in this run, for the listening check: (where, as written, samples)
TAUGHT = {}       # hard word as written, lower case -> (IPA, where it came from): what the voice was told in this run
UNKNOWN = set()   # rare words no source has a pronunciation for: the voice guessed


PAUSE = (0.45, 0.62)    # a pause the voice was asked for: at least and at most this long, in seconds
TAG = '[pause short]'   # Chirp 3: HD's own pause tag (voice_google sends a text that carries one in the markup field)


def pauses(par):
    """one take's text -> (the text as written, the text for the voice, its sentences, the sentence numbers a pause comes before).
    A pause is asked for in two places: where a script says [pause], and after a question that the next sentence
    answers. The voice is asked to make it itself, with its own pause tag, inside the one recording: Ian chose that
    over silence added afterwards ("i like the pause in 13"), and over recording in two pieces, where the second piece
    starts afresh at a slower pace ("i just want a pause and keep the same talking cadence"), 2026-11-30.
    A run of questions is left alone until the last."""
    sents, marks = [], set()
    for n, part in enumerate(par.split('[pause]')):
        these = sentences(part.strip()) if part.strip() else []
        if n and sents and these:
            marks.add(len(sents))
        sents += these
    asks = [x.rstrip('"\u201d\')').endswith('?') for x in sents]
    marks |= {k for k in range(1, len(sents)) if asks[k - 1] and not asks[k]}
    return ' '.join(sents), ' '.join((TAG + ' ' if k in marks else '') + x for k, x in enumerate(sents)), sents, sorted(marks)


def settle(samples, sents, marks):
    """the take with each asked-for pause brought inside PAUSE. The voice decides how long its pause is, and it can
    run to most of a second ("the pause is too long") or be skipped; the middle of the pause is cut or padded."""
    gaps, out, at = [g for _, g in boundaries(samples, sents)], [], 0
    for k in marks:
        if gaps[k - 1] is None:             # no pause found at that sentence break: nothing safe to change
            continue
        a, b = gaps[k - 1]
        mid, length = int((a + b) / 2 * RATE), b - a
        if length > PAUSE[1]:
            drop = int((length - PAUSE[1]) * RATE)
            out.append(samples[at:mid - drop // 2])
            at = mid + drop - drop // 2
        elif length < PAUSE[0]:
            out += [samples[at:mid], np.zeros(int((PAUSE[0] - length) * RATE), dtype=np.float32)]
            at = mid
    return np.concatenate(out + [samples[at:]])


def take_of(par, speed):
    """one take of a script or a page -> (its text, the recording with its pauses settled, its sentences)"""
    text, for_voice, sents, marks = pauses(par)
    samples = _voice(prep(for_voice), speed)
    return text, (settle(samples, sents, marks) if marks else samples), sents


def speak(text, where='', speed=LISTEN_SPEED, beat=0.35):
    """a passage -> samples. A line break in the text starts a new take after a short beat; [pause] is a pause inside one."""
    out = []
    for par in paragraphs(text):
        par, take, _ = take_of(par, speed)
        TAKES.append((where, par, take))
        out += [take, np.zeros(int(beat * RATE), dtype=np.float32)]
    return np.concatenate(out) if out else np.zeros(1, dtype=np.float32)


def listening_check(page_name, report_dir):
    """transcribe everything recorded for this page and report what does not match its script"""
    if ENGINE == 'google':
        import voice_google
        print('          ' + voice_google.summary())
    if not report_dir:
        return
    import hear
    if not hear.available():
        print('          listening check skipped: no speech-recognition model on this machine (see hear.py)')
        return
    found = hear.audit(TAKES)
    words = hear.word_list(TAUGHT, UNKNOWN)
    # each word that did not come from the built-in dictionary, said once on its own: the ones worth a person's ear
    said = [(w, _voice(prep(w.capitalize() + '.'), 1.0)) for w, ipa, (_, source, _) in words if source != 'dictionary'] if ENGINE == 'google' else []
    wrong, terms, reel, minutes = hear.report(page_name, TAKES, found, report_dir, words, said)
    if words:
        print('          hard words: %d looked up and taught to the voice, %d with no pronunciation found (left to the voice)'
              % (sum(1 for w in words if w[1]), sum(1 for w in words if not w[1])))
    print('          listening check: %d of %d takes heard exactly as written; %d with a word or number that may be wrong; '
          '%d names or terms to hear once (%.1f of %.1f minutes to listen to)' % (len(TAKES) - len(found), len(TAKES), wrong, terms, reel, minutes))


def encode(samples):
    """samples -> {'s': data URI of an MP3, 'd': seconds}"""
    import soundfile
    with tempfile.TemporaryDirectory() as tmp:
        soundfile.write(tmp + '/a.wav', samples, RATE)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp + '/a.wav', '-af', 'loudnorm=I=-18:TP=-2',
                        '-ac', '1', '-ar', str(RATE), '-b:a', '32k', tmp + '/a.mp3'], check=True)
        data = pathlib.Path(tmp + '/a.mp3').read_bytes()
    return {'s': 'data:audio/mpeg;base64,' + base64.b64encode(data).decode(), 'd': round(len(samples) / RATE, 2)}


def host_audio(data, page_name, folder, base_url, tag='', clean=True):
    """take each section's audio out of the page and write it as a file, to be served from a bucket. The page then holds
    only the addresses, and is a few hundred KB instead of 13 MB. A file's name carries a fingerprint of its contents, so
    a re-recorded section gets a new address and no browser plays a stale copy. -> (files, bytes)"""
    import urllib.parse
    stem = pathlib.Path(page_name).stem
    out = pathlib.Path(folder) / stem
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob(stem + '-*.mp3') if clean else ():     # this page's files from an earlier build
        old.unlink()
    tag = '-' + tag if tag else ''                      # a page in several voices: the voice is part of each file's name
    total = 0
    for n, c in enumerate(data, 1):
        raw = base64.b64decode(c['s'].split(',', 1)[1])
        name = '%s%s-%d-%s.mp3' % (stem, tag, n, hashlib.sha1(raw).hexdigest()[:8])
        (out / name).write_bytes(raw)
        c['s'] = '%s/%s/%s' % (base_url.rstrip('/'), urllib.parse.quote(stem), name)
        total += len(raw)
    return len(data), total


def script_for(page_name):
    f = HERE / 'narration' / (pathlib.Path(page_name).stem + '.json')
    if not f.exists():
        return {}
    d = json.loads(f.read_text(encoding='utf8'))
    if 'steps_from' in d:                   # another edition of the chapter carries the same widget: use its step scripts
        d['steps'] = json.loads((HERE / 'narration' / (d['steps_from'] + '.json')).read_text(encoding='utf8'))['steps']
    if 'summary_from' in d:                 # one summary per chapter, written from the Full: this edition plays that one
        base = json.loads((HERE / 'narration' / (d['summary_from'] + '.json')).read_text(encoding='utf8'))
        d.update(sections=base['sections'], mode=base.get('mode'), _shared=d['summary_from'])
        if 'figures' not in d:              # and, where it has none of its own, the Full's notes on the figures they share
            d.update(figures=base.get('figures'), _figures_borrowed=True)
    return d


def inject(page_html, tag_id, data, extra='', attrs=''):
    assert page_html.count('</body>') == 1 and ('id="%s"' % tag_id) not in page_html
    block = '<script type="application/json" id="%s"%s>%s</script>\n%s' % (tag_id, attrs, json.dumps(data).replace('</', '<\\/'), extra)
    return page_html.replace('</body>', block + '</body>')


# ---------------------------------------------------------------- steps: one clip per step of every stepper
WALK = '''() => window.__pv.players.map(p => {
  while (!p.back.disabled) p.back.click();
  const out = [];
  for (;;) { out.push(window.__pv.spoken(p.root.querySelector(p.k.cap))); if (p.next.disabled) break; p.next.click(); }
  while (!p.back.disabled) p.back.click();
  const t = p.root.querySelector('.pm-title, .tp-title');
  return { title: t ? t.textContent.trim() : '', steps: out }; })'''


def narrate_steps(path, report_dir=None):
    sys.path.insert(0, str(HERE.parent))
    from mobile_check import launch_kwargs
    from playwright.sync_api import sync_playwright
    path = pathlib.Path(path).resolve()
    with sync_playwright() as pw:
        b = pw.chromium.launch(**launch_kwargs())
        pg = b.new_page()
        pg.goto(path.as_uri())
        pg.wait_for_function('window.__pv && window.__pv.players.length > 0', timeout=30000)
        widgets = pg.evaluate(WALK)
        b.close()
    written = script_for(path.name).get('steps', {})
    learn(json.dumps(written, ensure_ascii=False))
    unused = set(written) - {w['title'] for w in widgets}
    assert not unused, 'scripts for widgets this page does not have: %s' % sorted(unused)
    data, as_written = [], []
    for w in widgets:
        lines = written.get(w['title'])
        if lines is None:
            as_written.append(w['title'])
            data.append([encode(speak(say(c), '%s, step %d' % (w['title'], i + 1))) for i, c in enumerate(w['steps'])])
            continue
        assert len(lines) == len(w['steps']), '%s: %d scripts for %d steps' % (w['title'], len(lines), len(w['steps']))
        for i, (line, cap) in enumerate(zip(lines, w['steps'])):
            check(line, cap, '%s, step %d' % (w['title'], i + 1))
        data.append([encode(speak(line, '%s, step %d' % (w['title'], i + 1))) for i, line in enumerate(lines)])
    path.write_text(inject(path.read_text(encoding='utf8'), 'pv-audio', data), encoding='utf8')
    print('narrated', path.name, len(data), 'widgets,', sum(len(w) for w in data), 'steps, %.0f s of audio' % sum(c['d'] for w in data for c in w),
          ('(read as written: %s)' % ', '.join(as_written)) if as_written else '')
    listening_check(path.name, report_dir)


# ---------------------------------------------------------------- listen: one clip per section of any notes page
SKIP_TAGS = {'script', 'style', 'noscript', 'table', 'iframe', 'button', 'svg', 'figure', 'summary'}
SKIP_CLASS = re.compile(r'\b(video-section|download-section|pertw|pmw|tpw|sdg|toc-box|date|hp10)\b')
VOID = {'img', 'br', 'hr', 'input', 'meta', 'link', 'source', 'col', 'wbr'}
HEAD = re.compile(r'<(h[12])\b[^>]*>(.*?)</\1>', re.S)
# a list item's block is its own text, up to any list nested inside it, so a nested item is found by its own words
BLOCK = re.compile(r'<(tr|p|h3|h4)\b[^>]*>(.*?)</\1>|<(li)\b[^>]*>((?:(?!<li\b|</li>|<ul\b|<ol\b).)*)', re.S)


class Sections(HTMLParser):
    """The page's h1/h2 sections as plain reading text, for a page with no script: tables, widgets and videos are left out."""
    def __init__(self):
        super().__init__()
        self.secs, self.skip, self.inhead, self.body = [], 0, False, False

    def handle_starttag(self, tag, attrs):
        if tag == 'body':
            self.body = True
        if tag in VOID:
            return
        if self.skip:
            self.skip += 1
            return
        if tag in SKIP_TAGS or SKIP_CLASS.search(dict(attrs).get('class') or ''):
            self.skip = 1
        elif tag in ('h1', 'h2'):
            self.secs.append({'level': tag, 'title': '', 'text': ''})
            self.inhead = True

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.skip:
            self.skip -= 1
            return
        if tag in ('h1', 'h2'):
            self.inhead = False
        elif tag in ('p', 'li', 'h3', 'h4', 'div') and self.secs and not self.secs[-1]['text'].rstrip().endswith(('.', ':', '?', '!')):
            self.secs[-1]['text'] = self.secs[-1]['text'].rstrip() + '. '

    def handle_data(self, data):
        if self.skip or not self.body or not self.secs:
            return
        self.secs[-1]['title' if self.inhead else 'text'] += data


def unmath(text):
    """LaTeX in the running text, turned into words a voice can read."""
    for _ in range(4):
        text = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r' \1 divided by \2 ', text)
        text = re.sub(r'\\(?:text|mathrm|textbf|mathbf)\{([^{}]*)\}', r'\1', text)
        text = re.sub(r'\\sqrt\{([^{}]*)\}', r' the square root of \1 ', text)
    for a, b in ((r'\\times', ' times '), (r'\\div', ' divided by '), (r'\\cdot', ' times '), (r'\\%', ' percent'), (r'\\\$', '$'),
                 (r'\\(?:sigma)', ' sigma '), (r'\\(?:mu)', ' mu '), (r'\\[()\[\]]', ' '), (r'\\[a-zA-Z]+', ' '), (r'[{}]', ' '), (r'\^2', ' squared'), (r'_', ' ')):
        text = re.sub(a, b, text)
    return text


def plain(fragment):
    """HTML -> the text a reader sees, table cells separated by ' | '"""
    t = re.sub(r'</?(?:b|strong|em|i|span|a|u|sub|sup)\b[^>]*>', '', fragment)      # inline tags leave no gap: <b>Term</b>: stays Term:
    t = re.sub(r'</t[dh]>', ' | ', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


WIDGET_PARTS = re.compile(r'class="[^"]*\b(?:tp|pt|pm|sdg|hp)-|class="[^"]*\bdate\b')
STOP = set('the a an and or of to in on at by for with from is are was were be it its this that these those as than then so but not no '
           'can may will each per which who whom into over under only also such etc via'.split())


def content_words(text):
    return {w for w in re.findall(r'[a-z]{3,}', text.lower()) if w not in STOP}


def coverage(block, said):
    """share of the block's words the passage also uses, comparing the first four letters (Jan / January, cost / costs)"""
    want, got = content_words(block), content_words(said)
    if len(want) < 3:
        return 1.0                      # a row of numbers: the number check already covers it
    return sum(1 for w in want if any(g.startswith(w[:4]) or w.startswith(g[:4]) for g in got)) / len(want)


def listen_scripted(s, written, summary=False, group=None, tags=None, loose=False):
    """-> (the page with each spoken-about block tagged data-ls, the clips, a list of thin passages to review)
    summary=True is a declared condensed narration ("mode": "summary" in the script), for a Full edition that would run
    45 minutes if everything were spoken: a block may go unspoken and not every number is said. What is said must still
    be on the page.
    group=('h1',) gives one clip per h1 with the h2 sections inside it, and each heading is spoken (and its words
    highlighted) as the listener reaches it, so someone who is not looking at the page knows where they are.
    loose=True plays a summary written from another edition of the chapter (Ian, 2026-11-30: "the summary mode can be
    the same for all of them"). The headings are the same across editions, the wording is not: a passage whose words
    are not on this page is tied to its heading instead of a paragraph, and the page's extra headings are not spoken.
    The numbers were checked against the edition the script was written from, so they are not checked again here."""
    masked = re.sub(r'<(script|style|noscript)\b.*?</\1>', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    body = masked.index('<body')
    heads = [h for h in HEAD.finditer(masked) if h.start() > body]
    parts = []          # (index of the heading among those the audio is divided at, title, samples, seg) per narrated heading
    titles = [plain(h.group(2)) for h in heads]
    if loose:
        assert set(written) <= set(titles), 'the shared summary speaks under headings this edition does not have: %s' % sorted(set(written) - set(titles))
        written = {t: written.get(t, []) for t in titles}
    assert set(titles) == set(written), 'headings without a script: %s; scripts without a heading: %s' % (
        sorted(set(titles) - set(written)), sorted(set(written) - set(titles)))
    tied = total = 0
    tags, data, thin, gap = {} if tags is None else tags, [], [], np.zeros(int(0.15 * RATE), dtype=np.float32)
    spoken = on_page = seen = touched = 0
    for k, h in enumerate(heads):
        end = heads[k + 1].start() if k + 1 < len(heads) else masked.index('</body>')
        title, passages = titles[k], written[titles[k]]
        if not passages:                                    # "Glossary": [] -- declared as not narrated; the bar goes on to the next section
            continue
        # the blocks a reader sees in this section; a block that is part of a widget's own chrome is not narrated line by line
        blocks = [dict(at=m.start(), tag=m.group(1) or m.group(3), text=plain(m.group(2) or m.group(4) or ''), head='<th' in (m.group(2) or ''), said='')
                  for m in BLOCK.finditer(masked, h.end(), end) if not WIDGET_PARTS.search(masked[m.start():masked.index('>', m.start())])]
        widgets = {m.group(1): m.start() for m in re.finditer(r'<div class="(tpw|pertw|pmw|sdg)\b', masked[h.end():end])}
        configs = ' '.join(re.findall(r'<script type="application/json">(.*?)</script>', s[h.end():end], flags=re.S))   # a widget's own numbers
        if not loose:
            check(' '.join(p[1] for p in passages), plain(masked[h.end():end]) + ' ' + configs, title)
        audio, seg, at = [], [], 0
        if group:
            part = np.concatenate([speak(say(title).rstrip(':.') + '.', title, speed=LISTEN_SPEED, beat=0.25), gap])
            seg.append([0, [tags.setdefault(h.start(), len(tags))]])
            audio.append(part)
            at += len(part)
        for anchors, text in passages:
            bids = []
            for anchor in ([anchors] if isinstance(anchors, str) else anchors):     # one passage may speak for several blocks
                if anchor.startswith('@'):                  # a passage about a whole widget: "@pertw"
                    if loose and anchor[1:] not in widgets:
                        continue
                    assert anchor[1:] in widgets, '%s: no %s widget in this section' % (title, anchor[1:])
                    bids.append(tags.setdefault(h.end() + widgets[anchor[1:]], len(tags)))
                    on_page += 90                           # a widget's content is not in the page's text, so it earns its own words
                elif anchor:
                    hit = [b for b in blocks if anchor in b['text']]
                    if loose and not hit:
                        continue
                    assert hit, '%s: nothing in this section contains "%s"' % (title, anchor)
                    hit[0]['said'] += ' ' + text
                    bids.append(tags.setdefault(hit[0]['at'], len(tags)))
            total += 1
            tied += bool(bids)
            if loose and not bids:                          # its words are not on this page: it is about this section, so mark the heading
                bids.append(tags.setdefault(h.start(), len(tags)))
            part = np.concatenate([speak(text, title, speed=LISTEN_SPEED, beat=0.25), gap])
            seg.append([round(at / RATE, 2), bids])
            audio.append(part)
            at += len(part)
        seen += sum(1 for b in blocks if b['tag'] in ('li', 'p', 'tr') and b['text'].strip(' |'))
        touched += sum(1 for b in blocks if b['said'])
        for b in blocks:                                    # nothing a reader sees goes unspoken
            if summary or b['tag'] not in ('li', 'p') or not b['text'].strip(' |'):       # a table is spoken for as a whole, never row by row
                continue
            assert b['said'], '%s: no passage for this %s: "%s"' % (title, b['tag'], b['text'][:90])
            missing = nums(b['text']) - nums(b['said'])
            assert not missing, '%s: the passage for "%s" never says %s' % (title, b['text'][:60], sorted(missing))
            got = coverage(b['text'], b['said'])
            if got < 0.5:
                thin.append('%s | %d%% of its words | %s' % (title, round(got * 100), b['text'][:80]))
        parts.append((k, title, np.concatenate(audio), seg))
        spoken += sum(len(p[1].split()) for p in passages)
        on_page += len(plain(masked[h.end():end]).split())
    # listening must not take longer than reading: the script may not outgrow the text it speaks for
    print('          %d words spoken for %d words on the page (%d%%)' % (spoken, on_page, round(100 * spoken / max(on_page, 1)))
          + ('; condensed narration, %d of %d paragraphs and bullets referenced' % (touched, seen) if summary else ''))
    if loose:
        print('          shared summary: %d of %d passages tied to a paragraph on this page, the rest to their heading' % (tied, total))
    assert loose or spoken <= 1.2 * on_page, 'the script is %d words for %d words of page: over the 120%% budget, tighten it' % (spoken, on_page)
    if group:                                               # one clip per heading of the chosen level, the sections under it joined on
        tops = [k for k, h in enumerate(heads) if h.group(1) in group]
        for n, top in enumerate(tops):
            mine = [p for p in parts if top <= p[0] < (tops[n + 1] if n + 1 < len(tops) else len(heads))]
            if not mine:
                continue
            audio, seg, at = [], [], 0
            for _, _, samples, sg in mine:
                seg += [[round(t + at / RATE, 2), bids] for t, bids in sg]
                audio.append(samples)
                at += len(samples)
            data.append(dict(encode(np.concatenate(audio)), h=n, t=titles[top], seg=seg))
    else:
        data = [dict(encode(samples), h=k, t=title, seg=seg) for k, title, samples, seg in parts]
    return data, thin, tags


def takes(text, limit=480):
    """a long paragraph, cut into takes of a few sentences each, so no single recording is a minute long"""
    out, cur = [], ''
    for sent in sentences(text):
        if cur and len(cur) + len(sent) > limit:
            out.append(cur)
            cur = ''
        cur = (cur + ' ' + sent).strip()
    return '\n'.join(out + [cur]) if cur else '\n'.join(out)


BLOCK_H2 = re.compile(BLOCK.pattern.replace('(tr|p|h3|h4)', '(tr|p|h2|h3|h4)'), re.S)      # when the audio is divided at h1 only


SENT = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9(])')
NOT_AN_END = re.compile(r'(?:^|[\s(])(?:Dr|Mr|Mrs|Ms|Prof|St|vs|Fig|No|ca|cf|approx|e\.g|i\.e|[A-Z])\.$')


def sentences(text):
    """a passage -> its sentences. "Dr. Gillooly" and "E. coli" are not two sentences: the voice does not pause there,
    so a split there puts the highlight a sentence out for the rest of the paragraph."""
    out = []
    for piece in SENT.split(text):
        if out and NOT_AN_END.search(out[-1]):
            out[-1] += ' ' + piece
        else:
            out.append(piece)
    return out


def loudness(samples):
    """how loud the take is, every hundredth of a second"""
    fr = int(0.01 * RATE)
    return np.sqrt(np.convolve(samples.astype(np.float64) ** 2, np.ones(fr) / fr, 'same'))[::fr]


def quiet_runs(env, below, shortest=10):
    """every stretch of 0.1 s or more (`shortest` hundredths) quieter than this share of the loudest moment, as
    (from, to) in seconds; not the silence at either end of the take"""
    quiet, runs, i = env < below * env.max(), [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if i > 0 and j < len(quiet) and (j - i) >= shortest:
                runs.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return runs


def time_to_say(sents):
    """how long each sentence takes to say, in letters, with each number at the length of its words ("2" is said as "two")"""
    return [len(re.sub(r'\d+', lambda m: in_words(int(m.group(0))) if len(m.group(0)) < 10 else m.group(0), x)) for x in sents]


def boundaries(samples, sents):
    """for each sentence of a take after the first: (when it begins, the pause before it as (from, to) or None).
    Each boundary is first guessed from the share of characters spoken so far, then moved to the nearest real pause.
    This is what settle() trims a pause with, so it decides how the recording sounds: leave it as it is, or every
    file's contents change and the bucket has to be filled again. The highlight is timed by sentence_starts()."""
    if len(sents) < 2:
        return []
    dur, gaps, said = len(samples) / RATE, quiet_runs(loudness(samples), 0.035), time_to_say(sents)
    share, out, first, last = np.cumsum(said) / sum(said), [], 0, 0.0
    for k in range(len(sents) - 1):
        guess = share[k] * dur
        near = [((b - a) - 0.07 * abs((a + b) / 2 - guess), n) for n, (a, b) in enumerate(gaps)
                if n >= first and abs((a + b) / 2 - guess) < 3.0 and b > last + 0.3]
        if near:
            n = max(near)[1]
            first = n + 1
            out.append((round(gaps[n][1], 2), gaps[n]))          # the sentence starts where the pause ends
        else:
            out.append((round(max(guess, last + 0.2), 2), None))
        last = out[-1][0]
    return out


STARTS = {}                     # how this run's sentence starts were found: 'heard', 'pause', 'guess' or 'not checked'
UNHEARD = []                    # (the sentence, where it was put, how): the starts nothing confirmed
QUIET = (0.035, 0.07, 0.12)     # a pause is looked for at each of these shares of the take's loudest moment
LEAD, LISTEN = 0.12, 2.5        # a start is checked by listening from this far before it, for this long


def heard_starts(samples, sents):
    """when each sentence of a take after the first begins, checked by listening -> (times, how each was found).

    A pause is a candidate, and there are several near every sentence end: the one after the full stop, and one at
    every comma and colon either side. Taking the longest near where the letters say the sentence should end is right
    for a voice whose pauses are silent, and was wrong one time in six for Leda, the default voice, who breathes in
    them: the breath is louder than the 3.5% that counts as quiet, the real pause is not found, and the highlight went
    to a comma a clause early or late. Ian saw it as the highlight not following at 2x (2026-12-08); it was as wrong at
    1x. So each candidate is now played to the recognizer, and it is the start of the sentence when what is heard from
    there begins with the sentence's own first words. A breath before the first word is part of the pause: the
    sentence starts where the pause ends at the most generous of the three measures, not where the breath begins."""
    import hear
    dur, env, said = len(samples) / RATE, loudness(samples), time_to_say(sents)
    pool = []                                                        # (from, to, which measure): each pause once, at the strictest measure that finds it
    for tier, below in enumerate(QUIET):
        pool += [(a, b, tier) for a, b in quiet_runs(env, below) if not any(abs(b - b0) < 0.03 for _, b0, _ in pool)]
    wide, heard = quiet_runs(env, QUIET[-1]), {}

    def word_begins(b):                                              # past the breath, to where the voice comes back
        later = [w[1] for w in wide if w[0] <= b + 0.02 and b + 0.05 < w[1] < b + 0.8]
        return max(b, later[0] - 0.06) if later else b               # the generous measure clips a soft first sound (an "sh") by about this much

    def listen(t):
        if t not in heard:
            a = max(0, int((t - LEAD) * RATE))
            heard[t] = hear._decode(samples[a:a + int(LISTEN * RATE)])
        return heard[t]

    out, how, last = [], [], 0.0
    for k in range(len(sents) - 1):
        guess = last + said[k] / sum(said[k:]) * (dur - last)        # measured from the last start found, so one long pause does not throw off the rest
        cands = [t for _, t in sorted(((b - a) - 0.07 * abs((a + b) / 2 - guess) - 0.05 * tier, word_begins(b)) for a, b, tier in pool
                                      if b > last + 0.3 and abs((a + b) / 2 - guess) < 6.0)[::-1]]
        # The likeliest eight first, then the rest: terse notes are all commas and brackets, and the pause before a
        # sentence can be the shortest of twenty. Last, where the voice ran two sentences together with no pause at
        # all ("KFC/Yum! Brands in China"), every dip between two words, nearest first, on an exact match only.
        dips = sorted((abs(b - guess), b) for _, b in quiet_runs(env, 0.2, 3) if last + 0.3 < b < guess + 6.0 and not any(abs(b - t) < 0.05 for t in cands))
        tries = [(cands[:8], True), (cands[:8], False), (cands[8:], True), (cands[8:], False), ([b for _, b in dips[:24]], True)]
        found = next((t for some, exact in tries for t in some if hear.begins(sents[k + 1], listen(t), exact)), None)
        if found is not None:
            out.append(round(found, 2)), how.append('heard')
        elif cands:
            out.append(round(cands[0], 2)), how.append('pause')      # no candidate was confirmed: the likeliest pause, and the build says so
        else:
            out.append(round(max(guess, last + 0.2), 2)), how.append('guess')
        last = out[-1]
    return out, how


def sentence_starts(samples, sents):
    """when each sentence of a take begins, in seconds: [0.0, ...]. Checked by listening where this machine can
    (hear.py), and kept beside the take, so a rebuild listens only to what was recorded since."""
    if len(sents) < 2:
        return [0.0]
    import hear
    if not hear.available():
        STARTS['not checked'] = STARTS.get('not checked', 0) + len(sents) - 1
        return [0.0] + [t for t, _ in boundaries(samples, sents)]
    f = CACHE / ('starts2-' + hashlib.sha1(samples.tobytes() + '\n'.join(sents).encode()).hexdigest()[:20] + '.json')
    out, how = json.loads(f.read_text()) if f.exists() else (None, ['not yet'])
    if set(how) != {'heard'}:                                        # a start nothing confirmed is looked for again on every build
        out, how = heard_starts(samples, sents)
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps([out, how]))
    for k, h in enumerate(how):
        STARTS[h] = STARTS.get(h, 0) + 1
        if h != 'heard':
            UNHEARD.append((sents[k + 1], out[k], h))
    return [0.0] + out


def sentence_ends(samples, starts):
    """for each sentence of a take but the last, when the voice stops saying it: where the pause before the next
    sentence begins. None where that cannot be told. The word marker runs to here; without it the bar allows a
    quarter second before the next start, and the pauses are nearer half a second, so the marker trailed the voice.
    Measured at the middle of the three levels: at the most generous one a sentence's last word, said as the voice
    falls away ("...the response, and the lesson."), counts as silence and the marker would finish a word early; at
    the strictest, a breath counts as speech."""
    runs, out = quiet_runs(loudness(samples), QUIET[1]), []
    for t in starts[1:]:
        before = [a for a, b in runs if abs(b - t) <= 0.09 and a < t]
        out.append(round(min(before), 2) if before else None)
    return out


def starts_report(since=None):
    """one line on how the sentence starts recorded since `since` (a copy of STARTS) were found, and each one nothing confirmed"""
    was = since or {}
    n = {h: STARTS.get(h, 0) - was.get(h, 0) for h in STARTS}
    total = sum(n.values())
    if not total:
        return
    if n.get('not checked'):
        print('          sentence timing: %d sentence starts placed at the likeliest pause and NOT checked by listening: no speech '
              'recognizer on this machine (see hear.py); run check_timings.py on the page where there is one' % n['not checked'])
        return
    print('          sentence timing: %d of %d sentence starts inside a recording confirmed by listening%s'
          % (n.get('heard', 0), total, '' if n.get('heard', 0) == total else '; the rest are at the likeliest pause, and are listed'))


def page_ranges(spoken, page, sents):
    """where each spoken sentence sits in the page's own text: (start, end) character offsets.
    The spoken text is the page text with symbols turned into words, so the two are lined up character by character."""
    import difflib
    blocks = difflib.SequenceMatcher(None, spoken, page, autojunk=False).get_matching_blocks()

    def to_page(i):
        for a, b, n in blocks:
            if i < a:
                return b
            if i < a + n:
                return b + (i - a)
        return len(page)
    out, pos = [], 0
    for sent in sents:
        at = spoken.find(sent, pos)
        at = pos if at < 0 else at
        pos = at + len(sent)
        c0, c1 = to_page(at), min(len(page), to_page(pos - 1) + 1)
        while c0 < c1 and page[c0].isspace():
            c0 += 1
        out.append((c0, max(c1, c0)))
    return out


WIDGET_CLASSES = ('tpw', 'pertw', 'pmw', 'sdg', 'hp10')


def figure_re(notes=None):
    """tables, widgets and images. A widget is a <div> of a known class; a chapter with a hand-built figure of its own
    (a sorting exercise in <div class="cg">, a drawn diagram in <div class="sf-fig">) declares it by giving it a note,
    ["@cg", "Below is ..."], and that div is then one figure like any other: summed up, never read line by line."""
    more = [a[1:] for a, _ in notes or [] if a.startswith('@') and a[1:] not in WIDGET_CLASSES + ('table', 'img')]
    names = '|'.join(re.escape(c) for c in dict.fromkeys(WIDGET_CLASSES + tuple(more)))
    return re.compile(r'<(table)\b[^>]*>.*?</table>|<div\b[^>]*?\bclass="((?:%s)(?![\w-])[^"]*)"|<(img)\b[^>]*>' % names, re.S)


FIGURE = figure_re()


def div_end(page, start):
    """where the <div> opening at start closes"""
    depth = 0
    for m in re.finditer(r'<(/?)div\b', page[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end()
    return len(page)


def figures_in(masked, notes, strict=True):
    """every table, widget and image on the page -> [(where it starts, where it ends, what to say or None)], in page order.

    A figure is never read out part by part (Ian's boss, 2026-11-30: "we don't need to describe the whole chart and all
    the columns and rows"). It gets one short passage: what it is a figure of, and the point it makes. That passage is
    a note in the page's script, "figures": [[words that identify the figure, what to say], ...], written by whoever
    prepares the chapter, from the figure itself. An empty note declares a picture that is not narrated (an illustration).
    Without a note a table or a widget is only named; an image is passed over in silence, as it always was.
    A table's note may only use numbers the table prints. strict=False is for notes borrowed from another edition of
    the chapter: one that matches nothing, or whose numbers this edition's table does not print, is left unused."""
    FIGURE = figure_re(notes)
    notes = [[a, t, False] for a, t in notes or []]

    def note(kind, key):
        for n in notes:
            if not n[2] and (n[0] == '@' + kind or (not n[0].startswith('@') and n[0].lower() in key.lower())):
                n[2] = True
                return n[1]
        return None

    widgets = [(m.start(), div_end(masked, m.start()), m.group(2).split()[0]) for m in FIGURE.finditer(masked) if m.group(2)]
    out, named, bare, silent = [], 0, [], 0
    for m in FIGURE.finditer(masked):
        if m.group(2):
            start, end, kind = next(w for w in widgets if w[0] == m.start())
            text = note(kind, kind + ' ' + plain(masked[start:end]))
            if text is None:
                title = re.search(r'class="[^"]*(?:title|-ttl|-h)\b[^"]*"[^>]*>\s*([^<]{4,90})<', masked[start:end])
                text = 'Below is an interactive figure' + (': ' + title.group(1).strip().rstrip('.') if title else '') + '.'
                bare.append('widget ' + kind)
            else:
                named += 1
        elif any(a < m.start() < b for a, b, _ in widgets) or 'toc-box' in masked[max(0, m.start() - 300):m.start()]:
            continue                                    # part of a widget (its own table, its fallback picture)
        elif m.group(1):
            start, end, body = m.start(), m.end(), plain(m.group(0))
            text = note('table', body)
            if text and nums(say(text)) - nums(body):
                assert not strict, 'the note for the table "%s" says %s, which the table does not print' % (body[:40], sorted(nums(say(text)) - nums(body)))
                text = None
            if text is None:
                head = re.search(r'<tr\b[^>]*>((?:(?!</tr>).)*<th\b.*?)</tr>', m.group(0), re.S)
                cols = [c.strip() for c in plain(head.group(1)).split('|') if c.strip()] if head else []
                text = 'Below is a table' + (' of ' + ', '.join(cols[:-1]) + ' and ' + cols[-1] if len(cols) > 1 else '') + '.'
                bare.append('table ' + (body[:40] or '(empty)'))
            else:
                named += 1
        else:
            start, end = m.start(), m.end()
            text = note('img', m.group(0))
            named += bool(text)
            silent += not text
        out.append((start, end, text or None))
    lost = [n[0] for n in notes if not n[2]] if strict else []
    assert not lost, 'a figure note matches no table, widget or image on the page: %s' % lost
    if out:
        print('          figures: %d with a sentence of their own, %d only named%s, %d pictures passed over' % (named, len(bare), ' (worth a note: ' + '; '.join(bare) + ')' if bare else '', silent))
    return out


def listen_read(s, levels=('h1', 'h2'), tags=None, figures=None, strict=True):
    """The whole page read as written, with no script: every heading, paragraph and bullet, in page order, each one
    highlighted while it is spoken. For a Full edition, whose text is already in sentences. A table, a widget or an
    image is not read out: it gets the one passage figures_in() gives it."""
    masked = re.sub(r'<(script|style|noscript)\b.*?</\1>', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    body = masked.index('<body')
    heads = [h for h in HEAD.finditer(masked) if h.start() > body and h.group(1) in levels]
    block = BLOCK if 'h2' in levels else BLOCK_H2            # an h2 inside an h1 section is read out as a title, and can be jumped to
    tags, data, gap, spoken = {} if tags is None else tags, [], np.zeros(int(0.15 * RATE), dtype=np.float32), 0
    found_so_far, unheard = dict(STARTS), len(UNHEARD)

    figs = figures_in(masked, figures, strict)

    def said(lo, hi):
        out = [(a, say(text), None) for a, b, text in figs if lo <= a < hi and text]
        for m in block.finditer(masked, lo, hi):
            if WIDGET_PARTS.search(masked[m.start():masked.index('>', m.start())]) or any(a < m.start() < b for a, b, _ in figs):
                continue                                # a row, or anything else inside a figure, is not read out
            tag, text = m.group(1) or m.group(3), plain(m.group(2) or m.group(4) or '')
            if tag == 'tr':
                continue
            page = text if tag in ('p', 'li', 'h2', 'h3', 'h4') else None      # a block whose words can be followed in the page's own text
            text = say(unmath(text))
            if not re.search(r'[A-Za-z0-9]', text):
                continue
            out.append((m.start(), text if text.endswith(('.', '?', '!', ':')) else text + '.', page))
        return sorted(out, key=lambda p: p[0])

    for k, h in enumerate(heads):
        end = heads[k + 1].start() if k + 1 < len(heads) else masked.index('</body>')
        title = plain(h.group(2))
        before = said(body, h.start()) if k == 0 else []      # anything above the first heading is read first
        # the heading is a passage like any other: its words are highlighted while it is read (Ian, 2026-11-18), its box is not restyled
        passages = before + [(h.start(), say(title).rstrip(':.') + '.', title)] + said(h.end(), end)
        audio, seg, at = [], [], 0
        for where, text, page in passages:
            bids = [] if where is None else [tags.setdefault(where, len(tags))]
            start, sents, times, ends, beat = at, [], [], [], np.zeros(int(0.25 * RATE), dtype=np.float32)
            for par in paragraphs(takes(text)):                 # one recording per few sentences, timed sentence by sentence
                par, take, these = take_of(par, LISTEN_SPEED)
                TAKES.append((title, par, take))
                sents += these
                found = sentence_starts(take, these)
                times += [round(at / RATE + t, 2) for t in found]
                ends += [None if e is None else round(at / RATE + e, 2) for e in sentence_ends(take, found)] + [None]
                audio += [take, beat]
                at += len(take) + len(beat)
            audio.append(gap)
            at += len(gap)
            entry = [round(start / RATE, 2), bids]
            if page is not None:                                # [time, start, end] for each sentence, and the length of the text they index;
                # a fourth number where the voice goes on to another sentence in the same recording: when it stops saying this one
                entry += [[[t, c0, c1] + ([e] if e is not None and e > t else []) for t, e, (c0, c1) in zip(times, ends, page_ranges(text, page, sents))], len(page)]
            seg.append(entry)
            spoken += len(text)
        data.append(dict(encode(np.concatenate(audio)), h=k, t=title, seg=seg))
    print('          read as written: %d headings, paragraphs, bullets and figures, %s characters spoken' % (len(tags), format(spoken, ',')))
    starts_report(found_so_far)
    for sent, t, h in UNHEARD[unheard:]:
        print('            not confirmed (%s, put at %.2f s into its recording): %s' % (h, t, sent[:90]))
    return data, tags


def tag_blocks(s, tags):
    """write each narrated block's number into the page. tags: {where its opening tag starts: number}. One numbering
    serves every recording of the page, so a summary and a full read can find each other's place."""
    for start in sorted(tags, reverse=True):                 # last first, so the earlier offsets stay true
        close = s.index('>', start)
        close -= s[close - 1] == '/'                   # <img ... />: the number goes before the slash
        s = s[:close].rstrip() + ' data-ls="%d"' % tags[start] + (' ' if s[close] == '/' else '') + s[close:]
    return s


def narrate_listen(src, out, report_dir=None, read=False, levels=('h1', 'h2'), audio=None, group=None, voices=None, also_read=None, first='full'):
    """One page, one or more recordings of it ("tracks"), each a version in a voice.
    voices: Google voice names to record in, the first being what a listener hears until they choose another.
    also_read: on a scripted (summary) page, voices to add a read-as-written track in, so the bar can offer both.
    Each track is a whole recording and is billed as one. With more than one, the bar gains a button to choose.
    first: the version a listener hears until they choose, 'full' or 'summary'."""
    global VOICE
    name_of = pathlib.Path(out).name
    page = pathlib.Path(src).read_text(encoding='utf8')
    script = script_for(pathlib.Path(src).name)
    learn((page if read or also_read else '') + json.dumps(script, ensure_ascii=False))
    written = None if read else script.get('sections')
    shared = script.get('_shared')                                   # this edition plays another edition's summary
    plan = [('full' if not written else 'summary', v) for v in voices or [VOICE]] + [('full', v) for v in (also_read or []) if written]
    # the first recording is what a listener hears until they choose: the full read where there is one (Ian, 2026-11-20)
    plan.sort(key=lambda p: p[0] != first)
    tags, thin, built = {}, [], []
    for style, voice in plan:
        VOICE, mark = voice, len(TAKES)
        if style == 'summary':
            data, thin, _ = listen_scripted(page, written, summary=script.get('mode') == 'summary', group=group, tags=tags, loose=bool(shared))
        else:
            data, _ = listen_read(page, group or levels, tags=tags, figures=script.get('figures'), strict=not script.get('_figures_borrowed'))
        if len(plan) > 1:                                   # the listening report says which recording a take is from
            TAKES[mark:] = [('%s [%s, %s]' % (w, style, voice.split('-')[-1]), par, take) for w, par, take in TAKES[mark:]]
        built.append((style, voice, data))
    hosted = [0, 0]
    for n, (style, voice, data) in enumerate(built):
        if audio:
            tag = '%s-%s' % (style, voice.split('-')[-1]) if len(built) > 1 else ''
            if shared and style == 'summary':               # the other edition's own files: one recording, one address, nothing more to upload
                host_audio(data, shared + '.html', *audio, tag=tag, clean=False)
                continue
            files, size = host_audio(data, name_of, *audio, tag=tag, clean=not hosted[0])
            hosted = [hosted[0] + files, hosted[1] + size]
    if len(built) > 1:
        # the menu shows each voice by its name alone. A description beside it ("a woman's voice") was taken off at Ian's
        # ask, 2026-11-20; narration/voices.json, {"Aoede": "words to show"}, puts one back for the voices it names.
        named = HERE / 'narration' / 'voices.json'
        kind = {k: v for k, v in json.loads(named.read_text(encoding='utf8')).items() if not k.startswith('_')} if named.exists() else {}
        payload = {'tracks': [dict(style=style, styleLabel={'summary': 'Summary', 'full': 'Full read'}[style], voice=voice.split('-')[-1],
                                   note=kind.get(voice.split('-')[-1], ''), clips=data) for style, voice, data in built]}
    else:
        payload = built[0][2]
    data = built[0][2]
    extra = '<style>\n' + (HERE / 'listen.css').read_text() + '</style>\n<script>\n' + (HERE / 'listen.js').read_text() + '</script>\n'
    heads_attr = ' data-heads="%s"' % ', '.join(group or (levels if not written else ('h1', 'h2')))
    # the page's own name, whatever address it is served from: what a listener's place in it is kept under
    heads_attr += ' data-key="%s"' % html.escape(pathlib.Path(name_of).stem, quote=True)
    pathlib.Path(out).write_text(inject(tag_blocks(page, tags), 'ls-audio', payload, extra, heads_attr), encoding='utf8')
    print('listen  ', name_of, len(data), 'sections;', '; '.join('%s in %s: %d passages, %.1f min' % (st, v.split('-')[-1], sum(len(c.get('seg', [])) for c in d),
          sum(c['d'] for c in d) / 60) for st, v, d in built))
    if audio:
        print('          audio: %d files, %.1f MB, in %s; the page expects them at %s' % (hosted[0], hosted[1] / 1e6, pathlib.Path(audio[0]) / pathlib.Path(out).stem, audio[1]))
    for t in thin:
        print('          thin passage, worth a read:', t)
    listening_check(name_of, report_dir)


if __name__ == '__main__':
    rep = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
    if sys.argv[1] == 'voices':                 # which Google voices this key can use
        import voice_google
        for name, gender in voice_google.voices():
            print(name, gender.lower())
    elif sys.argv[1] == 'sample':               # one clip in the current engine and voice, to compare by ear
        clip = encode(speak(sys.argv[2]))
        pathlib.Path(sys.argv[3]).write_bytes(base64.b64decode(clip['s'].split(',', 1)[1]))
        print('wrote', sys.argv[3], '%.1f s' % clip['d'], 'engine', ENGINE, 'voice', VOICE)
        listening_check(sys.argv[3], None)
    elif sys.argv[1] == 'steps':
        narrate_steps(sys.argv[2], rep)
    else:
        lv = tuple(sys.argv[sys.argv.index('--sections') + 1].split(',')) if '--sections' in sys.argv else ('h1', 'h2')
        # --audio-dir FOLDER --audio-url ADDRESS: write the audio as files for a bucket instead of inside the page
        au = (sys.argv[sys.argv.index('--audio-dir') + 1], sys.argv[sys.argv.index('--audio-url') + 1]) if '--audio-dir' in sys.argv else None
        # for a scripted page, --sections is also what asks for one clip per heading of that level, headings spoken
        # --voices Kore,Aoede,Charon: record the page in each (the first is the default) and give the bar a voice button
        vs = ['en-US-Chirp3-HD-' + v for v in sys.argv[sys.argv.index('--voices') + 1].split(',')] if '--voices' in sys.argv else None
        # --also-read Charon: on a summary page, add a read-as-written track in that voice, so the bar offers both versions
        ar = ['en-US-Chirp3-HD-' + v for v in sys.argv[sys.argv.index('--also-read') + 1].split(',')] if '--also-read' in sys.argv else None
        narrate_listen(sys.argv[2], sys.argv[3], rep, read='--read' in sys.argv, levels=lv, audio=au, group=lv if '--sections' in sys.argv else None, voices=vs, also_read=ar,
                       first=sys.argv[sys.argv.index('--default') + 1] if '--default' in sys.argv else 'full')      # --default summary opens on the summary
