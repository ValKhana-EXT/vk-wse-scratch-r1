"""Synthetic policy gate for the scratch fixture (standard library only).

Fails when a workflow file under .github/workflows has a runs-on value other than
ubuntu-24.04, mentions self-hosted, uses pull_request_target, issue_comment or workflow_run,
or has no top-level permissions key. Line based; it is not a YAML parser.
"""
import pathlib
import re
import unittest

DIR = pathlib.Path(__file__).resolve().parent / ".github" / "workflows"
BANNED = ("pull_request_target", "issue_comment", "workflow_run", "self-hosted")


def violations(text):
    out = []
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if not any(re.match(r"^permissions\s*:", ln) for ln in lines):
        out.append("no top-level permissions")
    for ln in lines:
        m = re.match(r"^\s*(?:-\s+)?runs-on\s*:\s*(.*?)\s*$", ln)
        if m and m.group(1).strip("'\"") != "ubuntu-24.04":
            out.append("runs-on: " + m.group(1))
        for word in BANNED:
            if word in ln:
                out.append("banned: " + word)
    return out


class PolicyTest(unittest.TestCase):
    def test_workflows(self):
        files = sorted(DIR.glob("*.y*ml"))
        self.assertTrue(files)
        for f in files:
            with self.subTest(f=f.name):
                self.assertEqual(violations(f.read_text(encoding="utf-8")), [])

    def test_detects_self_hosted(self):
        self.assertTrue(violations("permissions: {}\nruns-on: [self-hosted]\n"))


if __name__ == "__main__":
    unittest.main()
