import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import crm_sync  # noqa: E402

EXAMPLE = Path(__file__).resolve().parents[2] / "applications" / "harbor-analytics" / "director-data-platform"


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        crm_sync.main([str(a) for a in args])
    return out.getvalue()


class CrmSyncTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.folder = self.dir / "app"
        shutil.copytree(EXAMPLE, self.folder)
        app = json.loads((self.folder / "application.json").read_text())
        app["documents"]["files"] = ["a.docx"]
        (self.folder / "a.docx").write_bytes(b"first")
        (self.folder / "application.json").write_text(json.dumps(app))
        self.app = self.folder / "application.json"
        self.store = self.dir / "crm.json"

    def tearDown(self):
        shutil.rmtree(self.dir)

    def test_dry_run_writes_nothing(self):
        out = run(self.app, "--store", self.store)
        self.assertIn("CREATE  company", out)
        self.assertFalse(self.store.exists())

    def test_apply_then_nothing_to_do(self):
        run(self.app, "--store", self.store, "--apply")
        data = json.loads(self.store.read_text())
        self.assertEqual(len(data["companies"]), 1)
        self.assertEqual(len(data["notes"]), 4)
        self.assertIn("nothing to do", run(self.app, "--store", self.store))

    def test_status_only_moves_forward(self):
        run(self.app, "--store", self.store, "--apply")
        app = json.loads(self.app.read_text())
        app["posting"]["status"] = "APPLIED"
        self.app.write_text(json.dumps(app))
        self.assertIn("status FOUND -> APPLIED", run(self.app, "--store", self.store, "--apply"))
        app["posting"]["status"] = "FOUND"
        self.app.write_text(json.dumps(app))
        self.assertNotIn("status", run(self.app, "--store", self.store))

    def test_changed_file_is_uploaded_again(self):
        run(self.app, "--store", self.store, "--apply")
        (self.folder / "a.docx").write_bytes(b"second")
        self.assertIn("UPLOAD", run(self.app, "--store", self.store))

    def test_moves_forward(self):
        f = crm_sync.moves_forward
        self.assertTrue(f("FOUND", "APPLIED"))
        self.assertFalse(f("INTERVIEWING", "APPLIED"))
        self.assertTrue(f("SCREEN", "REJECTED"))
        self.assertFalse(f("REJECTED", "OFFER"))


if __name__ == "__main__":
    unittest.main()
