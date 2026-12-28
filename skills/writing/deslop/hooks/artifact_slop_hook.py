#!/usr/bin/env python3
"""
Artifact AI-Slop Hook - extends the deslop gate to artifacts that do NOT touch the
local filesystem and so bypass copy_slop_hook.py / design_slop_hook.py.

Targets: Google Docs / Slides / Sheets created through the Drive connector
(mcp__<id>__create_file, which carries the body inline as textContent / base64Content /
html), and the built-in Artifact tool (which publishes from a local file_path).

It reuses the existing copy + design hooks by re-emitting the artifact body as a
synthetic Write payload and piping it through both. If either blocks, this blocks.

Everything BLOCKS (no warn tier). Bypass a session with DISABLE_ANTI_SLOP_HOOK=1.
Exit codes: 0 = allow, 2 = block. Any internal error exits 0 (never break a tool call).
"""

import base64
import json
import os
import re
import subprocess
import sys
try: __import__('sys').path.insert(0, __import__('os').path.expanduser('~/.claude/hooks')); __import__('hooklog').install('artifact_slop')  # fire log for the experiments (10-26)
except Exception: pass

HOOK_DIR = os.path.dirname(os.path.abspath(__file__))
COPY = os.path.join(HOOK_DIR, "copy_slop_hook.py")
DESIGN = os.path.join(HOOK_DIR, "design_slop_hook.py")

# Only scan tools that produce a shippable prose/visual artifact from inline content
# or a file. Matched loosely so the connector's per-session UUID does not matter.
def is_artifact_tool(name):
    n = name or ""
    if n == "Artifact":
        return True
    # Figma writes carry the copy inside plugin JS (12-01: a designer said a Figma file was
    # "very obviously done by AI" and no deslop gate had ever seen a Figma text node)
    return n.startswith("mcp__") and n.endswith(("__create_file", "__update_file", "__use_figma"))


# text a Figma plugin script puts on the canvas: node.characters = "...", characters: "...",
# insertCharacters(0, "...") and name: "..." on text/frame nodes is left alone (layer names)
_FIGMA_TEXT = re.compile(
    r"""(?:\.characters\s*=\s*|\bcharacters\s*:\s*|insertCharacters\(\s*\d+\s*,\s*)"""
    r"""(?P<q>["'`])(?P<s>(?:\\.|(?!(?P=q)).)*)(?P=q)""", re.S)


def figma_text(code):
    """Copy a use_figma script writes, one line per text node. Template parts stay as ellipses."""
    out = []
    for m in _FIGMA_TEXT.finditer(code or ""):
        s = re.sub(r"\$\{[^}]*\}", "...", m.group("s"))
        s = s.replace("\\n", "\n").replace('\\"', '"').replace("\\'", "'").replace("\\`", "`")
        if s.strip():
            out.append(s.strip())
    return "\n\n".join(out)


def pick_ext(mime, fallback=".html"):
    m = (mime or "").lower()
    if "html" in m:
        return ".html"
    if "markdown" in m or m.endswith("/md"):
        return ".md"
    if "plain" in m or "text" in m:
        return ".txt"
    return fallback


