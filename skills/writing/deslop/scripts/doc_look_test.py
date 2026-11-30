#!/usr/bin/env python3
"""doc_audit.look_hits on hand-made deck JSON. Run: python3 doc_look_test.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doc_audit as A  # noqa: E402

W, H = 9144000, 5143500
size = {"pageSize": {"width": {"magnitude": W}, "height": {"magnitude": H}}}


def rgb(r, g, b):
    return {"solidFill": {"color": {"rgbColor": {"red": r / 255, "green": g / 255, "blue": b / 255}}}}


def box(words, w=W // 2, h=H // 3):
    return {"objectId": "t", "size": {"width": {"magnitude": w}, "height": {"magnitude": h}}, "transform": {"scaleX": 1, "scaleY": 1},
            "shape": {"text": {"textElements": [{"textRun": {"content": " ".join(["word"] * words)}}]}}}


def img(w, h):
    return {"objectId": "i", "size": {"width": {"magnitude": w}, "height": {"magnitude": h}}, "transform": {"scaleX": 1, "scaleY": 1}, "image": {}}


def slide(els, bg=None, layout=None):
    s = {"objectId": "s", "pageElements": els, "slideProperties": {"layoutObjectId": layout} if layout else {}}
    if bg:
        s["pageProperties"] = {"pageBackgroundFill": bg}
    return s


CASES = [
    ("cream own background", {"slides": [slide([box(5)], rgb(250, 247, 240))]}, 1),
    ("white background", {"slides": [slide([box(5)], rgb(255, 255, 255))]}, 0),
    ("cool gray background", {"slides": [slide([box(5)], rgb(244, 245, 247))]}, 0),
    ("cream from the layout", {"slides": [slide([box(5)], layout="L1")],
                               "layouts": [{"objectId": "L1", "pageProperties": {"pageBackgroundFill": rgb(245, 241, 232)}}]}, 1),
    ("cream full-slide rectangle", {"slides": [slide([{"objectId": "r", "size": {"width": {"magnitude": W}, "height": {"magnitude": H}},
                                                       "transform": {"scaleX": 1, "scaleY": 1},
                                                       "shape": {"shapeProperties": {"shapeBackgroundFill": rgb(253, 246, 227)}}}])]}, 1),
    ("80 words, no picture", {"slides": [slide([box(80)])]}, 1),
    ("80 words with a screenshot", {"slides": [slide([box(80), img(W // 2, H // 2)])]}, 0),
    ("80 words over a full-bleed background image only", {"slides": [slide([img(W, H), box(80)])]}, 1),
    ("40 words, no picture", {"slides": [slide([box(40)])]}, 0),
    ("skipped wordy slide", {"slides": [dict(slide([box(120)]), slideProperties={"isSkipped": True})]}, 0),
]
fail = 0
for name, deck, want in CASES:
    got = len(A.look_hits({**size, **deck}))
    if got != want:
        fail = 1
        print(f"FAIL {name}: want {want} got {got}")
print("doc_look_test: ok" if not fail else "doc_look_test: FAIL")
sys.exit(fail)
