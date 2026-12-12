"""Offline tests of the paired-PNG workflow. All inputs are disposable fixtures."""

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import stat
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from tools import local_textures as pages

try:
    from PIL import Image, PngImagePlugin
except ModuleNotFoundError as exc:
    if exc.name != "PIL":
        raise
    Image = None


# Known page IDs for solid RGB tiles. The 256-pixel width contributes a zero byte.
COLOR = (255, 32, 13)
IDS = {64: "86cc808d", 128: "3e4fe61d", 256: "e6dcb590"}


class PageIdTests(unittest.TestCase):
    def test_rgb_vectors(self):
        for width, expected in IDS.items():
            with self.subTest(width=width):
                self.assertEqual(pages.page_id(width, bytes(COLOR) * width**2), expected)

    def test_bad_width_or_byte_count(self):
        for width, length in ((32, 32 * 32 * 3), (64, 0), (64, 64 * 64 * 4), (128, 128 * 128 * 3 - 1)):
            with self.subTest(width=width, length=length), self.assertRaises(ValueError):
                pages.page_id(width, bytes(length))


class Fixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.game = self.root / "synthetic-game"
        self.source = self.root / "source"
        self.detail = self.root / "detail"
        self.output = self.game / "texpack-local"
        for folder in (self.game / "GameData", self.game / "FEData", self.source, self.detail):
            folder.mkdir(parents=True)
        for name in ("Porsche.exe", "install.txt"):
            (self.game / name).write_bytes(b"fixture")

    def run_cli(self, *args):
        log = StringIO()
        argv = ["local_textures.py", *map(str, args)]
        with mock.patch.object(sys, "argv", argv), redirect_stderr(log), redirect_stdout(log):
            try:
                pages.main()
                code = 0
            except SystemExit as exc:
                code = exc.code
        self.assertNotIn("Traceback", log.getvalue())
        self.assertNotIn(str(self.root), log.getvalue())
        return code, log.getvalue()

    def invoke(self, *args):
        return self.run_cli("--game", self.game, *args)

    def install(self):
        with redirect_stdout(StringIO()):
            return pages.install(self.game, self.source, self.detail, self.output)

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes() if p.is_file() else None
                for p in self.root.rglob("*")}