def extract(tool, ti):
    """Return (text, ext) for the artifact body, or (None, None) to skip."""
    # Built-in Artifact tool: content lives in a local file (already Write-gated,
    # but re-check here so a hand-placed file still gets caught).
    if tool == "Artifact":
        fp = ti.get("file_path")
        if fp and os.path.isfile(fp):
            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    return f.read(), os.path.splitext(fp)[1].lower() or ".html"
            except OSError:
                return None, None
        return None, None

    if tool.endswith("__use_figma"):
        t = figma_text(ti.get("code", ""))
        return (t, ".txt") if t else (None, None)

    # Drive connector create_file / update_file
    mime = ti.get("contentMimeType") or ti.get("mimeType")
    if ti.get("textContent"):
        return ti["textContent"], pick_ext(mime)
    if ti.get("content") and not ti.get("base64Content"):
        # deprecated create_file 'content' is base64; try decode, else treat as text
        raw = ti["content"]
        try:
            dec = base64.b64decode(raw, validate=True).decode("utf-8", "ignore")
            if dec.strip():
                return dec, pick_ext(mime)
        except Exception:
            return raw, pick_ext(mime)
    if ti.get("base64Content"):
        m = (mime or "").lower()
        if not any(k in m for k in ("html", "text", "markdown", "md")):
            return None, None  # binary (image/pdf/font) - nothing to slop-check
        try:
            dec = base64.b64decode(ti["base64Content"]).decode("utf-8", "ignore")
            return dec, pick_ext(mime)
        except Exception:
            return None, None
    if ti.get("html"):
        return ti["html"], ".html"
    return None, None


# 12-04 his note: "literally every figma link we generate and check in the valley. Do this systematically".
# Each use_figma script that changes the canvas is logged, so figmacheck.mjs knows which files are ours and
# that any check older than this edit is stale. Real question: "did we just change frames someone will see?"
FIGMA_LOG = os.environ.get("FIGMA_CHECK_LOG") or os.path.expanduser("~/Documents/JARRHEY OS/_meta/crews/figmachecks.jsonl")
_FIGMA_WRITE = re.compile(
    r"\b(?:create[A-Z]\w*|appendChild|insertChild|remove|resize\w*|clone|detachInstance|swapComponent|"
    r"setProperties|insertCharacters|deleteCharacters|setRangeFill\w*|setBoundVariable)\s*\("
    r"|\.(?:characters|name|fills|strokes|x|y|visible|layoutMode|itemSpacing|opacity|cornerRadius|effects|"
    r"paddingLeft|paddingTop|primaryAxisSizingMode|counterAxisSizingMode)\s*=(?!=)"
)


def log_figma_write(ti):
    try:
        key = ti.get("fileKey") or ""
        if not key or not _FIGMA_WRITE.search(ti.get("code") or ""):
            return
        import datetime
        row = {"op": "write", "file": key, "at": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
               "by": os.environ.get("CLAUDE_CODE_SESSION_ID") or os.environ.get("CLAUDE_SESSION_ID") or ""}
        with open(FIGMA_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    except Exception:
        pass


def run(hook_path, text, ext):
    payload = json.dumps({
        "tool_name": "Write",
        "tool_input": {"file_path": f"artifact{ext}", "content": text},
    })
    try:
        p = subprocess.run(
            ["python3", hook_path],
            input=payload, capture_output=True, text=True, timeout=8,
        )
        return p.returncode, (p.stderr or p.stdout or "").strip()
    except Exception:
        return 0, ""


def main():
    if os.environ.get("DISABLE_ANTI_SLOP_HOOK", "0") == "1":
        sys.exit(0)
    try:
        data = json.loads(sys.stdin.read())
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    tool = data.get("tool_name", "")
    if not is_artifact_tool(tool):
        sys.exit(0)
    ti = data.get("tool_input", {}) or {}

    text, ext = extract(tool, ti)
    if not text or not text.strip():
        if tool.endswith("__use_figma"):
            log_figma_write(ti)
        sys.exit(0)

    blocks = []
    for hook in (COPY, DESIGN):
        code, msg = run(hook, text, ext)
        if code == 2 and msg:
            blocks.append(msg)

    if blocks:
        sys.stderr.write(
            "Artifact AI-Slop BLOCKED before creating the artifact (deslop gate):\n\n"
            + "\n\n".join(blocks)
            + "\n\nFix the copy/design, then create the doc. Bypass a session with "
              "DISABLE_ANTI_SLOP_HOOK=1.\n"
        )
        sys.exit(2)
    if tool.endswith("__use_figma"):
        log_figma_write(ti)
    sys.exit(0)


if __name__ == "__main__":
    main()
