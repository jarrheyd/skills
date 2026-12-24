import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from piece_tells import check_piece_tells
import copy_slop_hook as H

# His notes on To review items, 12-20 to 12-24 (job Jmy1vcn5e015c): mm-dd dates on deck slides and
# a "the short answer" heading in a client doc. SOW section headings in caps pass (no eyebrow check in plain text).
DATES = ("Phase 2 lands 12-24, then the review.", "Moved 12-24: the runner plan", "his 12-23 10:23pm words",
         "Shipped on 12-22.", "Next review (12-28)", "12-24: booking flow live", "Review 12-28 at 3pm")
PLAIN = ("Teams of 10-12 people work best.", "It takes 05-10 minutes.", "Ships Dec 24.", "2026-12-24 release",
         "Call 0917-123-4567", "ACME\nFlex Savings", "| NAME | ROLE |\n| Ana | PM |", "# FLEX SAVINGS\nWe build it in four months.",
         "NOTE\nThis is a sentence that ends.", "SCOPE OF WORK\nTwo modules for 12 months", "CHANGE\nCOST (VAT-ex)", "Version 1.0-12 is live", "We meet from 10-12 on Monday.", "Open 10-12:30 daily",
         "after 10-12 weeks", "grew by 10-12%", "Before 10-12 people sign up", "starting 08-12 years old", "live 01-05 days",
         "09-12 - Workshop", "Schedule:\n10-12 - Opening", "Ages (10-12)")


def test_piece_tells_block_his_lines():
    for t in DATES:
        assert check_piece_tells(t), t


def test_piece_tells_pass_plain_lines():
    for t in PLAIN:
        assert not check_piece_tells(t), (t, check_piece_tells(t))


def test_doc_mode_only():
    # his own chat sends write dates as 11-19, so chat, email and ticket sends keep passing them
    line = "Phase 2 lands 12-24, then the review."
    assert H.run_send_checks(line, "doc")
    assert not H.run_send_checks(line, "chat")
    assert not H.run_send_checks(line, "prose")


def test_short_answer_label():
    for t in ("## The short answer", "The short answer: we ship in March.", "**Short version:** two weeks", "Here's the short answer: yes"):
        assert H.check_banned_phrases(t), t
    for t in ("Give a short answer to each question.", "the answer is short", "a shorter version ships first",
              "The short version is 30 seconds for reels.", "The long version is in the appendix.", "quick version is up, check it",
              "Quick version-control tips", "The short answer-key"):
        assert not H.check_banned_phrases(t), t


if __name__ == "__main__":
    test_piece_tells_block_his_lines(); test_piece_tells_pass_plain_lines(); test_doc_mode_only(); test_short_answer_label(); print("ok")
