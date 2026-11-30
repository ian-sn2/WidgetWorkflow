# Narration scripts

One JSON file per page, named after the page. The voice speaks the script, not the page.

```json
{
  "steps":    { "<widget title>": ["what to say on step 1", "step 2", "..."] },
  "sections": { "<h1 or h2 text>": [["<words found in the block this passage is about>", "what to say"], ["", "a passage about no one block"]] },
  "figures":  [["<words that identify a table, widget or image>", "Below is a ... of ... . The point it makes."]],
  "steps_from": "<another page's file name, no .json>",
  "summary_from": "<the Full edition's file name, no .json>"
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

A chapter's own hand-built figure is declared the same way. `["@cg", "Below is ..."]` makes every
`<div class="cg">` on the page one figure, summed up by that note and never read line by line; two diagrams of one
class take two notes, in page order (the GEB3373 CAGE chapter has a sorting exercise in `cg` and two drawn diagrams
in `sf-fig`). Without the note the builder does not know the div is a figure and reads the text inside it.

`summary_from` gives a Balanced or Concise edition the Full's summary (Ian, 2026-11-30: "the summary mode can be
the same for all of them"): the whole script is `{"summary_from": "<the Full's script>"}`. The edition's page then
carries its own full read and the Full's summary recording, which is recorded once and stored once. The headings
must match the Full's; a Concise's extra Glossary and Key Takeaways are simply not in the summary. A passage whose
anchor words are not on that edition's page is tied to its heading instead of a paragraph, so the highlight follows
by section there. The Full's `figures` notes are borrowed too, where the same table is on the page; an edition with
tables of its own (most Concise editions) lists its own `figures` beside `summary_from`. On a Concise the summary
can run longer than the page's own full read, since it was written from the Full.

`"mode": "summary"` declares a condensed narration for a Full edition: a block may go unspoken and not every
number is said, but what is said must still be on the page. Built with `--sections h1`, a scripted page gets one
clip per `<h1>` and each heading is spoken as the listener reaches it. A summary is the preferred style (2026-11-20):
about a third of the length and the characters of reading the page as written (`--read`).

## How to write one (this is the prompt for Claude each semester)

Write for the ear, as a tutor talking one student through the page.

* **Do not read the page, and do not chop it up.** Say what the bullet means in connected sentences. Each passage is
  recorded as one continuous take, so a run of two-word sentences sounds choppy; a line break starts a new take
  after a short beat (use one inside any passage longer than about 60 words).
* **Do not ask a question and answer it with a fragment.** "So which number do we use? The bigger one." came out
  of the voice sounding "almost sarcastic or snarky" (Ian, 2026-11-30). Say it as a statement that flows: "D has to
  wait for the slower of the two, so it starts at 3." Do not set a number off between commas either ("the bigger
  number, 3, because"): he heard that as robotic. A real question followed by a full sentence is fine,
  and the builder asks the voice for a short pause after it.
* **Ask for a pause with `[pause]`** between two sentences: "...until both of them are done. [pause] A finishes at
  2." The passage is still recorded in one take: the builder passes the voice its own pause tag, then keeps the
  pause between 0.45 and 0.62 seconds (`PAUSE` in `narrate.py`; a longer one was "too long"). Do not use a line
  break for this: a line break starts a new take, and the voice begins it at a slower pace ("why did it get slower
  after the pause?", Ian, 2026-11-30).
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
