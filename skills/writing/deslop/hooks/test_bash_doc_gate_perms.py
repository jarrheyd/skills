"""bash_doc_gate: a Drive share writes no copy and passes; a real Drive write still needs a deslop pass."""
import json
import os
import subprocess
import sys
import tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bash_doc_gate.py")


def run(cmd, home):
    env = {**os.environ, "HOME": home}
    env.pop("DISABLE_ANTI_SLOP_HOOK", None)
    p = subprocess.run([sys.executable, HOOK], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}}),
                       capture_output=True, text=True, env=env)
    return p.returncode


def main():
    home = tempfile.mkdtemp()  # no deslop-stamps.jsonl: no recent pass
    share = ('for f in abc def; do curl -s -X POST "https://www.googleapis.com/drive/v3/files/$f/permissions'
             '?sendNotificationEmail=false" -d \'{"type":"group","role":"reader","emailAddress":"team@example.com"}\'; done')
    assert run(share, home) == 0, "a share should pass"
    upload = 'curl -X POST "https://www.googleapis.com/upload/drive/v3/files?uploadType=media" --data-binary @deck.pdf'
    assert run(upload, home) == 2, "an upload with no deslop pass should block"
    both = share + ' && curl -X PATCH "https://www.googleapis.com/drive/v3/files/abc" -d \'{"name":"x"}\''
    assert run(both, home) == 2, "a share plus a file write still blocks"
    print("ok")


if __name__ == "__main__":
    main()
