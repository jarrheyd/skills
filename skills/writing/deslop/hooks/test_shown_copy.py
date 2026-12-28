# Source lines and sweep headlines in shown copy block (11-25, his ask on the Acme release page).
import json, subprocess, sys, os
HOOK = os.path.join(os.path.dirname(__file__), "copy_slop_hook.py")

def run(path, content):
    ti = {"file_path": path, "content": content}
    p = subprocess.run([sys.executable, HOOK], input=json.dumps({"tool_name": "Write", "tool_input": ti}), capture_output=True, text=True)
    return p.returncode

MOTHERBOARD = "From the Product Tracker, Delivery Timeline, last saved Nov 24, 5:41pm by Jane Doe."

def test_html_source_line_blocks():
    assert run("/tmp/site/releases.html", f"<p class=\"note\">{MOTHERBOARD}</p>") == 2

def test_tsx_source_label_blocks():
    assert run("/tmp/app/Page.tsx", "export const P = () => <p>Source: Jira board ACME</p>;") == 2

def test_py_emitted_html_blocks():
    assert run("/tmp/gen/build_page.py", 'html = f"""<h1>Every Acme release, across all pods</h1>"""\n') == 2

def test_md_sweep_headline_blocks():
    assert run("/tmp/site/landing.md", "# All your releases in one place\n\nShip dates for Acme.\n") == 2

def test_py_comment_and_docstring_pass():
    src = '"""Source: Product Tracker, last saved by Jane Doe."""\n# Data from the tracker sheet\nx = 1\n'
    assert run("/tmp/gen/build_page.py", src) == 0

def test_sources_note_passes():
    assert run("/tmp/vault/SOURCES.md", f"- {MOTHERBOARD}\n") == 0

def test_meta_note_passes():
    assert run("/tmp/vault/_meta/notes.md", "Source: Product Tracker tab.\n") == 0

def test_plain_page_passes():
    assert run("/tmp/site/releases.html", "<h1>Acme releases</h1><p>Last deploy before the freeze is Dec 11.</p>") == 0

def test_cli_print_passes():
    assert run("/tmp/tools/daily.py", 'print(f"Source: {source_type}")\n') == 0

def test_md_runsheet_sources_line_passes():
    assert run("/tmp/vault/_prep/runsheet.md", "Sources: the 11-19 minutes and the jobs list.\n") == 0


def test_comma_pair_headline_blocks():
    from copy_slop_hook import check_shown_copy
    page = '<main><h1>Go-lives, November to March</h1><h2>Your data, your way</h2></main>'
    hits = check_shown_copy(page, '/tmp/x/index.html')
    assert sum('Comma-pair headline' in m for _, m in hits) == 2


def test_plain_and_place_headings_pass():
    from copy_slop_hook import check_shown_copy
    page = '<h1>Acme roadmap</h1><h2>Cebu, Philippines</h2><h2>Hi team, here is the plan.</h2><h3>Paying with Acme Pay</h3>'
    hits = check_shown_copy(page, '/tmp/x/index.html')
    assert not any('Comma-pair headline' in m for _, m in hits)
