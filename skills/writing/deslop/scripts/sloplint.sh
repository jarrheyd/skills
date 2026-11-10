#!/bin/sh
# Static page check from Hallmark (github.com/Nutlope/hallmark @ 407fa68, MIT, vendored 11-11).
# Runs on .html/.css/.jsx/.tsx/.vue/.svelte/.astro. Drops gate 20 (Hallmark's own CSS stamp, not ours)
# and takes it out of the summary count too (11-11 fix: the count kept it, so a clean page read "1 FAIL").
# --render is not available here: it needs a browser; use the design gate's screenshot step instead.
# Exit 1 when any FAIL remains.
raw=$(node "$(dirname "$0")/vendor/hallmark-sloplint.mjs" "$@" 2>&1)
dropped=$(printf '%s\n' "$raw" | grep -c ' FAIL 20 ')
printf '%s\n' "$raw" | grep -v ' FAIL 20 ' | awk -v d="$dropped" '
  /^sloplint: [0-9]+ FAIL/ { n = $2 - d; sub(/^sloplint: [0-9]+ FAIL/, "sloplint: " n " FAIL") }
  { print }'
printf '%s\n' "$raw" | grep ' FAIL ' | grep -qv ' FAIL 20 ' && exit 1 || exit 0
