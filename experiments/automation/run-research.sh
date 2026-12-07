#!/usr/bin/env bash
# Runs one unattended research session with Claude Code, then exits.
# macOS and Linux version of run-research.ps1; same instructions and permissions.
#
# The session may read the repo, search and read the web, run curl, and write
# only under experiments/research/. Logs go to experiments/outputs/automation/
# (git-ignored). A lock file stops two runs from overlapping.
#
# Schedule it with cron, for example every 5 hours:
#   0 */5 * * * /bin/bash "/full/path/to/experiments/automation/run-research.sh"
# cron starts with a minimal PATH, so set CLAUDE_BIN to the full path of
# `claude` (find it with `command -v claude`) if the log says it was not found.
set -euo pipefail

STALE_LOCK_MINUTES=360

here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
out="$repo/experiments/outputs/automation"
lock="$out/run.lock"
mkdir -p "$out"

# Exit if another run is still going; clear a lock left by a crashed run.
if [ -f "$lock" ]; then
  if [ -z "$(find "$lock" -mmin +"$STALE_LOCK_MINUTES")" ]; then
    echo "Another run is in progress; exiting."
    exit 0
  fi
  rm -f "$lock"
fi

claude_bin="${CLAUDE_BIN:-$(command -v claude || true)}"
if [ -z "$claude_bin" ]; then
  echo "The claude command was not found; set CLAUDE_BIN to its full path." >&2
  exit 1
fi

stamp="$(date +%Y-%m-%d_%H%M%S)"
log="$out/run-$stamp.log"
echo "$stamp" > "$lock"
trap 'rm -f "$lock"' EXIT

cd "$repo"
echo "Started $stamp in $repo" > "$log"
set +e
"$claude_bin" -p "Read experiments/automation/research-instructions.md and follow it exactly." \
  --permission-mode dontAsk \
  --allowedTools Read Glob Grep WebSearch WebFetch "Bash(curl *)" "Edit(experiments/research/**)" \
  >> "$log" 2>&1
code=$?
set -e
echo "Finished $(date +%Y-%m-%d_%H%M%S) with exit code $code" >> "$log"
echo "Log: $log"
exit "$code"
