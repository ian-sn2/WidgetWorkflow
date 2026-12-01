# A prose chapter in Leda and Kore, with one summary for all three editions, 2026-11-30

The chapter is GEB3373 "CAGE and AAA Frameworks, Part 3", chosen from the 11.30.26 reference set because ECO and
statistics chapters are mostly numbers and data tables. It is prose and case studies with nine tables, an
interactive sorting exercise, two drawn diagrams, exam tips and Japanese terms, and few numbers.

Each edition's page carries four recordings, chosen from the reader button on the bar:

| Edition | Full read, Leda | Full read, Kore | Summary, Leda | Summary, Kore |
|---|---|---|---|---|
| Full | 44 min | 42 min | 14 min | 14 min |
| Balanced | 40 min | 38 min | 14 min | 14 min |
| Concise | 20 min | 19 min | 14 min | 14 min |

The page opens on the full read in Leda. The summary is one script, written from the Full
(`scripts/ideas/narration/GEB3373-263-Exam3-CAGEandAAAFrameworks-Part3-Full.json`), and all three editions play
the same recording of it. On the Concise it is therefore not much shorter than reading the page.

No table, diagram or exercise is read out: each gets one passage saying what it is and its main idea.

| Folder | What it is |
|---|---|
| `bucket-version/` | The three pages with the audio taken out (about 100 KB each). They play once the `listen-audio` folder built beside them (not committed, 40 files) has been dragged onto the top level of the `sntext2speech` bucket. |
| `embedded/` | The same three pages with the audio inside (22 to 37 MB each). Not committed. |
| `narration-check/` | The automatic listener's report for each edition, a clip of only the passages it doubts, and a clip of each looked-up hard word. From the build before the last fixes (the Concise's shorthand, three re-recorded takes). |
| `chapter-samples/` | One-minute samples cut from the Full page's own audio, in Leda. |
| `question-samples/` | The clips Ian chose the wording, speed and pause from. Clip 5's wording, 1.1 speed, and the voice's own short pause (clips 13 and 14) are what the builder now does. |

Rebuild (records only what is not already kept in `~/.cache/narrate`):

```bash
NARRATE_ENGINE=google python scripts/ideas/narrate.py listen <edition>.html ideas/2026-11-30/bucket-version/<edition>.html --sections h1 --voices Leda,Kore --also-read Leda,Kore --audio-dir ideas/2026-11-30/bucket-version/listen-audio --audio-url https://storage.googleapis.com/sntext2speech/listen-audio
```

Names entered by hand and still to be confirmed by ear: Ghemawat, Pankaj, minshuku, minpaku, Wahaha, Baltika,
Danone, Hakuba, Wagaya, Hofstede.
