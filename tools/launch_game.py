"""Launch an explicitly chosen local installation. A preview never starts a process."""
from dataclasses import dataclass
import os
from pathlib import Path
import stat
import subprocess
import sys

if __package__:
    from .check_game import BASE, Parser, available, checked_stat, game_root
else:
    from check_game import BASE, Parser, available, checked_stat, game_root


@dataclass(frozen=True)
class Target:
    data: Path
    executable: Path
    external: bool


def select(game, engine=None):
    root = game_root(game)
    # External engines can read the data folders without the Windows program.
    needed = BASE if engine is None else ("FEData/", "GameData/")
    if not all(available(root, item) for item in needed):
        raise ValueError("incomplete data")
    if engine is None:
        if sys.platform != "win32":
            raise ValueError("Windows required")
        exe = root / "Porsche.exe"
    else:
        if not engine or not Path(engine).is_absolute() or ".." in Path(engine).parts:
            raise ValueError("select the installed binary by absolute path")
        candidate = Path(engine)
        name = "OpenUnleashed.exe" if sys.platform == "win32" else "OpenUnleashed"
        if candidate.name != name:
            raise ValueError("unexpected program")
        exe = game_root(str(candidate.parent)) / name
    info = checked_stat(exe)
    if not stat.S_ISREG(info.st_mode) or info.st_size == 0 or not os.access(exe, os.X_OK):
        raise ValueError("program is not an executable file")
    return Target(root, exe, engine is not None)


def start(target):
    env = os.environ.copy()
    env.pop("NFS5_GAME_PATH", None)
    if target.external:
        env["NFS5_GAME_PATH"] = str(target.data)
    return subprocess.Popen([str(target.executable)], cwd=target.executable.parent,
                            env=env, shell=False, close_fds=True)


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("folder", help="Folder containing your own installed PC game")
    parser.add_argument("--engine", help="Absolute path to your installed OpenUnleashed binary")
    parser.add_argument("--launch", action="store_true", help="Start the selected local program")
    parser.add_argument("--lang", choices=["en", "zh"], default="en")
    args = parser.parse_args(argv)
    zh = args.lang == "zh"
    try:
        target = select(args.folder, args.engine)
    except (ValueError, OSError):
        print("请检查游戏目录、程序路径和平台。原版程序仅限 Windows。" if zh else
              "Check the game folder, executable and platform. The original requires Windows.",
              file=sys.stderr)
        return 2
    print(("独立引擎" if target.external else "原版程序") if zh else
          ("External engine" if target.external else "Original program"), target.executable.name)
    if not args.launch:
        print("仅预览。确认来源可信并备份存档后，可加 --launch 启动。" if zh else
              "Preview only. Back up saves and verify the program before adding --launch.")
        return 0
    try:
        child = start(target)
    except OSError:
        print("未能启动程序。" if zh else "Could not start the program.", file=sys.stderr)
        return 1
    print("已创建进程，进程号" if zh else "Process started, PID", child.pid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
