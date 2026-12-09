import argparse
import sys
from pathlib import Path

from src.lab08.models import format_student

from .group import (
    add_student,
    find_students,
    list_students,
    remove_student,
    update_student,
)


def parse_gpa(value: str) -> float:
    """Преобразовать текстовый аргумент GPA в число."""
    try:
        return float(value)
    except ValueError as error:
        raise ValueError(f"gpa: ожидалось число, получено {value!r}") from error


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Работа со списком студентов в CSV")
    parser.add_argument("--db", type=Path, default=Path("data/lab09/students.csv"), help="путь к CSV (по умолчанию data/lab09/students.csv)",)
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Добавить студента")
    add_parser.add_argument("--fio", required=True)
    add_parser.add_argument("--birthdate", required=True)
    add_parser.add_argument("--group", required=True)
    add_parser.add_argument("--gpa", required=True)

    list_parser = subparsers.add_parser("list", help="Вывести студентов")
    list_parser.add_argument("--sort", choices=("fio", "gpa"))

    find_parser = subparsers.add_parser("find", help="Найти по части ФИО")
    find_parser.add_argument("--q", required=True)

    remove_parser = subparsers.add_parser("remove", help="Удалить по полному ФИО")
    remove_parser.add_argument("--fio", required=True)

    update_parser = subparsers.add_parser("update", help="Изменить первую запись по ФИО")
    update_parser.add_argument("--fio", required=True)
    update_parser.add_argument("--gpa")
    update_parser.add_argument("--group")
    update_parser.add_argument("--birthdate")

    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            student = {
                "fio": args.fio,
                "birthdate": args.birthdate,
                "group": args.group,
                "gpa": parse_gpa(args.gpa),
            }
            add_student(args.db, student)
            print("Студент добавлен")

        elif args.command == "list":
            for student in list_students(args.db, sort_by=args.sort):
                print(format_student(student))

        elif args.command == "find":
            for student in find_students(args.db, args.q):
                print(format_student(student))

        elif args.command == "remove":
            print(f"Удалено записей: {remove_student(args.db, args.fio)}")

        elif args.command == "update":
            fields = {}
            if args.gpa is not None:
                fields["gpa"] = parse_gpa(args.gpa)
            if args.group is not None:
                fields["group"] = args.group
            if args.birthdate is not None:
                fields["birthdate"] = args.birthdate

            updated = update_student(args.db, args.fio, **fields)
            print("Студент обновлён" if updated else "Студент не найден")

    except (ValueError, KeyError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
