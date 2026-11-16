# Claude Docs and Drive doc writes go through the copy gate (11-13: they passed every hook).
import json, subprocess, sys, os
HOOK = os.path.join(os.path.dirname(__file__), "copy_slop_hook.py")

def run(name, ti):
    p = subprocess.run([sys.executable, HOOK], input=json.dumps({"tool_name": name, "tool_input": ti}), capture_output=True, text=True)
    return p.returncode

def test_docs_create_with_tell_blocks():
    ti = {"container": {"kind": "project", "create": {"name": "Plan", "doc": {"markdown": "# Plan\n\nLet us dive in and unlock the full potential of your team."}}}, "batch": []}
    assert run("mcp__claude_ai_Claude_Docs__batch", ti) == 2

def test_docs_update_game_changer_blocks():
    assert run("mcp__claude_ai_Claude_Docs__update", {"ref": {"object": "node", "id": "x"}, "payload": {"markdown": "Ultimately, this is a game-changer for the pods."}}) == 2

def test_docs_clean_passes():
    ti = {"container": {"kind": "project", "id": "p1"}, "batch": [{"op": "replace", "id": "s1", "markdown": "## Goals\n\nShip the dock change by Friday. Sam reviews the copy on Monday."}]}
    assert run("mcp__claude_ai_Claude_Docs__batch", ti) == 0

def test_docs_read_ignored():
    assert run("mcp__claude_ai_Claude_Docs__read", {"id": "x", "markdown": "Let us dive in."}) == 0
