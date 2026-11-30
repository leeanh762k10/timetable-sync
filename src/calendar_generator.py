"""Generate iCalendar from validated lesson records."""
from __future__ import annotations

from datetime import datetime
from hashlib import sha256
from pathlib import Path

from icalendar import Calendar, Event

from config import TIMEZONE


def build_calendar(lessons: list[dict], output_file: str, calendar_name: str = "Thời khóa biểu") -> None:
    calendar = Calendar()
    calendar.add("prodid", "-//timetable-sync//VN//")
    calendar.add("version", "2.0")
    calendar.add("x-wr-calname", calendar_name)
    calendar.add("x-wr-timezone", "Asia/Ho_Chi_Minh")

    for lesson in lessons:
        start = datetime.strptime(
            f"{lesson['date']} {lesson['start']}", "%Y-%m-%d %H:%M"
        ).replace(tzinfo=TIMEZONE)
        end = datetime.strptime(
            f"{lesson['date']} {lesson['end']}", "%Y-%m-%d %H:%M"
        ).replace(tzinfo=TIMEZONE)

        identity = "|".join(
            [lesson["date"], str(lesson["period"])]
        )
        uid = sha256(identity.encode("utf-8")).hexdigest() + "@timetable-sync"

        event = Event()
        event.add("uid", uid)
        event.add("dtstamp", datetime.now(TIMEZONE))
        event.add("dtstart", start)
        event.add("dtend", end)
        teacher = lesson.get("teacher", "").strip()
        summary = lesson["subject"].strip()
        if teacher:
            summary = f"{summary} — {teacher}"
        event.add("summary", summary)

        details = []
        if lesson.get("teacher"):
            details.append(f"Giáo viên: {lesson['teacher']}")
        if lesson.get("room"):
            details.append(f"Phòng: {lesson['room']}")
        if details:
            event.add("description", "\n".join(details))

        calendar.add_component(event)

    path = Path(output_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(calendar.to_ical())
