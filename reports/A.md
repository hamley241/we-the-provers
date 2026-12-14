# Report A: text witnesses, collation, official list of changed text

## What I made

| Path | Content |
|---|---|
| `tools/collate.py` | Parses the witnesses, aligns each provision, votes, writes the collation and the patch. |
| `tools/official.py` | Compares the official list of changed text with `data/supersession.json`. |
| `data/witnesses/*.json` | 10 parsed witnesses (source URL, commit, family, paragraphs for each provision). `official_checks.json`: 44 WebFetch answers. |
| `data/collation.json` | For each provision: the witnesses, and each place where the copies differ (position, our reading, the readings, majority, kind). |
| `data/text_patch.json` | 42 proposed replacements (43 places). NOT applied. Also 5 places that are not proposed, with the reason. |
| `data/official_changes.json` | 32 official items from 3 sources (14 different passages). |
| `data/supersession_proposed.json` | 1 proposed entry, 2 passages that the map format cannot express, 4 questions on present entries. |
| `docs/text-sources.md` | Sources, method, limits. |

I did not change `data/provisions.json`, `data/supersession.json`, `tools/check.py` or other paths.

## How to run

    python3 -I tools/collate.py                              # uses data/witnesses/*.json
    python3 -I tools/collate.py --src <src-usc>   # parses the raw checkouts again first
    python3 -I tools/official.py

The two tools exit 0 and print `RESULT: all checks passed`. `collate.py` exits 1 only if a provision
cannot be aligned or its self-test of the patch fails. `official.py` exits 1 only if an official item
or a proposed entry does not find its exact words.

## Witnesses

Raw checkouts are in `<src-usc>/` (one directory each). No code from them was run.

