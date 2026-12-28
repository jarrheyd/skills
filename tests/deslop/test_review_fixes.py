import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
DESLOP = os.path.abspath(os.path.join(HERE, "..", "..", "skills", "writing", "deslop"))
sys.path.insert(0, os.path.join(DESLOP, "hooks"))
import copy_slop_hook as H  # noqa: E402
from piece_tells import check_piece_tells  # noqa: E402
from shape_tells import check_shape_tells  # noqa: E402


class ReviewFixes(unittest.TestCase):
    def test_cream_text_color_is_not_a_background(self):
        from look_rules import cream_hits
        self.assertEqual(cream_hits("--foreground: #f5f1e8; --accent-foreground: #fffbeb;"), [])
        self.assertTrue(cream_hits("--background: #f5f1e8;"))

    def test_product_prefix_skips_word_density(self):
        # The real question: does a product name that holds a flagged word still count as AI filler?
        text = "Acme Nexus ships. Acme Nexus runs. " + "word " * 60
        with mock.patch.object(H, "_PRODUCT_PREFIXES", {"acme"}):
            self.assertEqual(H.check_word_density(text), [])
        self.assertTrue(H.check_word_density(text.replace("Acme ", "")))

    def test_captions_only_block_in_pieces_others_read(self):
        for line in ("Step 2 of 4", "Due today"):
            self.assertFalse(check_shape_tells(line))
            self.assertTrue(check_piece_tells(line))

    def test_sloplint_wrapper_passes_a_crash_through(self):
        d = tempfile.mkdtemp()
        w = os.path.join(d, "sloplint.sh")
        open(w, "w").write(open(os.path.join(DESLOP, "scripts", "sloplint.sh")).read())
        # no vendor/ next to this copy, so node fails to load the linter
        self.assertNotEqual(subprocess.run(["sh", w, d], capture_output=True).returncode, 0)


from unittest import mock  # noqa: E402

if __name__ == "__main__":
    unittest.main()
