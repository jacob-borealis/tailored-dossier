"""tools/check_public.py: files and commit history against a deny-list."""
import os
import subprocess
import sys
import tempfile
import unittest

CHECK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "check_public.py")
PUBLIC = "334746918+jacob-borealis@users.noreply.github.com"


def git(repo, *args, email=PUBLIC, name="Pat Owner"):
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email,
               GIT_COMMITTER_NAME=name, GIT_COMMITTER_EMAIL=email)
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, env=env)


def run_check(repo, patterns):
    env = dict(os.environ, DENY_PATTERNS=patterns)
    return subprocess.run([sys.executable, CHECK], cwd=repo, capture_output=True, text=True, env=env)


class CheckPublic(unittest.TestCase):
    def repo(self, text="hello", message="first", email=PUBLIC, name="Pat Owner"):
        d = tempfile.mkdtemp()
        git(d, "init", "-q")
        with open(os.path.join(d, "a.txt"), "w") as f:
            f.write(text)
        git(d, "add", "a.txt")
        git(d, "commit", "-q", "-m", message, email=email, name=name)
        return d

    def test_clean(self):
        r = run_check(self.repo(), r"\bSecretCo\b")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("1 commits", r.stdout)

    def test_file_hit(self):
        r = run_check(self.repo(text="worked at SecretCo"), r"\bSecretCo\b")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a.txt", r.stdout)

    def test_message_hit(self):
        r = run_check(self.repo(message="notes from SecretCo"), r"\bSecretCo\b")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("message matches deny pattern #1", r.stdout)

    def test_private_email(self):
        r = run_check(self.repo(email="someone@private.example"), r"\bSecretCo\b")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("author email is not a public address", r.stdout)

    def test_owner_name_allowed_as_author_only(self):
        r = run_check(self.repo(), r"\bPat Owner\b")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = run_check(self.repo(message="by Pat Owner"), r"\bPat Owner\b")
        self.assertIn("message matches deny pattern #1", r.stdout)

    def test_name_on_private_address(self):
        r = run_check(self.repo(name="Someone Else", email="x@private.example"), r"\bSomeone\b")
        self.assertIn("author name matches deny pattern #1", r.stdout)

    def test_no_list(self):
        r = run_check(self.repo(), "")
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
