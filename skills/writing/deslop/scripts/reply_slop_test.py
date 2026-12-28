"""Test for hooks/reply_slop_hook.py: run python3 reply_slop_test.py"""
import json,os,sys,tempfile
d=tempfile.mkdtemp(); T1=os.path.join(d,"t1.jsonl"); T2=os.path.join(d,"t2.jsonl")
open(T1,"w").write(json.dumps({"type":"assistant","message":{"content":[{"type":"text","text":"Done \u2014 shipped it \u00b7 see `a\u2014b` here.\n```\nx \u2014 y\n```"}]}})+"\n")
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","hooks","reply_slop_hook.py")
log=tempfile.mktemp()
env=dict(os.environ,HOME=os.environ["HOME"])
sys.path.insert(0,os.path.dirname(H)); import reply_slop_hook as R
R.LOG=log
R.stop({"transcript_path":T1,"session_id":"s1"})
r=json.loads(open(log).read().splitlines()[-1])
assert any("em dash" in h for h in r["hits"]), r
assert any("middot" in h for h in r["hits"]), r
assert all("2x" not in h for h in r["hits"]), "code spans must be stripped: "+str(r)
import io,contextlib
buf=io.StringIO()
with contextlib.redirect_stdout(buf): R.prompt({"session_id":"s1"})
out=json.loads(buf.getvalue()); assert "em dash" in out["hookSpecificOutput"]["additionalContext"]
buf=io.StringIO()
with contextlib.redirect_stdout(buf): R.prompt({"session_id":"other"})
assert buf.getvalue()=="" 
open(T2,"w").write(json.dumps({"type":"assistant","message":{"content":[{"type":"text","text":"All 7 pulled, reading them now."}]}})+"\n")
R.stop({"transcript_path":T2,"session_id":"s1"})
buf=io.StringIO()
with contextlib.redirect_stdout(buf): R.prompt({"session_id":"s1"})
assert buf.getvalue()=="", "clean reply must clear the note"
print("ok")
