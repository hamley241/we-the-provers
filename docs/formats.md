# Formats: the test suite, bills, lint and the expected outcomes

This document is the specification for an engine that applies amendment bills to the US
Constitution, asks the test suite, and runs lint. Two engines follow it now:

- `tools/bills.py` (Python). It writes `data/expected.json`.
- `tools/expected_check.mjs` (Node, no packages). It was written from this document and gives
  the same `data/expected.json` (6 bills and 70 variants, compared by value).

A new engine (for example, for the site) is correct if it gives the same outcomes as
`data/expected.json`.

General rules:

- All files are UTF-8 JSON.
- A day is an integer `yyyymmdd` (for example `20270101`).
- All positions and lengths are in UTF-8 bytes, not characters. Two provisions have a
  character that is not ASCII (`—` in `a1_s8` and `a3_s2`). In JavaScript, use `Buffer` or
  `Uint8Array` (`TextEncoder`) for the text, not string indexes.
- A provision name is `preamble`, `a1_s1` .. `a4_s4`, `a5`, `a6`, `a7`, `attestation`,
  `am1` .. `am27`. A bill can create a new name (the bills here use `am28`).
- "Words are in a text" always means: the bytes of the words are a part of the bytes of the
  text, with the same letter case, spaces and punctuation.

## 1. The operative text

The engine needs the operative text of each provision on a day. `tools/check.py` is the
reference (`build`, `run_edits`). The procedure:

1. Read `data/provisions.json`. For each item of `provisions`, in order: the history of
   `name` starts with `create` on `day` with the bytes of `text`.
2. Read `data/supersession.json`. Give each item of `entries` the day of its amendment
   (`by` = N has the `day` of provision `amN`). Sort the entries by that day (a stable sort:
   entries with the same day keep their order in the file). For each entry, with `t` = the
   current text of provision `in`:
   - `kind` = `repeal`: add `omit` on that day. The provision has no text after it.
   - `kind` = `strike` or `modified`: `i` = the position of `from` in `t` (it is in `t` one
     time). `j` = the position of the first `through` at or after `i`, plus the length of
     `through`. For `modified`, do nothing more. For `strike`, add an edit that removes the
     bytes `i` to `j` on that day, and remove them from the current text.
3. The operative text of a provision on day `d`: apply, in order, the edits with `day <= d`.
   With no edit, or after an `omit`, the provision is **not in force** (it has no text).

A **state** is a map from each provision name to its text (bytes) or to "no text". The
order of the names is the order of `data/provisions.json`. Names that a bill creates come
after them, in the order of creation.

Check: `data/expected.json`, field `constitution`, has the sha256 of each operative text on
the day `today`.

## 2. `data/charter.json`: the test suite

    {
     "format": 1,
     "today": 20260501,
     "tests": [
      {"name": "two_term_limit", "group": "limits",
       "doc": "No person is elected President more than twice (22nd Amendment).",
       "expr": {"speaks": ["am22", "No person shall be elected to the office of the President more than twice"]}}
     ]
    }

- `today`: the day for the text without a bill. It is `20260501` because that is `edition`
  in `Leanvidhan/Kernel/History.lean`, and the Lean `now` is that constant. The text has not
  changed since 19920507, so each later day gives the same answers.
- `name`: `^[a-z][a-z0-9_]*$`, used one time. It is also the name of a Lean theorem.
- `group`: one of `rights`, `structure`, `elections`, `limits`, `article_v`, `federalism`,
  `superseded`. Only for display.
- `doc`: one sentence that a person sees when the test falls.
- `expr`: an expression. An expression is an object with exactly one key:

| Expression | Value on a state |
|---|---|
| `{"speaks": [prov, words]}` | true if `prov` has text and `words` are in the text. False if `prov` has no text or is not in the state. |
| `{"exists": prov}` | true if `prov` has text. |
| `{"not": expr}` | not |
| `{"and": [expr, ...]}` | all are true |
| `{"or": [expr, ...]}` | one or more are true |

The Lean form (written by `tools/gen_bills.py`): `speaks` is `prov.speaks now law!"words"`,
`exists` is `(prov.on now).isSome`, `not` is `!(...)`, `and` is `&&`, `or` is `||`.

Each test is true on the state of `today`. A test is evaluated again on the state that a
bill gives. A test that is then false "falls" (would no longer hold). That is information
about the bill. It is not an error.

`tools/bills.py` also checks: each quotation that is not below a `not` is in the operative
text today; each quotation below a `not` is in the text as ratified (so that a spelling
error cannot make a negative test true).

