import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from .models import student_from_dict, student_to_dict


def students_to_json(students: list[dict], path: str | Path) -> None:
    """Сохранить проверенные записи в JSON-массив в кодировке UTF-8."""
    data = [student_to_dict(rec) for rec in students]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as file:
            temp_path = Path(file.name)
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.write("\n")
        temp_path.replace(path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def students_from_json(path: str | Path) -> list[dict]:
    """Прочитать JSON-массив. Остановиться на первой некорректной записи."""
    with Path(path).open(encoding="utf-8") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Некорректный JSON (строка {error.lineno}, столбец {error.colno}): {error.msg}") from error

    if not isinstance(data, list):
        raise ValueError("Ожидался JSON-массив записей студентов")

    students = []
    for number, rec in enumerate(data, start=1):
        try:
            students.append(student_from_dict(rec))
        except ValueError as error:
            raise ValueError(f"Запись №{number}: {error}") from error
    return students
