# Text sources and collation

Our text (`data/provisions.json`) is from one community repository
(JesseKPhillips/USA-Constitution). This page tells how the text is compared with other copies.

## Run

    python3 -I tools/collate.py                          # reads data/witnesses/*.json
    python3 -I tools/collate.py --src <src-usc>   # parses the raw checkouts again first
    python3 -I tools/official.py                         # official list of changed text against the map

No tool changes `data/provisions.json` or `data/supersession.json`.

## Witnesses

Each witness is a git checkout (github.com). The parsed text, the source URL and the commit are in
`data/witnesses/<name>.json`. The tools read the files as data. They run no code from a witness.

| Name | Family | Has | Source |
|---|---|---|---|
| `gpo_hman117` | gpo | all 53 | usgpo/house-manual, Constitution in the House Manual of the 117th Congress. Official GPO XML. |
| `cadojo` | congress-senate | all 53 | cadojo/constitution. README: copied from constitution.congress.gov. |
| `publicdocs` | congress-senate | 52 | publicdocs/usconstitution. File header: plain text from senate.gov. |
| `koubenecn` | congress-senate | 26 (1787 text) | koubenecn/theconstitution. No source given. Modern spelling. |
| `m1mollykay` | archives.gov | 25 (1787 text) | m1mollykay/usa-constitution. HTML copy of the National Archives transcript. |
| `gutenberg5` | gutenberg | 26 (1787 text) | GITenberg, Project Gutenberg EBook #5. |
| `hsurden`, `sartaj`, `markbiek`, `digitallawyer` | usconstitution.net | 51 to 53 | Four copies with numbered sections. `markbiek` names usconstitution.net as its source. |

A family is a group of copies with one upstream source. A family has one vote. The families come from
the source that each copy gives and from the agreement table that the tool prints
(`cadojo`/`publicdocs` 98% the same, `markbiek`/`digitallawyer` 100%, `hsurden` 92% with them).
Our copy is one more family (`jkp`).

The National Archives pages are not a witness, because the shell cannot download them. WebFetch gives
the answer of a model, not the bytes of the page. The answers are in
`data/witnesses/official_checks.json` and are used only as a tie-breaker.

## Method

1. Normalization. The full list is in `data/collation.json`, field `normalized`: white space, quote
   marks, dash forms, headings and section labels, markdown and HTML marks, and the annotation marks of
   the GPO print.
2. Tokens. A word is a token (an inner hyphen or apostrophe stays in the word). Each punctuation mark
   is a token.
3. Alignment. `difflib.SequenceMatcher` aligns each witness with our copy for each provision. A word
   that all witnesses have is an anchor. An anchor with another form is a one-word variant. The tokens
   between two anchors are a variant region.
4. Kind. `capitalization`, `punctuation`, `spacing` (hyphen or space between the same letters),
   `spelling`, `word`, and `dash-spacing` (spaces around a dash).
5. Vote. All copies vote, one vote for each family. `majority` is the reading with more than half of
   the votes, or null.
6. Patch (`data/text_patch.json`). A replacement is proposed only if:
   - 2 or more families (not our family) have the majority reading, and
   - all literal witnesses have the majority reading. A literal witness keeps 90% or more of the
     18th-century forms of our copy (`chuse`, `defence`, `Labour`, `Behaviour`, `encreased`, `controul`).
     Thus a modernized copy cannot outvote the engrossed text.
   - An official page that has our reading stops a patch. An official page that has the other reading
     permits a patch that the vote alone does not permit (confidence `medium`).
7. Self-test. Each `old` is in its provision one time. The patches do not overlap. The tool applies the
   patch in memory, collates again, and tests the supersession map and the rule quotations.

## Official list of changed text

`data/official_changes.json` has the passages that three official prints mark as changed by an
amendment: the National Archives transcript (hyperlinks, brackets, notes), the GPO House Manual
(brackets and annotations, read from the XML) and the Senate page (italic text).
`tools/official.py` finds each passage in our text with the span rule of `tools/check.py` and compares
the list with `data/supersession.json`.

## Limits

- No witness is an image of the parchment. All copies are transcriptions by persons.
- The National Archives and Senate data are answers of a model that read the page. An answer can be
  wrong. The Senate extents have `"confirmed": false`.
- Only one witness (`m1mollykay`) has the note on interlined words in the attestation.
- For the amendments there are three families only (gpo, congress-senate, usconstitution.net).
- Paragraph breaks, section labels and signatures are not compared.
- Families are a decision of a person. Another grouping changes some votes.
- The official prints do not agree on capital letters and punctuation in some places (for example
  `yeas`/`Yeas`, `Independance`/`Independence`). The tool lists these places. It does not decide them.
