#!/usr/bin/env python3
"""A product named with a jargon word ("Acme Nexus") passes when its prefix is in DESLOP_PRODUCT_PREFIXES; bare "nexus" still fails."""
import os, re, sys
os.environ["DESLOP_PRODUCT_PREFIXES"] = "acme"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks"))
import copy_slop_hook as H
pat = next(p for p, m in H.WEAK_PHRASES if "jargon-as" in m)
for text, flagged in [("provider payouts with Acme Nexus", False), ("the nexus of care", True)]:
    assert bool(re.search(pat, text)) == flagged, text
print("ok")