class ScanTests(Fixture):
    def fill(self, path):
        for folder in ("GameData", "FEData"):
            (path / folder).mkdir(parents=True, exist_ok=True)
            (path / folder / "data").write_bytes(b"fixture")
        for name in ("Porsche.exe", "install.txt"):
            (path / name).write_bytes(b"fixture")
        return path

    def report(self, base):
        before = self.snapshot()
        with mock.patch.dict(sys.modules, {"PIL": None}):
            code, out = self.run_cli("--scan", base)
        self.assertEqual(code, 0, out)
        self.assertEqual(before, self.snapshot())
        return json.loads(out)

    def test_direct_scan_and_target_states(self):
        self.fill(self.game)
        for state in ("missing", "present", "blocked"):
            with self.subTest(state=state):
                if state == "present":
                    self.output.mkdir()
                if state == "blocked":
                    self.output.rmdir()
                    self.output.write_bytes(b"do not overwrite")
                candidate, = self.report(self.game)["candidates"]
                self.assertEqual(candidate, dict(path=".", label="unknown", sample="unknown",
                                                 conflict=False, target="texpack-local", target_state=state))

    def test_multiple_folders_unicode_spaces_and_fingerprint_conflict(self):
        self.fill(self.game)
        label = "试车 35"
        child = self.fill(self.root / label / "Games" / "NFS")
        (child / "version.txt").write_bytes(b"3.0\n")
        content = b"g" * 2129965
        (child / "Porsche.exe").write_bytes(content)
        with mock.patch.dict(pages.PC_SAMPLES, {sha256(content).hexdigest(): "3.5"}):
            report = self.report(self.root)
        self.assertFalse(report["truncated"])
        self.assertEqual(report["errors"], 0)
        first, second = report["candidates"]
        self.assertEqual(first["path"], self.game.name)
        self.assertEqual(second, dict(path=label + "/Games/NFS", label="3.0", sample="3.5", conflict=True,
                                      target=label + "/Games/NFS/texpack-local", target_state="missing"))

    def test_archive_count_and_empty_or_incomplete_games(self):
        (self.root / "archive.ZIP").write_bytes(b"not a valid archive")
        (self.game / "GameData" / "file").touch()
        child = self.fill(self.root / "incomplete")
        (child / "install.txt").write_bytes(b"")
        report = self.report(self.root)
        self.assertEqual(report["archives"], 1)
        self.assertEqual(report["candidates"], [])
        self.assertFalse(report["truncated"])
        code, message = self.run_cli("--scan", self.root / "archive.ZIP")
        self.assertEqual(code, 1)
        self.assertIn("archive", message)

    def test_scan_isolated_from_write_modes_and_drives(self):
        before = self.snapshot()
        for args in (("--scan", ""), ("--scan", self.root, "--game", self.game),
                     ("--scan", self.root, "--source", self.source, "--detail", self.detail),
                     ("--scan", self.root, "--output", self.output),
                     ("--scan", self.root, "--pages", self.detail)):
            self.assertEqual(self.run_cli(*args)[0], 2)
        with mock.patch.object(pages.os, "scandir", side_effect=AssertionError("should never enumerate")):
            for path in (self.game.anchor, self.game / ".."):
                self.assertEqual(self.run_cli("--scan", path)[0], 1)
        self.assertEqual(before, self.snapshot())

    def test_wrong_target_and_unmounted_paths_do_not_expand_scope(self):
        self.fill(self.game)
        self.output.mkdir()
        before = self.snapshot()
        paths = [self.output, self.game / "GameData", self.root / "missing-device" / "Games"]
        if pages.os.name == "nt":
            paths.append("/mobile-storage/example-game")
        with mock.patch.object(pages.os, "scandir", side_effect=AssertionError("expanded scope")):
            for path in paths:
                with self.subTest(path=Path(path).name):
                    self.assertEqual(self.run_cli("--scan", path)[0], 1)
        self.assertEqual(before, self.snapshot())

    def test_scan_skips_data_and_private_subtrees(self):
        for name in ("texpack", "texpack-local", "SaveData", "Replays", "backups", "backup-2024",
                     "待删除", "旧备份", "NFS-old", ".git", "GameData", "FEData"):
            self.fill(self.root / name / "copy")
        self.assertEqual(self.report(self.root)["candidates"], [])
        self.assertEqual(self.run_cli("--scan", self.root / "待删除" / "copy")[0], 1)

    def test_cutoffs_are_explicit(self):
        self.fill(self.root / "a" / "b" / "c" / "d")
        report = self.report(self.root)
        self.assertTrue(report["truncated"])
        self.assertEqual(report["candidates"], [])
        for limit, field in (("MAX_DIRS", "directories"), ("MAX_ENTRIES", "entries")):
            with self.subTest(limit=limit), mock.patch.object(pages, limit, 1):
                report = self.report(self.root)
                self.assertTrue(report["truncated"])
                self.assertEqual(report[field], 1)

    def test_scanner_skips_link_and_junction_entries(self):
        self.fill(self.game)
        for mode, flags in ((stat.S_IFLNK, 0), (stat.S_IFDIR, stat.FILE_ATTRIBUTE_REPARSE_POINT)):
            entry = mock.Mock()
            entry.name = self.game.name
            entry.stat.return_value = SimpleNamespace(st_mode=mode, st_file_attributes=flags)
            listing = mock.MagicMock()
            listing.__enter__.return_value = iter([entry])
            with mock.patch.object(pages.os, "scandir", return_value=listing) as enumerate_dir:
                report = pages.scan(self.root)
                self.assertEqual(report["candidates"], [])
                enumerate_dir.assert_called_once_with(self.root)
                entry.stat.assert_called_once_with(follow_symlinks=False)

    def test_access_failure_is_reported(self):
        real_scandir = pages.os.scandir

        def denied(path):
            if path == self.detail:
                raise PermissionError
            return real_scandir(path)

        self.fill(self.game)
        with mock.patch.object(pages.os, "scandir", denied):
            report = pages.scan(self.root)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(len(report["candidates"]), 1)


