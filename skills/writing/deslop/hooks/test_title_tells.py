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