- `usgpo_house-manual` (official: GPO, House Manual 117th Congress, sparse checkout of one XML file)
- `cadojo_constitution`, `publicdocs_usconstitution`, `koubenecn_theconstitution`
- `m1mollykay_usa-constitution` (copy of the National Archives transcript, 1787 text)
- `GITenberg_The-United-States-Constitution_5` (Project Gutenberg #5, 1787 text)
- `hsurden_us-constitution`, `sartaj_United-States-Constitution-Markdown`, `markbiek_constitution.json`, `digitallawyer_uslaw`

Not used: `Vaquill-AI_open-us-law` (no plain text of the Constitution found), `laws_United-States-Constitution`
(empty repository), `JesseKPhillips_USA-Constitution` (a second clone of our base; the directory
`USA-Constitution` was there before). The integrator can delete these three directories.

10 witnesses, 5 families (+ our copy). 7 witnesses have the amendments (3 families).

## Result of `tools/collate.py` (real output)

```
1. WITNESSES: 10 (+ our copy), 5 families
   gpo_hman117    family gpo                 53 provisions  7350 words  commit 1348b80563  old spelling kept 20/21  (literal)
   cadojo         family congress-senate     53 provisions  7353 words  commit fddd6c93cc  old spelling kept 19/21  (literal)
   publicdocs     family congress-senate     52 provisions  7302 words  commit 7684c7bf25  old spelling kept 19/21  (literal)
   m1mollykay     family archives.gov        25 provisions  4215 words  commit a81ddca7ff  old spelling kept 21/21  (literal)
   gutenberg5     family gutenberg           26 provisions  4372 words  commit 474c00255b  old spelling kept 12/21  (modernized)
   koubenecn      family congress-senate     26 provisions  4372 words  commit 69319ce659  old spelling kept 8/21  (modernized)
   hsurden        family usconstitution.net  52 provisions  7307 words  commit 916c5324c7  old spelling kept 15/21  (modernized)
   sartaj         family usconstitution.net  53 provisions  7357 words  commit e39b98955f  old spelling kept 19/21  (literal)
   markbiek       family usconstitution.net  51 provisions  7278 words  commit 67c2db0382  old spelling kept 5/21  (modernized)
   digitallawyer  family usconstitution.net  53 provisions  7352 words  commit 38f3f9be59  old spelling kept 5/21  (modernized)

2. ALIGNMENT of the 53 provisions
   OK   preamble      52 words  10 witnesses    2 places differ, our copy is the outlier in 0
   OK   a1_s1         25 words  10 witnesses    0 places differ, our copy is the outlier in 0
   OK   a1_s2        293 words  10 witnesses   16 places differ, our copy is the outlier in 0
   OK   a1_s3        347 words  10 witnesses   15 places differ, our copy is the outlier in 1
   OK   a1_s4         74 words  10 witnesses    3 places differ, our copy is the outlier in 0
   OK   a1_s5        177 words  10 witnesses    6 places differ, our copy is the outlier in 0
   OK   a1_s6        144 words  10 witnesses    7 places differ, our copy is the outlier in 0
   OK   a1_s7        315 words  10 witnesses    7 places differ, our copy is the outlier in 1
   OK   a1_s8        429 words  10 witnesses   12 places differ, our copy is the outlier in 0
   OK   a1_s9        256 words  10 witnesses   12 places differ, our copy is the outlier in 0
   OK   a1_s10       186 words  10 witnesses    3 places differ, our copy is the outlier in 0
   OK   a2_s1        663 words  10 witnesses   35 places differ, our copy is the outlier in 3
   OK   a2_s2        223 words   9 witnesses    7 places differ, our copy is the outlier in 0
   OK   a2_s3         97 words  10 witnesses    3 places differ, our copy is the outlier in 0
   OK   a2_s4         31 words  10 witnesses    2 places differ, our copy is the outlier in 0
   OK   a3_s1         67 words  10 witnesses    3 places differ, our copy is the outlier in 0
   OK   a3_s2        221 words  10 witnesses   14 places differ, our copy is the outlier in 2
   OK   a3_s3         80 words  10 witnesses    3 places differ, our copy is the outlier in 0
   OK   a4_s1         46 words  10 witnesses    2 places differ, our copy is the outlier in 0
   OK   a4_s2        122 words  10 witnesses    6 places differ, our copy is the outlier in 0
   OK   a4_s3        109 words  10 witnesses    2 places differ, our copy is the outlier in 0
   OK   a4_s4         43 words  10 witnesses    2 places differ, our copy is the outlier in 0
   OK   a5           143 words  10 witnesses    4 places differ, our copy is the outlier in 0
   OK   a6           154 words  10 witnesses    2 places differ, our copy is the outlier in 0
   OK   a7            24 words   9 witnesses    0 places differ, our copy is the outlier in 0
   OK   attestation  118 words   7 witnesses   10 places differ, our copy is the outlier in 2
   OK   am1           45 words   7 witnesses    1 places differ, our copy is the outlier in 1
   OK   am2           27 words   7 witnesses    4 places differ, our copy is the outlier in 2
   OK   am3           32 words   7 witnesses    2 places differ, our copy is the outlier in 1
   OK   am4           54 words   7 witnesses    2 places differ, our copy is the outlier in 2
   OK   am5          108 words   7 witnesses    8 places differ, our copy is the outlier in 4
   OK   am6           81 words   7 witnesses    4 places differ, our copy is the outlier in 4
   OK   am7           50 words   7 witnesses    6 places differ, our copy is the outlier in 2
   OK   am8           16 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am9           21 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am10          28 words   7 witnesses    2 places differ, our copy is the outlier in 2
   OK   am11          43 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am12         398 words   7 witnesses   12 places differ, our copy is the outlier in 3
   OK   am13          43 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am14         425 words   7 witnesses    4 places differ, our copy is the outlier in 1
   OK   am15          46 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am16          30 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am17         134 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am18         107 words   7 witnesses    1 places differ, our copy is the outlier in 1
   OK   am19          39 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am20         341 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am21          90 words   7 witnesses    1 places differ, our copy is the outlier in 0
   OK   am22         162 words   7 witnesses    6 places differ, our copy is the outlier in 5
   OK   am23         128 words   7 witnesses    0 places differ, our copy is the outlier in 0
   OK   am24          72 words   7 witnesses    1 places differ, our copy is the outlier in 0
   OK   am25         388 words   7 witnesses    4 places differ, our copy is the outlier in 0
   OK   am26          49 words   7 witnesses    1 places differ, our copy is the outlier in 1
   OK   am27          24 words   7 witnesses    2 places differ, our copy is the outlier in 0

3. PLACES THAT DIFFER, by kind (all / our copy is the outlier)
   dash-spacing                   4 /   2
   capitalization               117 /  25
   punctuation                   53 /   4
   spacing                       26 /   3
   spelling                      27 /   1
   word                          12 /   3
   total                        239 /  38

4. AGREEMENT between copies at the places that differ (% same reading)
                  ours gpo_ cado publ m1mo gute koub hsur sart mark digi
   ours              -  64%  72%  71%  90%  54%  74%  53%  75%  52%  51%
   gpo_hman117     64%    -  71%  70%  73%  46%  60%  51%  69%  50%  50%
   cadojo          72%  71%    -  98%  85%  53%  85%  62%  81%  62%  62%
   publicdocs      71%  70%  98%    -  85%  52%  87%  61%  81%  62%  62%
   m1mollykay      90%  73%  85%  85%    -  51%  73%  59%  90%  56%  54%
   gutenberg5      54%  46%  53%  52%  51%    -  41%  41%  54%  39%  39%
   koubenecn       74%  60%  85%  87%  73%  41%    -  55%  75%  64%  64%
   hsurden         53%  51%  62%  61%  59%  41%  55%    -  72%  92%  92%
   sartaj          75%  69%  81%  81%  90%  54%  75%  72%    -  72%  73%
   markbiek        52%  50%  62%  62%  56%  39%  64%  92%  72%    - 100%
   digitallawyer   51%  50%  62%  62%  54%  39%  64%  92%  73% 100%    -

5. PATCH: 42 replacements for 43 places (high 31, medium 11); 5 outliers not proposed; outliers after the patch: 4
   a1_s3       capitalization 'impeachment' -> 'Impeachment'  [high, official page: confirms]
   a1_s9       capitalization 'Enumeration' -> 'enumeration'  [medium, official page: confirms]
   a2_s1       spacing        'VicePresident ,' -> 'Vice President ,'  [high, official page: confirms]
   a2_s1       dash-spacing   ':— "' -> ':—"'  [high, official page: confirms]
   a3_s2       dash-spacing   '; —' -> ';—'  [high, official page: confirms]
   a3_s2       spacing        'appellateJurisdiction ,' -> 'appellate Jurisdiction ,'  [high, official page: confirms]
   attestation punctuation    '" ... " ,' -> ', " ... , "'  [medium, official page: confirms]
   attestation spelling       'eight' -> 'eighth'  [medium, official page: confirms]
   attestation punctuation    '.' -> ','  [medium, official page: confirms]
   am1         capitalization 'government' -> 'Government'  [high, official page: confirms]
   am2         capitalization 'militia' -> 'Militia'  [high, official page: confirms]
   am2         capitalization 'state' -> 'State'  [high, official page: confirms]
   am2         capitalization 'arms' -> 'Arms'  [medium, official page: confirms]
   am3         capitalization 'soldier' -> 'Soldier'  [medium, official page: confirms]
   am3         capitalization 'owner' -> 'Owner'  [high, official page: confirms]
   am4         capitalization 'warrants' -> 'Warrants'  [high, official page: confirms]
   am4         capitalization 'oath' -> 'Oath'  [high, official page: confirms]
   am5         capitalization 'grand' -> 'Grand'  [high, official page: confirms]
   am5         capitalization 'jury' -> 'Jury'  [high, official page: confirms]
   am5         capitalization 'militia' -> 'Militia'  [high, official page: confirms]
   am5         capitalization 'war' -> 'War'  [high, official page: confirms]
   am5         spelling       'offense' -> 'offence'  [medium, official page: confirms]
   am6         capitalization 'state' -> 'State'  [high, official page: confirms]
   am6         capitalization 'assistance' -> 'Assistance'  [high, official page: confirms]
   am6         capitalization 'counsel' -> 'Counsel'  [high, official page: confirms]
   am6         spelling       'defense .' -> 'defence .'  [high, official page: confirms]
   am7         capitalization 'suits' -> 'Suits'  [medium, official page: confirms]
   am7         spacing        'reexamined' -> 're-examined'  [high, official page: confirms]
   am7         capitalization 'court' -> 'Court'  [high, official page: confirms]
   am10        capitalization 'states' -> 'States'  [high, official page: confirms]
   am10        capitalization 'states' -> 'States'  [high, official page: confirms]
   am12        word           '' -> 'of'  [high, official page: confirms]
   am12        punctuation    '.' -> '; —'  [medium, official page: confirms]
   am12        punctuation    '.' -> '; —'  [medium, official page: confirms]
   am14        punctuation    ',' -> ''  [high, official page: confirms]
   am18        word           'the territory' -> 'territory'  [medium, official page: confirms]
   am22        capitalization 'article' -> 'Article'  [high, official page: confirms]
   am22        capitalization 'article' -> 'Article'  [high, official page: confirms]
   am22        capitalization 'article' -> 'Article'  [high, official page: confirms]
   am22        capitalization 'states' -> 'States'  [high, official page: confirms]
   am22        capitalization 'states' -> 'States'  [high, official page: confirms]
   am26        word           'the' -> ''  [high, official page: confirms]
   not proposed:
   a1_s7       capitalization 'yeas' -> 'Yeas'  [official page: contradicts]
   a2_s1       punctuation    '' -> ':'  [official page: contradicts]
   attestation capitalization 'done' -> 'Done'  [official page: contradicts]
   attestation spelling       'Independence' -> 'Independance'  [official page: confirms]
   attestation capitalization 'witness' -> 'Witness'  [official page: contradicts]
   wrote data/collation.json, data/text_patch.json

6. EFFECT of the patch on other data (nothing is changed; this is a test in memory)
   supersession map: all 13 entries find their words in the patched text; citations that fail: none
   rule quotations (data/rules): 473 read; 27 are in the present text but not in the patched text
      a1_s3: 'Judgment in Cases of impeachment shall not extend further than to remo'
      a1_s9: 'No Capitation, or other direct, Tax shall be laid, unless in Proportio'
      a2_s1: 'In Case of the Removal of the President from Office, or of his Death, '
      a3_s2: 'In all the other Cases before mentioned, the supreme Court shall have '
      am1: 'and to petition the government for a redress of grievances'
      am10: 'The powers not delegated to the United States by the Constitution, nor'
      am12: 'they shall make distinct lists of all persons voted for as President, '
      am14: 'Congress may, by a vote of two-thirds of each House, remove such disab'
      am18: 'the importation thereof into, or the exportation thereof from the Unit'
      am2: 'A well regulated militia, being necessary to the security of a free st'
      am2: 'the right of the people to keep and bear arms, shall not be infringed'
      am22: 'this article shall not apply to any person holding the office of Presi'
      am22: 'shall not prevent any person who may be holding the office of Presiden'
      am22: 'This article shall be inoperative unless it shall have been ratified a'
      am22: 'within seven years from the date of its submission to the states by th'
      am26: 'The Congress shall have the power to enforce this article by appropria'
      am3: 'No soldier shall, in time of peace be quartered in any house, without '
      am4: 'no warrants shall issue, but upon probable cause'
      am4: 'supported by oath or affirmation'
      am5: 'No person shall be held to answer for a capital, or otherwise infamous'
      am5: 'except in cases arising in the land or naval forces, or in the militia'
      am5: 'nor shall any person be subject for the same offense to be twice put i'
      am6: 'by an impartial jury of the state and district wherein the crime shall'
      am6: 'and to have the assistance of counsel for his defense'
      am7: 'In suits at common law, where the value in controversy shall exceed tw'
      am7: 'no fact tried by a jury, shall be otherwise reexamined in any court of'
      attestation: 'The Word "the", being interlined between the seventh and eight Lines o'

RESULT: all checks passed
```

### Counts

- Places where the copies differ: 239 (capitalization 117, punctuation 53, spelling 27, spacing 26, word 12, dash-spacing 4).
- Places where our copy is the outlier: 38 (capitalization 25, punctuation 4, spacing 3, word 3, dash-spacing 2, spelling 1).
- Patches: 42 replacements for 43 places. 31 high, 11 medium. All 43 places have a WebFetch answer from a National Archives page that confirms the new reading.
- Not proposed: 5 places. In 4 the National Archives page has OUR reading (`yeas`, no colon after `follows`, `done`, `witness`). In 1 (`Independance`) the National Archives has the other spelling but 6 witnesses and the GPO print have ours.

### The patch

`old` -> `new` are exact strings. `\n` is a paragraph break.

| Provision | old | new | kind | confidence | witnesses |
|---|---|---|---|---|---|
| a1_s3 | `impeachment` | `Impeachment` | capitalization | high | 10 for, 0 against |
| a1_s9 | `Enumeration` | `enumeration` | capitalization | medium | 5 for, 5 against |
| a2_s1 | `the VicePresident, and` | `the Vice President, and` | spacing | high | 10 for, 0 against |
| a2_s1 | `Affirmation:-- "I` | `Affirmation:—"I` | dash-spacing | high | 5 for, 0 against |
| a3_s2 | `State; —between` | `State;—between` | dash-spacing | high | 4 for, 0 against |
| a3_s2 | `have appellateJurisdiction, both` | `have appellate Jurisdiction, both` | spacing | high | 10 for, 0 against |
| attestation | `The Word "the", being` | `The Word, "the," being` | punctuation | medium | 1 for, 0 against |
| attestation | `and eight Lines` | `and eighth Lines` | spelling | medium | 1 for, 0 against |
| attestation | `Page. The` | `Page, The` | punctuation | medium | 1 for, 0 against |
| am1 | `government` | `Government` | capitalization | high | 7 for, 0 against |
| am2 | `militia` | `Militia` | capitalization | high | 7 for, 0 against |
| am2 | `state` | `State` | capitalization | high | 7 for, 0 against |
| am2 | `arms` | `Arms` | capitalization | medium | 6 for, 1 against |
| am3 | `soldier` | `Soldier` | capitalization | medium | 6 for, 1 against |
| am3 | `owner` | `Owner` | capitalization | high | 7 for, 0 against |
| am4 | `warrants` | `Warrants` | capitalization | high | 7 for, 0 against |
| am4 | `oath` | `Oath` | capitalization | high | 7 for, 0 against |
| am5 | `grand` | `Grand` | capitalization | high | 7 for, 0 against |
| am5 | `jury` | `Jury` | capitalization | high | 7 for, 0 against |
| am5 | `militia` | `Militia` | capitalization | high | 7 for, 0 against |
| am5 | `war` | `War` | capitalization | high | 7 for, 0 against |
| am5 | `same offense to` | `same offence to` | spelling | medium | 3 for, 4 against |
| am6 | `state` | `State` | capitalization | high | 7 for, 0 against |
| am6 | `assistance` | `Assistance` | capitalization | high | 7 for, 0 against |
| am6 | `counsel` | `Counsel` | capitalization | high | 7 for, 0 against |
| am6 | `his defense.` | `his defence.` | spelling | high | 7 for, 0 against |
| am7 | `suits` | `Suits` | capitalization | medium | 6 for, 1 against |
| am7 | `otherwise reexamined in` | `otherwise re-examined in` | spacing | high | 6 for, 1 against |
| am7 | `court` | `Court` | capitalization | high | 7 for, 0 against |
| am10 | `the states,` | `the States,` | capitalization | high | 7 for, 0 against |
| am10 | `the states respectively` | `the States respectively` | capitalization | high | 7 for, 0 against |
| am12 | `and all` | `and of all` | word | high | 7 for, 0 against |
| am12 | `Senate.\nThe` | `Senate;—The` | punctuation | medium | 3 for, 4 against |
| am12 | `counted.\nThe` | `counted;—The` | punctuation | medium | 3 for, 4 against |
| am14 | `may, by` | `may by` | punctuation | high | 7 for, 0 against |
| am18 | `all the territory subject` | `all territory subject` | word | medium | 6 for, 1 against |
| am22 | `this article shall` | `this Article shall` | capitalization | high | 7 for, 0 against |
| am22 | `this article was` | `this Article was` | capitalization | high | 7 for, 0 against |
| am22 | `this article becomes` | `this Article becomes` | capitalization | high | 7 for, 0 against |
| am22 | `several states within` | `several States within` | capitalization | high | 7 for, 0 against |
| am22 | `the states by` | `the States by` | capitalization | high | 7 for, 0 against |
| am26 | `have the power` | `have power` | word | high | 7 for, 0 against |
Notes on the patch:

- Most places are capital letters in the Bill of Rights and in Amendment XXII. Our base repository made them small. All witnesses and the National Archives have the capital letters.
- Three places are missing or added words: Amendment XII `and of all persons`, Amendment XVIII `all territory`, Amendment XXVI `shall have power`.
- Amendment XII: two paragraph breaks go (`Senate.\nThe` -> `Senate;—The`). The official prints have one paragraph with `;—`. After the patch Amendment XII has 2 paragraphs, not 4.
- `Affirmation:-- "I` -> `Affirmation:—"I`: the two hyphens become one dash (U+2014), the form that is in the other places of our text.
- Medium confidence = the vote alone did not permit the patch (the GPO print or the usconstitution.net family has another reading, or only one witness has the passage). A National Archives answer decided. Look at these 11 before you apply them.
- The known quirks: `VicePresident` and `; —between` are in the patch. `appellateJurisdiction` also.

## Result of `tools/official.py` (real output)

```
1. OFFICIAL ITEMS: 32 from 3 sources; each must find its exact words
   32 of 32 located
   GPO: 8 items agree with the 7 long brackets in the XML; brackets not in the list: 0

2. EACH OFFICIAL ITEM against the map
   id   source   in      by  status                                     words (punctuation at the ends is not compared)
   A1   archives a1_s2   14  map has it: strike, map has fewer words    Representatives and direct T ... hs of all other Persons.
   A2   archives a1_s3   17  map has it: strike, same words             chosen by the Legislature thereof
   A3   archives a1_s3   17  map has it: strike, same words             and if Vacancies happen by R ... hen fill such Vacancies.
   A4   archives a1_s4   20  map has it: strike, map has more words     the first Monday in December
   A5   archives a1_s9   16  map has it: modified, map has more words   unless in Proportion to the  ... re directed to be taken.
   A6   archives a2_s1   12  map has it: strike, same words             The Electors shall meet in t ... llot the Vice President.
   A7   archives a2_s1   25  map has it: strike, same words             In Case of the Removal of th ... sident shall be elected.
   A8   archives a3_s2   11  map has it: modified, same words           between a State and Citizens of another State
   A9   archives a4_s2   13  map has it: strike, same words             No Person held to Service or ... Labour may be due.
   C1   archives am12    20  map has it: strike, same words             And if the House of Represen ... bility of the President.
   C2   archives am14    26  map has it: modified, same words           being twenty-one years of age
   C3   archives am18    21  map has it: repeal, same words             After one year from the rati ...  States by the Congress.
   G1   gpo      a1_s2   14  map has it: strike, map has fewer words    Representatives and direct T ... hs of all other Persons.
   G2   gpo      a1_s2   16  NOT in the map                             Representatives and direct T ... hs of all other Persons.
   G3   gpo      a1_s3   17  map has it: strike, map has fewer words    The Senate of the United Sta ... tor shall have one Vote.
   G4   gpo      a1_s3   17  map has it: strike, same words             and if Vacancies happen by R ... hen fill such Vacancies.
   G5   gpo      a1_s4   20  map has it: strike, map has fewer words    The Congress shall assemble  ... appoint a different Day.
   G6   gpo      a1_s9   16  map has it: modified, same words           No Capitation, or other dire ... re directed to be taken.
   G7   gpo      a2_s1   12  map has it: strike, same words             The Electors shall meet in t ... llot the Vice President.
   G8   gpo      am18    21  map has it: repeal, same words             After one year from the rati ...  States by the Congress.
   S1   senate   a1_s2   14  map has it: strike, map has fewer words    Representatives and direct T ... ths of all other Persons
   S2   senate   a1_s3   17  map has it: strike, same words             chosen by the Legislature thereof,
   S3   senate   a1_s3   17  map has it: strike, same words             and if Vacancies happen by R ... then fill such Vacancies
   S4   senate   a1_s4   20  map has it: strike, map has more words     be on the first Monday in December
   S5   senate   a1_s9    -  no amendment (ends by its own words)       The Migration or Importation ...  dollars for each Person
   S6   senate   a2_s1   12  map has it: strike, same words             The Electors shall meet in t ... allot the Vice President
   S7   senate   a2_s1   25  map has it: strike, same words             In Case of the Removal of th ... esident shall be elected
   S8   senate   a4_s2   13  map has it: strike, same words             No Person held to Service or ... ice or Labour may be due
   S9   senate   a5       -  no amendment (ends by its own words)       no Amendment which may be ma ... ion of the first Article
   S10  senate   am12    20  map has it: strike, same words             And if the House of Represen ... ability of the President
   S11  senate   am14    26  map has it: modified, same words           being twenty-one years of age
   S12  senate   am18    21  map has it: repeal, same words             After one year from the rati ...  States by the Congress.

3. BY PASSAGE (provision + amendment): which sources mark it, and the map
   a1_s2  by 14  archives,gpo,senate    in the map (other extent)
   a1_s2  by 16  gpo                    NOT in the map
   a1_s3  by 17  archives,gpo,senate    in the map
   a1_s4  by 20  archives,gpo,senate    in the map (other extent)
   a1_s9  by  -  senate                 outside the map (no amendment)
   a1_s9  by 16  archives,gpo           in the map
   a2_s1  by 12  archives,gpo,senate    in the map
   a2_s1  by 25  archives,senate        in the map
   a3_s2  by 11  archives               in the map
   a4_s2  by 13  archives,senate        in the map
   a5     by  -  senate                 outside the map (no amendment)
   am12   by 20  archives,senate        in the map
   am14   by 26  archives,senate        in the map
   am18   by 21  archives,gpo,senate    in the map
   passages: 14; in the map 11; not in the map 1; no amendment 2

4. MAP ENTRIES and their official support
   strike   a2_s1  by 12  A6,G7,S6                   The Electors shall meet in their respective 
   strike   a4_s2  by 13  A9,S8                      No Person held to Service or Labour in one S
   strike   a1_s2  by 14  A1,G1,S1                   , which shall be determined by adding to the
   strike   a1_s3  by 17  A2,G3,S2                   , chosen by the Legislature thereof,
   strike   a1_s3  by 17  A3,G4,S3                   ; and if Vacancies happen by Resignation
   strike   a1_s4  by 20  A4,G5,S4                   , and such Meeting shall be on the first Mon
   strike   am12   by 20  C1,S10                     And if the House of Representatives shall no
   repeal   am18   by 21  C3,G8,S12                  (full provision)
   strike   a2_s1  by 25  A7,S7                      In Case of the Removal of the President from
   modified a3_s2  by 11  A8                         between a State and Citizens of another Stat
   modified a1_s9  by 16  A5,G6                      No Capitation, or other direct, Tax shall be
   modified am14   by 19  NO OFFICIAL SUPPORT        male inhabitants of such State
   modified am14   by 26  C2,S11                     being twenty-one years of age
   entries: 13; with official support 12; without 1

5. PROPOSED ADDITIONS (data/supersession_proposed.json): the span rule of tools/check.py
   OK   modified a1_s2 by 16: 'Representatives and direct Taxes shall be apportio' ... 'ng to their respective Numbers'
   note a1_s9: words found, but the map has no kind for them (S5)
   note a5: words found, but the map has no kind for them (S9)

SUMMARY: official items 32: map has 21 with the same words, 8 with another extent, 1 not in the map, 2 with no amendment. Passages 14: 11 in the map, 1 missed, 2 no amendment. Map entries 13: 1 with no official support. Proposed additions: 1.

RESULT: all checks passed
```

### Comparison in words

- The official prints mark 14 passages. 12 name an amendment. The map has 11 of the 12.
- Missed: Article I, Section 2 as changed by the 16th Amendment (GPO annotation only). Proposed as a `modified` entry in `data/supersession_proposed.json`. `official.py` builds the map with this entry and the replay passes.
- 2 passages have no amendment (Article I Section 9 clause 1 and the 1808 proviso of Article V; marked in italic by the Senate page). They ended in 1808 by their own words. The map format cannot express this (an entry needs `by`).
- Map entries with no official support: 1 of 13 (`modified am14 by 19`, `male inhabitants of such State`).
- Extent: 21 official items have the same words as the map entry (punctuation at the two ends is not compared). 8 have another extent: the GPO print puts the full clause in brackets (Article I Section 2 clause 3, Section 3 clause 1, Section 4 clause 2); the National Archives marks fewer words in Article I Section 4 (`the first Monday in December`) and Section 9 (`unless in Proportion ... to be taken`).
- The National Archives uses 'superseded' for 3 passages (Article II Section 1 by the 12th, Article IV Section 2 by the 13th, the 12th by the 20th) and 'modified', 'changed' or 'affected' for the others. The map uses `strike` for some passages that the Archives calls 'modified' or 'affected' (17th, 20th, 25th, 14th).

## Decisions for the integrator

1. Apply `data/text_patch.json`? If yes: 27 rule quotations (`data/rules/*.json`, field `q`) are in the present text but not in the patched text. The list is in the output above (section 6). The same replacements must be applied to these quotations. The supersession map and its 22 citations stay correct with the patched text (tested in memory).
2. Which print is the base? Our copy follows the National Archives transcript (for example `yeas`, `done`, no colon after `follows`). The GPO and congress.gov prints have `Yeas`, `Done`, `follows:`. I kept our reading where the National Archives has it. One open place: `Independance` (National Archives) or `Independence` (our copy, GPO, 6 witnesses).
3. Amendment XII paragraph breaks (see the notes on the patch).
4. Add the proposed `modified a1_s2 by 16` entry?
5. Is `strike` correct for Article II Section 1 clause 6 (25th Amendment)? The National Archives says 'affected', the GPO print has no brackets there.
6. A new kind for words that end by their own terms (1808)?

## Problems and limits

- WebFetch gives a model's answer and limits each quotation to about 125 characters. I asked short questions about exact words. Each answer is recorded with its URL in `data/witnesses/official_checks.json`. An answer can be wrong; `Enumeration` -> `enumeration` in Article I Section 9 was asked two times with the same answer.
- The National Archives extents in `official_changes.json` are the first and last five words that WebFetch gave. The Senate items have `"confirmed": false` (a model read the italic formatting).
- For the amendments there are only 3 independent families. No copy of the National Archives pages for the amendments is on GitHub that I found.
- Only one witness has the note on interlined words (attestation, first paragraph). 3 patches there depend on this witness and on a WebFetch answer.
- One place has no majority and stays as it is: Article III Section 2 `different States, —between` (the GPO print has `;—`, other copies `,—`). 4 outliers stay after the patch (the 4 places where the National Archives has our reading).
- Paragraph breaks, section labels (`Section. 1.`) and signatures are not compared.
- The witness `m1mollykay` has broken dashes and some joined words; the tool repairs the dashes and this witness does not vote on spaces around a dash.
- `tools/collate.py` imports `tools/check.py` (read only) for the test in section 6. I ran `python3 tools/check.py` one time; it wrote `USC/Text.lean` again with the same content (git shows no change).
- No Lean was written for this task.
