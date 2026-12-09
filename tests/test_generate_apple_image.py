"""Tests for scripts/generate_apple_image.py (ontology: daily-apple-image.ttl)."""

import importlib.util
import plistlib
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("gen", REPO_ROOT / "scripts" / "generate_apple_image.py")
gen = importlib.util.module_from_spec(_spec)
sys.modules["gen"] = gen
_spec.loader.exec_module(gen)

TTL = (REPO_ROOT / "ontology" / "domains" / "daily-apple-image.ttl").read_text(encoding="utf-8")


class OntologyConformanceTest(unittest.TestCase):
    def test_identifiers_exist_in_ontology(self):
        for name in ("ScheduleTrigger", "ImageGenerator", "AppleImage", "StorageDirectory",
                     "triggers", "produces", "savedTo", "scheduleTime", "promptOrSpec",
                     "fileName", "format", "path"):
            self.assertRegex(TTL, rf"ex:{name} a owl:", name)

    def test_dataclass_fields_match_ontology(self):
        fields = lambda cls: set(cls.__dataclass_fields__)
        self.assertLessEqual({"triggers", "scheduleTime"}, fields(gen.ScheduleTrigger))
        self.assertLessEqual({"promptOrSpec", "produces"}, fields(gen.ImageGenerator))
        self.assertLessEqual({"fileName", "format", "savedTo"}, fields(gen.AppleImage))
        self.assertLessEqual({"path"}, fields(gen.StorageDirectory))


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.storage = gen.StorageDirectory(path=self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_file_name_contains_date(self):
        image = gen.AppleImage.for_date(date(2026, 12, 9), savedTo=self.storage)
        self.assertEqual(image.fileName, "apple_20261209.png")
        self.assertEqual(image.format, "png")

    def test_generates_valid_png(self):
        image = gen.AppleImage.for_date(date(2026, 1, 2), savedTo=self.storage)
        generator = gen.ImageGenerator(size=64, supersample=1)
        gen.ScheduleTrigger(triggers=generator).fire(image)
        data = image.full_path.read_bytes()
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(generator.produces, [image])

    def test_generates_jpg(self):
        image = gen.AppleImage.for_date(date(2026, 1, 2), savedTo=self.storage, format="jpg")
        gen.ImageGenerator(size=32, supersample=1).generate(image)
        self.assertTrue(image.full_path.read_bytes().startswith(b"\xff\xd8"))

    def test_does_not_overwrite(self):
        image = gen.AppleImage.for_date(date(2026, 1, 2), savedTo=self.storage)
        image.full_path.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):
            gen.ImageGenerator(size=8, supersample=1).generate(image)
        self.assertEqual(image.full_path.read_bytes(), b"existing")

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            gen.StorageDirectory(path="relative/dir")
        with self.assertRaises(ValueError):
            gen.AppleImage(fileName="apple.gif", savedTo=self.storage, format="gif")
        with self.assertRaises(ValueError):
            gen.ScheduleTrigger(triggers=gen.ImageGenerator(), scheduleTime={"Hour": 25, "Minute": 0})

    def test_missing_directory_is_reported(self):
        storage = gen.StorageDirectory(path=str(Path(self._tmp.name) / "missing"))
        with self.assertRaises(FileNotFoundError):
            gen.ImageGenerator(size=8).generate(gen.AppleImage.for_date(date.today(), savedTo=storage))


class LaunchdPlistTest(unittest.TestCase):
    def test_schedule_is_daily_0800(self):
        with open(REPO_ROOT / "launchd" / "com.han.daily.apple.plist", "rb") as fh:
            plist = plistlib.load(fh)
        self.assertEqual(plist["Label"], "com.han.daily.apple")
        self.assertEqual(plist["StartCalendarInterval"], gen.ScheduleTrigger(triggers=gen.ImageGenerator()).scheduleTime)
        self.assertTrue(plist["ProgramArguments"][-1].endswith("scripts/generate_apple_image.py"))


if __name__ == "__main__":
    unittest.main()
