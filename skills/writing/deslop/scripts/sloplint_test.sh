#!/bin/sh
# sloplint.sh: gate 20 is dropped from the lines and the count; real FAILs still fail.
cd "$(dirname "$0")" || exit 1
fail=0
out=$(sh sloplint.sh fixtures/sloplint/clean.html --scope page); rc=$?
printf '%s\n' "$out" | grep -q '^sloplint: 0 FAIL' && [ $rc = 0 ] || { echo "clean page not clean: $out"; fail=1; }
out=$(sh sloplint.sh fixtures/sloplint/literal-color.html --scope page); rc=$?
printf '%s\n' "$out" | grep -q '^sloplint: 1 FAIL' && [ $rc = 1 ] || { echo "literal color not caught: $out"; fail=1; }
[ $fail = 0 ] && echo "sloplint_test: ok"; exit $fail
