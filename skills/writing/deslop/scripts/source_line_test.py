"""doc_audit.source_hits: a credits line on a slide holds unless the slide carries a figure. Run: python3 source_line_test.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from doc_audit import source_hits  # noqa: E402

# his 12-16 note: "remove the source on the last part of open street map ... maybe only include it in the data slide about 1.47T spending"
pages = [
    (1, ["2027 Year of Wellness", "Map: OpenStreetMap contributors"], ""),
    (2, ["Filipinos spend more on health", "PHP 1.47T in health spending, 2024", "Source: PSA, Philippine National Health Accounts"], ""),
    (3, ["Clinics we visited", "Sources: our team, December visits"], ""),
    (4, ["The source of the delay was the API"], ""),
]
hits = source_hits(pages, set())
assert [i for i, _ in hits] == [1, 3], hits
assert all("[BLOCK]" in m for _, m in hits)
print("source_line_test: ok")
