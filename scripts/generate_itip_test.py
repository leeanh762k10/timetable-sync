"""Generate an isolated iTIP REQUEST/CANCEL/restore/update feed for Apple Calendar experiments."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from icalendar import Calendar, Event

MODE_FILE = Path("data/itip_test_mode.txt")
OUTPUT = Path("public/itip-test/calendar.ics")
TZ = ZoneInfo("Asia/Ho_Chi_Minh")

UID = "apple-calendar-itip-cancel-test-20261215@timetable-sync"
TEST_EMAIL = "leeanh762k10@gmail.com"


def main() -> None:
    mode = MODE_FILE.read_text(encoding="utf-8").strip() if MODE_FILE.exists() else "request"
    if mode not in {"request", "cancel", "restore", "update"}:
        raise ValueError(f"Invalid iTIP test mode: {mode!r}")

    method = "CANCEL" if mode == "cancel" else "REQUEST"
    sequence = {"request": 0, "cancel": 1, "restore": 2, "update": 3}[mode]
    summary = (
        "TEST B - Môn học đã cập nhật"
        if mode == "update"
        else "TEST B - Sự kiện thử nghiệm iTIP"
    )

    cal = Calendar()
    cal.add("prodid", "-//timetable-sync iTIP experiment//VN//")
    cal.add("version", "2.0")
    cal.add("calscale", "GREGORIAN")
    cal.add("method", method)
    cal.add("x-wr-calname", "TEST B - iTIP REQUEST/CANCEL/UPDATE")

    event = Event()
    event.add("uid", UID)
    event.add("dtstamp", datetime.now(TZ))
    event.add("sequence", sequence)
    event.add("organizer", f"mailto:{TEST_EMAIL}")
    event.add("attendee", f"mailto:{TEST_EMAIL}")
    event.add("summary", summary)
    event.add("dtstart", datetime(2026, 12, 15, 9, 0, tzinfo=TZ))
    event.add("dtend", datetime(2026, 12, 15, 9, 30, tzinfo=TZ))
    event.add("description", "Sự kiện thử nghiệm riêng, không thuộc thời khóa biểu.")
    event.add("status", "CANCELLED" if mode == "cancel" else "CONFIRMED")

    cal.add_component(event)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(cal.to_ical())
    print(f"Generated iTIP {mode.upper()} feed at {OUTPUT}; UID={UID}; SEQUENCE={sequence}; SUMMARY={summary}")


if __name__ == "__main__":
    main()
