"""Общие фикстуры проекта тестов «МедАрхив».

Тесты работают с отдельной временной базой SQLite: на каждый тест
создаётся свой файл в ``tmp_path``, поэтому данные тестов не смешиваются
и рабочая база приложения не затрагивается.

Перед запуском приложение должно быть установлено в текущее окружение:

    pip install -e ../medarchive
"""

from __future__ import annotations

import pytest

try:
    from medarchve import auth, repository
    from medarchve.database import connect, init_db
except ModuleNotFoundError as exc:  # pragma: no cover - подсказка при неверной настройке
    raise pytest.UsageError(
        "Не найден пакет medarchve. Установите приложение командой "
        "«pip install -e ../medarchive» или укажите путь к его репозиторию."
    ) from exc


@pytest.fixture()
def conn(tmp_path):
    """Отдельная база на каждый тест, без демонстрационных данных."""
    connection = connect(tmp_path / "test.db")
    init_db(connection, seed_demo=False)
    yield connection
    connection.close()


@pytest.fixture()
def user(conn):
    return auth.register(
        conn,
        login="test_user",
        password="secret1",
        password_repeat="secret1",
        full_name="Иванов Иван Иванович",
        birth_date="01.01.1990",
        phone="+7 (900) 123-45-67",
    )


@pytest.fixture()
def other_user(conn):
    return auth.register(
        conn,
        login="other_user",
        password="secret2",
        password_repeat="secret2",
        full_name="Петрова Мария Сергеевна",
    )


@pytest.fixture()
def doctor(conn):
    doctor_id = repository.add_doctor(conn, "Сидорова Анна Петровна", "Терапевт")
    return next(
        row for row in repository.list_doctors(conn) if int(row["id"]) == doctor_id
    )


@pytest.fixture()
def visit(conn, user, doctor):
    visit_id = repository.add_visit(
        conn,
        int(user["id"]),
        int(doctor["id"]),
        visit_date="01.11.2026",
        conclusion="ОРВИ",
        recommendations="Пить больше жидкости.",
    )
    return repository.get_visit(conn, int(user["id"]), visit_id)
