"""Runs the tests that sit next to the code they test, so `npm test` covers them.

Stands in for the real question: would a break in a skill's own hooks or scripts fail `npm test`?
Each file runs in its own process from its own folder: script-style files assert at the top level,
pytest-style files define test_* functions, and both count here.
"""
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHIM = (
    "import runpy, sys\n"
    "f = sys.argv[1]; sys.argv = [f]\n"
    "try:\n"
    "    g = runpy.run_path(f, run_name='__main__')\n"
    "except SystemExit as e:\n"
    "    if e.code not in (0, None): raise\n"
    "    g = runpy.run_path(f)\n"
    "for k, v in list(g.items()):\n"
    "    if k.startswith('test_') and callable(v) and getattr(v, '__module__', None) in (None, '__main__', '<run_path>'):\n"
    "        v()\n"
)


def colocated():
    for p in sorted((ROOT / "skills").rglob("*.py")):
        if p.name.startswith("test_") or p.name.endswith("_test.py"):
            yield p


class Colocated(unittest.TestCase):
    def test_python(self):
        files = list(colocated())
        self.assertTrue(files)
        for p in files:
            with self.subTest(file=str(p.relative_to(ROOT))):
                r = subprocess.run([sys.executable, "-c", SHIM, p.name], cwd=p.parent, capture_output=True, text=True, timeout=300)
                self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-1500:])

    def test_shell(self):
        for p in sorted((ROOT / "skills").rglob("*_test.sh")):
            with self.subTest(file=str(p.relative_to(ROOT))):
                r = subprocess.run(["bash", p.name], cwd=p.parent, capture_output=True, text=True, timeout=300)
                self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-1500:])


if __name__ == "__main__":
    unittest.main()
