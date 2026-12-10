#!/usr/bin/env python3
"""Put a chapter's intro where the house format wants it: above the first <h1>, under the contents.

    python scripts/intro_note.py PAGE.html [OUT.html]      (OUT defaults to PAGE, in place)

Ian, 2026-11-16 and 2026-11-30: an intro paragraph is `<p id="intro-note"><i>...</i></p>`, first under
<body> after the date pill and before the first <h1>, with the one-line mover script in the head after
studyguide/sn25-v2.js (it moves the contents box above the intro, so the page reads date, contents,
intro, first heading). Notes often arrive with the intro written as an all-italic paragraph directly
*under* the first <h1> ("Recall that we left off last class..."); this moves it up.

It also repairs a page that has the intro above the <h1> as a plain or italic paragraph without the
id, and adds the mover script wherever an intro-note lacks it. The wording is never changed (asserted).
check_file.py fails a page this would change.
"""
import re
import sys

MOVER = ("<script>document.addEventListener('DOMContentLoaded', function () { var b = document.getElementById("
         "'intro-note'), t = document.querySelector('details.toc-box'); if (b && t) b.parentNode.insertBefore(t, b); });</script>")
SG = re.compile(r'(<script\b[^>]*studyguide/sn25-v\d+\.js[^>]*></script>)')
ITALIC_P = re.compile(r'<p>\s*<(em|i)>(?P<text>(?:(?!</?(?:em|i)>).)*?)</\1>\s*</p>', re.S)


def words(html):
    body = html[html.index("<body"):]
    body = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", " ", body, flags=re.S)
    return re.sub(r"<[^>]+>", " ", body).split()


def intro_under_h1(t):
    """The all-italic paragraph standing directly after the first <h1>, if there is one."""
    h1 = re.search(r"<h1\b[^>]*>.*?</h1>\s*", t, re.S)
    if not h1:
        return None, None
    m = ITALIC_P.match(t, h1.end())
    return h1, m


def fix(t):
    s = t
    h1, m = intro_under_h1(t)
    if m:
        note = '<p id="intro-note"><i>%s</i></p>\n\n' % m.group("text").strip()
        t = t[:m.start()] + t[m.end():]                       # out from under the heading
        t = t[:h1.start()] + note + t[h1.start():]            # in above it (after any date pill)
    else:
        # an intro already above the first <h1> but not marked as one
        body = t.index("<body")
        first = re.search(r"<h1\b", t[body:])
        if first:
            above = t[body:body + first.start()]
            for p in re.finditer(r'<p>(.*?)</p>', above, re.S):
                inner = p.group(1).strip()
                im = re.fullmatch(r'<(em|i)>(.*)</\1>', inner, re.S)
                new = '<p id="intro-note"><i>%s</i></p>' % (im.group(2) if im else inner)
                t = t[:body + p.start()] + new + t[body + p.end():]
                break
    if 'id="intro-note"' in t and not re.search(r"getElementById\(\s*['\"]intro-note['\"]", t):
        assert SG.search(t), "the intro-note needs studyguide/sn25-v2.js in the head"
        t = SG.sub(lambda g: g.group(1) + "\n    " + MOVER, t, count=1)
    assert sorted(words(t)) == sorted(words(s)), "the wording changed"   # same words; the intro moved
    return t


def main(src, out=None):
    t = open(src, encoding="utf-8").read()
    new = fix(t)
    open(out or src, "w", encoding="utf-8").write(new)
    print(("moved the intro above the first <h1>" if new != t else "nothing to move") + ": " + (out or src))


if __name__ == "__main__":
    main(*sys.argv[1:3])
