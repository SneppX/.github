import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from sneppx_audit import tracked_tree_counts


class TrackedTreeCountsTests(unittest.TestCase):
    def test_counts_tracked_files_and_parent_directories(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "one" / "two").mkdir(parents=True)
            (root / "one" / "a.txt").write_text("alpha\n", encoding="utf-8")
            (root / "one" / "two" / "b.txt").write_text("beta\n", encoding="utf-8")
            import subprocess
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.invalid"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
            subprocess.run(["git", "-C", str(root), "add", "."], check=True)
            result = tracked_tree_counts(root)
            self.assertEqual(result["tracked_files"], 2)
            self.assertEqual(result["tracked_directories"], 2)
            self.assertEqual(result["tracked_bytes"], 11)
            self.assertEqual(result["unreadable_tracked_files"], [])

    def test_untracked_files_are_not_counted(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "tracked.txt").write_text("tracked", encoding="utf-8")
            import subprocess
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.invalid"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
            subprocess.run(["git", "-C", str(root), "add", "tracked.txt"], check=True)
            (root / "untracked.txt").write_text("not counted", encoding="utf-8")
            result = tracked_tree_counts(root)
            self.assertEqual(result["tracked_files"], 1)


if __name__ == "__main__":
    unittest.main()
