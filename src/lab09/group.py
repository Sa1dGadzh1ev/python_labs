import csv
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student


def ensure_storage(path: str | Path) -> None:
    """Создать папки и CSV с заголовком при первом обращении."""
    path = Path(path)
    if path.exists():
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8", newline="") as file:
            csv.DictWriter(file, fieldnames=STUDENT_FIELDS).writeheader()
    except FileExistsError:
        # Файл мог появиться после проверки path.exists().
        pass


def _student_from_row(row: dict) -> dict:
    if None in row:
        raise ValueError("лишние значения после колонки gpa")
    if None in row.values():
        raise ValueError("пропущены колонки")

    try:
        row["gpa"] = float(row["gpa"])
    except ValueError as error:
        raise ValueError(f"gpa: ожидалось число, получено {row['gpa']!r}") from error

    return student_from_dict(row)


def load_students(path: str | Path) -> list[dict]:
    """Прочитать CSV, проверить заголовок и каждую запись."""
    ensure_storage(path)
    students = []

    with Path(path).open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        try:
            if reader.fieldnames != list(STUDENT_FIELDS):
                header = ",".join(STUDENT_FIELDS)
                raise ValueError(f"Неверный заголовок CSV. Ожидался {header}")

            for row in reader:
                try:
                    students.append(_student_from_row(row))
                except ValueError as error:
                    raise ValueError(f"CSV, строка {reader.line_num}: {error}") from error
        except csv.Error as error:
            raise ValueError(f"Некорректный CSV: {error}") from error

    return students


def save_students(path: str | Path, students: list[dict]) -> None:
    """Проверить записи и заменить CSV после успешной записи."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False) as file:
            temp_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
            writer.writeheader()
            for student in students:
                validate_student(student)
                writer.writerow(student)

        temp_path.replace(path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def add_student(path: str | Path, student: dict) -> None:
    """Проверить и добавить запись в конец списка."""
    validate_student(student)
    students = load_students(path)
    students.append(student)
    save_students(path, students)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    """Вернуть записи в порядке файла или по возрастанию выбранного поля."""
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError(f"Неизвестная сортировка {sort_by!r}. Допустимы fio и gpa")

    students = load_students(path)
    if sort_by is None:
        return students
    return sorted(students, key=lambda student: student[sort_by])


def find_students(path: str | Path, substr: str) -> list[dict]:
    """Найти все ФИО, содержащие подстроку без учёта регистра."""
    query = substr.casefold()
    students = load_students(path)
    return [student for student in students if query in student["fio"].casefold()]


def remove_student(path: str | Path, fio: str) -> int:
    """Удалить все точные совпадения ФИО и вернуть их количество."""
    students = load_students(path)
    remaining = [student for student in students if student["fio"] != fio]
    removed = len(students) - len(remaining)

    if removed:
        save_students(path, remaining)
    return removed


def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Обновить первую запись с точным совпадением ФИО."""
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле {field!r}")

    students = load_students(path)
    for student in students:
        if student["fio"] == fio:
            if fields:
                student.update(fields)
                save_students(path, students)
            return True
    return False
