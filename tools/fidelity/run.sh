#!/bin/bash
# Run the two blind Codex calls for one unit. Usage: tools/fidelity/run.sh PACKETDIR UNIT
# Codex runs read-only in an empty folder, so it sees only the prompt.
set -eu
P=$1; U=$2; HERE=$(cd "$(dirname "$0")" && pwd)
EMPTY=$(mktemp -d)
prompt() { awk -v s="$1" '$0=="## "s{f=1;next} /^## /{f=0} f' "$HERE/prompts.md"; }
fill() { python3 -I -c '
import sys; t=sys.stdin.read()
for k,f in zip(sys.argv[1::2],sys.argv[2::2]): t=t.replace("<<<"+k+">>>", open(f).read().strip())
print(t)' "$@"; }
cd "$EMPTY"
# Call 1 sees only the clause; an answer that is already there (the same clause) is used again.
if [ ! -s "$P/$U.call1.json" ]; then
  prompt "Call 1 (the clause only)" | fill CLAUSE "$P/$U.clause.txt" > "$P/$U.call1.prompt"
  codex exec -s read-only --skip-git-repo-check -m gpt-5.6-sol -c model_reasoning_effort=high -o "$P/$U.call1.json" "$(cat "$P/$U.call1.prompt")" < /dev/null > "$P/$U.call1.log" 2>&1
fi
if [ -f "$P/$U.role.txt" ]; then
  prompt "Call 2 with a role (the clause, the reader's meaning, the role and the code)" | fill CLAUSE "$P/$U.clause.txt" MEANING "$P/$U.call1.json" ROLE "$P/$U.role.txt" CODE "$P/$U.code.lean" > "$P/$U.call2.prompt"
else
  prompt "Call 2 (the clause, the reader's meaning and the code)" | fill CLAUSE "$P/$U.clause.txt" MEANING "$P/$U.call1.json" CODE "$P/$U.code.lean" > "$P/$U.call2.prompt"
fi
codex exec -s read-only --skip-git-repo-check -m gpt-5.6-sol -c model_reasoning_effort=high -o "$P/$U.call2.json" "$(cat "$P/$U.call2.prompt")" < /dev/null > "$P/$U.call2.log" 2>&1
rmdir "$EMPTY"; echo "$U done"
