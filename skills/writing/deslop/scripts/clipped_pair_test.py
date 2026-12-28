"""The real question: does the clipped-pair rule stop slogan pairs without blocking plain status lines?
This checks the rule on known lines only; the full copy hook tests cover the rest."""
import sys, unittest, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hooks"))
from abstract_tells import check_clipped_pair

class ClippedPair(unittest.TestCase):
    def test_slogans_block(self):
        for t in ["Maria books appointment. Bea gets the plan.", "3 steps. 1 product."]:
            self.assertTrue(check_clipped_pair(t), t)
    def test_status_and_steps_pass(self):
        for t in ["Wrong code. 2 tries left.", "Three failed on login. Fix the selector and rerun."]:
            self.assertEqual(check_clipped_pair(t), [], t)

if __name__ == "__main__":
    unittest.main()