There are 60 tests: rights 24, structure 15, elections 5, limits 3, article_v 4,
federalism 3, superseded 6.

## 3. `data/bills/<name>.json`: a bill

    {
     "name": "DCVotingRights",
     "order": 4,
     "kind": "historical",
     "title": "District of Columbia Voting Rights Amendment (proposed by Congress, 1978)",
     "day": 20270101,
     "proposed": 19780822,
     "status": "Proposed by the 95th Congress on 22 August 1978 (H.J.Res. 554). Not ratified ...",
     "source": ["https://www.govinfo.gov/content/pkg/CDOC-108hdoc95/html/CDOC-108hdoc95.htm", "..."],
     "confirmed": true,
     "note": "...",
     "clauses": [
      {"sec": "1-4", "create": "am28", "id": "Proposed article (...)", "title": "...", "text": "Section 1. ...\nSection 2. ...\n"},
      {"sec": "3", "repeal": "am23", "why": "Section 3 of the proposal: ..."}
     ]
    }

Fields that the engine uses: `day` and `clauses`. All other fields are for people:

- `name`: a Lean identifier that starts with a capital letter. The file is `<name>.json`.
- `order`: the position in lists.
- `kind`: `historical` (Congress proposed this text) or `hypothetical` (made only to show
  the tools; the title starts with `HYPOTHETICAL`).
- `day`: the day that the bill is taken to come into force. It is `now` for the tests inside
  the bill. The bills here use `20270101`. This is not a real day. A historical proposal is
  applied to the text of today, not to the text of its year.
- `proposed`: the day Congress proposed it (historical bills only).
- `source`: URLs. `confirmed`: true if the text was compared word for word with a source.
- `status`, `note`: neutral description.

### Clauses

A clause is an object with a string `sec` (the section of the proposal that the clause
comes from; it can be `""`) and exactly one of the keys `create`, `strike`, `repeal`.

| Clause | Effect | Lean (`Leanvidhan/Lang/Bill.lean`) |
|---|---|---|
| `{"sec", "create": name, "id", "title", "text"}` | A new provision `name` with the bytes of `text`. `name` matches `^[a-z][a-z0-9_]*$`. `text` is not empty; each paragraph ends with `\n`. `id` is the name for display. | `clause "sec" create name "title" "text"` |
| `{"sec", "in": prov, "strike": words}` | Removes `words` from provision `prov`. The words must be in the text exactly one time. | `clause "sec" in prov strike "words"` |
| `{"sec", "in": prov, "within": w, "strike": words}` | The same for words that are in the text more than one time: the first place at or after the start of `w`. `w` must be in the text exactly one time. | `clause "sec" in prov within "w" strike "words"` |
| `{"sec", "repeal": prov}` | The provision has no text after this clause. | `clause "sec" strike prov` |

`why` is an optional string on `strike` and `repeal` (for people).

A US amendment does not edit the old text. Thus a `strike` clause is a statement by the
person who writes the bill: "the new article supersedes these exact words". For a real
proposal this is an interpretation, unless the proposal itself says it (as a repeal does).

### How a bill is applied

1. If `day` is not an integer: refused, kind `format`.
2. If `day` is less than the day of the last edit of the Constitution (now 19920507):
   refused, kind `day`.
3. If `clauses` is not a list with one or more items: refused, kind `format`.
4. Start with the state on `day`. `changed` is an empty list. Apply the clauses in order.
   Each clause sees the text as the clauses before it left it. The first clause that does
   not fit stops the bill: the bill is refused, and nothing is reported but that error.
5. For one clause (`k` = its index from 0):
   - not an object, or `sec` is not a string: `format`.
   - not exactly one of `create`, `strike`, `repeal`: `format`.
   - `create`: wrong name or a missing/empty string field: `format`. The name is a key of
     the state (also if that provision has no text, such as `am18`, and also if an earlier
     clause created or repealed it): `exists`. If not, set the text.
   - `strike` / `repeal`: `in`/`repeal`, `strike`, `within` not strings: `format`. The
     provision is not in the state or has no text: `no-provision`.
   - `repeal`: set the provision to "no text".
   - `strike`: see "Words" below for `occurrences` and `nearest`.
     - If there is `within`: `ws = occurrences(t, within, 0)`. No item: `within-no-words`
       (with `nearest(t, within)`). More than one: `within-ambiguous` (`count` = number).
       Else `lo = ws[0]`. Without `within`, `lo = 0`.
     - `xs = occurrences(t, words, lo)`. No item: `no-words` (with `nearest(t, words)`;
       `nearest` always searches the full text). More than one item and no `within`:
       `ambiguous` (`count` = number).
     - Remove the bytes `xs[0]` to `xs[0] + length(words)`.
   - Put the provision name at the end of `changed` if it is not in it.

