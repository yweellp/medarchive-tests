"""Дополнительные проверки CRUD и сводок, не вошедшие в основной набор.

Здесь покрыты обновление и удаление записей, изоляция документов и
назначений между пользователями, а также данные экранов «Главная» и
«План лечения».
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from medarchve import repository
from medarchve.repository import NotFoundError


def iso(days: int = 0) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


# -- врачи и лекарства ------------------------------------------------------


def test_doctor_update_and_delete(conn):
    doctor_id = repository.add_doctor(conn, "Орлов Пётр", "Хирург")

    repository.update_doctor(conn, doctor_id, "Орлов Пётр Иванович", "Хирург")
    doctor = next(
        row for row in repository.list_doctors(conn) if int(row["id"]) == doctor_id
    )
    assert doctor["full_name"] == "Орлов Пётр Иванович"
    assert doctor["visit_count"] == 0

    repository.delete_doctor(conn, doctor_id)
    assert all(int(row["id"]) != doctor_id for row in repository.list_doctors(conn))


def test_medication_crud(conn):
    medication_id = repository.add_medication(conn, "Тестовый препарат", "Описание")
    medication = next(
        row
        for row in repository.list_medications(conn)
        if int(row["id"]) == medication_id
    )
    assert medication["prescription_count"] == 0

    repository.update_medication(conn, medication_id, "Тестовый препарат 2", "")
    updated = next(
        row
        for row in repository.list_medications(conn)
        if int(row["id"]) == medication_id
    )
    assert updated["name"] == "Тестовый препарат 2"
    assert updated["description"] is None

    repository.delete_medication(conn, medication_id)
    assert all(
        int(row["id"]) != medication_id for row in repository.list_medications(conn)
    )


# -- посещения --------------------------------------------------------------


def test_upcoming_visits_and_visits_without_conclusion(conn, user, doctor):
    user_id = int(user["id"])
    doctor_id = int(doctor["id"])

    past = repository.add_visit(conn, user_id, doctor_id, visit_date=iso(-2))
    future = repository.add_visit(conn, user_id, doctor_id, visit_date=iso(3))
    repository.add_visit(
        conn, user_id, doctor_id, visit_date=iso(-1), conclusion="Осмотр"
    )

    upcoming = repository.list_visits(conn, user_id, upcoming=True)
    assert [int(row["id"]) for row in upcoming] == [future]
    assert len(repository.list_visits(conn, user_id)) == 3

    assert repository.visits_without_conclusion(conn, user_id) == 1
    assert int(past) not in [int(row["id"]) for row in upcoming]


# -- диагнозы и анализы -----------------------------------------------------


def test_diagnosis_update_and_delete(conn, user, visit):
    user_id = int(user["id"])
    diagnosis_id = repository.add_diagnosis(
        conn, user_id, "Гастрит", diagnosed_at="01.11.2026", description="desc"
    )

    repository.update_diagnosis(
        conn,
        user_id,
        diagnosis_id,
        name="Гастрит хронический",
        diagnosed_at="02.11.2026",
        description="уточнённый",
        visit_id=int(visit["id"]),
    )
    row = next(
        item
        for item in repository.list_diagnoses(conn, user_id)
        if int(item["id"]) == diagnosis_id
    )
    assert row["name"] == "Гастрит хронический"
    assert row["visit_id"] == int(visit["id"])

    repository.delete_diagnosis(conn, user_id, diagnosis_id)
    with pytest.raises(NotFoundError):
        repository.delete_diagnosis(conn, user_id, diagnosis_id)


def test_analysis_update_and_isolation(conn, user, other_user, visit):
    user_id = int(user["id"])
    analysis_id = repository.add_analysis(
        conn, user_id, "Кровь", analysis_date="01.11.2026", result="норма"
    )

    repository.update_analysis(
        conn,
        user_id,
        analysis_id,
        name="Кровь (повтор)",
        place="Лаборатория",
        analysis_date="02.11.2026",
        result="норма",
        norm="120-160",
        visit_id=int(visit["id"]),
    )
    row = repository.get_analysis(conn, user_id, analysis_id)
    assert row["name"] == "Кровь (повтор)"
    assert row["norm"] == "120-160"

    with pytest.raises(NotFoundError):
        repository.get_analysis(conn, int(other_user["id"]), analysis_id)

    repository.delete_analysis(conn, user_id, analysis_id)
    with pytest.raises(NotFoundError):
        repository.delete_analysis(conn, user_id, analysis_id)


# -- документы --------------------------------------------------------------


def test_document_update_replaces_file(conn, user, visit):
    user_id = int(user["id"])
    document_id = repository.add_document(
        conn,
        user_id,
        int(visit["id"]),
        "Справка",
        uploaded_at="01.11.2026",
        file_name="old.txt",
        file_data=b"old",
    )

    repository.update_document(
        conn,
        user_id,
        document_id,
        visit_id=int(visit["id"]),
        doc_type="Справка",
        uploaded_at="02.11.2026",
        description="новая версия",
        file_name="new.txt",
        file_data=b"new",
    )

    assert repository.get_document_file(conn, user_id, document_id) == (
        "new.txt",
        b"new",
    )

    repository.delete_document(conn, user_id, document_id)
    with pytest.raises(NotFoundError):
        repository.delete_document(conn, user_id, document_id)


def test_documents_are_isolated_between_users(conn, user, other_user, visit):
    document_id = repository.add_document(
        conn, int(user["id"]), int(visit["id"]), "Выписка", uploaded_at="01.11.2026"
    )
    other_id = int(other_user["id"])

    assert repository.list_documents(conn, other_id) == []
    with pytest.raises(NotFoundError):
        repository.get_document(conn, other_id, document_id)
    with pytest.raises(NotFoundError):
        repository.delete_document(conn, other_id, document_id)


# -- назначения -------------------------------------------------------------


def test_prescription_update_and_isolation(conn, user, other_user, visit):
    user_id = int(user["id"])
    medication = repository.list_medications(conn)[0]
    prescription_id = repository.add_prescription(
        conn,
        user_id,
        int(visit["id"]),
        int(medication["id"]),
        dose="1 таблетка",
        frequency="1 раз в день",
        start_date=iso(-1),
        end_date=iso(5),
    )

    repository.update_prescription(
        conn,
        user_id,
        prescription_id,
        visit_id=int(visit["id"]),
        medication_id=int(medication["id"]),
        dose="2 таблетки",
        frequency="2 раза в день",
        start_date=iso(-2),
        end_date=iso(10),
        description="после еды",
    )
    row = repository.get_prescription(conn, user_id, prescription_id)
    assert row["dose"] == "2 таблетки"
    assert row["description"] == "после еды"

    other_id = int(other_user["id"])
    assert repository.list_prescriptions(conn, other_id) == []
    with pytest.raises(NotFoundError):
        repository.get_prescription(conn, other_id, prescription_id)

    repository.delete_prescription(conn, user_id, prescription_id)
    with pytest.raises(NotFoundError):
        repository.delete_prescription(conn, user_id, prescription_id)


# -- сводки -----------------------------------------------------------------


def test_recent_and_upcoming_events(conn, user, doctor, visit):
    user_id = int(user["id"])
    repository.add_analysis(
        conn, user_id, "Кровь", analysis_date=iso(-1), result="норма"
    )
    future_visit = repository.add_visit(
        conn, user_id, int(doctor["id"]), visit_date=iso(5)
    )
    medication = repository.list_medications(conn)[0]
    repository.add_prescription(
        conn,
        user_id,
        int(visit["id"]),
        int(medication["id"]),
        dose="1 таблетка",
        frequency="1 раз в день",
        start_date=iso(-1),
        end_date=iso(3),
    )

    recent_kinds = {event["kind"] for event in repository.recent_events(conn, user_id)}
    assert {"visit", "analysis"} <= recent_kinds

    upcoming = repository.upcoming_events(conn, user_id)
    assert any(event["kind"] == "visit" and int(event["id"]) == future_visit for event in upcoming)
    assert any(event["kind"] == "prescription" for event in upcoming)


def test_only_doctors_of_user_filters_foreign_visits(conn, user, other_user, doctor):
    other_doctor = repository.add_doctor(conn, "Чужой Врач", "Терапевт")
    repository.add_visit(
        conn, int(other_user["id"]), other_doctor, visit_date=iso(-1)
    )

    doctors = repository.only_doctors_of_user(conn, int(user["id"]))
    assert [int(row["id"]) for row in doctors] == []
    assert all(row["full_name"] != "Чужой Врач" for row in doctors)


def test_dashboard_counts_are_user_scoped(conn, user, other_user, visit):
    user_counts = repository.dashboard_counts(conn, int(user["id"]))
    other_counts = repository.dashboard_counts(conn, int(other_user["id"]))

    assert user_counts["visits"] == 1
    assert other_counts["visits"] == 0
    assert other_counts["diagnoses"] == 0
    assert other_counts["documents"] == 0
