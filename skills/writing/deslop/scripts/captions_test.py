"""captions.caption_gap on his 12-16 screens deck: the 6 captions he flagged hold, captions in the screen's words pass.
Run: python3 captions_test.py"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from captions import caption_gap, near, screen_title  # noqa: E402

fx = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "captions-1216.json")))
for p in fx["pairs"]:
    gap = caption_gap(p["caption"], p["screen"])
    assert bool(gap) == p["held"], (p["caption"], gap)
assert sum(p["held"] for p in fx["pairs"]) == 6
assert caption_gap("Lola at her kitchen", "LOLA") == [], "a screen with under 3 words read is not judged"
assert near("circie", "circle") and not near("ask", "asks")
assert screen_title("9:41\n<\nSkip for Now\nWho is part of your story?\nChoose all that apply.") == "Who is part of your story"
print("captions_test: ok")
