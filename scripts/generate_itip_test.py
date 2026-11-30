"""Generate an isolated iTIP REQUEST/CANCEL feed for Apple Calendar experiments."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from icalendar import Calendar, Event

MODE_FILE = Path("data/itip_test_mode.txt")
OUTPUT = Path("public/itip-test/calendar.ics")
TZ = ZoneInfo("Asia/Ho_Chi_Minh")

# A fixed identity is essential: CANCEL must refer to the exact REQUEST event.
UID = "apple-calendar-itip-cancel-test-20261215@timetable-sync"
TEST_EMAIL = "leeanh762k10@gmail.com"
ORGANIZER = TEST_EMAIL
ATTENDEE = TEST_EMAIL


def main() -> None:
    mode = MODE_FILE.read_text(encoding="utf-8").strip() if MODE_FILE.exists() else "request"
    if mode not in {"request", "cancel"}:
        raise ValueError(f"Invalid iTIP test mode: {mode!r}")

    cal = Calendar()
    cal.add("prodid", "-//timetable-sync iTIP experiment//VN//")
    cal.add("version", "2.0")
    cal.add("calscale", "GREGORIAN")
    cal.add("method", "REQUEST" if mode == "request" else "CANCEL")
    cal.add("x-wr-calname", "TEST B - iTIP REQUEST/CANCEL")

    event = Event()
    event.add("uid", UID)
    event.add("dtstamp", datetime.now(TZ))
    event.add("sequence", 0 if mode == "request" else 1)
    event.add("organizer", f"mailto:{ORGANIZER}")
    event.add("attendee", f"mailto:{ATTENDEE}")
    event.add("summary", "TEST B - Sự kiện thử nghiệm iTIP")
    event.add("dtstart", datetime(2026, 12, 15, 9, 0, tzinfo=TZ))
    event.add("dtend", datetime(2026, 12, 15, 9, 30, tzinfo=TZ))
    event.add("description", "Sự kiện thử nghiệm riêng, không thuộc thời khóa biểu.")

    if mode == "cancel":
        event.add("status", "CANCELLED")

    cal.add_component(event)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(cal.to_ical())
    print(f"Generated iTIP {mode.upper()} feed at {OUTPUT}; UID={UID}; SEQUENCE={0 if mode == 'request' else 1}")


if __name__ == "__main__":
    main()
