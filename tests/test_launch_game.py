"""No game or installed runtime required. Processes are intercepted in all tests."""
from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import launch_game as launcher


class LaunchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name)
        self.root = base / "赛车 & 55"
        for name in ("GameData", "FEData"):
            place = self.root / name
            place.mkdir(parents=True)
            (place / "test").write_text("dummy")
        self.engine = base / ("OpenUnleashed.exe" if sys.platform == "win32" else "OpenUnleashed")
        self.engine.write_bytes(b"synthetic")
        self.engine.chmod(0o700)
        self.args = [str(self.root), "--engine", str(self.engine)]
        mock = patch.object(launcher.subprocess, "Popen")
        self.proc = mock.start()
        self.addCleanup(mock.stop)
        self.err = io.StringIO()
        self.out = io.StringIO()

    def call(self, *args):
        with redirect_stdout(self.out), redirect_stderr(self.err):
            return launcher.main(list(args))

    def test_preview_is_default_and_contains_no_location(self):
        self.assertEqual(self.call(*self.args), 0)
        self.assertNotIn(str(self.root), self.out.getvalue())
        self.proc.assert_not_called()

    def test_separate_engine_with_no_pc_exe(self):
        with patch.dict(os.environ, {"NFS5_GAME_PATH": "previous"}):
            self.assertEqual(self.call(*self.args, "--lang", "zh", "--launch"), 0)
            self.assertEqual(os.environ["NFS5_GAME_PATH"], "previous")
        args, options = self.proc.call_args
        self.assertEqual(args, ([str(self.engine)],))
        self.assertEqual(options["env"]["NFS5_GAME_PATH"], str(self.root))
        self.assertFalse(options["shell"])
        self.assertEqual(options["cwd"], self.engine.parent)

    def test_stock_on_windows(self):
        program = self.root / "Porsche.exe"
        program.write_bytes(b"synthetic")
        program.chmod(0o700)
        (self.root / "install.txt").write_bytes(b"test")
        with patch.object(sys, "platform", "win32"), patch.dict(os.environ, {"NFS5_GAME_PATH": "stale"}):
            self.assertEqual(self.call(str(self.root), "--launch"), 0)
        args, options = self.proc.call_args
        self.assertEqual(args, ([str(program)],))
        self.assertEqual(options["cwd"], self.root)
        self.assertNotIn("NFS5_GAME_PATH", options["env"])
        self.assertFalse(options["shell"])
        self.proc.reset_mock()
        with patch.object(sys, "platform", "linux"):
            self.assertEqual(self.call(str(self.root), "--launch"), 2)
        self.proc.assert_not_called()

    def test_wrong_folder_cannot_fall_back(self):
        (self.root / "FEData" / "test").unlink()
        self.assertEqual(self.call(*self.args, "--launch"), 2)
        self.assertNotIn(str(self.root), self.err.getvalue())
        self.proc.assert_not_called()

    def test_no_command_strings_or_search_path(self):
        for name in ("", "OpenUnleashed", "Porsche.exe", str(self.engine) + " --argument",
                     str(self.root / ".." / self.engine.name), str(self.root / "launch.bat")):
            self.assertEqual(self.call(str(self.root), "--engine", name, "--launch"), 2)
        self.proc.assert_not_called()

    def test_linked_engine_rejected(self):
        real = self.engine.with_name("other")
        self.engine.rename(real)
        try:
            self.engine.symlink_to(real)
        except (NotImplementedError, OSError):
            self.skipTest("symlink creation unavailable")
        self.assertEqual(self.call(*self.args, "--launch"), 2)
        self.proc.assert_not_called()

    def test_child_failure_is_reported(self):
        self.proc.side_effect = OSError(str(self.root))
        self.assertEqual(self.call(*self.args, "--launch"), 1)
        self.assertNotIn(str(self.root), self.err.getvalue())
        self.proc.assert_called_once()

    def test_partial_launch_flag_rejected(self):
        with self.assertRaises(SystemExit):
            self.call(*self.args, "--la")
        self.proc.assert_not_called()
