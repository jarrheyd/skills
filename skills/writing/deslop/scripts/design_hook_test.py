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
    ('<div className="bg-gradient-to-r from-fuchsia-500 via-white to-cyan-400" />', True),
    ('<div className="bg-gradient-to-r from-cyan-400 to-pink-500" />', True),
    ('<div className="bg-gradient-to-r from-sky-500 to-blue-700" /><p className="text-pink-600">x</p>', False),
    ("".join(".s%d{background:linear-gradient(to top,transparent 8%%,#000 62%%)}" % i for i in range(5)), False),
    (".a{background:linear-gradient(#f00,#00f)}.b{background:linear-gradient(#0f0,#ff0)}.c{background:radial-gradient(#123,#456)}.d{background:conic-gradient(red,#abc)}", True),
    (".hero{min-height:100vh}", True),
    (".hero{min-height:100vh;min-height:100dvh}", False),
    (".hero{height:100dvh}", False),
    # cream backgrounds, his 11-22 "Can we not have a cream background?"
    ("body{background:#FAF7F0}", True),
    (":root{--bg:#f5f1e8;--ink:#1a1a1a}", True),
    (".page{background-color:rgb(253, 246, 227)}", True),
    ("main{background:ivory}", True),
    ('<main className="min-h-dvh bg-amber-50" />', True),
    ('<main className="bg-[#FFF8E7]" />', True),
    ("body{background:#ffffff}", False),
    ("body{background:#f4f4f2}", False),
    ("body{background:#f5f7fa}", False),
    (".tag{color:#f5f1e8}", False),
    ("/* cream-ok: client brand book uses Linen */ body{background:#faf0e6}", False),
    ('<main className="bg-stone-50" />', False),
    # 12-26 "The warm background makes it look very old maybe something more neutral like off white or gray etc"
    ("body{background:#F7F5F2}", True),                       # a warm app ground that went out in a video
    (":root{--ground:#efe9df}", True),                        # a sand shade it was not written from
    ("body{background:#F7F7F8}", False),                      # the neutral redo
    ("body{background:#f5f5f4}", False),
    ("/* warm-ok: client brand book is sand */ body{background:#f4ecd8}", False),
]
# theme files (.ts/.js): only the cream check runs there (a warm app ground lived in a tailwind config and theme.ts)
THEME = [
    ("tailwind.config.js", "colors: { ground: '#F7F5F2', well: '#ECE8E3' }", True),
    ("theme.constants.ts", "export const screen = { backgroundColor: '#FDF6E3' };", True),
    ("theme.constants.ts", "export const screen = { backgroundColor: '#FFFFFF' };", False),
    ("tailwind.config.js", "colors: { ground: '#F7F7F8' }", False),
    ("tailwind.config.js", "colors: { ground: '#F7F5F2' } // warm-ok: client print kit", False),
    ("theme.test.ts", "colors: { ground: '#F7F5F2' }", False),
    ("Chip.tsx", "<View style={{ backgroundColor: '#FFF3D6' }} />", False),  # a chip, not a page ground
    ("Screen.tsx", "const s = { surface: '#FAF6EE' };", True),
]
fail = 0
for css, want in CASES:
    data = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/tmp/x/site.css" if css.startswith(".") else "/tmp/x/Hero.tsx", "content": css}})
    rc = subprocess.run([sys.executable, HOOK], input=data, capture_output=True, text=True,
                        env={**os.environ, "DISABLE_ANTI_SLOP_HOOK": "0"}).returncode
    if (rc == 2) != want:
        fail = 1; print(("MISSED: " if want else "FALSE HIT: ") + css)
for name, src, want in THEME:
    data = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/tmp/x/" + name, "content": src}})
    rc = subprocess.run([sys.executable, HOOK], input=data, capture_output=True, text=True,
                        env={**os.environ, "DISABLE_ANTI_SLOP_HOOK": "0"}).returncode
    if (rc == 2) != want:
        fail = 1; print(("MISSED: " if want else "FALSE HIT: ") + name + " " + src)
print("design_hook_test: ok" if not fail else "design_hook_test: FAIL"); sys.exit(fail)
