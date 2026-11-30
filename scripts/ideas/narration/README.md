# Narration scripts

One JSON file per page, named after the page. The voice speaks the script, not the page.

```json
{
  "steps":    { "<widget title>": ["what to say on step 1", "step 2", "..."] },
  "sections": { "<h1 or h2 text>": [["<words found in the block this passage is about>", "what to say"], ["", "a passage about no one block"]] },
  "figures":  [["<words that identify a table, widget or image>", "Below is a ... of ... . The point it makes."]],
  "keypoints": { "<h1 or h2 text>": [["<words found in the block>", "the one thing to leave this section with"]] },
  "steps_from": "<another page's file name, no .json>"
}
```

`steps` narrates a step-by-step widget (the Play button and the recorded video). `sections` narrates a whole
page (the Listen bar): one list per heading, in reading order, one passage per bullet or paragraph.
The first string of a passage is copied from the page; the builder finds the first `li`, `tr`, `p`, `h3` or `h4`
in that section containing it, and the Listen bar highlights and scrolls to that block while the passage plays.
For a table row use the first cell followed by ` |` (`"Brand manager |"`). `steps_from` reuses another edition's
step scripts when the same widget appears on both.

Hard words are looked up before recording and the voice is told how to say them (`../pronounce.py`).
`pronounce.json` is the list entered by hand: names and terms no dictionary has, and anything said wrong, as
`"word": {"ipa": "...", "from": "where it came from"}`. `learned.json` is written by the builder: what it looked
up on Wiktionary, so each word is asked for once. Both apply to every chapter.

`figures` is for a page that is read as written (`--read`, or the full-read track beside a summary). **A table, a
widget or an image is never read out part by part** (Ian's boss, 2026-11-30): it gets one short passage that says
what it is a figure of and the point it makes, "Below is a graph of reproductive isolation against genetic
divergence. Pairs that have diverged a great deal are nearly all strongly isolated ...". Notes are matched in page
order: a table by words from its text (`"Month | Expected Demand"`), an image by part of its file name, a widget by
`@tpw`, `@pmw`, `@sdg` or `@pertw`. Look at the figure before writing its note, and take every number in it from
the page. An empty note (`["archaeopteryx-illustration", ""]`) declares a picture that is not narrated, which is
right for an illustration the next sentence describes anyway. Without a note, a table or a widget is only named
("Below is a table of Month, Demand and Days.") and the build lists it as worth a note; an image is passed over.

`keypoints` is the few-minute version (2026-11-30), built beside the summary when the script has it: the same
shape as `sections`, but only what a student must leave with. Definitions, the one result of each worked example,
and every exam tip; no examples told at length. A heading it does not name is not spoken. Aim for 350 to 500 words,
which is about three minutes. It was added after the question "what is the point of a 15-minute listen when they
can listen to the lecture": whether it stays beside the summary or replaces it is Ian's boss's call.

`"mode": "summary"` declares a condensed narration for a Full edition: a block may go unspoken and not every
number is said, but what is said must still be on the page. Built with `--sections h1`, a scripted page gets one
clip per `<h1>` and each heading is spoken as the listener reaches it. A summary is the preferred style (2026-11-20):
about a third of the length and the characters of reading the page as written (`--read`).

## How to write one (this is the prompt for Claude each semester)

Write for the ear, as a tutor talking one student through the page.

* **Do not read the page, and do not chop it up.** Say what the bullet means in connected sentences. Each passage is
  recorded as one continuous take, so a run of two-word sentences sounds choppy; a line break starts a new take
  after a short beat (use one inside any passage longer than about 60 words).
* **Keep it shorter than reading.** The build stops if a script is more than 120% of the words of the text it
  speaks for. No warm-up ("Here is a worked example"), no restating. A Concise chapter should come to 7 to 9 minutes.
* **Do not narrate the Glossary.** Give it an empty list (`"Glossary": []`): every term is already defined where
  it comes up. Key Takeaways is a recap: group several bullets under one passage by giving a list of anchors,
  `[["first bullet", "second bullet"], "one passage for both"]`.
* **Leave nothing else out.** Every bullet and paragraph gets a passage, in page order, and every number in it is
  spoken. The build stops otherwise.
* **Sum a table up; do not read it.** One passage, anchored to its header row, saying what the table sets out and
  the point to take from it. Its rows need no passages of their own, and a listener should never hear a run of
  cells. (Until 2026-11-30 this guide asked for every column to be named and every row spoken; that was reversed.)
* **Sum a widget up the same way.** Anchor one passage to the widget itself with `@pertw`, `@tpw`, `@pmw` or
  `@sdg`: what it is a figure of, and its main idea. Not its rows, columns, nodes or axes one by one.
* **Every number comes from that step or section of the page**, written as digits (`105,152 dollars`, `1.5 percent`).
  Spell out counts of things (`three paths`).
* **Never mention a source** (the transcript, the lecture, the slides, the recording, the board, the file).
* Do not put "too", "to" or "for" straight after a number ("at 0 too" is heard as "zero two"): say "as well" or "also".
* Write money as `40 dollars`, percentages as `10 percent`. `ROI`, `CMO`, `MRP` are spelled out by the voice;
  `PERT` is read as a word. A capital `A` used as a name (Activity A) is handled by the builder.

## Checking a recording without listening to all of it

`narrate.py ... --report DIR` transcribes every recorded paragraph with speech recognition (`hear.py`) and compares
it with the script. It writes `<page>.listening-check.txt`, listing each paragraph where a number or a content word
was heard differently, and `<page>.listen-to-these.mp3`, which is only those paragraphs. Review is: read the script
(the build has already checked its numbers and its coverage), then play that one clip.
