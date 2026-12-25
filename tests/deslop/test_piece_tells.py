import json
import os
import subprocess
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS = os.path.abspath(os.path.join(HERE, "..", "..", "skills", "writing", "deslop", "hooks"))
sys.path.insert(0, HOOKS)
from piece_tells import check_piece_tells, check_provenance_dates  # noqa: E402
import copy_slop_hook as H  # noqa: E402

# Author notes on reviewed pieces, 12-20 to 12-24: mm-dd dates on deck slides, a "the short answer" heading in a doc.
DATES = ("Phase 2 lands 12-24, then the review.", "Shipped on 12-22.", "as of 12-20", "sent 12-17",
         "his 12-23 10:23pm words", "lands 12-24 then the review", "Moved on 12-24, then the new plan",
         "our 12-17 call", "Launch on 12-24\nOwner: Sam", "Notes 12-23 10:23pm")
PLAIN = ("Teams of 10-12 people work best.", "It takes 05-10 minutes.", "Ships Dec 24.", "2026-12-24 release",
         "Call 0917-123-4567", "Version 1.0-12 is live", "We meet from 10-12 on Monday.", "Open 10-12:30 daily",
         "after 10-12 weeks", "grew by 10-12%", "Before 10-12 people sign up", "starting 08-12 years old", "live 01-05 days",
         "The team ships 10-12 features a month", "Based on 10-12 interviews", "Focus on 10-12 key accounts",
         "09-12 - Workshop", "10-12: Opening remarks", "Ages (10-12)", "Recommended group size (10-12)", "Interviews (05-10)",
         "Workshop 09-11, 1pm lunch", "Morning session 09-12\n1pm Lunch", "Workshop 09-12, 12:30pm lunch", "Workshop 09-13, 12:30pm lunch", "Ages 10-14 at 4pm",
         "Focus on 10-15 Key Accounts", "Based on 10-20 Interviews", "Grow revenue by 10-12 in Q1", "Hire by 10-15 for the pilot",
         "Grow revenue by 10-12.", "Shipped on 12-01", "Grow the team by 10-15.", "Cut churn by 10-20 or more", "Hire by 10-15 to staff the pilot",
         "Focus on 10-15 or more key accounts", "Based on 10-20 or so interviews", "after 10-14 or more days", "We sent 10-20 to each reviewer", "Support is live 09-17, Monday to Friday", "Open until 10-18.",
         "SCOPE OF WORK\nTwo modules for 12 months", "CHANGE\nCOST (VAT-ex)")


class PieceTells(unittest.TestCase):
    def setUp(self):
        os.environ["DESLOP_HOUSE"] = "1"

    def tearDown(self):
        os.environ.pop("DESLOP_HOUSE", None)

    def test_house_rule_only(self):
        os.environ.pop("DESLOP_HOUSE", None)
        self.assertFalse(check_piece_tells("Contract signed on 12-15."))

    def test_log_dates_block(self):
        for t in DATES:
            self.assertTrue(check_piece_tells(t), t)

    def test_counts_slots_and_ages_pass(self):
        for t in PLAIN:
            self.assertFalse(check_piece_tells(t), t)

    def test_doc_mode_only(self):
        # the author's own chat sends write dates as 11-19, so chat, email and ticket sends keep passing them
        line = "Phase 2 lands 12-24, then the review."
        self.assertTrue(H.run_send_checks(line, "doc"))
        self.assertFalse(H.run_send_checks(line, "chat"))
        self.assertFalse(H.run_send_checks(line, "prose"))

    def test_doc_send_end_to_end(self):
        # a doc write's intent says "his 12-23 note" to the tool, not to the doc's readers; its content and title do
        def send(tool_input):
            p = subprocess.run(["python3", os.path.join(HOOKS, "copy_slop_hook.py")], capture_output=True, text=True,
                               input=json.dumps({"tool_name": "mcp__claude_docs__update", "tool_input": tool_input}))
            return p.returncode, "date written as our logs write it" in p.stderr
        self.assertEqual(send({"intent": "apply his 12-23 note to the plan", "content": "We ship the plan in March with the clinic team."}), (0, False))
        self.assertEqual(send({"intent": "update the plan", "content": "Phase 2 lands 12-24, then the review."}), (2, True))
        self.assertEqual(send({"name": "Revamp plan, lands 12-24", "content": "We ship the plan in March with the clinic team."}), (2, True))

    def test_short_answer_label(self):
        for t in ("## The short answer", "The short answer: we ship in March.", "**Short version:** two weeks", "The short answer - no",
                  "Here's the short answer: yes"):
            self.assertTrue(H.check_banned_phrases(t), t)
        for t in ("Give a short answer to each question.", "the answer is short", "a shorter version ships first",
                  "The short version is 30 seconds for reels.", "The long version is in the appendix.",
                  "quick version is up, check it", "Quick version-control tips", "The short answer-key"):
            self.assertFalse(H.check_banned_phrases(t), t)



