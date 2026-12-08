# The highlight at 2x, 2026-12-08

Ian: "when I put it on 2x speed the highlighted part does not follow along accurately, especially if i return it to
1x speed later".

Speed was not the cause. Two things were wrong, and both are fixed in the three GEB3373 pages in
`ideas/2026-11-30/bucket-version/`. The audio did not change, so the bucket needs nothing new.

1. **One sentence in six was timed wrong in Leda's recording, at every speed.** The builder found each sentence's
   start by the longest pause near where the letters said it should be. Leda breathes in her pauses, the breath was
   loud enough to hide the real pause, and the highlight went to a comma a clause early or late. The builder now plays
   each candidate pause to the speech recognizer and keeps the one where the sentence's own first words are heard.

   | Full edition, sentence starts found inside a recording | before | now |
   |---|---|---|
   | Leda | 137 of 162 right | 162 of 162 |
   | Kore | 157 of 162 right | 162 of 162 |

   Checked on the finished pages with `python scripts/ideas/check_timings.py PAGE.html`, which cuts the audio at every
   stored start and listens.
   The Balanced edition is 151 of 151 in both voices and the Concise 45 of 45.

2. **At 2x the paragraph highlight changed late.** The bar moved it when the browser reported the time, about four
   times a second whatever the speed, so at 2x the last paragraph stayed lit for up to 0.42 s of speech. It is now set
   on every screen frame: within 0.07 s of speech at 2x, in a test that samples every frame at 1x, 2x, back at 1x,
   1.5x, 1.75x and 0.85x.

Also: a sentence now starts when its first word does, not at the breath before it (up to 0.4 s earlier), and the word
marker runs to where the voice stops rather than a quarter second before the next sentence. The pauses are about 0.6 s,
so the marker had been trailing the voice by about a third of a second at each sentence end.

In Chromium the audio clock stays on the sound: within 0.05 s after eight minutes of speech at 2x and after returning
to 1x. That is not tested in Safari or on an iPhone, which this container cannot run.

Not rebuilt: the earlier demo pages (`ideas/2026-11-16` to `2026-11-20`), which keep the old bar and timings.

Found on the way, not changed: the Balanced edition's source page has a script error that stops its sorting activity.
Line 166 of the source, `'The value of that country's currency against the euro keeps falling'`: the apostrophe in
"country's" ends the text early.
