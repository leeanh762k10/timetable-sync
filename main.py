"""Discover, parse, cache and publish the current timetable."""
from __future__ import annotations

import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

from config import OUTPUT_FILE
from src.crawler import discover_timetable, download_xml
from src.xml_parser import parse_subgroup_xml
from src.calendar_generator import build_calendar

CACHE_DIR = Path("data")
CACHE_XML = CACHE_DIR / "current_schedule.xml"
STATE_FILE = CACHE_DIR / "schedule_state.json"


def monday_of(day: date) -> date:
    return day - timedelta(days=day.weekday())


def main() -> None:
    today = date.today()
    current_monday = monday_of(today)
    source_url = None
    source_effective_date = None
    source_error = None

    try:
        source = discover_timetable()
        xml_content = download_xml(source.xml_url)
        # Do not replace the last known-good XML until parsing succeeds.
        proposed_week = max(source.effective_date, current_monday)
        lessons = parse_subgroup_xml(xml_content, proposed_week)

        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        CACHE_XML.write_bytes(xml_content)
        source_url = source.xml_url
        source_effective_date = source.effective_date.isoformat()
        source_status = "live"
    except Exception as exc:
        source_error = str(exc)
        if not CACHE_XML.exists():
            raise RuntimeError(
                f"Không lấy được TKB trực tuyến và chưa có XML cache: {source_error}"
            ) from exc

        xml_content = CACHE_XML.read_bytes()
        # When the school leaves the previous week's timetable online,
        # reuse its lesson pattern for the current week.
        lessons = parse_subgroup_xml(xml_content, current_monday)
        source_status = "cached"

    digest = hashlib.sha256(xml_content).hexdigest()
    state = {
        "xml_sha256": digest,
        "source_url": source_url,
        "source_effective_date": source_effective_date,
        "applied_week_start": lessons[0]["date"],
        "status": source_status,
        "last_error": source_error,
    }
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    build_calendar(lessons, OUTPUT_FILE)
    print(
        f"Generated {len(lessons)} events for week starting "
        f"{lessons[0]['date']} ({source_status})."
    )
    if source_error:
        print(f"Live source unavailable; used cached XML: {source_error}")
    for lesson in lessons:
        print(
            f"{lesson['date']} | Tiết {lesson['period']} | "
            f"{lesson['start']}-{lesson['end']} | "
            f"{lesson['subject']} | {lesson['teacher']}"
        )


if __name__ == "__main__":
    main()
