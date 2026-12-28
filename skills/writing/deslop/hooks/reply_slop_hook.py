#!/usr/bin/env python3
"""Chat replies get the deslop check too (reel d2, kem_glitch 11-15: rules in CLAUDE.md drift as a chat
grows; a hook that scores every reply and tells the next one what slipped holds them).

Baseline 11-15: 786 of 7,872 final replies in the week before (9%) carried a tell CLAUDE.md already
bans, 442 of them em dashes. The write hooks never saw them, because chat is not a file.

  reply_slop_hook.py stop     Stop hook: score the last reply with the chat checks, log it. Never blocks:
                              the reply is already on his screen, and a corrected resend is noise.
  reply_slop_hook.py prompt   UserPromptSubmit hook: if this chat's last reply slipped, tell this turn what.
  reply_slop_hook.py report [--days 7]   share of replies with a tell, by tell, for retro and the lab.

Log: ~/.local/state/valley/reply-slop.jsonl, one line per scored reply {at, session, words, hits}.
"""
import calendar
import json
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LOG = os.path.expanduser("~/.local/state/valley/reply-slop.jsonl")


def last_reply(path):
    """Final assistant text of the main chat (sidechains and Codex skipped)."""
    text = ""
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                if d.get("type") != "assistant" or d.get("isSidechain"):
                    continue
                c = (d.get("message") or {}).get("content")
                if isinstance(c, list):
                    t = "\n".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                    if t.strip():
                        text = t
    except Exception:
        return ""
    return text


def strip_code(text):
    """Code blocks and inline code quote files and commands, not prose he reads."""
    out, fence = [], False
    for ln in text.splitlines():
        if ln.strip().startswith("```"):
            fence = not fence
            continue
        if not fence:
            out.append(ln)
    import re
    return re.sub(r"`[^`\n]*`", "", "\n".join(out))


def score(text):
    import copy_slop_hook as H
    hits = H.run_send_checks(strip_code(text), "chat")
    return [m.replace("[BLOCK] ", "") for _, m in hits]


def stop(ev):
    text = last_reply(ev.get("transcript_path") or "")
    if not text.strip():
        return
    rec = {"at": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()), "session": ev.get("session_id", ""),
           "words": len(text.split()), "hits": score(text)}
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")


def prompt(ev):
    sid = ev.get("session_id", "")
    last = None
    try:
        with open(LOG, "rb") as f:
            # only the tail: the log grows by a row a reply, and this chat's last row is near the end
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - 512 * 1024))
            for line in f.read().decode("utf-8", "replace").splitlines():
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if r.get("session") == sid:
                    last = r
    except FileNotFoundError:
        return
    if not last or not last.get("hits"):
        return
    # 11-20 OS opt: em dash was still 1.3% of replies (172 in 7d), repeating up to 8x in one chat after
    # the generic note; name the swap outright when it is the slip.
    dash = any("em dash" in h for h in last["hits"])
    msg = (("Em dash again in your last reply: type a plain ' - ' (space hyphen space) or a comma, never the long dash. " if dash else "")
           + "Your last reply to him slipped past the deslop chat check: "
           + "; ".join(h.split(" - ")[0] for h in last["hits"][:6])
           + ". Keep this reply clean (plain hyphen, no middot, American spelling, no banned frames).")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}}))


def report(days):
    cut = time.time() - days * 86400
    n = bad = 0
    fam = Counter()
    try:
        for line in open(LOG):
            try:
                r = json.loads(line)
                if calendar.timegm(time.strptime(r["at"][:19], "%Y-%m-%dT%H:%M:%S")) < cut:
                    continue
            except Exception:
                continue
            n += 1
            if r["hits"]:
                bad += 1
            for h in r["hits"]:
                fam[h.split(" - ")[0][:70]] += 1
    except FileNotFoundError:
        pass
    print(f"replies {n}, with a tell {bad} ({100 * bad // max(n, 1)}%), last {days} days")
    for k, v in fam.most_common(10):
        print(f"  {v}  {k}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "report":
        days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 7
        return report(days)
    if os.environ.get("DISABLE_ANTI_SLOP_HOOK", "0") == "1":
        return
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    try:
        (stop if mode == "stop" else prompt if mode == "prompt" else (lambda e: None))(ev)
    except Exception:
        pass  # a scoring failure never changes the turn


if __name__ == "__main__":
    main()
