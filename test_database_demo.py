"""Проверки подключения к базе, инициализации схемы и справочников."""

from __future__ import annotations

from medarchve import reference_data
from medarchve.database import connect, get_db_path, init_db, open_database


def test_db_path_can_be_overridden(monkeypatch, tmp_path):
    custom = tmp_path / "custom.db"
    monkeypatch.setenv("MEDARCHVE_DB", str(custom))
    assert get_db_path() == custom


def test_connect_creates_parent_directories(tmp_path):
    path = tmp_path / "nested" / "dir" / "app.db"
    conn = connect(path)
    try:
        assert path.parent.is_dir()
    finally:
        conn.close()


def test_open_database_creates_file_and_demo_profile(tmp_path):
    path = tmp_path / "app.db"
    conn = open_database(path)
    try:
        assert path.is_file()
        users = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
        assert users == 1
    finally:
        conn.close()


def test_demo_profile_contains_plan_tasks(tmp_path):
    conn = open_database(tmp_path / "demo_tasks.db")
    try:
        demo = conn.execute(
            "SELECT id FROM users WHERE login = 'demo'"
        ).fetchone()
        count = conn.execute(
            "SELECT COUNT(*) AS cnt FROM plan_tasks WHERE user_id = ?",
            (int(demo["id"]),),
        ).fetchone()["cnt"]
        assert count > 0
    finally:
        conn.close()


def test_demo_profile_is_not_added_to_non_empty_database(conn, user):
    init_db(conn, seed_demo=True)

    logins = {row["login"] for row in conn.execute("SELECT login FROM users")}
    assert "test_user" in logins
    assert "demo" not in logins


def test_medication_reference_is_seeded_once(conn):
    before = conn.execute("SELECT COUNT(*) AS cnt FROM medications").fetchone()["cnt"]
    reference_data.seed_medications(conn)
    after = conn.execute("SELECT COUNT(*) AS cnt FROM medications").fetchone()["cnt"]
    assert after == before


def test_init_db_is_idempotent(conn, user):
    init_db(conn, seed_demo=False)
    init_db(conn, seed_demo=False)

    users = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
    medications = conn.execute("SELECT COUNT(*) AS cnt FROM medications").fetchone()["cnt"]
    assert users == 1
    assert medications == len(reference_data.MEDICATIONS)
