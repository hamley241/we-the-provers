#!/usr/bin/env bash
# All Python and JavaScript checks, in dependency order. Also regenerates the generated files.
# Exit 0 only if each tool passes. Lean is not run here: see tools/verify.sh and `lake build`.
set -u
cd "$(dirname "$0")/.."
fail=0
run() {
  out=$("$@" 2>&1); code=$?
  printf '[%s] %s :: %s\n' "$([ $code -eq 0 ] && echo ok || echo FAIL)" "$*" "$(echo "$out" | tail -1 | cut -c1-120)"
  if [ $code -ne 0 ]; then echo "$out" | tail -25; fail=1; fi
}
run python3 tools/check.py            # replay, supersession map, citations, model arithmetic; writes USC/Text.lean
run python3 -I tools/collate.py       # text witnesses vote on each word
run python3 tools/textvote.py         # FAIL if our text is an outlier in a place that is not accepted
run python3 -I tools/official.py      # supersession map against official prints
run python3 tools/rules.py            # 473 rules: exact quotations, coverage; writes data/powers.json
run python3 tools/gen_rules.py        # writes USC/Rules/
run python3 tools/bills.py --json     # amendment language, charter tests, lint; writes data/expected.json
run python3 tools/bills.py
run python3 tools/mutation.py --json  # broken histories must fail; writes data/mutation.json
run python3 tools/mutation.py
run python3 tools/gen_bills.py        # writes USC/Charter.lean, USC/Bills/, USC/Tests/
run python3 tools/cases.py            # each Lean model theorem has a Python check
run python3 tools/fidelity_check.py   # deviation register; writes USC/Tests/Fidelity.lean (the fixed counterexamples)
run bash tools/cases_selftest.sh      # a manifest without the domain runs_to (a callable) fails tools/cases.py
run python3 tools/tour.py             # the Guided tour: facts, quotes and theorem names (data/tour.json)
run python3 tools/history.py          # the models against 60 elections, 27 ratifications, 47 presidencies
run python3 tools/agree_dump.py       # writes data/agree.json
run node tools/expected_check.mjs     # second engine (Node)
run node tools/agree.mjs              # third engine (site/engine.js) against the Python engine
run python3 site/build.py             # writes site/index.html
run python3 -I launch/build.py       # writes launch/index.html (the We the Provers page)
run bash tools/page_fresh_selftest.sh  # the page freshness check (tools/reproduce.sh) fails on a stale page
run python3 tools/tour.py --page      # the Guided tour in the built page: payload, quotes, views, no second copy
run node tools/tour_controls.mjs      # the six tour calculators in the built page, headless, on the boundary inputs
run node tools/agree.mjs --page       # the engine and data inside the built page
run node tools/quote_selftest.mjs     # the quote checker of the launch page, on the data inside launch/index.html
run bash tools/selftest_isolation.sh      # a self-test whose copy step fails stops and changes no file of the real tree
run python3 tools/statements.py --check   # no Lean statement changed without a record
run python3 tools/pins.py --check         # LAST: no data file changed without a record
[ $fail -eq 0 ] && echo "RESULT: all checks passed" || echo "RESULT: FAIL"
exit $fail
