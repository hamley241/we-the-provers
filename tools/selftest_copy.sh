# Sourced (not run) by each self-test that changes files: tools/audit_selftest.sh, tools/model_correspondence_selftest.sh,
# tools/scanner_selftest.sh. Call it from the repository root under `set -euo pipefail`. It copies the repository to
# "$tmp/repo", goes into the copy, and stops the self-test unless the current directory is the copy: a self-test must
# never change the real tree. A trap removes the copy.
# SELFTEST_BREAK=copy (the copy fails) or SELFTEST_BREAK=cd (the `cd` stays in the repository) is only for
# tools/selftest_isolation.sh, which shows that the self-test then stops and changes nothing.
root=$(pwd -P)
tmp=$(mktemp -d)
[ -n "$tmp" ] && [ -d "$tmp" ]
trap 'rm -rf "$tmp"' EXIT
copy=(cp -a . "$tmp/repo")
into="$tmp/repo"
case "${SELFTEST_BREAK:-}" in
  copy) copy=(false) ;;
  cd) into=. ;;
esac
"${copy[@]}"
cd "$into"
here=$(pwd -P)
if [ "$here" != "$(cd "$tmp/repo" && pwd -P)" ] || [ "$here" = "$root" ]; then
  echo "[FAIL] the self-test is not in its copy of the repository ($here): it changes no file"
  echo "RESULT: FAIL"
  exit 1
fi