### Words

    occurrences(t, q, lo): each byte position i >= lo where q starts in t. Positions can
        overlap ("aa" is in "aaaa" at 0, 1, 2). If q is empty, there are no positions.

    nearest(t, q): for each position i of t, k(i) = the number of bytes for which t from i
        and q from 0 are the same. Take the largest k; if two positions have the same k,
        the first. (If no byte is the same, k = 0 and i = 0.) The result is the bytes of t
        from i to min(length(t), i + k + 50), decoded as UTF-8. If these bytes are not valid
        UTF-8 (the cut is inside a character), the result is the empty string.

These are the functions `occurrences`, `nearest` and `bytesBetween` of `Bill.lean`.

### Errors

A refused bill has one error object:

    {"kind": "no-words", "clause": 1, "sec": "x", "prov": "a5", "count": 0,
     "nearest": "three fourths of the several States, or by Conventions in",
     "message": "clause x: provision a5 has no such words. Nearest: “three fourths of the several States, or by Conventions in”"}

`clause` is the index from 0, `sec` the `sec` string, `prov` the provision, `count` the
number of places, `nearest` the string from `nearest`. A field that does not apply is `null`.
The quotation marks in a message are `“` (U+201C) and `”` (U+201D).

| kind | clause, sec | prov | count | nearest | message |
|---|---|---|---|---|---|
| `format` (no day) | null | null | null | null | ``the bill has no day (a number yyyymmdd)`` |
| `day` | null | null | null | null | ``the bill's day {day} is before the last edit of the Constitution ({last})`` |
| `format` (no clauses) | null | null | null | null | ``the bill has no clauses`` |
| `format` (clause is not an object, or no `sec`) | k, null | null | null | null | ``clause number {k+1}: a clause is an object with a string `sec` `` |
| `format` (operations) | k, sec | null | null | null | ``clause {sec}: a clause has exactly one of `create`, `strike`, `repeal` `` |
| `format` (create fields) | k, sec | null | null | null | ``clause {sec}: `create` needs a name (a-z, 0-9, _) and the strings `id`, `title`, `text` `` |
| `format` (strings) | k, sec | null | null | null | ``clause {sec}: `in`, `strike`, `within` and `repeal` are strings`` |
| `exists` | k, sec | name | null | null | ``clause {sec}: provision {prov} already exists`` |
| `no-provision` | k, sec | name | null | null | ``clause {sec}: there is no provision {prov} on that day`` |
| `within-no-words` | k, sec | name | 0 | text | ``clause {sec}: provision {prov} has no such words. Nearest: “{nearest}”`` |
| `within-ambiguous` | k, sec | name | n | null | ``clause {sec}: these words are in provision {prov} {n} times`` |
| `no-words` | k, sec | name | 0 | text | ``clause {sec}: provision {prov} has no such words. Nearest: “{nearest}”`` |
| `ambiguous` | k, sec | name | n | null | ``clause {sec}: these words are in provision {prov} {n} times. Say which with `within` `` |

(The messages in the table that end with a backquote have no space after it. The exact
strings are in `tools/bills.py` and in `data/expected.json`.)

## 4. Lint

Lint reads words. It proves nothing. It shows where to look.

### 4.1 Cross-references

For a state: for each provision that has text, in the order of the state, find references
in its text (as a string). There are six patterns, in this order. Flags: `i` = ignore case
(ASCII only). `\b` is the ASCII word boundary (JavaScript `\b`; Python with `re.ASCII`).

`ORD` is `(?:w1|w2|...)` with the 39 ordinal words `first` .. `ninth`, `tenth` ..
`nineteenth`, `twentieth`, `twenty-first` .. `twenty-ninth`, `thirtieth`, `thirty-first` ..
`thirty-ninth`, sorted by length (longest first), then by alphabet.

