#!/bin/sh
# Static page check from Hallmark (github.com/Nutlope/hallmark @ 407fa68, MIT, vendored 11-11).
# Runs on .html/.css/.jsx/.tsx/.vue/.svelte/.astro. Drops gate 20 (Hallmark's own CSS stamp, not ours).
# --render is not available here: it needs a browser; use the design gate's screenshot step instead.
# Exit 1 when any FAIL remains.
out=$(node "$(dirname "$0")/vendor/hallmark-sloplint.mjs" "$@" 2>&1 | grep -v ' FAIL 20 ')
printf '%s\n' "$out"
printf '%s\n' "$out" | grep -q ' FAIL ' && exit 1 || exit 0
