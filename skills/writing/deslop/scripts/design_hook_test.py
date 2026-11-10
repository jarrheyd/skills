#!/usr/bin/env python3
"""design_slop_hook: each case is (css, should_block). Run: python3 design_hook_test.py"""
import json, os, subprocess, sys
HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "design_slop_hook.py")
CASES = [
    (".hero{background:conic-gradient(from 90deg,#ff00ff,#ffff00,#00ffff,#ff00ff)}", True),
    (".orb{background:linear-gradient(120deg, cyan, magenta)}", True),
    (".card{background:radial-gradient(circle,#f0f 0%,#0ff 100%)}", True),
    (".hero{background:linear-gradient(180deg,#0b3d91,#1f4e8c)}", False),
    (".grain{background-image:url(noise.svg);background-color:#f4f4f2}", False),
    (".brand{color:magenta}.alt{color:cyan}", False),
]
fail = 0
for css, want in CASES:
    data = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/tmp/x/site.css", "content": css}})
    rc = subprocess.run([sys.executable, HOOK], input=data, capture_output=True, text=True,
                        env={**os.environ, "DISABLE_ANTI_SLOP_HOOK": "0"}).returncode
    if (rc == 2) != want:
        fail = 1; print(("MISSED: " if want else "FALSE HIT: ") + css)
print("design_hook_test: ok" if not fail else "design_hook_test: FAIL"); sys.exit(fail)
