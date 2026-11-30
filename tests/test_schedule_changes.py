"""Tests for timetable edits and cancellations reflected in the published ICS."""
import hashlib
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from icalendar import Calendar

from config import CLASS_LABEL
from src.calendar_generator import build_calendar
from src.xml_parser import parse_subgroup_xml


ROOT = Path(__file__).resolve().parents[1]
SOURCE_XML = ROOT / "data" / "current_schedule.xml"
WEEK_START = date(2026, 12, 7)


def uid_text(event):
    value = event.decoded("uid")
    return value.decode("utf-8") if isinstance(value, bytes) else str(value)


def find_class(root):
    return next(
        node for node in root.findall(".//Subgroup")
        if node.attrib.get("name", "").split()[0:1] == [CLASS_LABEL]
    )


def event_map(ics_path):
    calendar = Calendar.from_ical(ics_path.read_bytes())
    return {
        uid_text(event): event
        for event in calendar.walk()
        if event.name == "VEVENT"
    }


class ScheduleChangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not SOURCE_XML.exists():
            raise FileNotFoundError("Thiếu data/current_schedule.xml.")
        cls.original_xml = SOURCE_XML.read_bytes()
        cls.original_lessons = parse_subgroup_xml(cls.original_xml, WEEK_START)

    def make_xml(self, mutate):
        root = ET.fromstring(self.original_xml)
        subgroup = find_class(root)
        mutate(subgroup)
        return ET.tostring(root, encoding="utf-8", xml_declaration=True)

    def test_subject_and_teacher_change_updates_summary_but_keeps_uid(self):
        def change_first_lesson(subgroup):
            monday = next(d for d in subgroup.findall("Day")
                          if d.attrib.get("name") == "Thứ 2")
            first_hour = next(h for h in monday.findall("Hour")
                              if h.attrib.get("name") == "Tiết 1")
            first_hour.find("Subject").set("name", "Toán")
            first_hour.find("Teacher").set("name", "Thầy Giáo Viên Mới")

        changed_xml = self.make_xml(change_first_lesson)
        changed_lessons = parse_subgroup_xml(changed_xml, WEEK_START)

        with tempfile.TemporaryDirectory() as tmp:
            old_path = Path(tmp) / "old.ics"
            new_path = Path(tmp) / "new.ics"
            build_calendar(self.original_lessons, str(old_path))
            build_calendar(changed_lessons, str(new_path))
            old_events = event_map(old_path)
            new_events = event_map(new_path)

        first_lesson = next(x for x in self.original_lessons
                            if x["date"] == "2026-12-07" and x["period"] == 1)
        expected_uid = hashlib.sha256(
            "2026-12-07|1".encode("utf-8")
        ).hexdigest() + "@timetable-sync"

        self.assertIn(expected_uid, old_events)
        self.assertIn(expected_uid, new_events)
        self.assertEqual(
            (new_events[expected_uid].decoded("summary").decode("utf-8") if isinstance(new_events[expected_uid].decoded("summary"), bytes) else str(new_events[expected_uid].decoded("summary"))),
            "Toán — Thầy Giáo Viên Mới",
        )
        self.assertEqual(len(old_events), 29)
        self.assertEqual(len(new_events), 29)

    def test_cancelled_lesson_disappears_from_regenerated_calendar(self):
        def cancel_tuesday_period_one(subgroup):
            tuesday = next(d for d in subgroup.findall("Day")
                           if d.attrib.get("name") == "Thứ 3")
            first_hour = next(h for h in tuesday.findall("Hour")
                              if h.attrib.get("name") == "Tiết 1")
            subject = first_hour.find("Subject")
            first_hour.remove(subject)

        cancelled_xml = self.make_xml(cancel_tuesday_period_one)
        remaining_lessons = parse_subgroup_xml(cancelled_xml, WEEK_START)

        with tempfile.TemporaryDirectory() as tmp:
            old_path = Path(tmp) / "old.ics"
            new_path = Path(tmp) / "after-cancellation.ics"
            build_calendar(self.original_lessons, str(old_path))
            build_calendar(remaining_lessons, str(new_path))
            old_events = event_map(old_path)
            new_events = event_map(new_path)

        cancelled_uid = hashlib.sha256(
            "2026-12-08|1".encode("utf-8")
        ).hexdigest() + "@timetable-sync"

        self.assertEqual(len(old_events), 29)
        self.assertEqual(len(new_events), 28)
        self.assertIn(cancelled_uid, old_events)
        self.assertNotIn(cancelled_uid, new_events)


if __name__ == "__main__":
    unittest.main()
