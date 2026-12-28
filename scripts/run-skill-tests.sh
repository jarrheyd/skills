#!/bin/sh
# Runs the node tests that live next to each skill (*.test.mjs), which the tests/ glob in package.json does not reach.
# The Python and shell tests next to each skill run from tests/test_colocated.py. Any failure fails the run.
cd "$(dirname "$0")/.." || exit 1
fail=0
node --test skills/*/*/scripts/*.test.mjs >/dev/null 2>&1 || { echo "FAIL skill .test.mjs"; fail=1; }
[ "$fail" = 0 ] && echo "skill-local tests ok"
exit $fail
