"""Offline, read-only layout check for a local PC installation. Python 3.10+."""

import argparse
import os
from pathlib import Path
import stat
import sys


# Fixed public file names only. A trailing slash means a nonempty directory.
BASE = ("Porsche.exe", "install.txt", "FEData/", "GameData/")
TABLES = ("FEData/Locale/festrings.loc", "FEData/Locale/hud.loc",
          "GameData/DashHud/hud.loc")
FONTS = tuple(
    f"FEData/Art/Univers{name}.ffn"
    for name in ("7b", "8b", "10b", "11b", "14b", "17b", "20b", "24b",
                 "C11b", "C11m", "C12b", "45b")
) + ("GameData/DashHud/UniversC12b.ffn", "GameData/DashHud/unviers9b.ffn",
     "GameData/DashHud/unviers9bi.ffn")
LAYOUTS = tuple(
    f"FEData/Layouts/{name}.lay"
    for name in ("carsetupdesc", "factdone", "factfirst", "factwelcome",
                 "levelvictory", "missionbrief", "partsdesc", "teamprofile",
                 "tournament")
)
MOVIES = tuple(f"FEData/Movies/er{i}pc-av.mad" for i in range(1, 5))
GROUPS = (
    (BASE, "Launcher basics", "启动目录基础项"),
    (TABLES, "Key non-English text tables", "非英语关键文本表"),
    (FONTS, "Additional language fonts", "扩展语言字体"),
    (LAYOUTS, "Additional language layouts", "扩展语言布局"),
    (MOVIES, "Optional Evolution movies", "可选生涯影片"),
)


def checked_stat(path):
    """Reject links and Windows reparse points, including directory junctions."""
    info = os.lstat(path)
    attrs = getattr(info, "st_file_attributes", 0)
    if stat.S_ISLNK(info.st_mode) or attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError
    return info


def game_root(raw):
    """Validate ancestors in order. Resolving the path first would follow links."""
    path = Path(raw)
    if (not raw or ".." in path.parts or raw.startswith(("//", "\\\\"))
            or "\n" in raw or "\r" in raw):
        raise ValueError
    if not path.is_absolute():
        if path.drive or path.root:
            raise ValueError
        path = Path.cwd() / path
    if path.drive.startswith("\\\\"):
        raise ValueError
    current = Path(path.anchor)
    for part in path.parts[1:]:
        if os.name == "nt" and (":" in part or part.endswith((" ", "."))):
            raise ValueError
        current /= part
        if not stat.S_ISDIR(checked_stat(current).st_mode):
            raise ValueError
    return current


def child(parent, name):
    """Honor the exact spelling first, then one unambiguous case variant."""
    path = parent / name
    try:
        return path, checked_stat(path)
    except FileNotFoundError:
        with os.scandir(parent) as entries:
            matches = [entry.name for entry in entries
                       if entry.name.isascii() and entry.name.lower() == name.lower()]
        if len(matches) != 1:
            raise ValueError from None
        path = parent / matches[0]
        return path, checked_stat(path)


def available(root, item):
    """Check a fixed item without walking subtrees or reading file contents."""
    if not any(item in group for group, _, _ in GROUPS):
        return False
    try:
        directory = root
        parts = item.rstrip("/").split("/")
        for name in parts[:-1]:
            directory, info = child(directory, name)
            if not stat.S_ISDIR(info.st_mode):
                return False
        # Launcher names are looked up directly. Locale assets accept case variants.
        if item in BASE:
            path = directory / parts[-1]
            info = checked_stat(path)
        else:
            path, info = child(directory, parts[-1])
        if item.endswith("/"):
            if not stat.S_ISDIR(info.st_mode):
                return False
            with os.scandir(path) as entries:
                return next(entries, None) is not None
        if not stat.S_ISREG(info.st_mode) or info.st_size <= 0:
            return False
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        fd = os.open(path, flags)
        try:
            opened = os.fstat(fd)
            return stat.S_ISREG(opened.st_mode) and opened.st_size > 0
        finally:
            os.close(fd)
    except (OSError, ValueError):
        return False


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # Default argparse errors may repeat private arguments.
        self.print_usage(sys.stderr)
        self.exit(2, "Invalid arguments. See --help. / 参数有误，请查看 --help。\n")


def main(argv=None):
    parser = Parser(
        prog="check_game.py", allow_abbrev=False,
        description="Read-only PC folder check. / 只读检查 PC 游戏目录。",
        epilog="0 = basics OK, 1 = check folder, 2 = usage error. "
               "Only the first group affects the folder result. / "
               "0 基础项通过，1 请检查目录，2 用法错误。只有第一组影响目录结果。",
    )
    parser.add_argument("folder", metavar="PATH",
                        help="Direct local path without links or '..'. / 本地目录，不能含链接或上级引用。")
    parser.add_argument("--lang", choices=("en", "zh"), default="en",
                        help="Report language (default English). / 报告语言，默认英语。")
    args = parser.parse_args(argv)
    zh = args.lang == "zh"
    try:
        root = game_root(args.folder)
    except (OSError, ValueError):
        print("请选择可读的本地目录，避免链接和上级引用。" if zh else
              "Choose a readable local folder without links or parent references.")
        return 1

    print("只检查关键目录结构，不验证版本兼容性、文件内容或授权。" if zh else
          "Layout only. File contents, version compatibility and licensing are unverified.")
    print("未通过项可能缺失、为空、不可读、类型不符或含链接。" if zh else
          "Flagged items may be missing, empty, unreadable, of the wrong type or linked.")
    for items, en_name, zh_name in GROUPS:
        missing = [name for name in items if not available(root, name)]
        name = zh_name if zh else en_name
        print(f"\n{name}  {len(items) - len(missing)}/{len(items)}")
        for relative in missing:
            print("  - " + relative)
        if items is BASE and missing:
            print("请检查所选目录层级和基础项。其余检查已跳过。" if zh else
                  "Check the selected folder and basic items. Remaining checks skipped.")
            return 1
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
