"""use_figma writes go through the copy gate (12-01: a designer said a Figma file read as AI-made)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artifact_slop_hook import figma_text
import tempfile
os.environ["FIGMA_CHECK_LOG"] = tempfile.mktemp(suffix=".jsonl")  # never the real figmachecks.jsonl

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "artifact_slop_hook.py")

def fire(code, tool="mcp__figma__use_figma"):
    p = subprocess.run(["python3", HOOK], input=json.dumps({"tool_name": tool, "tool_input": {"fileKey": "x" * 22, "code": code, "description": "d"}}), capture_output=True, text=True, timeout=30)
    return p.returncode

SLOP = 'const t = figma.createText(); t.characters = "Unlock seamless, cutting-edge onboarding — a comprehensive solution that empowers your team.";'
CLEAN = 'const t = figma.createText(); t.characters = "Invite your team"; const b = {characters: `Send ${n} invites`};'
OTHER = 'await node.insertCharacters(0, "Our robust, innovative platform — delivering synergy at scale.");'

assert figma_text(CLEAN) == "Invite your team\n\nSend ... invites", figma_text(CLEAN)
assert fire(SLOP) == 2, "slop copy on a text node must block"
assert fire(OTHER) == 2, "insertCharacters copy must block too"
assert fire(CLEAN) == 0, "plain copy passes"
assert fire('figma.currentPage.selection = [];') == 0, "a script with no text passes"
# 12-04: canvas writes are logged for figmacheck.mjs, reads and blocked writes are not
import tempfile
log = tempfile.mktemp(suffix=".jsonl")
os.environ["FIGMA_CHECK_LOG"] = log
fire(CLEAN)
fire('const n = await figma.getNodeByIdAsync("1:2"); return n.children.map(c => c.name);')
fire('const f = figma.createFrame(); f.x = 10;')
rows = [json.loads(l) for l in open(log)] if os.path.exists(log) else []
assert len(rows) == 2 and rows[0]["op"] == "write" and rows[0]["file"] == "x" * 22, rows
fire(SLOP)
assert len(open(log).read().splitlines()) == 2, "a blocked write is not logged"
print("figma gate: 7/7")
