"""Check the published documentation and Android package boundaries without game data."""
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ANDROID = "{http://schemas.android.com/apk/res/android}"


class DistributionTests(unittest.TestCase):
    def test_downloads_follow_manifest(self):
        manifest = ET.parse(ROOT / "android/AndroidManifest.xml").getroot()
        version = manifest.get(ANDROID + "versionName")
        code = manifest.get(ANDROID + "versionCode")
        tag = f"v{version}-b{code}"
        for path in ("README.md", "README.en.md", "docs/verification.md"):
            with self.subTest(path=path):
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertIn(f"/releases/tag/{tag})", text)
                self.assertIn(f"NFS5-Launcher-{tag}.apk", text)

                if path.startswith("README"):
                    base = re.search(r"https://github\.com/[^/]+/[^/]+/releases/", text)
                    self.assertIsNotNone(base)
                    downloads = set(re.findall(r"https://github\.com/[^/]+/[^/]+/releases/download/[^)]+", text))
                    filenames = {f"NFS5-Launcher-{tag}{suffix}" for suffix in (".apk", "-Guide.html", "-Source.zip")}
                    filenames.add("SHA256SUMS.txt")
                    self.assertEqual(downloads, {f"{base.group()}download/{tag}/{name}" for name in filenames})

    def test_guides_match_android_labels(self):
        for guide, resources in (("README.md", "values-zh"), ("README.en.md", "values")):
            text = (ROOT / guide).read_text(encoding="utf-8")
            labels = ET.parse(ROOT / "android/res" / resources / "strings.xml")
            for key in ("app_name", "action", "again", "gn", "engine", "open", "keep", "forget"):
                with self.subTest(guide=guide, label=key):
                    value = labels.findtext(f"string[@name='{key}']")
                    self.assertTrue(value)
                    self.assertIn(f"**{value}**", text)

    def test_homepage_navigation(self):
        for name in ("README.md", "README.en.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            anchors = re.findall(r'<a name="([^"]+)"></a>', text)
            self.assertEqual(len(anchors), len(set(anchors)))
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if link.startswith("#"):
                    self.assertIn(link[1:], anchors)
                elif not link.startswith("https://"):
                    dest = (ROOT / link.split("#")[0]).resolve()
                    self.assertTrue(dest.is_relative_to(ROOT) and dest.is_file(), link)
            self.assertEqual(text.count("<details>"), text.count("</details>"))

    def test_android_manifest_and_resources(self):
        root = ET.parse(ROOT / "android/AndroidManifest.xml").getroot()
        self.assertEqual({child.tag for child in root}, {"application", "queries", "uses-sdk"})
        application = root.find("application")
        self.assertEqual(application.get(ANDROID + "debuggable"), "false")
        self.assertFalse((ROOT / "android/assets").exists())
        self.assertFalse((ROOT / "android/libs").exists())
