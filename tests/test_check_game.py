"""Only synthetic, disposable fixtures are used. Run from the repository root."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from tools import check_game as check


class PreflightTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "private-folder"
        self.root.mkdir()
        self.fixtures = []

    def put(self, name, data=b"x"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.fixtures.append(path)
        return path

    def basics(self):
        for name in ("Porsche.exe", "install.txt", "FEData/stub", "GameData/stub"):
            self.put(name)

    def report(self, *args):
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            try:
                code = check.main(list(args))
            except SystemExit as exc:
                code = exc.code
        text = output.getvalue()
        self.assertNotIn("private-folder", text)
        self.assertNotIn("Traceback", text)
        return code, text

    def test_empty_folder_fails_basics_and_stops(self):
        code, text = self.report(str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("0/4", text)
        self.assertNotIn("movies", text)

    def test_wrong_type_empty_file_and_empty_directory(self):
        (self.root / "Porsche.exe").mkdir()
        self.put("install.txt", b"")
        (self.root / "FEData").mkdir()
        self.put("GameData", b"directory expected")
        code, text = self.report(str(self.root), "--lang", "zh")
        self.assertEqual(code, 1)
        self.assertIn("基础项  0/4", text)

    def test_unreadable_file_without_path_disclosure(self):
        self.basics()
        with mock.patch.object(os, "open", side_effect=PermissionError("private-folder")):
            code, text = self.report(str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("install.txt", text)

    def test_optional_groups_do_not_block_basics(self):
        self.basics()
        self.put("SaveData/private-folder")
        self.put("unrelated/private-folder")
        code, text = self.report(str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("Launcher basics  4/4", text)
        self.assertIn("0/15", text)
        self.assertIn("0/9", text)
        self.assertIn("Optional Evolution movies  0/4", text)
        self.assertNotIn("SaveData", text)

    def test_complete_fixture_stays_unchanged(self):
        self.basics()
        for items in (check.TABLES, check.FONTS, check.LAYOUTS, check.MOVIES):
            for name in items:
                self.put(name)

        def snapshot():
            return {f: (f.stat().st_mtime_ns, f.read_bytes())
                    for f in self.fixtures}

        before = snapshot()
        code, text = self.report("--lang", "zh", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("扩展语言字体  15/15", text)
        self.assertIn("扩展语言布局  9/9", text)
        self.assertIn("可选生涯影片  4/4", text)
        self.assertNotIn("  - ", text)
        self.assertEqual(snapshot(), before)

    def test_case_variant_and_empty_movie(self):
        self.basics()
        self.put("FEData/Art/Univers45b.FFN")
        self.put("FEData/Movies/er1pc-av.mad", b"")
        code, text = self.report(str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("1/15", text)
        self.assertIn("  - FEData/Movies/er1pc-av.mad", text)

    def test_bad_path_and_usage_redacted(self):
        for path in ("", str(self.root / "none"), str(self.root / ".."),
                     "//private-folder/share", "\\\\private-folder\\share", "a\nb"):
            self.assertEqual(self.report(path)[0], 1)
        self.assertEqual(self.report(str(self.root), "private-folder")[0], 2)
        self.assertEqual(self.report("--help")[0], 0)

    def test_unlisted_targets_rejected_before_any_access(self):
        with mock.patch.object(os, "lstat", side_effect=AssertionError):
            for item in ("../outside", "/root", "FEData/../Porsche.exe", "SaveData/"):
                self.assertFalse(check.available(self.root, item))

    def test_no_descendant_access_through_reparse_point(self):
        self.basics()
        self.put("FEData/Movies/er1pc-av.mad")
        point = self.root / "FEData/Movies"
        real_lstat = os.lstat

        def guarded(path, *args, **kwargs):
            if Path(path) == point:
                return SimpleNamespace(st_mode=stat.S_IFDIR,
                                       st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            self.assertNotIn(point, Path(path).parents)
            return real_lstat(path, *args, **kwargs)

        with mock.patch.object(os, "lstat", side_effect=guarded):
            self.assertEqual(self.report(str(point / "private-folder"))[0], 1)
            code, text = self.report(str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("0/4", text)

    def test_symlink_metadata(self):
        with mock.patch.object(os, "lstat", return_value=SimpleNamespace(st_mode=stat.S_IFLNK)):
            with self.assertRaises(ValueError):
                check.checked_stat(self.root)

    def test_native_symlink_file_and_directory(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        target = outside / "file"
        target.write_bytes(b"x")
        try:
            (self.root / "Porsche.exe").symlink_to(target)
            (self.root / "FEData").symlink_to(outside, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("This runner cannot create symlinks")
        self.put("install.txt")
        self.put("GameData/stub")
        code, text = self.report(str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("  - Porsche.exe", text)
        self.assertIn("  - FEData/", text)
        self.assertEqual(self.report(str(self.root / "FEData"))[0], 1)


if __name__ == "__main__":
    unittest.main()
