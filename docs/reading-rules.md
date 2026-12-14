# Reading a provision into rules

We read each paragraph of the Constitution of the United States and wrote down each rule in it: who must, may or must not do what, and when.
A rule is a reading. What is *checked* is that the rule quotes the provision exactly and that no paragraph was skipped.
The tools do not check that a rule is a fair reading of its quotation.

The text is the text **as ratified** (`data/provisions.json`). Read all of it. Words that a later amendment superseded are read too.
`tools/rules.py` then finds, for each rule, if its quoted words are in force on a given day.

Write one file for each provision: `data/rules/<name>.json`

```json
{"prov": "a1_s2", "rules": [
  {"k": "qualification", "who": "Representatives", "what": "be at least twenty five years old", "num": [25, "years of age"],
   "q": "No Person shall be a Representative who shall not have attained to the Age of twenty five Years"},
  {"k": "duty", "who": "State executives", "what": "issue writs of election to fill vacancies in the State's representation",
   "if": ["vacancies happen in the Representation from the State"],
   "q": "the Executive Authority thereof shall issue Writs of Election to fill such Vacancies"}
 ],
 "doubts": []}
```

## Fields

| | |
|---|---|
| `k` | the kind, from the list below |
| `who` | the holder: the actor that has the duty, power or right, or that the rule binds. From the list of actors below |
| `to` | optional: the actor that the rule is owed to or used on, from the same list |
| `what` | the action or content, in plain words, under 15 words. Start with a verb if it is an action |
| `if` | optional list of conditions, short |
| `unless` | optional list of exceptions, short |
| `when` | optional time or time limit, in words |
| `num` | optional `[number, unit]` if the rule turns on a number: `[10, "days, Sundays excepted"]`, `[35, "years of age"]`, `[0.6667, "of the Members present"]` |
| `q` | the exact words that the rule rests on, copied from the provision: one stretch without a break, inside one paragraph, usually 6 to 40 words |

Fractions are decimals with the unit: two thirds is `0.6667`, three fifths is `0.6`, one fifth is `0.2`, one third is `0.3333`.
A majority is `[0.5, "of ..., more than"]`.

`q` must be the same as the text byte for byte: the spelling of 1787 (`chuse`, `encreased`, `Controul`, `it's inspection Laws`) and the capital letters.
If the same words are in the provision more than one time, make the quotation longer until it is in the text one time. The tool uses the first place.

## Kinds

`duty` must do · `ban` must not do · `power` may do, and the act changes a legal position · `right` is entitled to · `immunity` cannot be arrested, questioned or made to do something ·
`definition` says what a word or a number means · `creation` makes a body or an office · `qualification` who can hold an office, or cannot ·
`limit` a maximum, a minimum, a term, an age or a majority · `procedure` how a step is done · `effect` a legal result that follows without an act ·
`override` applies notwithstanding, or is subject to, a different rule · `goal` an aim that no court enforces · `saving` keeps something that existed before

Use the most specific kind. These decisions make the reading the same from one reader to the next:

- `shall have Power` and `may` are a `power`. Example: "The Congress shall have Power ... To borrow Money on the credit of the United States".
- `shall` with an action of an actor is a `duty`, also when the act is a choice. "The House of Representatives shall chuse their Speaker" and "he shall nominate, and ... shall appoint" are duties: the text commands the act, and the actor selects the person.
- `No ... shall` and `shall not` are a `ban`. In Article I Section 9 and Section 10, each item of a list is one ban.
- `No Person shall be a Senator who ...` is a `qualification`: one rule for each condition (age, years a citizen, inhabitant).
- A number of votes that an act needs (`two thirds of the Members present`) is a `limit` on the body that acts.
- `shall be vested in` is a `power` of the body that gets it. `shall consist of` and `shall be composed of` are a `creation`.
- `reserving to the States` is a `saving`.
- A result that follows from facts (`the Same shall be a Law`, `shall be removed from Office on Impeachment`) is an `effect`.
- The Preamble gives one `creation` (ordain and establish) and one `goal` for each aim.

## Actors

President, Vice President, Congress, House of Representatives, Senate, Speaker, President of the Senate,
Representatives, Senators, Members of Congress, Supreme Court, Chief Justice, Judges, Inferior courts, All courts, Juries,
Executive departments, Officers of the United States, Electors, States, State legislatures, State executives, State courts, State conventions,
District of Columbia, United States, The People, Citizens, Persons, The accused, Voters, Other

- `Each House` and `either House` are `Congress`; say "each House ..." in `what`.
- `Electors` are the electors of President and Vice President. In Article I Section 2 and the 17th Amendment the word "Electors" means the persons who vote: use `Voters`.
- `Members of Congress` is for rules on Senators and Representatives together. Use `Senators` or `Representatives` if the rule is for one of them.
- `United States` is the federal government as a whole, if the text names no branch ("No Title of Nobility shall be granted by the United States").
- If the text names no actor, give the actor that the words bind most directly and write a doubt of kind `reading`.
- Use `Other` only if no actor on the list fits ("the Votes shall then be counted").

## Coverage

A paragraph is the text between two line breaks (`python3 tools/rules.py --text a1_s8` prints them with numbers).
Each paragraph must contain the full quotation of one or more rules. Long paragraphs usually hold many rules.
Each clause of Article I Section 8 is a paragraph, so each has a minimum of one rule.

## Doubts

While you read, write down anything that looks wrong **in the text**, and each place where you were not sure of your reading.
Use only what you can show with words from the Constitution:

```json
{"kind": "gap", "q": "the Votes shall then be counted", "why": "The words do not say who counts the votes."}
{"kind": "gap", "q": "exact words", "other": {"prov": "a1_s3", "q": "exact words there"}, "why": "one or two sentences"}
```

Kinds: `contradiction` two rules cannot both be obeyed · `overlap` two provisions cover one case differently · `circular` a thing is defined or decided by itself ·
`impossible` a condition that nothing can meet · `gap` a case that the rule must decide and does not · `double-definition` · `undefined-term` a technical term that is used and not defined ·
`stale` refers to something that does not exist now, or a date long past, and the supersession map keeps the words in force · `misaligned` provisions that mirror each other (House and Senate, President and Vice President) but are different without a clear reason ·
`grammar` a sentence that cannot be parsed · `wrong-word` · `reading` the reader was not sure of the kind or of the holder

A broad standard is not a fault. A policy that you do not like is not a fault. Zero doubts is a normal result.
The tools make no decision on doubts. A second reader who has only the text must read each doubt again.

## Done

`python3 tools/rules.py <name> ...` prints `OK` for each provision, and `python3 tools/rules.py` ends with `RESULT: all checks passed`.
Then `python3 tools/gen_rules.py` writes the Lean files in `USC/Rules/`.
