"""Find local game folders, inspect data or install paired PNGs for b19.

Offline only. No game archives are opened, no models are downloaded, and no
executable is launched. The optional image step needs Pillow (>= 10).
"""
import argparse
from collections import deque
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import tempfile

SOURCES = (("GameData/Track", ".fsh"), ("GameData/Track/Sky", ".fsh"),
           ("GameData/CarModel", ".fsh"), ("GameData/CarModel", ".tpg"),
           ("GameData/DashHud", ".fsh"), ("GameData/Render", ".fsh"),
           ("FEData/Art", ".fsh"), ("FEData/TrackArt", ".fsh"))
FOLDER = "texpack-local"
LIMIT = 2048
MAX_DEPTH, MAX_DIRS, MAX_ENTRIES = 3, 1000, 20000
ARCHIVES = {".zip", ".7z", ".rar", ".iso", ".tar", ".tgz"}
SKIP_NAMES = {"gamedata", "fedata", "texpack", FOLDER, "savedata", "savegames",
              "saves", "save", "replay", "replays", "frames", "待删除", "回放", "存档"}
BACKUP = re.compile(r"(?:^|[ ._-])(?:backups?|bak|old|trash|texpack)(?:$|[ ._-])|备份|待删除")
PC_SAMPLES = {
    "493e8b07acba0dc5486b10fe201418b50fb68425ecfe0189ea8cb315cbae2d96": "3.0",
    "d1e6e662e3bd2c12929c0eec8f74dbb5c2447988afd2ab083b9f8eab6b29ab8e": "3.5",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def linked(attr):
    return stat.S_ISLNK(attr.st_mode) or bool(
        getattr(attr, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def checked(path, directory=True):
    path = Path(path).expanduser()
    require(".." not in path.parts, "Use a direct path without parent references")
    require(path.is_absolute() or not path.anchor, "Use a complete path on one volume")
    if os.name == "nt":
        require(all(":" not in p and not p.endswith((" ", ".")) for p in path.parts if p != path.anchor),
                "Use a direct local path")
    path = path.absolute()
    require(not path.anchor.startswith(("//", "\\\\")), "Use a local volume")
    for part in (*reversed(path.parents), path):
        attr = part.lstat()
        require(not linked(attr), "Links and reparse points are not supported")
    test = stat.S_ISDIR if directory else stat.S_ISREG
    require(test(attr.st_mode), "Unexpected file type")
    return path


def layout(game):
    game = checked(game)
    for name in ("Porsche.exe", "install.txt"):
        require(checked(game / name, False).stat().st_size > 0, "Empty game marker")
    for root in ("GameData", "FEData"):
        checked(game / root)
    return game


def identify(game):
    tag = "unknown"
    marker = game / "version.txt"
    if os.path.lexists(marker):
        with checked(marker, False).open("rb") as f:
            value = f.read(64).strip().strip(b"\0")
            if value in (b"3.0", b"3.5"):
                tag = value.decode("ascii")
    exe = checked(game / "Porsche.exe", False)
    version = "unknown"
    if exe.stat().st_size == 2129965:
        with exe.open("rb") as f:
            version = PC_SAMPLES.get(hashlib.sha256(f.read(2129966)).hexdigest(), "unknown")
    return {"label": tag, "sample": version, "conflict": "unknown" not in (version, tag) and tag != version}


def excluded(name):
    key = name.casefold()
    return key.startswith(".") or key in SKIP_NAMES or bool(BACKUP.search(key))


def target_state(target):
    try:
        checked(target)
    except FileNotFoundError:
        return "missing"
    except (OSError, ValueError):
        return "blocked"
    return "present"


def scan(root):
    """Return candidate paths relative to a user-selected folder, without writing."""
    require(Path(root).suffix.lower() not in ARCHIVES,
            "An archive cannot be scanned. Choose the extracted game folder.")
    root = checked(root)
    require(root.parent != root and not os.path.ismount(root), "Choose a folder below the volume root")
    require(not excluded(root.name) and "待删除" not in root.parts,
            "Choose the game folder or a parent outside excluded folders")
    report = dict(candidates=[], truncated=False, errors=0, archives=0, directories=0, entries=0)

    class BudgetReached(Exception):
        pass

    def entries(path):
        if report["directories"] >= MAX_DIRS:
            raise BudgetReached
        report["directories"] += 1
        with os.scandir(checked(path)) as stream:
            for entry in stream:
                if report["entries"] >= MAX_ENTRIES:
                    raise BudgetReached
                report["entries"] += 1
                try:
                    info = entry.stat(follow_symlinks=False)
                except OSError:
                    report["errors"] += 1
                    continue
                if not linked(info):
                    yield entry.name, info.st_mode

    def candidate(folder):
        try:
            layout(folder)
        except (FileNotFoundError, NotADirectoryError, ValueError):
            return
        for data in ("GameData", "FEData"):
            if not any(stat.S_ISREG(mode) or stat.S_ISDIR(mode) for _, mode in entries(folder / data)):
                return
        rel = folder.relative_to(root)
        report["candidates"].append({
            "path": rel.as_posix(), **identify(folder),
            "target": (rel / FOLDER).as_posix(), "target_state": target_state(folder / FOLDER)
        })

    pending = deque([(root, 0)])
    try:
        while pending:
            folder, depth = pending.popleft()
            try:
                candidate(folder)
                for name, mode in entries(folder):
                    if stat.S_ISREG(mode) and Path(name).suffix.lower() in ARCHIVES:
                        report["archives"] += 1
                    if not stat.S_ISDIR(mode) or excluded(name):
                        continue
                    if depth == MAX_DEPTH or len(pending) >= MAX_DIRS:
                        report["truncated"] = True
                        continue
                    child = folder / name
                    if not os.path.ismount(child):
                        pending.append((child, depth + 1))
            except (OSError, ValueError):
                report["errors"] += 1
    except BudgetReached:
        report["truncated"] = True
    report["candidates"].sort(key=lambda item: item["path"])
    return report


def inspect(game):
    game = layout(game)
    identity = identify(game)
    print("PC label (unverified)", identity["label"])
    print("PC executable sample (SHA-256)", identity["sample"])
    if identity["conflict"]:
        print("WARNING: conflicting label and executable sample")
    for rel, suffix in SOURCES:
        try:
            directory = checked(game / rel)
        except FileNotFoundError:
            print(rel, "missing", suffix)
            continue
        count = sum(1 for p in directory.iterdir() if p.suffix.lower() == suffix
                    and checked(p, False).stat().st_size > 0)
        print(rel, suffix, count)
    return game


def page_id(width, rgb):
    require(width in (64, 128, 256) and len(rgb) == width * width * 3,
            "Unsupported source dimensions")
    return hashlib.sha256(rgb + bytes([width & 255])).hexdigest()[8:16]


def files(folder):
    result = {}
    for path in folder.iterdir():
        if path.suffix.lower() != ".png":
            continue
        require(len(result) < LIMIT, "Too many pages")
        name = path.name.casefold()
        require(name not in result, "Conflicting names")
        result[name] = checked(path, False)
    require(result, "No PNGs supplied")
    return result


def read(path, sizes):
    from PIL import Image
    require(path.stat().st_size <= 8 * 1024 * 1024, "Input PNG exceeds 8 MiB")
    with path.open("rb") as f:
        header = f.read(26)
    require(len(header) == 26 and header[12:16] == b"IHDR" and header[24] == 8
            and header[25] in (2, 6), "Expected an 8-bit RGB or RGBA PNG")
    w, h = struct.unpack_from(">II", header, 16)
    require(w == h and w in sizes, "Unsupported PNG dimensions")
    with Image.open(path, formats=["PNG"]) as im:
        require(im.width == im.height and im.width in sizes and im.mode in ("RGB", "RGBA")
                and not im.is_animated, "Use single-frame RGB or RGBA PNGs at supported sizes")
        im.load()
        return im.convert("RGBA")


def read_bgra(path):
    """Read only simple uncompressed 32-bit BMPs with a meaningful alpha byte."""
    from PIL import Image
    require(path.stat().st_size <= 54 + 256 * 256 * 4, "Oversized BMP")
    data = path.read_bytes()
    require(len(data) >= 54 and data[:2] == b"BM", "Invalid BMP")
    offset, header, w, h, planes, depth, compression = struct.unpack_from("<IIiiHHI", data, 10)
    require(offset == 54 and header == 40 and planes == 1 and depth == 32 and compression == 0,
            "Expected an uncompressed 32-bit BGRA BMP")
    require(w in (64, 128, 256) and abs(h) == w and len(data) == 54 + w*w*4,
            "Unsupported BMP dimensions or length")
    return Image.frombytes("RGBA", (w, w), data[offset:], "raw", "BGRA", 0, -1 if h > 0 else 1)


def components(src):
    from PIL import Image
    mask = src.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    require(mask.getbbox() is not None, "Invisible source page")
    plain = Image.new("RGB", src.size)
    plain.paste(src.convert("RGB"), mask=mask)
    return plain, mask


def prepare(game, pages, source):
    """Convert a flat, explicitly selected set of authorized pages to fresh PNGs."""
    game, pages = checked(game), checked(pages)
    source = Path(source).expanduser().absolute()
    checked(source.parent)
    require(source.name not in ("", ".", "..") and not os.path.lexists(source)
            and not source.is_relative_to(game) and not source.is_relative_to(pages),
            "Choose a new source folder outside the game and input directories")
    inputs = []
    for path in pages.iterdir():
        if path.suffix.lower() in (".png", ".bmp"):
            require(len(inputs) < LIMIT, "Split the inputs into smaller batches")
            inputs.append(checked(path, False))
    require(inputs, "No page images supplied")
    with tempfile.TemporaryDirectory(dir=source.parent) as tmp:
        stage = Path(tmp) / "pages"
        stage.mkdir()
        ids = {}
        for path in sorted(inputs):
            src = read_bgra(path) if path.suffix.lower() == ".bmp" else read(path, (64, 128, 256))
            rgb, mask = components(src)
            key = page_id(src.width, rgb.tobytes())
            name = f"page_{key}_{src.width}.png"
            fingerprint = hashlib.sha256(rgb.tobytes() + mask.tobytes()).digest()
            if name in ids:
                require(ids[name] == fingerprint, "Ambiguous source identity")
                continue
            ids[name] = fingerprint
            rgb.putalpha(mask)
            rgb.save(stage / name, format="PNG")
        require(not os.path.lexists(source), "Source folder exists")
        stage.rename(source)
    print("Prepared pages", len(ids), "duplicates skipped", len(inputs) - len(ids))


def render(original, detail, stage):
    from PIL import Image
    src = read(original, (64, 128, 256))
    w = src.width
    k = 4 if w == 64 else 2
    target = (w * k, w * k)
    plain, mask = components(src)
    key = page_id(w, plain.tobytes())
    donor = read(detail, (w * 4, w * k)).convert("RGB")
    # The renderer retains the game's low-frequency colour and alpha. Only
    # detail comes from the supplied page. Do not copy paths or metadata.
    if donor.size != target:
        donor = donor.resize(target, Image.Resampling.LANCZOS)
    out = Image.new("RGB", target)
    out.paste(donor, mask=mask.resize(target, Image.Resampling.NEAREST))
    name = f"ai_{key}_{w}_{target[0]}x{target[1]}.png"
    dest = stage / name
    require(not dest.exists(), "Duplicate source identity")
    out.save(dest, format="PNG", interlace=0, compress_level=6)
    with Image.open(dest) as check:
        require(check.mode == "RGB" and check.size == target and check.tobytes() == out.tobytes(),
                "Output validation failed")
    return name


def install(game, source, detail, output):
    game, source, detail = map(checked, (game, source, detail))
    output = Path(output).expanduser().absolute()
    require(output == game / FOLDER and output.name == FOLDER, "Use the game's texpack-local directory")
    for path in (source, detail):
        require(not path.is_relative_to(output) and not output.is_relative_to(path),
                "Inputs must be separate from the destination")
    require(not source.is_relative_to(detail) and not detail.is_relative_to(source),
            "Use separate source and detail folders")
    a, b = files(source), files(detail)
    require(a.keys() == b.keys(), "Source and detail PNG names must match one to one")
    previous = set()
    if os.path.lexists(output):
        checked(output)
        for file in output.iterdir():
            checked(file, False)
            if file.suffix.lower() not in (".png", ".bmp"):
                continue
            m = re.fullmatch(r".+_([a-f0-9]{8}_(?:64|128|256))_[0-9]+x[0-9]+\.(png|bmp)", file.name)
            require(m and m[1] not in previous, "Review existing unrecognized or duplicate pages")
            previous.add(m[1])
    require(len(previous) + len(a) <= LIMIT, "Pack exceeds the 2048-page limit")
    # Validate the entire batch before exposing any files to the renderer.
    with tempfile.TemporaryDirectory(prefix=".local-pages-", dir=game) as tmp:
        stage = Path(tmp)
        names = []
        for name in sorted(a):
            candidate = render(a[name], b[name], stage)
            key = "_".join(candidate.split("_")[1:3])
            require(key not in previous, "An existing page has the same identity")
            names.append(candidate)
        output.mkdir(exist_ok=True)
        checked(output)
        added = []
        try:
            for name in names:
                target = output / name
                blob = (stage / name).read_bytes()
                with target.open("xb") as f:
                    added.append(target)
                    f.write(blob)
                    f.flush()
                    os.fsync(f.fileno())
                require(target.read_bytes() == blob, "Output read-back mismatch")
        except BaseException:
            for target in added:
                target.unlink(missing_ok=True)
            raise
    for name in names:
        print(FOLDER + "/" + name)
    return names


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    where = parser.add_mutually_exclusive_group(required=True)
    where.add_argument("--scan", help="Read-only JSON discovery under one folder, at most three levels down")
    where.add_argument("--game", help="Exact game folder selected after scanning")
    parser.add_argument("--pages", type=Path, help="Normalize supplied PNG or BGRA BMP pages into a new --source folder")
    for key in ("source", "detail", "output"):
        parser.add_argument("--" + key, type=Path)
    args = parser.parse_args()
    if args.scan is not None:
        if not args.scan.strip() or any((args.pages, args.source, args.detail, args.output)):
            parser.error("Use --scan with one nonempty folder path and no other options")
    elif not args.game.strip():
        parser.error("Choose a game folder")
    elif args.pages:
        if not args.source or args.detail or args.output:
            parser.error("Use --pages with --game and --source only")
    elif any((args.source, args.detail, args.output)) and not (args.source and args.detail):
        parser.error("Supply --source and --detail together, optionally with --output")
    try:
        if args.scan is not None:
            print(json.dumps(scan(args.scan), indent=2))
            return
        game = inspect(args.game)
        if args.pages:
            prepare(game, args.pages, args.source)
        elif args.source:
            names = install(game, args.source, args.detail, args.output or game / FOLDER)
            print("Verified PNG pages written", len(names))
    except ImportError:
        parser.exit(1, "Image processing requires a local installation of Pillow.\n")
    except ValueError as e:
        parser.exit(1, str(e) + "\n")
    except (OSError, SyntaxError):
        if args.scan is not None:
            parser.exit(1, "Choose an existing, readable local folder on this device.\n")
        parser.exit(1, "Check the game root, permissions, PNG data and free space.\n")


if __name__ == "__main__":
    main()
