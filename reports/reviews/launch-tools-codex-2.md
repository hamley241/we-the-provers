CHANGES

1. Fix partial note coverage. A 79-word query spanning the expired Migration clause and operative Habeas Corpus clause is classified wholly `expired`. Return/render “partly expired/modified” when a note covers only some queried words, and preserve mixed notes.

2. In `stateLine()`, replace amendment-date wording `from DATE` with `effective DATE`. Add a delayed-effect test asserting Article I, Section 4 changes on 15 October 1933—not the 20th Amendment’s ratification date.

3. The blank date-reader link opens the site’s tour. Make it target `../site/index.html#read`; selected dates must target `#read@YYYYMMDD`.

4. Add rendered-output and date-link tests. The 26 cases test only `QUOTE.check()`; they do not exercise `show()`, `stateLine()`, or hash generation as round 1 requested.