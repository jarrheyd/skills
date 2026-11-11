#!/bin/sh
# sloplint.sh: gates 20, 48 and 24b are dropped from the lines and the counts; real FAILs still fail.
cd "$(dirname "$0")" || exit 1
fail=0
out=$(sh sloplint.sh fixtures/sloplint/clean.html --scope page); rc=$?
printf '%s\n' "$out" | grep -q '^sloplint: 0 FAIL' && [ $rc = 0 ] || { echo "clean page not clean: $out"; fail=1; }
out=$(sh sloplint.sh fixtures/sloplint/literal-color.html --scope page); rc=$?
printf '%s\n' "$out" | grep -q '^sloplint: 0 FAIL' && [ $rc = 0 ] || { echo "literal color should be dropped: $out"; fail=1; }
out=$(SLOPLINT_ALL=1 sh sloplint.sh fixtures/sloplint/literal-color.html --scope page); rc=$?
printf '%s\n' "$out" | grep -q '^sloplint: 1 FAIL' && [ $rc = 1 ] || { echo "SLOPLINT_ALL lost gate 48: $out"; fail=1; }
out=$(sh sloplint.sh fixtures/sloplint/hidden-at-rest.html --scope page); rc=$?
printf '%s\n' "$out" | grep -q ' FAIL 62 ' && [ $rc = 1 ] || { echo "hidden-at-rest heading not caught: $out"; fail=1; }
out=$(sh sloplint.sh fixtures/sloplint/fail-no-reflex.html --scope page); rc=$?
printf '%s\n' "$out" | grep -q '^sloplint: 1 FAIL, ' && [ $rc = 1 ] || { echo "count with no REFLEX line kept dropped gates: $out"; fail=1; }
[ $fail = 0 ] && echo "sloplint_test: ok"; exit $fail
