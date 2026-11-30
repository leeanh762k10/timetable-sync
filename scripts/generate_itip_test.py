"""Generate an isolated iTIP REQUEST/CANCEL/restore feed for Apple Calendar experiments."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from icalendar import Calendar, Event

MODE_FILE = Path("data/itip_test_mode.txt")
OUTPUT = Path("public/itip-test/calendar.ics")
TZ = ZoneInfo("Asia/Ho_Chi_Minh")

# Keep the same UID across REQUEST -> CANCEL -> REQUEST (restore).
UID = "apple-calendar-itip-cancel-test-20261215@timetable-sync"
TEST_EMAIL = "leeanh762k10@gmail.com"


def main() -> None:
    mode = MODE_FILE.read_text(encoding="utf-8").strip() if MODE_FILE.exists() else "request"
    if mode not in {"request", "cancel", "restore"}:
        raise ValueError(f"Invalid iTIP test mode: {mode!r}")

    method = "CANCEL" if mode == "cancel" else "REQUEST"
    sequence = {"request": 0, "cancel": 1, "restore": 2}[mode]

    cal = Calendar()
    cal.add("prodid", "-//timetable-sync iTIP experiment//VN//")
    cal.add("version", "2.0")
    cal.add("calscale", "GREGORIAN")
    cal.add("method", method)
    cal.add("x-wr-calname", "TEST B - iTIP REQUEST/CANCEL/RESTORE")

    event = Event()
    event.add("uid", UID)
    event.add("dtstamp", datetime.now(TZ))
    event.add("sequence", sequence)
    event.add("organizer", f"mailto:{TEST_EMAIL}")
    event.add("attendee", f"mailto:{TEST_EMAIL}")
    event.add("summary", "TEST B - Sự kiện thử nghiệm iTIP")
    event.add("dtstart", datetime(2026, 12, 15, 9, 0, tzinfo=TZ))
    event.add("dtend", datetime(2026, 12, 15, 9, 30, tzinfo=TZ))
    event.add("description", "Sự kiện thử nghiệm riêng, không thuộc thời khóa biểu.")

    if mode == "cancel":
        event.add("status", "CANCELLED")
    else:
        event.add("status", "CONFIRMED")

    cal.add_component(event)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(cal.to_ical())
    print(f"Generated iTIP {mode.upper()} feed at {OUTPUT}; UID={UID}; SEQUENCE={sequence}")


if __name__ == "__main__":
    main()
