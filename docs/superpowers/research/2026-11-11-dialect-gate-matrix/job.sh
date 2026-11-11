#!/bin/sh
# job.sh NAME "sender reader" ...   one job: its own cache and run directory, cells in sequence, both dialects.
name=$1; shift
export DIALECT_GATE_OMLX_KEY=dummy-key
cd "$HOME/src/sys/agent-mail/.worktrees/dialects" || exit 1
base=$HOME/.cache/dialect-gate/pilot2
for pair in "$@"; do
  set -- $pair
  for d in dense-1 free-1; do
    echo "== $(date -u +%H:%M:%SZ) $d $1 -> $2"
    python3 -I dialects/dialect-gate run --dialect dialects/$d.md --sender "$1" --reader "$2" --seed 1 --count 30 --out "$base/$name" --cache "$base/calls-$name.jsonl" 2>&1 | head -2
  done
done
echo "== $(date -u +%H:%M:%SZ) done"
