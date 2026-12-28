#!/usr/bin/env python3
"""Run the deslop copy checks on files or text from the command line.

For anything the Write/Edit hook never sees: decks rendered by a script, Docs and Slides
pushed over REST, drafts saved by a script, text built in a heredoc.

  deslop_check.py FILE...            prose mode (.html is unescaped, tags stripped)
  deslop_check.py --chat FILE|-      chat mode (drafts, chat sends)
  deslop_check.py --learn "TEXT" --why "their words"
                                     add a flagged line to flagged.txt in $DESLOP_DATA
                                     (default ~/.claude/deslop-data); the regression
                                     run fails until a check blocks it

A pass writes a stamp (~/.claude/deslop-stamps.jsonl). The Bash document gate lets a
Slides, Docs or Drive push through only after a pass in the last 45 minutes.
Exit 0 clean, 2 blocked.
"""
import html
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
import copy_slop_hook as H  # noqa: E402

STAMPS = os.path.expanduser("~/.claude/deslop-stamps.jsonl")
DATA = os.path.expanduser(os.environ.get("DESLOP_DATA", "~/.claude/deslop-data"))


def text_of(path):
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8", errors="replace").read()
    ext = os.path.splitext(path)[1].lower()
    if ext in (".html", ".htm"):
        # an inline script's copy is still copy: a deck whose slides are template strings had every page
        # skipped (12-15, TSH deck slides 12 and 13 passed as clean with a clipped pair on each)
        raw = re.sub(r"(?is)<script\b[^>]*>(.*?)</script>", lambda m: "\n" + script_copy(m.group(1)) + "\n", raw)
        raw = re.sub(r"(?is)<style\b.*?</style>", " ", raw)
        # keep bold as ** so the bold-lead checks still see it after the tags go (11-17: "<b>Who accepts
        # the offers.</b> The one BnK person..." passed as clean because the strip ate the <b>)
        raw = re.sub(r"(?is)<(b|strong)\b[^>]*>(.*?)</\1>", lambda m: "**" + re.sub(r"<[^>]+>", "", m.group(2)) + "**", raw)
        raw = re.sub(r"(?i)<br\s*/?>|</(p|div|h\d|li|section)>", "\n", raw)
        raw = html.unescape(re.sub(r"<[^>]+>", " ", raw))
        raw = "\n".join(re.sub(r"[ \t]+", " ", l).strip() for l in raw.split("\n"))
        raw = re.sub(r"\n{2,}", "\n\n", raw)
    elif ext in H.SOURCE_EXTENSIONS:
        raw = H.extract_string_literals(raw, path)
    return raw


def script_copy(body):
    """Template-string markup (with ${...} dropped) plus quoted strings, read as page markup."""
    tick = r"`([^`\\]*(?:\\.[^`\\]*)*)`"
    tpl = [re.sub(r"\$\{[^{}]*\}", " ", t) for t in re.findall(tick, body)]
    # quoted strings only outside the templates, or attribute quotes in the markup read as strings twice
    return "\n\n".join(tpl) + "\n\n" + H.extract_string_literals(re.sub(tick, " ", body), "inline.js")


def check(text, chat):
    if chat:
        return H.run_send_checks(text, "chat")
    return H.run_send_checks(text, "prose") + H.check_interface_narration(text) + bold_colon_leads(text)


# a deliverable never opens a line with "**Title:** body" either: he writes "bold phrase - supporting
# words" (his 11-17). Here only, not in the Write hook: memory files keep their **Why:** lines.
def bold_colon_leads(text):
    out = []
    if not H.HOUSE:  # his taste, house rules only
        return out
    for i, line in enumerate(text.split("\n"), 1):
        if re.search(r"^\s*(?:[-*]\s+)?\*\*[^*\n]{2,70}(?::\*\*|\*\*:)\s+[A-Za-z0-9]", line):
            out.append((i, "[BLOCK] bold-colon lead ('**Title:** body') - he writes 'bold phrase - supporting words' with a spaced hyphen"))
    return out


def main(argv):
    if "--learn" in argv:
        t = argv[argv.index("--learn") + 1]
        why = argv[argv.index("--why") + 1] if "--why" in argv else ""
        os.makedirs(DATA, exist_ok=True)
        with open(os.path.join(DATA, "flagged.txt"), "a") as f:
            f.write(t.replace("\n", " ") + "\n")
        with open(os.path.join(DATA, "flagged-why.jsonl"), "a") as f:
            f.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "text": t, "why": why}) + "\n")
        blocked = bool(check(t, chat=True) or check(t, chat=False))
        print("learned" + ("" if blocked else ": NOT caught yet, add a check in hooks/shape_tells.py and run scripts/regress.py"))
        return 0
    chat = "--chat" in argv
    files = [a for a in argv if not a.startswith("--")] or ["-"]
    bad = 0
    for f in files:
        hits = check(text_of(f), chat)
        if hits:
            bad += len(hits)
            print(f"{f}: {len(hits)} slop pattern(s)")
            for ln, msg in hits[:30]:
                print(f"  line ~{ln}: {msg}")
    if bad:
        print("\nFix every line, then run this again. Pushes stay blocked until it passes.")
        return 2
    # only a document pass unlocks a push; a draft or chat pass does not
    if chat:
        print("deslop: clean")
        return 0
    with open(STAMPS, "a") as s:
        s.write(json.dumps({"at": time.time(), "files": [os.path.abspath(f) for f in files if f != "-"], "chat": chat}) + "\n")
    print("deslop: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
