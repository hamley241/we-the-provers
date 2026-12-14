CHANGES

The word-day/cause mapping and Sunday-first date math are correct; the [Pocket Veto opinion](https://www.govinfo.gov/content/pkg/USREPORTS-279/pdf/USREPORTS-279-655.pdf#page=18) confirms 24 June → 6 July 1926.

1. Stop calling every uncut passage “in force.” Queries covering expired words currently say both “in force today” and “ended by their own terms.” Render: unchanged; remains in text but effect changed; remains in text but expired; superseded; or repealed. Use “effective DATE” for cause dates. Also compare days to `Q.today`, not `Q.end`.

2. Render every exact occurrence, not only `hits[0]`. For example, “be determined” first appears in superseded text but also remains operative elsewhere; the current headline is misleading and does not fulfill the plan’s “every matching provision” requirement.

3. Fix verdict wording. Say “This wording appears in Amendment II,” not “Yes. Amendment II … in force.” Say “not found in the text searched,” not categorically “not in the Constitution.” Do not claim an entire query is from a source when it merely contains a known phrase: “all men are created equal today” currently does that. Jefferson’s actual wording is “a wall of separation between Church & State,” not the entered phrase. Also stop reusing `stateLine()` for close matches—it can output “Yes, in…” after saying the words are not exact.

4. Make the punctuation claim true or qualify it. Curly apostrophes and hyphens are not ignored: `executing it’s inspection Laws` misses exact text containing `it's`, and `two-thirds` becomes a one-word “short” query. Normalize these consistently in Python and JavaScript. Handle/test numeric forms too: `25 Years` currently says there is no close wording despite “twenty five Years.”

5. Replace “any date” with the disclosed snapshot range: the control silently ends at 1 May 2026. Also remove “with each word … marked,” because the linked explorer defaults to hiding superseded words; say users can turn that display on.

6. Strengthen the self-test with modified, expired, partial, delayed-effective-date, mixed duplicate-status, curly-apostrophe, hyphen, numeric, common-word, and KNOWN-with-extra-words cases. Add tests for rendered verdicts and actual-date/hash behavior. The 2,000 random checks pass, but mostly prove consistency with the same generated payload, not equivalence to `check.py`.