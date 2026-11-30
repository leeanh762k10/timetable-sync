"""Discover, validate, cache and publish the current timetable."""
from __future__ import annotations

import hashlib
import json
from datetime import date, timedelta
from pathlib import Path
from typing import Callable

from config import OUTPUT_FILE
from src.crawler import TimetableSource, discover_timetable, download_xml
from src.xml_parser import parse_subgroup_xml
from src.calendar_generator import build_calendar

CACHE_DIR = Path("data")
CACHE_XML = CACHE_DIR / "current_schedule.xml"
STATE_FILE = CACHE_DIR / "schedule_state.json"


def monday_of(day: date) -> date:
    return day - timedelta(days=day.weekday())


def resolve_schedule(
    today: date,
    cache_path: Path,
    discover: Callable[[], TimetableSource],
    fetch_xml: Callable[[str], bytes],
) -> tuple[list[dict], bytes, dict]:
    """Prefer a newly discovered valid XML; otherwise reuse last known-good XML."""
    current_monday = monday_of(today)
    live_error = None

    try:
        source = discover()
        content = fetch_xml(source.xml_url)
        # Parse before touching the cache: invalid XML must never replace good data.
        applied_week = max(source.effective_date, current_monday)
        lessons = parse_subgroup_xml(content, applied_week)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_bytes(content)
        metadata = {
            "source_url": source.xml_url,
            "source_effective_date": source.effective_date.isoformat(),
            "status": "live",
            "last_error": None,
        }
        return lessons, content, metadata
    except Exception as exc:
        live_error = str(exc)

    if not cache_path.exists():
        raise RuntimeError(
            f"Không lấy được TKB trực tuyến và chưa có XML cache: {live_error}"
        )

    cached_content = cache_path.read_bytes()
    # Reapply the known-good weekly pattern to the current Monday.
    lessons = parse_subgroup_xml(cached_content, current_monday)
    metadata = {
        "source_url": None,
        "source_effective_date": None,
        "status": "cached",
        "last_error": live_error,
    }
    return lessons, cached_content, metadata


def main() -> None:
    today = date.today()
    lessons, xml_content, metadata = resolve_schedule(
        today, CACHE_XML, discover_timetable, download_xml
    )

    digest = hashlib.sha256(xml_content).hexdigest()
    state = {
        "xml_sha256": digest,
        **metadata,
        "applied_week_start": lessons[0]["date"],
    }
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    build_calendar(lessons, OUTPUT_FILE)
    print(
        f"Generated {len(lessons)} events for week starting "
        f"{lessons[0]['date']} ({metadata['status']})."
    )
    if metadata["last_error"]:
        print(
            "Live source unavailable/invalid; used cached XML: "
            f"{metadata['last_error']}"
        )
    for lesson in lessons:
        print(
            f"{lesson['date']} | Tiết {lesson['period']} | "
            f"{lesson['start']}-{lesson['end']} | "
            f"{lesson['subject']} | {lesson['teacher']}"
        )


if __name__ == "__main__":
    main()
