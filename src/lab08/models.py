from datetime import date


STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def make_student(fio: str, birthdate: str, group: str, gpa: int | float) -> dict:
    """Собрать и проверить запись студента."""
    rec = {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    validate_student(rec)
    rec["gpa"] = float(gpa)
    return rec


def validate_student(rec: dict) -> None:
    """Проверить поля и значения записи. При ошибке вызвать ValueError."""
    if not isinstance(rec, dict):
        raise ValueError("Запись студента должна быть словарём")

    keys = set(rec)
    expected = set(STUDENT_FIELDS)
    if keys != expected:
        missing = sorted(expected - keys)
        extra = sorted(repr(key) for key in keys - expected)
        details = []
        if missing:
            details.append(f"нт полей {', '.join(missing)}")
        if extra:
            details.append(f"лишние поля {', '.join(extra)}")
        raise ValueError(f"Неверный набор полей ({', '.join(details)})")

    for field in ("fio", "group"):
        value = rec[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field}: ожидалась непустая строка, получено {value!r}")

    birthdate = rec["birthdate"]
    if not isinstance(birthdate, str):
        raise ValueError(f"birthdate: ожидалась строка YYYY-MM-DD, получено {birthdate!r}")
    try:
        born = date.fromisoformat(birthdate)
    except ValueError as error:
        raise ValueError(f"birthdate: ожидалась существующая дата YYYY-MM-DD, получено {birthdate!r}") from error
    if born.isoformat() != birthdate:
        raise ValueError(f"birthdate: ожидался формат YYYY-MM-DD, получено {birthdate!r}")
    if born > date.today():
        raise ValueError(f"birthdate: дата {birthdate!r} находится в будущем")

    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError(f"gpa: ожидалось число, получено {gpa!r}")
    if not 0 <= gpa <= 5:
        raise ValueError(f"gpa: ожидалось число от 0 до 5, получено {gpa!r}")


def student_age(rec: dict, today: date | None = None) -> int:
    """Посчитать полные годы для корректной записи на указанную дату."""
    born = date.fromisoformat(rec["birthdate"])
    if today is None:
        today = date.today()
    if today < born:
        raise ValueError("today: дата расчёта раньше даты рождения")

    age = today.year - born.year
    if (today.month, today.day) < (born.month, born.day):
        age -= 1
    return age


def format_student(rec: dict) -> str:
    """Вернуть строку с фамилией, инициалами, группой, возрастом и GPA."""
    surname, *names = rec["fio"].split()
    initials = "".join(f"{name[0].upper()}." for name in names)
    short_fio = f"{surname} {initials[:4]}".strip()
    age = student_age(rec)
    return f"{short_fio} ({rec['group'].strip()}), {age} лет, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    """Вернуть отдельный словарь с проверенными полями записи."""
    validate_student(rec)
    return rec.copy()


def student_from_dict(d: dict) -> dict:
    """Проверить входной словарь, скопировать его и привести GPA к float."""
    rec = student_to_dict(d)
    rec["gpa"] = float(rec["gpa"])
    return rec
