from config import CLASS_LABELS, SOURCE_URL
from src.crawler import fetch_html
from src.parser import parse_class_table


def main() -> None:
    soup = fetch_html(SOURCE_URL)
    lessons = parse_class_table(soup, CLASS_LABELS)
    print(f"Parsed {len(lessons)} lessons")
    # Calendar publication is enabled only after parser validation.


if __name__ == "__main__":
    main()
