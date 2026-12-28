# python3 scripts/body_feelings_test.py: stock body-part feelings block; plain feelings and literal body talk pass (reel DaWHIQCPmLM, 11-16)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'hooks'))
import copy_slop_hook as c
for bad in ['My chest tightened when the deploy failed.', 'There was a knot in my stomach.', 'Her heart sank at the number.', 'His jaw clenched.']:
    assert c.check_body_feelings(bad), bad
for ok in ['i was nervous about the deploy', 'my chest x-ray came back fine', 'the throat lozenges ran out', 'heart rate data from the watch']:
    assert not c.check_body_feelings(ok), ok
print('ok')
