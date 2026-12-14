#!/usr/bin/env bash
# The pages in the tree must be fresh: site/index.html and launch/index.html must be exactly what
# `python3 site/build.py` and `python3 -I launch/build.py` write from the sources in the tree (data/, reports/, site/,
# launch/, tools/, USC/). tools/all.sh writes the pages again before it checks them, so run this check BEFORE any step
# that rebuilds a page: tools/reproduce.sh (and so CI) runs it first. It builds in a scratch copy and changes no file
# of the tree. Self-test: tools/page_fresh_selftest.sh.
set -uo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d) || exit 1
trap 'rm -rf "$tmp"' EXIT
cp -R data reports site launch tools USC "$tmp/" || { echo "RESULT: FAIL"; exit 1; }
fail=0
for page in site launch; do
  flag=""; [ "$page" = launch ] && flag="-I"
  if ! (cd "$tmp" && python3 $flag "$page/build.py" >"$tmp/$page.log" 2>&1); then
    tail -5 "$tmp/$page.log"; echo "$page/build.py failed in the scratch copy"; fail=1; continue
  fi
  if cmp -s "$page/index.html" "$tmp/$page/index.html"; then
    echo "$page/index.html is what $page/build.py writes from the sources in the tree"
  else
    echo "$page/index.html is stale: run 'python3 $flag $page/build.py' (or 'bash tools/all.sh') and keep $page/index.html"
    fail=1
  fi
done
[ "$fail" -eq 0 ] && echo "RESULT: all checks passed" || { echo "RESULT: FAIL"; exit 1; }
