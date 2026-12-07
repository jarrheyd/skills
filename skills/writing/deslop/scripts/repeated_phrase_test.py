import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from doc_audit import repeated_phrases

rep = [(i, [f"Item {i} is covered in our product roadmap for 2027 release."], "") for i in range(1, 9)]
hits = repeated_phrases(rep, set())
assert hits and "repeats" in hits[0][1], hits
clean = [(1, ["Booking runs on the clinic app."], ""), (2, ["Payouts settle every Friday."], "")]
assert repeated_phrases(clean, set()) == []
cells = {"Item 1 is covered in our product roadmap for 2027 release."}
assert repeated_phrases(rep[:1], cells) == []
print("ok")

from doc_audit import one_owner_hits
def tbl(rows):
    return {"body": {"content": [{"table": {"tableRows": [{"tableCells": [{"content": [{"paragraph": {"elements": [{"textRun": {"content": c}}]}}]} for c in r]} for r in rows]}}]}}
same = tbl([["Item", "Owner"]] + [[f"Task {i}", "Drew"] for i in range(6)])
assert one_owner_hits(same), "one owner on every row should flag"
mixed = tbl([["Item", "Owner"]] + [[f"Task {i}", n] for i, n in enumerate(["Ana", "Ben", "Cris", "Ana", "Dee", "Eli"])])
assert one_owner_hits(mixed) == []
print("owner ok")

from doc_audit import long_title_hits
deck = [(1, ["Competitor analysis", "body"], ""), (2, ["Rivals who sell bookings and subscriptions to the same patients", "x"], ""), (3, ["Pay per booking or pay a subscription", "y"], "")]
h = long_title_hits(deck, set())
assert [i for i, _ in h] == [2, 3], h
assert long_title_hits([(4, ["Owned, managed, and customized"], "")], set()) == []
assert long_title_hits([(5, ["A very long table cell header text here"], "")], {"A very long table cell header text here"}) == []
print("title ok")
