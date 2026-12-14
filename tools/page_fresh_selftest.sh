#!/usr/bin/env bash
# tools/page_fresh.sh must fail on a stale page. In a scratch copy of the repository (tools/selftest_copy.sh): the
# check passes on the copy as it is, fails after a change of reports/lean-build.md without a rebuild (the case of
# commit 0dd9aae), fails after a change of site/index.html, and passes again after `python3 site/build.py`. The same
# for the launch page: it fails after a change of launch/index.html or of launch/page.html without a rebuild.
set -euo pipefail
cd "$(dirname "$0")/.."
source tools/selftest_copy.sh
fail=0
expect() { # $1 0 (pass) or 1 (fail), $2 the case
  if bash tools/page_fresh.sh >/dev/null 2>&1; then got=0; else got=1; fi
  if [ "$got" = "$1" ]; then echo "[ok] $2"; else echo "[FAIL] $2"; fail=1; fi
}
expect 0 "the check passes on the page as it is"
cp reports/lean-build.md "$tmp/lean-build.md"
echo "A new line of the record." >> reports/lean-build.md
expect 1 "the check fails when reports/lean-build.md changes and the page is not rebuilt"
python3 site/build.py >/dev/null
expect 0 "the check passes after python3 site/build.py"
cp "$tmp/lean-build.md" reports/lean-build.md
python3 site/build.py >/dev/null
printf ' ' >> site/index.html
expect 1 "the check fails when site/index.html changes"
python3 site/build.py >/dev/null
expect 0 "the check passes after the site page is rebuilt"
printf ' ' >> launch/index.html
expect 1 "the check fails when launch/index.html changes"
python3 -I launch/build.py >/dev/null
expect 0 "the check passes after python3 -I launch/build.py"
sed -i.bak 's/What this is not/What this is NOT/' launch/page.html && rm -f launch/page.html.bak
expect 1 "the check fails when launch/page.html changes and the page is not rebuilt"
[ $fail -eq 0 ] && echo "RESULT: all checks passed" || echo "RESULT: FAIL"
exit $fail