class InputTests(Fixture):
    def test_sample_is_independent_of_label(self):
        (self.game / "version.txt").write_bytes(b"3.0")
        content = bytes(2129965)
        (self.game / "Porsche.exe").write_bytes(content)
        self.assertIn("sample (SHA-256) unknown", self.invoke()[1])
        with mock.patch.dict(pages.PC_SAMPLES, {sha256(content).hexdigest(): "3.5"}):
            code, log = self.invoke()
            self.assertEqual(code, 0)
            self.assertIn("sample (SHA-256) 3.5", log)
            self.assertIn("conflicting label", log)

    def test_inspection_only_counts_matching_nonempty_files(self):
        cars = self.game / "GameData" / "CarModel"
        cars.mkdir()
        for name in ("one.FSH", "two.fsh", "one.TpG", "ignore.png"):
            (cars / name).write_bytes(b"sample")
        (cars / "empty.tpg").touch()
        for marker, label in ((b"3.0\0", "3.0"), (b"3.5\r\n", "3.5"), (b"custom", "unknown")):
            with self.subTest(label=label), mock.patch.dict(sys.modules, {"PIL": None}):
                (self.game / "version.txt").write_bytes(marker)
                before = self.snapshot()
                code, log = self.invoke()
                self.assertEqual(code, 0)
                self.assertIn("PC label (unverified) " + label, log)
                self.assertIn("GameData/CarModel .fsh 2", log)
                self.assertIn("GameData/CarModel .tpg 1", log)
                self.assertIn("GameData/Track missing", log)
                self.assertEqual(before, self.snapshot())

    def test_missing_or_empty_markers(self):
        (self.game / "install.txt").write_bytes(b"")
        self.assertEqual(self.invoke()[0], 1)
        (self.game / "Porsche.exe").unlink()
        self.assertEqual(self.invoke()[0], 1)
        self.assertFalse(self.output.exists())

    def test_partial_batch_is_rejected(self):
        for args in (("--source", self.source), ("--output", self.output, "--detail", self.detail)):
            with self.subTest(args=args):
                self.assertEqual(self.invoke(*args)[0], 2)
                self.assertFalse(self.output.exists())

    def test_paths_checked_before_rendering(self):
        child = self.source / "nested"
        child.mkdir()
        self.output.mkdir()
        paths = [
            (self.source, self.detail, self.game / "texpack"),
            (self.source, self.detail, self.root / "texpack-local"),
            (self.source, self.source, self.output),
            (child, self.source, self.output),
            (self.source, child, self.output),
            (self.output, self.detail, self.output),
            (self.source, self.game, self.output),
            (self.source / ".." / "source", self.detail, self.output),
        ]
        before = self.snapshot()
        with mock.patch.object(pages, "files", side_effect=AssertionError("unsafe path reached file scan")):
            for args in paths:
                with self.subTest(args=args), self.assertRaises(ValueError):
                    pages.install(self.game, *args)
        self.assertEqual(before, self.snapshot())

    def test_link_and_reparse_point_in_ancestor(self):
        # Simulate both attributes portably, even where creating a link needs privileges.
        real_stat = Path.lstat
        for mode, flags in ((stat.S_IFLNK, 0), (stat.S_IFDIR, stat.FILE_ATTRIBUTE_REPARSE_POINT)):
            def lstat(path):
                if path == self.game:
                    return SimpleNamespace(st_mode=mode, st_file_attributes=flags)
                return real_stat(path)

            with self.subTest(flags=flags), mock.patch.object(Path, "lstat", lstat):
                with self.assertRaises(ValueError):
                    pages.checked(self.game / "GameData")

    def test_names_and_batch_limit_checked_before_decode(self):
        (self.source / "a.png").touch()
        (self.detail / "b.png").touch()
        with self.assertRaisesRegex(ValueError, "one to one"):
            self.install()
        (self.source / "b.png").touch()
        (self.detail / "a.png").touch()
        with mock.patch.object(pages, "LIMIT", 1), self.assertRaises(ValueError):
            self.install()
        # Case-insensitive collisions must also fail on case-sensitive hosts.
        pair = [self.source / "a.png", self.source / "A.PNG"]
        with mock.patch.object(Path, "iterdir", return_value=iter(pair)), self.assertRaisesRegex(ValueError, "Conflicting"):
            pages.files(self.source)
        self.assertFalse(self.output.exists())


