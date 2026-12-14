CHANGES

1. “291 of 291 mutants are killed” overstates the evidence. Twelve mutants did not compile and tested nothing; moreover, the second run occurred before the final `inTime` boundary examples existed ([report](reports/model-mutation.md:40)). This affects [README.md](README.md:141), [docs/findings.md](docs/findings.md:91), and the “killed” tile in [site/app.js](site/app.js:846).

   Exact fix: say, “The second run produced 291 mutants: 279 were rejected by a proof/example or checked manually, while 12 did not compile; none was oracle-only. Afterward, a repaired `inTime` mutant was killed by the new boundary example.” In the site, split out the 12 noncompiling mutants and rename “first failing check” to “disposition.”

2. “22 real events” is the wrong unit. There are 22 Lean examples but only 18 report-table entries, and several examples are counterfactual boundary checks—such as 8 of 16 States and 148 of 294—not events that happened ([History.lean](USC/Tests/History.lean:26), [history-replay.md](reports/history-replay.md:6)). This affects README, F10, and the site paragraph.

   Exact fix: replace with “22 Lean checks cover 18 historical entries; all checks pass.” Have `history_replay_findings()` return both `checks` and `entries`, and render both rather than calling all 22 examples real events.

3. F10’s title has the wrong event year: “the Court’s tenth day of 1929.” The case was decided in 1929, but the presentment and tenth day were June 24 and July 6, 1926, respectively ([official U.S. Reports](https://www.govinfo.gov/content/pkg/USREPORTS-279/pdf/USREPORTS-279-655.pdf)).

   Exact fix: `## F10. The model gives the tenth day in the 1929 Pocket Veto Case`.

4. The Johnson sentence blurs the 1836 electoral vote and the later Senate choice, while also risking the implication that the model computes the vice-presidential choice. The totals 147 of 294 are correct, but the Senate elected Johnson 33–16 on February 8, 1837; the Lean receipt checks only the majority predicate and a separate Senate threshold ([National Archives](https://www.archives.gov/electoral-college/1836), [U.S. Senate](https://www.senate.gov/about/officers-staff/vice-president/senate-elects-vice-president.htm)).

   Exact fix: “In the 1836 election Johnson received 147 of 294 electoral votes; the model’s majority predicate returns false. Historically, the Senate elected him 33–16 on 8 February 1837.”

5. “Corrected four details” is unsupported. The receipt lists six correction bullets, with one covering two overrides ([history-replay.md](reports/history-replay.md:32)).

   Exact fix: replace it with “corrected the details listed in the report,” avoiding an ambiguous count.

6. The site says every mutant proceeds to both “the Lean build and the oracle.” The oracle runs only when the build passes ([model-mutation.md](reports/model-mutation.md:16)).

   Exact fix in [site/app.js](site/app.js:845): “The Lean build runs first; only mutants that build proceed to the oracle.”

The remaining principal totals match the receipts: 291 unique second-run mutants across 65 definitions, 285 unique first-run mutants after removing two duplicate rows, 13 unique oracle-only first-run mutations, 99,400 oracle rows, 10 instance-first cases, and 26/26 planted errors rejected.