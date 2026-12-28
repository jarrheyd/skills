#!/bin/sh
# Static page check from Hallmark (github.com/Nutlope/hallmark @ 407fa68, MIT, vendored 11-11).
# Runs on .html/.css/.jsx/.tsx/.vue/.svelte/.astro. --render is not available here: it needs a
# browser; use the design gate's screenshot step instead. Exit 1 when any FAIL remains.
#
# Dropped from the lines and the counts:
#   FAIL 20   Hallmark's own CSS stamp, not ours.
#   FAIL 48   color literal outside tokens, and REFLEX 24b, off the 4px spacing scale.
#             11-11 head-to-head on the Agos brand page, the InTown town page and the standards
#             grill app: 43 of 66 FAILs and 80 of 87 REFLEXes were these two, none a real defect
#             (mask #000, scrim rgba, our spacing is not on a 4px scale). SLOPLINT_ALL=1 keeps them.
drop=' (FAIL 20|FAIL 48|REFLEX 24b) '
[ "${SLOPLINT_ALL:-0}" = 1 ] && drop=' FAIL 20 '
raw=$(node "$(dirname "$0")/vendor/hallmark-sloplint.mjs" "$@" 2>&1); rc=$?
df=$(printf '%s\n' "$raw" | grep -E "$drop" | grep -c ' FAIL ')
dr=$(printf '%s\n' "$raw" | grep -E "$drop" | grep -c ' REFLEX ')
printf '%s\n' "$raw" | grep -Ev "$drop" | awk -v f="$df" -v r="$dr" '
  /^sloplint: [0-9]+ FAIL/ {
    split($0, w, " "); nf = w[2] - f
    sub(/^sloplint: [0-9]+ FAIL/, "sloplint: " nf " FAIL")
    if (match($0, /, [0-9]+ REFLEX/)) { nr = substr($0, RSTART + 2, RLENGTH - 9) - r
      sub(/, [0-9]+ REFLEX/, nr > 0 ? ", " nr " REFLEX" : "") } }
  { print }'
# a crash, a bad path or a missing node passes through, so it never reads as a pass: the linter exits non-zero
# with no FAIL line in its output
[ "$rc" -gt 1 ] && exit "$rc"
[ "$rc" -ne 0 ] && ! printf '%s\n' "$raw" | grep -q ' FAIL ' && ! printf '%s\n' "$raw" | grep -q '^sloplint: ' && exit "$rc"
printf '%s\n' "$raw" | grep ' FAIL ' | grep -Eqv "$drop" && exit 1 || exit 0
