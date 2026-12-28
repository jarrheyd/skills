#!/bin/sh
# Runs the tests that live next to each skill (hooks/test_*.py, scripts/*_test.py, sloplint_test.sh, *.test.mjs),
# which the tests/ globs in package.json do not reach. Any failure fails the run.
cd "$(dirname "$0")/.." || exit 1
fail=0
for f in skills/*/*/hooks/test_*.py skills/*/*/scripts/*_test.py; do
  [ -f "$f" ] || continue
  python3 "$f" >/dev/null 2>&1 || { echo "FAIL $f"; fail=1; }
done
for f in skills/*/*/scripts/*_test.sh; do
  [ -f "$f" ] || continue
  sh "$f" >/dev/null 2>&1 || { echo "FAIL $f"; fail=1; }
done
node --test skills/*/*/scripts/*.test.mjs >/dev/null 2>&1 || { echo "FAIL skill .test.mjs"; fail=1; }
[ "$fail" = 0 ] && echo "skill-local tests ok"
exit $fail