@unittest.skipIf(Image is None, "Pillow is optional for the image tests")
class ImageTests(Fixture):
    def test_default_output_is_game_relative_and_does_not_overwrite(self):
        self.pair("one.png")
        args = ("--source", self.source, "--detail", self.detail)
        code, log = self.invoke(*args)
        self.assertEqual(code, 0, log)
        self.assertTrue((self.output / "ai_86cc808d_64_256x256.png").is_file())
        before = self.snapshot()
        self.assertEqual(self.invoke(*args)[0], 1)
        self.assertEqual(self.invoke(*args, "--output", self.root / "texpack-local")[0], 1)
        self.assertEqual(before, self.snapshot())

    def test_supplied_pages_to_png(self):
        tile = Image.new("RGBA", (64, 64), (*COLOR, 255))
        tile.putpixel((0, 0), (3, 8, 30, 127))
        tile.putpixel((0, 63), (0, 8, 30, 128))
        tile.save(self.source / "rgb.png")
        tile.save(self.source / "bottom-up.bmp")
        buf = bytearray((self.source / "bottom-up.bmp").read_bytes())
        struct.pack_into("<i", buf, 22, -64)
        buf[54:] = tile.tobytes("raw", "BGRA")
        (self.source / "top-down.bmp").write_bytes(buf)
        fresh = self.root / "normalized"
        args = ("--pages", self.source, "--source", fresh)
        code, log = self.invoke(*args)
        self.assertEqual(code, 0, log)
        self.assertIn("duplicates skipped 2", log)
        path, = fresh.glob("*.png")
        with Image.open(path) as copy:
            self.assertEqual(copy.getpixel((0, 0)), (0, 0, 0, 0))
            self.assertEqual(copy.getpixel((0, 63)), (0, 8, 30, 255))
        self.assertEqual(self.invoke(*args)[0], 1)
        for dest in (self.source / "raw", self.game / "raw"):
            self.assertEqual(self.invoke("--pages", self.source, "--source", dest)[0], 1)
            self.assertFalse(dest.exists())

    def test_malformed_bmp_does_not_publish_partial_batch(self):
        Image.new("RGB", (64, 64), COLOR).save(self.source / "a.png")
        fresh = self.root / "normalized"
        for content in (b"BM", b"BM" + bytes(52)):
            (self.source / "b.bmp").write_bytes(content)
            self.assertEqual(self.invoke("--pages", self.source, "--source", fresh)[0], 1)
            self.assertFalse(fresh.exists())

    def pair(self, name, width=64, donor=256, color=COLOR):
        Image.new("RGB", (width, width), color).save(self.source / name)
        info = PngImagePlugin.PngInfo()
        info.add_text("Comment", "synthetic input metadata")
        Image.new("RGB", (donor, donor), (60, 90, 120)).save(self.detail / name, pnginfo=info)

    def test_batch_names_rgb8_and_pixels(self):
        expected = []
        for name, width, donor, side in (("a", 64, 256, 256), ("b", 128, 256, 256), ("c", 256, 1024, 512)):
            self.pair(name + ".png", width, donor)
            expected.append(f"ai_{IDS[width]}_{width}_{side}x{side}.png")
        before = self.snapshot()
        code, log = self.invoke("--source", self.source, "--detail", self.detail, "--output", self.output)
        self.assertEqual(code, 0)
        self.assertIn("Verified PNG pages written 3", log)
        self.assertEqual(sorted(p.name for p in self.output.iterdir()), sorted(expected))
        for name, side in zip(expected, (256, 256, 512)):
            self.assertIn("texpack-local/" + name, log)
            page = self.output / name
            self.assertEqual(page.read_bytes()[24:29], bytes((8, 2, 0, 0, 0)))
            with Image.open(page) as result:
                self.assertEqual((result.format, result.mode, result.size), ("PNG", "RGB", (side, side)))
                self.assertNotIn("Comment", result.info)
                self.assertEqual(result.tobytes(), bytes((60, 90, 120)) * side**2)
        after = self.snapshot()
        self.assertEqual(before, {k: v for k, v in after.items() if "texpack-local" not in k.parts})

    def test_mask_threshold_applies_to_hash_and_pixels(self):
        src = Image.new("RGBA", (64, 64), COLOR + (127,))
        src.paste(COLOR + (128,), (32, 0, 64, 64))
        src.save(self.source / "alpha.png")
        Image.new("RGBA", (256, 256), (4, 5, 6, 0)).save(self.detail / "ALPHA.PNG")
        rgb = (bytes(32 * 3) + bytes(COLOR) * 32) * 64
        key = sha256(rgb + bytes([64])).hexdigest()[8:16]
        name = f"ai_{key}_64_256x256.png"
        self.assertEqual(self.install(), [name])
        with Image.open(self.output / name) as result:
            row = bytes(128 * 3) + bytes((4, 5, 6)) * 128
            self.assertEqual(result.tobytes(), row * 256)

    def test_invalid_pages_leave_no_output(self):
        for folder, mode, size in (
            (self.source, "RGB", (96, 96)),
            (self.source, "RGB", (64, 63)),
            (self.source, "L", (64, 64)),
            (self.source, "RGBA", (64, 64)),  # entirely transparent
            (self.detail, "RGB", (128, 128)),
            (self.detail, "RGB", (256, 128)),
        ):
            with self.subTest(folder=folder.name, mode=mode, size=size):
                self.pair("a.png")
                Image.new(mode, size).save(folder / "a.png")
                before = self.snapshot()
                with self.assertRaises(ValueError):
                    self.install()
                self.assertEqual(before, self.snapshot())

    def test_bad_second_file_does_not_expose_first(self):
        self.pair("a.png")
        self.pair("b.png", color=(1, 2, 3))
        (self.detail / "b.png").write_bytes(b"broken")
        before = self.snapshot()
        code, _ = self.invoke("--source", self.source, "--detail", self.detail, "--output", self.output)
        self.assertEqual(code, 1)
        self.assertEqual(before, self.snapshot())

    def test_duplicate_source_identity(self):
        self.pair("a.png")
        self.pair("b.png")
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "Duplicate source"):
            self.install()
        self.assertEqual(before, self.snapshot())

    def test_same_identity_never_overwrites_existing_files(self):
        self.pair("one.png")
        self.output.mkdir()
        for name in ("ai_86cc808d_64_256x256.png", "custom_86cc808d_64_512x512.bmp"):
            with self.subTest(name=name):
                existing = self.output / name
                existing.write_bytes(b"keep")
                before = self.snapshot()
                with self.assertRaisesRegex(ValueError, "same identity"):
                    self.install()
                self.assertEqual(before, self.snapshot())
                existing.unlink()

    def test_second_write_failure_rolls_back_only_added_pages(self):
        self.pair("a.png")
        self.pair("b.png", color=(7, 8, 9))
        self.output.mkdir()
        (self.output / "note.txt").write_bytes(b"keep")
        before = self.snapshot()
        with mock.patch.object(pages.os, "fsync", side_effect=[None, OSError("full")]) as sync:
            with self.assertRaises(OSError):
                self.install()
        self.assertEqual(sync.call_count, 2)
        self.assertEqual(before, self.snapshot())


if __name__ == "__main__":
    unittest.main()
