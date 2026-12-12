"""Проверки задач плана лечения.

Задача — самостоятельная запись пользователя: название и необязательный
срок. Эти тесты проверяют CRUD, изоляцию, переключение выполнения и
счётчики для верхних карточек.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from medarchve import repository
from medarchve.repository import NotFoundError
from medarchve.validators import ValidationError


def iso(days: int = 0) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def test_add_and_list_task(conn, user):
    user_id = int(user["id"])
    task_id = repository.add_task(
        conn, user_id, "Сдать анализ крови", due_date=iso(3)
    )

    tasks = repository.list_tasks(conn, user_id)
    assert [int(row["id"]) for row in tasks] == [task_id]
    assert tasks[0]["title"] == "Сдать анализ крови"
    assert tasks[0]["due_date"] == iso(3)
    assert tasks[0]["done"] == 0
    assert tasks[0]["completed_at"] is None


def test_task_title_and_date_are_validated(conn, user):
    user_id = int(user["id"])
    with pytest.raises(ValidationError):
        repository.add_task(conn, user_id, "   ")
    with pytest.raises(ValidationError):
        repository.add_task(conn, user_id, "Задача", due_date="32.13.2026")


def test_tasks_are_isolated_between_users(conn, user, other_user):
    user_id = int(user["id"])
    other_id = int(other_user["id"])
    task_id = repository.add_task(conn, user_id, "Своя задача")

    assert repository.list_tasks(conn, other_id) == []
    assert repository.task_stats(conn, other_id)["total"] == 0
    with pytest.raises(NotFoundError):
        repository.update_task(conn, other_id, task_id, "Чужая задача")
    with pytest.raises(NotFoundError):
        repository.toggle_task(conn, other_id, task_id)
    with pytest.raises(NotFoundError):
        repository.delete_task(conn, other_id, task_id)


def test_toggle_marks_task_done_and_back(conn, user):
    user_id = int(user["id"])
    task_id = repository.add_task(conn, user_id, "Записаться к врачу")

    assert repository.toggle_task(conn, user_id, task_id) is True
    row = repository.list_tasks(conn, user_id)[0]
    assert row["done"] == 1
    assert row["completed_at"] == iso(0)

    assert repository.toggle_task(conn, user_id, task_id) is False
    row = repository.list_tasks(conn, user_id)[0]
    assert row["done"] == 0
    assert row["completed_at"] is None


def test_update_task_changes_title_and_due_date(conn, user):
    user_id = int(user["id"])
    task_id = repository.add_task(conn, user_id, "Старое название", due_date=iso(1))

    repository.update_task(
        conn, user_id, task_id, "Новое название", due_date=iso(5)
    )
    row = repository.list_tasks(conn, user_id)[0]
    assert row["title"] == "Новое название"
    assert row["due_date"] == iso(5)

    repository.update_task(conn, user_id, task_id, "Без срока", due_date="")
    row = repository.list_tasks(conn, user_id)[0]
    assert row["title"] == "Без срока"
    assert row["due_date"] is None


def test_delete_task(conn, user):
    user_id = int(user["id"])
    task_id = repository.add_task(conn, user_id, "Удаляемая задача")

    repository.delete_task(conn, user_id, task_id)
    assert repository.list_tasks(conn, user_id) == []
    with pytest.raises(NotFoundError):
        repository.delete_task(conn, user_id, task_id)


def test_task_stats_count_overdue_done_and_nearest(conn, user):
    user_id = int(user["id"])
    repository.add_task(conn, user_id, "Просроченная", due_date=iso(-2))
    repository.add_task(conn, user_id, "На сегодня", due_date=iso(0))
    repository.add_task(conn, user_id, "Будущая", due_date=iso(4))
    repository.add_task(conn, user_id, "Выполненная", due_date=iso(1), done=True)

    stats = repository.task_stats(conn, user_id)
    assert stats["total"] == 4
    assert stats["active"] == 3
    assert stats["done"] == 1
    assert stats["overdue"] == 1
    assert stats["nearest"] == iso(0)
    assert stats["percent"] == 25


def test_tasks_are_sorted_by_due_date_without_date_last(conn, user):
    user_id = int(user["id"])
    repository.add_task(conn, user_id, "Будущая", due_date=iso(5))
    repository.add_task(conn, user_id, "Без срока")
    repository.add_task(conn, user_id, "Просроченная", due_date=iso(-1))
    repository.add_task(conn, user_id, "На сегодня", due_date=iso(0))

    titles = [row["title"] for row in repository.list_tasks(conn, user_id)]
    assert titles == ["Просроченная", "На сегодня", "Будущая", "Без срока"]


def test_done_tasks_go_to_the_end(conn, user):
    user_id = int(user["id"])
    repository.add_task(conn, user_id, "Активная", due_date=iso(1))
    repository.add_task(conn, user_id, "Выполненная", due_date=iso(-3), done=True)

    titles = [row["title"] for row in repository.list_tasks(conn, user_id)]
    assert titles == ["Активная", "Выполненная"]


def test_task_stats_are_zero_without_tasks(conn, user):
    stats = repository.task_stats(conn, int(user["id"]))
    assert stats == {
        "total": 0,
        "active": 0,
        "done": 0,
        "overdue": 0,
        "nearest": None,
        "percent": 0,
    }


def test_recommendations_are_scoped_to_user(conn, user, other_user, visit):
    own = repository.list_recommendations(conn, int(user["id"]))
    assert own
    assert own[0]["recommendations"] == "Пить больше жидкости."
    assert repository.list_recommendations(conn, int(other_user["id"])) == []
