import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

ROOT = os.path.join(os.path.dirname(__file__), "..")
SAMPLE = os.path.join(ROOT, "examples", "sample-notes.md")


def run_cli(*args):
    env = dict(os.environ)
    env["PYTHONPATH"] = os.path.join(ROOT, "src")
    return subprocess.run(
        [sys.executable, "-m", "quiz_from_notes.cli", *args],
        capture_output=True, text=True, env=env,
    )


class TestCLI(unittest.TestCase):
    def test_generates_quiz(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "quiz.html")
            r = run_cli(SAMPLE, "-o", out, "--seed", "42", "--title", "Sample")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("5 questions ->", r.stdout)
            with open(out, encoding="utf-8") as f:
                html = f.read()
            self.assertIn("Sample", html)
            self.assertIn("5 questions", html)

    def test_malformed_input_fails(self):
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "bad.md")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("## Q?\n- [ ] A\n- [ ] B\n")
            out = os.path.join(d, "quiz.html")
            r = run_cli(bad, "-o", out)
            self.assertEqual(r.returncode, 2)
            self.assertIn("no option marked", r.stderr)
            self.assertFalse(os.path.exists(out))

    def test_missing_file_fails(self):
        with tempfile.TemporaryDirectory() as d:
            r = run_cli(os.path.join(d, "nope.md"), "-o", os.path.join(d, "q.html"))
            self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
