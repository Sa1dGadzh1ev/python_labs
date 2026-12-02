import argparse
from pathlib import Path

from src.lab08.models import format_student, make_student
from src.lab08.serialize import students_from_json, students_to_json


DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "lab08"


def show_roundtrip() -> None:
    output_path = DATA_DIR / "students_output.json"
    students = students_from_json(DATA_DIR / "students_input.json")
    students_to_json(students, output_path)

    for student in students:
        print(format_student(student))

    restored = students_from_json(output_path)
    print("Записи совпали после записи и чтения:", restored == students)


def main() -> None:
    parser = argparse.ArgumentParser(description="Запуск примеров ЛР8")
    parser.add_argument(
        "example", nargs="?", choices=("json", "bad-date", "bad-gpa"), default="json"
    )
    args = parser.parse_args()

    if args.example == "json":
        show_roundtrip()
        return

    try:
        if args.example == "bad-date":
            students_from_json(DATA_DIR / "students_bad.json")
        else:
            make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 7)
    except ValueError as error:
        print(f"ValueError: {error}")


if __name__ == "__main__":
    main()
