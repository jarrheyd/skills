# python3 scripts/coined_terms_test.py: a flagged word the draft defines passes; one it doesn't stays flagged (his rule 11-15)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'hooks'))
import copy_slop_hook as c
filler = ' '.join(['word'] * 200)
assert c.check_word_density('The harness runs it. Then the harness checks it. ' + filler), 'undefined term still flagged'
assert not c.check_word_density('I call that layer the meta harness, the checks on top. The harness runs it. ' + filler), 'defined term passes'
assert c.check_word_density('We leverage synergy. We leverage it again. ' + filler), 'other words still flagged'
print('ok')
