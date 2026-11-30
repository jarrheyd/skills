import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from shape_tells import check_internal_notes

def test_flags_his_example():
    assert check_internal_notes("Step 3: pay\nNo screenshot: needs a submitted test booking\n")

def test_flags_variants():
    for line in ["- TODO: add the link", "(Screenshot pending: staging down)", "**Note to self:** ask Dan", "| No image yet - waiting on Dan |"]:
        assert check_internal_notes(line), line

def test_leaves_reader_copy():
    for line in ["No screenshot is needed for this step.", "Take a screenshot of the receipt.", "The todo list shows your tasks:", "No photo ID needed at the door"]:
        assert not check_internal_notes(line), line
