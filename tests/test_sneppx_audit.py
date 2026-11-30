import importlib.util
import tempfile
import unittest
from pathlib import Path

_module_path = Path(__file__).resolve().parents[1] / "tools" / "sneppx_audit.py"
_spec = importlib.util.spec_from_file_location("sneppx_audit", _module_path)
assert _spec is not None and _spec.loader is not None
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
tracked_tree_counts = _module.tracked_tree_counts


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

    def test_uses_index_object_sizes_and_does_not_follow_symlinks(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            root.mkdir()
            outside = Path(temporary) / "outside.txt"
            outside.write_text("outside data that must not be counted", encoding="utf-8")
            (root / "tracked.txt").write_text("tracked\\n", encoding="utf-8")
            (root / "outside-link").symlink_to(outside)

            import subprocess
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "config", "core.symlinks", "true"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.invalid"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
            subprocess.run(["git", "-C", str(root), "add", "."], check=True)

            # A dirty working tree must not change the measured Git-index bytes.
            (root / "tracked.txt").write_text("modified after staging", encoding="utf-8")
            result = tracked_tree_counts(root)

            self.assertEqual(result["tracked_files"], 2)
            self.assertEqual(
                result["tracked_bytes"],
                len(b"tracked\\n") + len(str(outside).encode("utf-8")),
            )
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
