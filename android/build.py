"""Build and verify the standalone launcher APK with an installed SDK and JDK."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile


HERE = Path(__file__).resolve().parent
PACKAGE = "org.nfs5tools.datacheck"
VERSION, CODE, MIN, TARGET = "1.1.0", "2", "26", "35"
FILENAME = f"NFS5-Launcher-v{VERSION}-b{CODE}-unsigned.apk"
ANDROID = "{http://schemas.android.com/apk/res/android}"
EXE = ".exe" if os.name == "nt" else ""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def toolchains():
    sdk = os.environ.get("ANDROID_SDK_ROOT") or os.environ.get("ANDROID_HOME")
    if sdk:
        roots = [Path(sdk).expanduser()]
    else:
        home = Path.home()
        roots = [home / sub for sub in ("Android/Sdk", "Library/Android/sdk",
                                         "AppData/Local/Android/Sdk")]
    for root in roots:
        bt = root / "build-tools/35.0.0"
        platform = root / "platforms/android-35/android.jar"
        sdk_files = [platform, bt / ("aapt2" + EXE), bt / ("zipalign" + EXE), bt / "lib/d8.jar"]
        if all(file.is_file() for file in sdk_files):
            break
    else:
        raise ValueError("Set ANDROID_SDK_ROOT or ANDROID_HOME to an SDK with Platform 35 and Build-Tools 35.0.0.")
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        bin_dir = Path(java_home).expanduser() / "bin"
    else:
        javac = shutil.which("javac")
        require(javac, "Set JAVA_HOME to a JDK or put javac and java on PATH.")
        bin_dir = Path(javac).parent
    jdk_files = [bin_dir / (name + EXE) for name in ("javac", "java")]
    require(all(file.is_file() for file in jdk_files), "JAVA_HOME must point to a full JDK.")
    return [file.absolute() for file in sdk_files + jdk_files]


def plain(path):
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode)
            and not (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT),
            f"Link or reparse point refused: {path.name}")
    require(stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode), "Unexpected input type")


def inputs():
    # Keep the tool independent of game directories, generated code and packaged libraries.
    for child in HERE.iterdir():
        require(child.name in {"AndroidManifest.xml", "src", "res", "tests", "build.py", "BUILD.md", "__pycache__"},
                f"Unexpected item in android/: {child.name}")
        plain(child)
    for base, suffix in (("res", ".xml"), ("src", ".java")):
        root = HERE / base
        require(root.is_dir(), f"Missing {base}/")
        for d, folders, files in os.walk(root):
            for item in folders + files:
                plain(Path(d) / item)
            require(all(name.endswith(suffix) for name in files), f"Only {suffix} allowed in {base}/")
    sources = sorted((HERE / "src").rglob("*.java"))
    package_dir = HERE / "src" / PACKAGE.replace(".", "/")
    require(sources and all(s.parent == package_dir for s in sources), "Unexpected Java source package")
    manifest = HERE / "AndroidManifest.xml"
    xml = ET.parse(manifest).getroot()
    require(xml.tag == "manifest" and xml.get("package") == PACKAGE and
            xml.get(ANDROID + "versionCode") == CODE and xml.get(ANDROID + "versionName") == VERSION,
            "Unexpected package or version")
    require(sorted(node.tag for node in xml) == ["application", "queries", "uses-sdk"],
            "Only one specific engine query is allowed, with no permissions")
    query = xml.find("queries")
    require([node.tag for node in query.iter()] == ["queries", "intent", "action"] and
            query.find("intent/action").attrib == {ANDROID + "name": "org.nfs5tools.action.OPEN_GAME"},
            "Unexpected package visibility")
    sdk = xml.find("uses-sdk")
    require(sdk.get(ANDROID + "minSdkVersion") == MIN and sdk.get(ANDROID + "targetSdkVersion") == TARGET,
            "Unexpected SDK levels")
    app = xml.find("application")
    for key in ("debuggable", "testOnly"):
        require(app.get(ANDROID + key, "false") == "false", f"Release must disable {key}")
    require([node.tag for node in app] == ["activity"], "Expected a single launcher activity")
    activity = app.find("activity")
    name = activity.get(ANDROID + "name", "")
    if name.startswith("."):
        name = PACKAGE + name
    elif "." not in name:
        name = PACKAGE + "." + name
    require(name.startswith(PACKAGE + ".") and activity.get(ANDROID + "exported") == "true",
            "Unexpected launcher activity")
    return manifest, sources, name


def write_zip(path, entries):
    # ZIP_STORED avoids tool-specific compression differences. zipalign runs afterwards.
    with zipfile.ZipFile(path, "x") as out:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, data)


def build(temp):
    manifest, sources, launcher = inputs()
    platform, aapt, align, d8, javac, java = toolchains()
    env = os.environ.copy()
    for key in ("CLASSPATH", "JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS", "JDK_JAVAC_OPTIONS"):
        env.pop(key, None)
    env.update(TEMP=str(temp), TMP=str(temp), TMPDIR=str(temp), ANDROID_USER_HOME=str(temp),
               TZ="UTC", SOURCE_DATE_EPOCH="315532800")

    def run(*args):
        return subprocess.run([str(arg) for arg in args], cwd=temp, env=env,
                              stdout=subprocess.PIPE, check=True).stdout.decode("utf-8", "replace")

    # Use relative input names for native SDK tools. Some Windows AAPT2 builds
    # cannot open absolute paths containing non-ASCII characters.
    shutil.copyfile(manifest, temp / "AndroidManifest.xml")
    shutil.copytree(HERE / "res", temp / "res")
    if not str(platform).isascii():
        shutil.copyfile(platform, temp / "android.jar")
        platform = Path("android.jar")
    for subdir in ("generated", "classes", "dex", "src"):
        (temp / subdir).mkdir()
    for source in sources:
        shutil.copyfile(source, temp / "src" / source.name)
    sources = [Path("src") / source.name for source in sources]
    print(run(javac, "-version").strip())
    subprocess.run([str(aapt), "version"], cwd=temp, env=env, check=True)
    run(aapt, "compile", "--dir", "res", "-o", "res.zip")
    run(aapt, "link", "-o", "resources.apk", "-I", platform, "--manifest", "AndroidManifest.xml",
        "--java", "generated", "res.zip")
    sources += sorted(p.relative_to(temp) for p in (temp / "generated").rglob("*.java"))
    # javac provides Java 8 language support. D8 resolves Android APIs against android.jar.
    run(javac, f"-J-Djava.io.tmpdir={temp}", "-encoding", "UTF-8", "--release", "8", "-Xlint:-options",
        "-proc:none", "-g:none", "-classpath", platform, "-d", "classes", *sources)
    classes = temp / "classes"
    entries = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    require(launcher.replace(".", "/") + ".class" in entries and
            all(name.startswith(PACKAGE.replace(".", "/") + "/") for name in entries),
            "Missing launcher class or unexpected compiled package")
    write_zip(temp / "app.jar", entries)
    run(java, f"-Djava.io.tmpdir={temp}", "-Dfile.encoding=UTF-8", "-cp", d8,
        "com.android.tools.r8.D8", "--release", "--min-api", MIN, "--lib", platform,
        "--thread-count", "1", "--output", "dex", "app.jar")
    require([p.name for p in (temp / "dex").iterdir()] == ["classes.dex"], "Expected exactly one DEX")
    with zipfile.ZipFile(temp / "resources.apk") as base:
        names = base.namelist()
        require(len(set(names)) == len(names) and {"AndroidManifest.xml", "resources.arsc"} <= set(names)
                and all(n in {"AndroidManifest.xml", "resources.arsc"} or
                        re.fullmatch(r"res/[a-zA-Z0-9_-]+/[a-z0-9_]+\.xml", n) for n in names),
                "Unexpected APK payload. Only the manifest, compiled resources and XML are allowed.")
        entries = {name: base.read(name) for name in names}
    entries["classes.dex"] = (temp / "dex/classes.dex").read_bytes()
    write_zip(temp / "unaligned.apk", entries)
    run(align, "4", "unaligned.apk", FILENAME)
    run(align, "-c", "4", FILENAME)
    apk = temp / FILENAME
    with zipfile.ZipFile(apk) as final:
        require(sorted(final.namelist()) == sorted(entries) and
                all(final.read(n) == data for n, data in entries.items()), "Final APK payload mismatch")
    report = run(aapt, "dump", "badging", FILENAME)
    for item in (f"package: name='{PACKAGE}'", f"versionCode='{CODE}'", f"versionName='{VERSION}'",
                 f"minSdkVersion:'{MIN}'", f"targetSdkVersion:'{TARGET}'", f"launchable-activity: name='{launcher}'"):
        require(item in report, f"APK metadata mismatch, missing {item}")
    require("uses-permission" not in report and "application-debuggable" not in report,
            "Unexpected permissions or debug flag")
    return apk.read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path,
                        help="New directory outside this checkout, under an existing directory")
    args = parser.parse_args()
    output = args.output.expanduser().absolute()
    require(output.name not in ("", ".", "..") and ".." not in output.parts and
            not os.path.lexists(output), "Choose a new output directory without parent references")
    parent = output.parent.resolve(strict=True)
    require(parent.is_dir() and not (parent / output.name).is_relative_to(HERE.parent),
            "Choose an existing parent outside the repository")
    with tempfile.TemporaryDirectory(dir=parent, prefix="datacheck-build-") as tmp:
        data = build(Path(tmp))
    dest = parent / output.name
    dest.mkdir()
    apk = dest / FILENAME
    with apk.open("xb") as file:
        file.write(data)
    require(apk.read_bytes() == data, "Output verification failed")
    print(f"Verified {PACKAGE} {VERSION} ({CODE}), SDK {MIN}/{TARGET}, no permissions, aligned, unsigned")
    print(f"SHA-256 {hashlib.sha256(data).hexdigest()}  {apk.name} ({len(data)} bytes)")
    print(f"Output directory: {dest}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile, ET.ParseError) as exc:
        sys.exit(f"Build failed: {exc}")
