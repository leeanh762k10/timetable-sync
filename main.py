from config import OUTPUT_FILE, SOURCE_URL
from src.crawler import fetch_html
from src.parser import parse_class_table
from src.calendar_generator import build_calendar


def main() -> None:
    soup = fetch_html(SOURCE_URL)
    lessons = parse_class_table(soup)
    build_calendar(lessons, OUTPUT_FILE)
    print(f"Generated {len(lessons)} lesson events: {OUTPUT_FILE}")
    for lesson in lessons:
        print(
            f"{lesson['date']} | Tiết {lesson['period']} | "
            f"{lesson['start']}-{lesson['end']} | {lesson['subject']} | "
            f"{lesson['teacher']}"
        )


if __name__ == "__main__":
    main()