class ProvenanceDates(unittest.TestCase):
    # 12-21 note on a client proposal: a piece that leans on a past meeting the reader never saw
    LEANS = ("based on what we shared last oct 23", "We shared a first look with the client on October 27.",
             "As presented in Sept 4, the plan holds.", "Per our Oct 23 deck, we propose two phases.",
             "We shared the deck on October 27th.", "Since our Oct 23rd deck, the scope has not moved.",
             "As we discussed on Oct 23, the plan holds.", "- We shared the deck on Oct 23", "We also shared the deck on Oct 23.",
             "We've shared the deck on Oct 23.", "As discussed in our Oct 23 call, phase 1 starts first.",
             "We presented both concepts on Oct 23 and the client picked one.", "We shared the deck on Oct 23 with your team.",
             "As we discussed on Oct 23 with Maria, the plan holds.", "We presented in Sept 4 and the client agreed.",
             "Last week we shared the deck on Oct 23.", "Then we presented both concepts on Oct 23.",
             "We sent the deck to your team on Oct 23.", "We presented the plan to the board on Oct 23.",
             "We presented the concepts for your team on Oct 23.")
    PLAIN = ("We agreed on decision 2.", "We aligned on market 3 first.", "Ships Dec 24.", "Phase 2 starts March 3.",
             "We sent 10 invites.", "Contract signed on 12-15.", "Final concepts presented on Jan 15.",
             "Invoices are sent on June 1.", "Kickoff: the Jan 15 workshop", "We will present on Jan 15.",
             "Final files ship after the Jan 15 workshop.", "In the Jan 15 workshop we walk the team through both concepts.",
             "Outputs from the Jan 15 workshop feed phase 2.",
             "We shared both concepts and the final review is on Jan 15.", "Revisions you sent by Friday land on Jan 15.",
             "Assets you sent by Friday go to print on Jan 15.", "Content they shared at kickoff goes live on Jan 15.",
             "We agreed to launch on Jan 15.", "They agreed to sign on Feb 3.",
             "Final files ship following our Jan 15 workshop.", "We shared both concepts before the final review on Jan 15.",
             "We aligned on scope before kickoff on Jan 15.", "We sent the brief so kickoff starts on Jan 15.", "We presented in March 3 concepts, and the client picked one.")

    def test_leaning_lines_block_with_house_off(self):
        env = {k: v for k, v in os.environ.items() if k != "DESLOP_HOUSE"}
        env["DESLOP_DATA"] = "/nonexistent-deslop-data"
        with mock.patch.dict(os.environ, env, clear=True):
            for t in self.LEANS:
                self.assertTrue(check_piece_tells(t), t)

    def test_plain_lines_pass(self):
        for t in self.PLAIN:
            self.assertFalse(check_provenance_dates(t), t)

    def test_chat_mode_skips_it(self):
        # a chat to someone who was in the meeting is fine; only docs others read get this check
        line = "we agreed on Dec 3."
        self.assertTrue([h for h in H.run_send_checks(line, "doc") if "past meeting" in h[1]])
        self.assertFalse([h for h in H.run_send_checks(line, "chat") if "past meeting" in h[1]])

if __name__ == "__main__":
    unittest.main()
