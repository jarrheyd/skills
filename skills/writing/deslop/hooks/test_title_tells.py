import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape_tells import check_title_tells


def test_his_flagged_lines_block():
    for line in ("That is the real limit now, more than the tools.", "What goes live, now to March",
                 "Search, preview, and download", "## Behind the numbers and data sources"):
        assert check_title_tells(line + "\n"), line


def test_plain_lines_pass():
    for line in ("what goes live na? lmk", "What goes live in March is the booking flow.",
                 "Search and download work on prod now.", "the real fix is in pr 1811",
                 "Behind schedule by two days because of the UAT block."):
        assert not check_title_tells(line + "\n"), line


if __name__ == "__main__":
    test_his_flagged_lines_block(); test_plain_lines_pass(); print("ok")


def test_deck_captions_1216():
    from shape_tells import check_title_tells, check_deck_captions
    from piece_tells import check_piece_tells
    assert check_deck_captions("Intro 1 of 3") and check_piece_tells("Intro 1 of 3\n")
    assert check_deck_captions("Acme today") and check_piece_tells("Acme today\n")
    for line in ("Step 1 of 3", "Due today", "Open today", "Not today", "Intro 1 of 3", "Acme today"):
        assert not check_title_tells(line + "\n"), line
    assert check_title_tells("Every main screen in Acme today, in order, from the store version.")
    assert check_title_tells("Happy paths first.")
    assert not check_title_tells("name 30 of 30 characters, subtitle 27 of 30")
    assert not check_title_tells("We go through the screens in order on the call")
