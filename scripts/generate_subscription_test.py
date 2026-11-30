"""Generate an isolated, stable-URL ICS feed to test Apple Calendar deletions."""
from __future__ import annotations

from datetime import date
from pathlib import Path
import sys

# Ensure the repository root is importable when this file is run directly.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.calendar_generator import build_calendar
from src.xml_parser import parse_subgroup_xml

CACHE_XML = Path("data/current_schedule.xml")
MODE_FILE = Path("data/subscription_test_mode.txt")
OUTPUT = Path("public/subscription-test/timetable-test.ics")
TEST_WEEK = date(2026, 12, 7)


def main() -> None:
    if not CACHE_XML.exists():
        raise FileNotFoundError("Chưa có data/current_schedule.xml hợp lệ.")

    mode = MODE_FILE.read_text(encoding="utf-8").strip() if MODE_FILE.exists() else "29"
    if mode not in {"29", "28"}:
        raise ValueError(f"Mode thử nghiệm không hợp lệ: {mode!r}")

    lessons = parse_subgroup_xml(CACHE_XML.read_bytes(), TEST_WEEK)
    if len(lessons) != 29:
        raise RuntimeError(
            f"XML cache hiện có {len(lessons)} tiết, cần đúng 29 để chạy thử."
        )

    if mode == "28":
        # Cancel Tuesday (weekday index 1), period 1 in the isolated test copy.
        lessons = [
            lesson for lesson in lessons
            if not (lesson["day"] == "Thứ 3" and lesson["period"] == 1)
        ]

    if len(lessons) != int(mode):
        raise RuntimeError(
            f"Feed test cần {mode} sự kiện nhưng parser tạo {len(lessons)}."
        )

    build_calendar(
        lessons,
        str(OUTPUT),
        calendar_name="TEST - Kiểm tra xóa sự kiện",
    )
    print(
        f"Generated Apple Calendar test feed with {len(lessons)} events "
        f"(mode={mode}) at {OUTPUT}."
    )


if __name__ == "__main__":
    main()
