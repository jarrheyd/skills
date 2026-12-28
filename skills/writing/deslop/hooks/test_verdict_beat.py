# Real question: "does a short sentence only grade the one before it instead of saying a fact?" (retro 11-26, class ai-tells)
import importlib.util, os
spec = importlib.util.spec_from_file_location('h', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'copy_slop_hook.py'))
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
BLOCK = ["QA signed it off. That holds.", "The build is done. The date holds.", "Revenue share at 20%. It checks out.", "<p>That holds.</p>"]
PASS = ["point to the Acme table column that holds it", "He holds the keys. Send it Friday.", "The offer stands until Friday."]
for t in BLOCK: assert h.check_banned_phrases(t), t
for t in PASS: assert not h.check_banned_phrases(t), t
print('ok verdict beat', len(BLOCK) + len(PASS))
