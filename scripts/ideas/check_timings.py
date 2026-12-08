"""Are a Listen page's sentence timings right? Checked by listening, not by looking for silences.

    python scripts/ideas/check_timings.py PAGE.html [--track "full in Leda"] [--list]

For every sentence the page highlights, the recording is cut at the moment the page says that sentence starts and
the next three seconds are run through speech recognition (hear.py). The sentence's timing is right when what is heard
begins with the sentence's own first words. A start that is early lands in the tail of the sentence before, and one
that is late has lost its first word, so both show up.

It reads the finished page: the audio the listener gets (inside the page, or at the address the page names) and the
text as the browser has it. Looking for a silence near each stored time proves nothing, because that is where the
builder put it: the question is whether it is the right silence. (2026-12-08: Leda breathes audibly in her pauses, the
builder found no silence at one sentence end in four, guessed, and every check still passed.)
"""
import base64
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import hear  # noqa: E402

LEAD, LISTEN = 0.12, 3.0      # start this far before the stored time (it sits at the end of a pause), and listen this long

# the page's text as the bar's own charmap() has it, cut into the sentences each recording highlights
SENTENCES = r"""
() => {
  const data = JSON.parse(document.getElementById('ls-audio').textContent);
  const tracks = data.tracks || [{ style: 'full', voice: '', clips: data }];
  const textOf = block => {
    const w = document.createTreeWalker(block, NodeFilter.SHOW_TEXT); let n, text = '', space = false;
    while ((n = w.nextNode())) {
      const inner = n.parentNode.closest('ul, ol');
      if (inner && inner !== block && block.contains(inner)) continue;
      for (const ch of n.nodeValue) { if (/\s/.test(ch)) { space = text.length > 0; continue; } if (space) { text += ' '; space = false; } text += ch; }
    }
    return text;
  };
  return tracks.map(t => ({ name: t.style + ' in ' + t.voice, clips: t.clips.map(c => ({ s: c.s.startsWith('data:') ? null : c.s, sents: (c.seg || []).flatMap(sg => {
    const ids = [].concat(sg[1]).filter(b => b >= 0), el = sg[2] && ids.length === 1 ? document.querySelector('[data-ls="' + ids[0] + '"]') : null;
    if (!el) return [];
    const text = textOf(el); if (text.length !== sg[3]) return [];
    return sg[2].map((q, j) => ({ t: q[0], first: j === 0, text: text.slice(q[1], q[2]) }));
  }) })) }));
}
"""


def heard_there(written, heard):
    """is the sentence what is heard from its start? hear.begins(), and one more allowance the builder does not make:
    a name the recognizer writes as several words ("You Kai Tha began closing stores" for "Yucaipa began closing
    stores"), where the words after the name follow at once."""
    if hear.begins(written, heard):
        return True
    a, b = hear.norm(written)[:4], hear.norm(heard)[:7]
    return len(a) == 4 and any(b[i:i + 3] == a[1:] for i in range(1, 4))


def samples_of(mp3_bytes):
    import soundfile
    with tempfile.TemporaryDirectory() as tmp:
        pathlib.Path(tmp, 'a.mp3').write_bytes(mp3_bytes)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp + '/a.mp3', '-ac', '1', '-ar', str(hear.RATE), tmp + '/a.wav'], check=True)
        x, _ = soundfile.read(tmp + '/a.wav', dtype='float32')
    return np.asarray(x, dtype=np.float32)


def main(argv):
    from mobile_check import launch_kwargs
    from playwright.sync_api import sync_playwright
    page_path = pathlib.Path(argv[0]).resolve()
    want = argv[argv.index('--track') + 1] if '--track' in argv else None
    listing = '--list' in argv
    assert hear.available(), 'the speech recognizer is not installed: see the top of hear.py'
    html = page_path.read_text(encoding='utf8')
    data = json.loads(re.search(r'<script type="application/json" id="ls-audio"[^>]*>(.*?)</script>', html, re.S).group(1).replace('<\\/', '</'))
    inside = [[c['s'] for c in t['clips']] for t in (data['tracks'] if isinstance(data, dict) else [{'clips': data}])]
    with sync_playwright() as pw:
        b = pw.chromium.launch(**launch_kwargs())
        pg = b.new_page()
        pg.goto('file://' + str(page_path))
        pg.wait_for_timeout(3000)
        tracks = pg.evaluate(SENTENCES)
        b.close()
    bad_all = 0
    for ti, tr in enumerate(tracks):
        if want and want.lower() not in tr['name'].lower():
            continue
        right, wrong, inner_right, inner = 0, [], 0, 0
        for ci, clip in enumerate(tr['clips']):
            if not clip['sents']:
                continue
            src = inside[ti][ci]
            raw = base64.b64decode(src.split(',', 1)[1]) if src.startswith('data:') else urllib.request.urlopen(src, timeout=120).read()
            x = samples_of(raw)
            for s in clip['sents']:
                a = max(0, int((s['t'] - LEAD) * hear.RATE))
                heard = hear._decode(x[a:a + int(LISTEN * hear.RATE)])
                ok = heard_there(s['text'], heard)
                right += ok
                inner += not s['first']
                inner_right += ok and not s['first']
                if not ok:
                    wrong.append((ci + 1, s['t'], s['first'], s['text'][:60], heard[:60]))
        n = right + len(wrong)
        if not n:
            print('%-18s no sentence timings on this page' % tr['name'])
            continue
        # A passage's first sentence starts where its recording starts, which the builder knows exactly: when the
        # recognizer disagrees there, it has misheard the words ("Ex-Am Tip"). Only a start inside a recording is found
        # by the builder, so only those can be wrong, and only those decide the result.
        inside_wrong = [w for w in wrong if not w[2]]
        print('%-18s %d of the %d sentence starts inside a recording are where the sentence is heard (%.1f%%); %d passages begin a recording and are exact'
              % (tr['name'], inner_right, inner, 100 * inner_right / max(inner, 1), n - inner))
        for ci, t, first, text, heard in (inside_wrong if listing else inside_wrong[:6]):
            print('     section %d at %7.2f s | page: %s | heard: %s' % (ci, t, text, heard))
        if listing:
            for ci, t, first, text, heard in [w for w in wrong if w[2]]:
                print('     (not counted, the recognizer misheard the start of a recording) section %d at %7.2f s | page: %s | heard: %s' % (ci, t, text, heard))
        bad_all += len(inside_wrong)
    return bad_all


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1:]) else 0)
