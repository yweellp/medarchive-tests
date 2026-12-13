"""Проверки напоминаний о приёме лекарств.

Расписание строится из кратности назначения, отметки хранятся в отдельной
таблице ``intake_log`` и не смешиваются между пользователями.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from medarchve import repository, validators


def _day(offset: int) -> str:
    return (date.today() + timedelta(days=offset)).isoformat()


def _ru(value: date) -> str:
    return value.strftime("%d.%m.%Y")


def make_prescription(
    conn,
    user,
    visit,
    frequency: str = "2 раза в день",
    name: str = "Магний B6",
    start_offset: int = -5,
    end_offset: int = 5,
):
    medication_id = repository.add_medication(conn, name)
    start = date.today() + timedelta(days=start_offset)
    end = date.today() + timedelta(days=end_offset)
    prescription_id = repository.add_prescription(
        conn,
        int(user["id"]),
        int(visit["id"]),
        medication_id,
        "2 таблетки",
        frequency,
        _ru(start),
        _ru(end),
    )
    return repository.get_prescription(conn, int(user["id"]), prescription_id)


@pytest.fixture()
def prescription(conn, user, visit):
    return make_prescription(conn, user, visit)


# -- разбор кратности ------------------------------------------------------


def test_default_times_by_frequency():
    assert repository.parse_intake_times("1 раз в день") == ["09:00"]
    assert repository.parse_intake_times("2 раза в день") == ["09:00", "21:00"]
    assert repository.parse_intake_times("3 раза в день") == ["09:00", "15:00", "21:00"]


def test_explicit_times_have_priority():
    assert repository.parse_intake_times("2 раза в день, 08:00 и 20:30") == [
        "08:00",
        "20:30",
    ]


def test_unclear_frequency_means_one_morning_dose():
    assert repository.parse_intake_times("по требованию") == ["09:00"]
    assert repository.parse_intake_times("") == ["09:00"]


# -- расписание ------------------------------------------------------------


def test_schedule_uses_course_period(conn, user, visit):
    make_prescription(conn, user, visit, start_offset=5, end_offset=10)  # ещё не начат
    make_prescription(conn, user, visit, start_offset=-20, end_offset=-10)  # завершён
    assert repository.today_schedule(conn, int(user["id"])) == []


def test_schedule_statuses_during_day(conn, user, visit, prescription):
    schedule = repository.today_schedule(conn, int(user["id"]), now="10:00")
    assert [item["time"] for item in schedule] == ["09:00", "21:00"]
    assert [item["status"] for item in schedule] == [
        repository.INTAKE_DUE,
        repository.INTAKE_UPCOMING,
    ]


def test_late_dose_becomes_missed(conn, user, visit, prescription):
    schedule = repository.today_schedule(conn, int(user["id"]), now="23:00")
    assert schedule[0]["status"] == repository.INTAKE_MISSED
    assert schedule[1]["status"] == repository.INTAKE_DUE


def test_past_and_future_days(conn, user, visit, prescription):
    past = repository.today_schedule(conn, int(user["id"]), on_date=_day(-1))
    future = repository.today_schedule(conn, int(user["id"]), on_date=_day(1))
    assert {item["status"] for item in past} == {repository.INTAKE_MISSED}
    assert {item["status"] for item in future} == {repository.INTAKE_UPCOMING}


def test_weekly_course_only_on_start_weekday(conn, user, visit):
    monday = date(2026, 12, 7)
    wednesday = monday + timedelta(days=2)
    medication_id = repository.add_medication(conn, "Витамин D3")
    repository.add_prescription(
        conn,
        int(user["id"]),
        int(visit["id"]),
        medication_id,
        "50 000 МЕ",
        "1 раз в неделю",
        _ru(monday),
        _ru(monday + timedelta(days=30)),
    )
    assert len(repository.today_schedule(conn, int(user["id"]), on_date=monday.isoformat())) == 1
    assert repository.today_schedule(conn, int(user["id"]), on_date=wednesday.isoformat()) == []


# -- отметки ---------------------------------------------------------------


def test_mark_intake_is_idempotent(conn, user, prescription):
    user_id = int(user["id"])
    prescription_id = int(prescription["id"])
    repository.mark_intake(conn, user_id, prescription_id, "09:00")
    repository.mark_intake(conn, user_id, prescription_id, "09:00")
    count = conn.execute("SELECT COUNT(*) AS cnt FROM intake_log").fetchone()["cnt"]
    assert count == 1
    schedule = repository.today_schedule(conn, user_id)
    assert schedule[0]["status"] == repository.INTAKE_TAKEN


def test_toggle_intake_marks_and_unmarks(conn, user, prescription):
    user_id = int(user["id"])
    prescription_id = int(prescription["id"])
    assert repository.toggle_intake(conn, user_id, prescription_id, "09:00") is True
    assert repository.toggle_intake(conn, user_id, prescription_id, "09:00") is False
    assert repository.today_schedule(conn, user_id)[0]["status"] != repository.INTAKE_TAKEN


def test_invalid_slot_is_rejected(conn, user, prescription):
    with pytest.raises(validators.ValidationError):
        repository.mark_intake(
            conn, int(user["id"]), int(prescription["id"]), "25:99"
        )


def test_foreign_prescription_is_not_accessible(conn, user, other_user, prescription):
    with pytest.raises(repository.RepositoryError):
        repository.mark_intake(
            conn, int(other_user["id"]), int(prescription["id"]), "09:00"
        )
    assert repository.today_schedule(conn, int(other_user["id"])) == []


def test_deleting_prescription_removes_intake_log(conn, user, prescription):
    user_id = int(user["id"])
    repository.mark_intake(conn, user_id, int(prescription["id"]), "09:00")
    repository.delete_prescription(conn, user_id, int(prescription["id"]))
    count = conn.execute("SELECT COUNT(*) AS cnt FROM intake_log").fetchone()["cnt"]
    assert count == 0


# -- сводки ----------------------------------------------------------------


def test_intake_stats_counts_and_next_time(conn, user, prescription):
    user_id = int(user["id"])
    repository.mark_intake(conn, user_id, int(prescription["id"]), "09:00")
    stats = repository.intake_stats(conn, user_id, now="10:00")
    assert stats["total"] == 2
    assert stats["taken"] == 1
    assert stats["upcoming"] == 1
    assert stats["percent"] == 50
    assert stats["next_time"] == "21:00"


def test_intake_stats_are_empty_without_prescriptions(conn, user):
    stats = repository.intake_stats(conn, int(user["id"]))
    assert stats == {
        "total": 0,
        "taken": 0,
        "due": 0,
        "missed": 0,
        "upcoming": 0,
        "percent": 0,
        "next_time": None,
    }


def test_due_intakes_returns_only_due_slots(conn, user, visit, prescription):
    make_prescription(conn, user, visit, frequency="1 раз в день", name="Цетиризин")
    due = repository.due_intakes(conn, int(user["id"]), now="09:30")
    assert {(item["medication_name"], item["time"]) for item in due} == {
        ("Магний B6", "09:00"),
        ("Цетиризин", "09:00"),
    }
