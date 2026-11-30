"""Regression tests for last-known-good timetable fallback."""
import tempfile
import unittest
from datetime import date
from pathlib import Path

from src.crawler import TimetableSource
from main import resolve_schedule


GOOD_XML = """<?xml version="1.0" encoding="UTF-8"?>
<Students_Timetable>
  <Subgroup name="11B04 Nhóm con tự động">
    <Day name="Thứ 2">
      <Hour name="Tiết 1">
        <Activity id="1"/>
        <Teacher name="Cô Sương"/>
        <Subject name="Hóa"/>
      </Hour>
    </Day>
  </Subgroup>
</Students_Timetable>
""".encode("utf-8")
BAD_XML = b"<Students_Timetable><Subgroup"


class ScheduleFallbackTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.cache = Path(self.temp.name) / "current_schedule.xml"
        self.cache.write_bytes(GOOD_XML)

    def tearDown(self):
        self.temp.cleanup()

    def test_unchanged_timetable_is_reused_for_new_week(self):
        def discover():
            return TimetableSource(
                "https://school.example/week.xml", date(2026, 11, 30)
            )

        lessons, content, meta = resolve_schedule(
            date(2026, 12, 7), self.cache, discover, lambda _url: GOOD_XML
        )

        self.assertEqual(meta["status"], "live")
        self.assertEqual(content, GOOD_XML)
        self.assertEqual(lessons[0]["date"], "2026-12-07")
        self.assertEqual(self.cache.read_bytes(), GOOD_XML)

    def test_website_failure_uses_cache_for_new_week(self):
        def discover():
            raise RuntimeError("website unavailable")

        lessons, content, meta = resolve_schedule(
            date(2026, 12, 7), self.cache, discover, lambda _url: self.fail()
        )

        self.assertEqual(meta["status"], "cached")
        self.assertEqual(content, GOOD_XML)
        self.assertEqual(lessons[0]["date"], "2026-12-07")
        self.assertIn("website unavailable", meta["last_error"])

    def test_invalid_new_xml_does_not_replace_good_cache(self):
        def discover():
            return TimetableSource(
                "https://school.example/broken.xml", date(2026, 12, 7)
            )

        lessons, content, meta = resolve_schedule(
            date(2026, 12, 7), self.cache, discover, lambda _url: BAD_XML
        )

        self.assertEqual(meta["status"], "cached")
        self.assertEqual(content, GOOD_XML)
        self.assertEqual(lessons[0]["date"], "2026-12-07")
        self.assertEqual(self.cache.read_bytes(), GOOD_XML)

    def test_no_cache_and_website_failure_fails_safely(self):
        self.cache.unlink()

        with self.assertRaisesRegex(RuntimeError, "chưa có XML cache"):
            resolve_schedule(
                date(2026, 12, 7),
                self.cache,
                lambda: (_ for _ in ()).throw(RuntimeError("offline")),
                lambda _url: self.fail(),
            )


if __name__ == "__main__":
    unittest.main()