| # | kind | pattern | flags |
|---|---|---|---|
| 0 | amendment | `\bthe (ORD) article of amendment\b` | i |
| 1 | amendment | `\bthe (ORD) amendment\b` | i |
| 2 | section-of-article | `\b(?:the (ORD(?:(?:, \| and \|, and )ORD)*) Clauses? (?:in\|of) )?the (ORD) Section of the (ORD) Article\b` | i |
| 3 | section | `\bSections? ([0-9]+(?:(?:, \| and \| or \|, and \|, or )[0-9]+)*)\b(?: of this article\b)?` | i |
| 4 | article | `\b[Aa]rticle (I\|II\|III\|IV\|V\|VI\|VII)\b(?: of this Constitution\b)?` | none |
| 5 | self | `\bthis (?:article\|amendment)\b` | i |

(In the table `\|` is the regular-expression `|`.)

Find all matches of each pattern (each pattern alone, from left to right, matches of one
pattern do not overlap). Put all matches in one list and sort by start position, then by
pattern number. Matches of different patterns can overlap; each is used. For each match,
make entries `{in, ref, target, ok, why, repeals}`: `in` is the provision that has the
words, `ref` the matched words.

- **amendment**: `target` = `am` + the number of the ordinal. See "provision check".
- **section-of-article**: `target` = `a{article}_s{section}` (for example, "the Ninth
  Section of the first Article" is `a1_s9`). Do the provision check. If it is in force and
  the match has no clause group: one entry, ok. If it has the clause group: one entry for
  each ordinal word `n` in the group, with `target` = `"a1_s9 clause n"`. A clause is a
  paragraph: split the target text at `\n`, ignore empty parts. ok if `n` <= the number of
  paragraphs, else `why` = `no such clause`.
- **section**: if the match starts at position 0 or directly after `\n`, it is a label
  ("Section 2. ..."), not a reference: ignore it. Else, for each number `n` in group 1:
  - if `in` has the form `aM_sK`: `target` = `aM_sn`; provision check.
  - else: `target` = `"{in} Section n"`. ok if the text of `in` (the same provision) has a
    paragraph that starts with `Section n.`; else `why` = `no such section`.
- **article**: `target` = `"Article V"` (with the Roman numeral of the match). The names
  are the state keys equal to `a5` or starting with `a5_s` (for numeral V). ok if one of
  them has text. Else `why` = `not in force` if there are such keys, `no such provision`
  if there are none.
- **self**: `target` = `in`, ok.

**Provision check** for a target name: if it is not a key of the state: not ok, `why` =
`no such provision`. If it has no text: not ok, `why` = `not in force`. Else ok.
`why` is `""` when ok.

`repeals`: take the text directly after the match. If it starts with
` to the Constitution of the United States`, remove that. `repeals` is true if the rest
starts with ` is hereby repealed`. (A reference in such a sentence always points at a
provision that is not in force: these words are the repeal. Section 1 of the 21st
Amendment is the example in the text of today.)

A reference is **dangling** if it is not ok. Lint of one state gives
`{"refs": number of entries, "dangling": [{in, ref, target, why, repeals}]}`.

For a bill, lint is done on the state before the bill (the state on the bill's `day`) and
on the state after it. Each dangling entry after the bill has `new`: true if no dangling
entry before the bill has the same `in`, `ref` and `target`.

Today there are 22 references (16 to the provision itself, 6 to other text) and 1 is
dangling: `am21`, "The eighteenth article of amendment" -> `am18`, not in force,
`repeals` true.

### 4.2 Article V

    "article_v": {"house": [290, 435], "senate": [67, 100], "states": [38, 50],
                  "equal_suffrage": false, "lost": [], "senate_words": []}

- `house`, `senate`: the least `y` with `2n <= 3y` for `n` = 435 and `n` = 100 ("two thirds
  of both Houses"). `states`: the least `y` with `3n <= 4y` for `n` = 50 ("three fourths of
  the several States"). 435, 100 and 50 are parameters: they are not in the Constitution.
  The numbers are for all members; the practice of Congress counts two thirds of the
  members present. The numbers are the same for each bill.
- `lost`: the items `{prov, words}` of this list for which `speaks(prov, words)` is true
  before the bill and false after it, in this order:

      a5     "no State, without its Consent, shall be deprived of its equal Suffrage in the Senate"
      a1_s3  "two Senators from each State"
      a1_s3  "each Senator shall have one Vote"
      am17   "two Senators from each State"
      am17   "each Senator shall have one vote"

- `equal_suffrage`: true if `lost` is not empty. Article V says that no State loses its
  equal suffrage in the Senate without its consent. The flag says that the bill removes
  words that give it. It does not say what the legal effect is.
- `senate_words`: the items of `["Senate", "Senator", "representation in the Congress"]`
  that are in the text of the provisions that the bill creates (joined in the order of
  creation; only those that have text after the bill). This is a note only: the tool
  cannot tell if new words change equal suffrage.

## 5. The outcome of a bill

Refused:

    {"accepted": false, "error": { ... }}

Accepted:

    {"accepted": true,
     "changed": [{"prov": "am28", "sha256": "2683...27f"}, {"prov": "am23", "sha256": null}],
     "steps": [{"sec": "1-4", "prov": "am28", "op": "create", "at": null, "removed": 0, "added": 789},
               {"sec": "3", "prov": "am23", "op": "repeal", "at": null, "removed": 768, "added": 0}],
     "fall": ["district_has_electors"],
     "lint": {"refs": 24, "dangling": [ ... ], "article_v": { ... }}}

- `changed`: each provision that a clause touched, in the order of the first touch. `sha256`
  is the lowercase hex sha256 of the UTF-8 bytes of its text after the bill, or `null` if it
  has no text.
- `steps`: one item for each clause. `op` is `create`, `strike` or `repeal`. `at` is the
  byte position of a strike (else `null`). `removed` and `added` are numbers of bytes (a
  repeal removes the full length of the text).
- `fall`: the names of the tests that are false on the state after the bill, in the order
  of `data/charter.json`.
- `lint`: section 4.

## 6. `data/expected.json`

    {"format": 1,
     "today": 20260501,
     "constitution": [{"prov": "preamble", "sha256": "..."}, ..., {"prov": "am18", "sha256": null}, ...],
     "charter": {"tests": 60, "fall_today": []},
     "lint_today": {"refs": 22, "dangling": [{"in": "am21", "ref": "The eighteenth article of amendment",
                                              "target": "am18", "why": "not in force", "repeals": true}]},
     "bills": [{"name": "ERA", "file": "data/bills/ERA.json", "outcome": { ... }}, ...],
     "variants": [{"name": "ERA__strike_wrong_word", "what": "...", "bill": { ... }, "outcome": { ... }}, ...]}

- `constitution`: the state of `today`, in order.
- `bills`: each file of `data/bills/`, sorted by `order`, with its outcome.
- `variants`: 70 bills that `tools/bills.py` makes automatically from the six bills, and
  some fixed ones (`probe__...`). The complete bill is in the field `bill`, so an engine
  does not make them again: it applies `bill` and compares with `outcome`. 58 are refused
  (wrong word, words that are in the text two times, repeal of a provision that is not
  there or not in force, create of a name that is there, a clause two times, a wrong
  `within`, a wrong day, a wrong format). 12 are accepted; they show `within`, the
  equal-suffrage flag and dangling references of each kind.

To compare, parse the JSON and compare values (deep equality; lists in order; the order of
the keys of an object is not important). `python3 tools/bills.py` (no `--json`) and
`node tools/expected_check.mjs` do this comparison.

The outcomes change when `data/provisions.json`, `data/supersession.json`,
`data/charter.json` or a bill changes. Then run `python3 tools/bills.py --json`.

## 7. `data/mutation.json`

Written by `python3 tools/mutation.py --json`. `mutants`, `survivors`,
`survivors_in_force`, `by_mutation`, `by_op`, `list` (each survivor: `prov`, `edit` =
index of the edit, `op`, `mutation`, `in_force`, `why`), `by_provision`.

The five mutations of one edit (the same as `Tests/Mutation.lean`):

| Mutation | Applies to | The spoiled history |
|---|---|---|
| `drop` | each edit | without the edit |
| `twice` | each edit | the edit two times |
| `shift` | a splice (strike) | the cut one byte further on |
| `typoOld` | a splice with removed words | the first byte of the removed words becomes `x` (or `y` if it is `x`) |
| `typoNew` | a create; a splice that puts in words (there are none here) | the first byte of the new words becomes `x` (or `y`) |

A mutant is accepted if the replay of its edits (each edit must fit: a create needs "no
text", a splice needs its exact old bytes at its position, an omit needs a text; days in
order) gives exactly the stored operative text. An accepted mutant is a survivor.

## 8. Commands

    python3 tools/bills.py                 # report, all checks, compare with data/expected.json
    python3 tools/bills.py --json          # the same, and write data/expected.json
    python3 tools/bills.py my_bill.json    # report for one bill file
    node    tools/expected_check.mjs       # second engine, compares with data/expected.json
    python3 tools/mutation.py [--json]     # mutation test
    python3 tools/gen_bills.py             # write USC/Charter.lean, USC/Bills/*.lean, USC/Tests/Mutation.lean, USC/Lang.lean
