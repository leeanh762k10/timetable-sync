"""Full-week rollover tests using the committed last-known-good school XML."""
import hashlib
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from icalendar import Calendar, Event

from src.xml_parser import parse_subgroup_xml
from src.calendar_generator import build_calendar


ROOT = Path(__file__).resolve().parents[1]
CACHED_XML = ROOT / "data" / "current_schedule.xml"
WEEK_13 = date(2026, 11, 30)
WEEK_14 = date(2026, 12, 7)


def uid_text(event):
    value = event.decoded("uid")
    return value.decode("utf-8") if isinstance(value, bytes) else str(value)


class WeekRolloverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not CACHED_XML.exists():
            raise FileNotFoundError(
                "Thiếu data/current_schedule.xml: cần cache XML hợp lệ trong repo."
            )
        cls.xml = CACHED_XML.read_bytes()
        cls.week13 = parse_subgroup_xml(cls.xml, WEEK_13)
        cls.week14 = parse_subgroup_xml(cls.xml, WEEK_14)

    def test_all_29_lessons_shift_exactly_seven_days(self):
        self.assertEqual(len(self.week13), 29)
        self.assertEqual(len(self.week14), 29)

        old_pattern = [
            (x["day"], x["period"], x["start"], x["end"], x["subject"], x["teacher"])
            for x in self.week13
        ]
        new_pattern = [
            (x["day"], x["period"], x["start"], x["end"], x["subject"], x["teacher"])
            for x in self.week14
        ]
        self.assertEqual(old_pattern, new_pattern)

        for old, new in zip(self.week13, self.week14):
            old_date = date.fromisoformat(old["date"])
            new_date = date.fromisoformat(new["date"])
            self.assertEqual(new_date - old_date, timedelta(days=7))
            self.assertEqual(old_date.weekday(), new_date.weekday())

    def test_calendar_contains_29_events_for_week_14(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "rollover.ics"
            build_calendar(self.week14, str(output))
            calendar = Calendar.from_ical(output.read_bytes())
            events = [c for c in calendar.walk() if c.name == "VEVENT"]

        self.assertEqual(len(events), 29)
        dates = sorted(
            event.decoded("dtstart").date().isoformat() for event in events
        )
        self.assertEqual(dates[0], "2026-12-07")
        self.assertEqual(dates[-1], "2026-12-12")

    def test_uid_is_deterministic_for_date_and_period(self):
        with tempfile.TemporaryDirectory() as tmp:
            first_path = Path(tmp) / "first.ics"
            second_path = Path(tmp) / "second.ics"
            changed_content = [dict(x) for x in self.week14]
            changed_content[0]["subject"] = "Môn thay thế"
            changed_content[0]["teacher"] = "Giáo viên khác"

            build_calendar(self.week14, str(first_path))
            build_calendar(changed_content, str(second_path))

            first_events = {
                (e.decoded("dtstart").date(), e.decoded("dtstart").hour,
                 e.decoded("summary")): uid_text(e)
                for e in Calendar.from_ical(first_path.read_bytes()).walk()
                if e.name == "VEVENT"
            }
            second_calendar = Calendar.from_ical(second_path.read_bytes())
            second_events = [
                e for e in second_calendar.walk() if e.name == "VEVENT"
            ]

            first_uid = next(
                str(e.decoded("uid"))
                for e in Calendar.from_ical(first_path.read_bytes()).walk()
                if e.name == "VEVENT"
                and e.decoded("dtstart").date().isoformat() == "2026-12-07"
                and e.decoded("dtstart").hour == 7
                and e.decoded("dtstart").minute == 15
            )
            changed_uid = next(
                str(e.decoded("uid")) for e in second_events
                if e.decoded("dtstart").date().isoformat() == "2026-12-07"
                and e.decoded("dtstart").hour == 7
                and e.decoded("dtstart").minute == 15
            )
            self.assertEqual(first_uid, changed_uid)

            expected = hashlib.sha256(
                "2026-12-07|1".encode("utf-8")
            ).hexdigest() + "@timetable-sync"
            self.assertEqual(first_uid, expected)

    def test_week_13_and_week_14_uids_are_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            path13 = Path(tmp) / "week13.ics"
            path14 = Path(tmp) / "week14.ics"
            build_calendar(self.week13, str(path13))
            build_calendar(self.week14, str(path14))

            def first_uid(path):
                return next(
                    str(e.decoded("uid"))
                    for e in Calendar.from_ical(path.read_bytes()).walk()
                    if e.name == "VEVENT"
                )

            self.assertNotEqual(first_uid(path13), first_uid(path14))


if __name__ == "__main__":
    unittest.main()
