"""Проверки самой тестовой инфраструктуры.

Эти тесты подтверждают требования из отчёта: используется отдельная
временная база, демо-данные не попадают в тесты, внешние ключи включены,
а базы разных тестов не пересекаются.
"""

from __future__ import annotations

from medarchve.database import connect, init_db


def test_test_database_is_created_without_demo_data(conn):
    users = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
    assert users == 0

    medications = conn.execute(
        "SELECT COUNT(*) AS cnt FROM medications"
    ).fetchone()["cnt"]
    assert medications > 0  # справочник лекарств заполняется всегда


def test_foreign_keys_are_enabled(conn):
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_databases_are_isolated(tmp_path):
    first = connect(tmp_path / "first.db")
    second = connect(tmp_path / "second.db")
    init_db(first, seed_demo=False)
    init_db(second, seed_demo=False)

    first.execute(
        "INSERT INTO users (login, password_hash, full_name) VALUES (?, ?, ?)",
        ("only_in_first", "hash", "Первый Пользователь"),
    )
    first.commit()

    assert first.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1
    assert second.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0

    first.close()
    second.close()


def test_demo_profile_is_seeded_only_when_requested(tmp_path):
    demo_conn = connect(tmp_path / "demo.db")
    init_db(demo_conn, seed_demo=True)

    logins = {
        row["login"] for row in demo_conn.execute("SELECT login FROM users").fetchall()
    }
    assert "demo" in logins
    demo_conn.close()
