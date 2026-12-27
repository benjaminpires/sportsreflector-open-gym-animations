"""Exercise the CLI against the published catalog and disposable copies."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "animations-manifest-latest.json"


class PackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.output = self.work / "pack.zip"

    def run_cli(self, *args, root=ROOT, success=True):
        result = subprocess.run(
            [sys.executable, str(root / "pack.py"), *args],
            cwd=self.work,
            capture_output=True,
            text=True,
            check=False,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
        return result

    def test_offline_subset_has_exact_media_and_attribution(self):
        self.run_cli("--equipment", "dumbbell", "--group", "CHEST", "-o", "pack.zip")
        catalog = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
        selected = [r for r in catalog if r["equipment"] == "Dumbbell" and r["group"] == "Chest"]
        self.assertTrue(selected)
        with ZipFile(self.output) as archive:
            rows = json.loads(archive.read("manifest.json"))
            self.assertEqual(len(rows), len(selected))
            files = {"manifest.json", "LICENSE", "CREDIT.md"}
            for name in ("LICENSE", "CREDIT.md"):
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
            for row, source in zip(rows, selected):
                expected = dict(source)
                for key in ("video", "poster"):
                    path = source[key].removeprefix("/animations-media/")
                    self.assertEqual(archive.read(path), (ROOT / path).read_bytes())
                    expected[key] = path
                    files.add(path)
                self.assertEqual(row, expected)
            self.assertCountEqual(archive.namelist(), files)

    def test_list_from_another_directory_writes_nothing(self):
        result = self.run_cli("--equipment", "Bodyweight", "--list")
        self.assertIn("bw-pushup", result.stdout)
        self.assertNotIn("barbell-squat", result.stdout)
        self.assertEqual(list(self.work.iterdir()), [])

    def test_repeatable_slug_selection_and_identical_archives(self):
        for name in ("one.zip", "two.zip"):
            self.run_cli("--slug", "bw-plank", "--slug", "bw-pushup", "-o", name)
        self.assertEqual((self.work / "one.zip").read_bytes(), (self.work / "two.zip").read_bytes())
        with ZipFile(self.work / "one.zip") as archive:
            rows = json.loads(archive.read("manifest.json"))
            self.assertEqual({r["slug"] for r in rows}, {"bw-plank", "bw-pushup"})

    def test_typo_empty_selection_and_existing_output(self):
        for filters in (
            ["--slug", "bw-plank", "--slug", "typo"],
            ["--equipment", "Machine", "--group", "Bodyweight"],
        ):
            self.run_cli(*filters, "-o", "pack.zip", success=False)
            self.assertFalse(self.output.exists())
        self.output.write_bytes(b"keep")
        self.run_cli("--slug", "bw-plank", "-o", "pack.zip", success=False)
        self.assertEqual(self.output.read_bytes(), b"keep")

    def test_complete_library_has_all_pairs_and_no_broken_paths(self):
        self.run_cli("-o", "pack.zip")
        source = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
        with ZipFile(self.output) as archive:
            rows = json.loads(archive.read("manifest.json"))
            self.assertEqual([r["slug"] for r in rows], [r["slug"] for r in source])
            self.assertEqual(len(archive.namelist()), 2 * len(rows) + 3)
            for row in rows:
                for field in ("video", "poster"):
                    path = row[field]
                    self.assertEqual(archive.read(path), (ROOT / path).read_bytes())

    def test_damaged_or_unsafe_catalog_fails_without_an_archive(self):
        for name in ("pack.py", "LICENSE", "CREDIT.md"):
            shutil.copyfile(ROOT / name, self.work / name)
        source = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))[0]
        for media in ("videos", "posters"):
            (self.work / media).mkdir()
        for field in ("video", "poster"):
            path = source[field].removeprefix("/animations-media/")
            shutil.copyfile(ROOT / path, self.work / path)
        for rows in (
            [source, source],
            [dict(source, credit="")],
            [dict(source, slug="../outside")],
            [dict(source, video="../fake.mp4")],
        ):
            (self.work / MANIFEST).write_text(json.dumps(rows), encoding="utf-8")
            self.run_cli("-o", "pack.zip", root=self.work, success=False)
            self.assertFalse(self.output.exists())
        (self.work / MANIFEST).write_text(json.dumps([source]), encoding="utf-8")
        poster = self.work / source["poster"].removeprefix("/animations-media/")
        poster.unlink()
        self.run_cli("-o", "pack.zip", root=self.work, success=False)
        self.assertFalse(self.output.exists())
        try:
            poster.symlink_to(self.work / "LICENSE")
        except OSError:
            return  # Windows may require additional privileges to create a link.
        self.run_cli("-o", "pack.zip", root=self.work, success=False)
        self.assertFalse(self.output.exists())
