# Тест-кейсы проекта «МедАрхив»

Все проверки автоматизированы и запускаются командой `pytest` из
отдельного проекта `medarchive-tests`. Каждый тест работает со своей
временной базой SQLite (`tmp_path/test.db`, `seed_demo=False`), поэтому
рабочие данные не затрагиваются.

Обозначения: **API** — проверка слоя данных/логики, **UI** — проверка
ресурсов интерфейса, **INFRA** — проверка самой тестовой инфраструктуры.

## Авторизация и пароли (`test_auth.py`, `test_auth_extra.py`)

| ID | Тест | Проверяет | Тип |
|---|---|---|---|
| TC-AUTH-01 | `test_registration_and_authentication` | регистрация и вход с корректными данными | API |
| TC-AUTH-02 | `test_wrong_password_is_rejected` | отказ при неверном пароле | API |
| TC-AUTH-03 | `test_unknown_login_is_rejected` | отказ при неизвестном логине | API |
| TC-AUTH-04 | `test_duplicate_login_is_rejected` | запрет повторного логина | API |
| TC-AUTH-05 | `test_password_is_stored_as_hash` | пароль не хранится в открытом виде | API |
| TC-AUTH-06 | `test_hash_is_salted` | одинаковые пароли дают разные хеши | API |
| TC-AUTH-07 | `test_password_change_flow` | смена пароля и отказ старому паролю | API |
| TC-AUTH-08 | `test_short_password_is_rejected` | минимальная длина пароля | API |
| TC-AUTH-09 | `test_password_mismatch_is_rejected` | несовпадение повторов пароля | API |
| TC-AUTH-10 | `test_invalid_login_is_rejected` | кириллица и недопустимые символы в логине | API |
| TC-AUTH-11 | `test_future_birth_date_is_rejected` | дата рождения не в будущем | API |
| TC-AUTH-12 | `test_authenticate_strips_surrounding_spaces` | пробелы вокруг логина игнорируются | API |
| TC-AUTH-13 | `test_malformed_password_hash_is_rejected` | повреждённый хеш не пускает в систему | API |
| TC-AUTH-14 | `test_change_password_for_unknown_user` | смена пароля несуществующего пользователя | API |
| TC-AUTH-15 | `test_change_password_checks_new_password` | проверки нового пароля при смене | API |
| TC-AUTH-16 | `test_registered_password_is_not_stored_in_plain_text` | формат хеша `pbkdf2_sha256$…` | API |

## Валидаторы (`test_validators.py`)

| ID | Тест | Проверяет | Тип |
|---|---|---|---|
| TC-VAL-01 | `test_parse_date_accepts_both_formats` | приём `ДД.ММ.ГГГГ` и ISO | API |
| TC-VAL-02 | `test_parse_date_rejects_invalid_value` | отказ при 32.13.2026 | API |
| TC-VAL-03 | `test_parse_date_optional` | обязательные и необязательные даты | API |
| TC-VAL-04 | `test_parse_date_not_future` | запрет будущей даты | API |
| TC-VAL-05 | `test_format_date_roundtrip` | форматирование и пустое значение | API |
| TC-VAL-06 | `test_phone_validation` | телефон: формат, пустое значение, ошибка | API |
| TC-VAL-07 | `test_login_validation` | логин: длина, пробелы, кириллица | API |
| TC-VAL-08 | `test_password_validation` | длина и совпадение паролей | API |
| TC-VAL-09 | `test_require_text` | обрезка пробелов, обязательность | API |
| TC-VAL-10 | `test_period_validation` | дата окончания не раньше начала | API |
| TC-VAL-11 | `test_human_days` | подписи «сегодня/завтра/вчера» | API |

## Медицинские данные (`test_repository.py`, `test_repository_extra.py`)

| ID | Тест | Проверяет | Тип |
|---|---|---|---|
| TC-DATA-01 | `test_schema_contains_required_tables` | наличие обязательных таблиц схемы | API |
| TC-DATA-02 | `test_visit_crud` | создание, чтение, изменение, удаление посещения | API |
| TC-DATA-03 | `test_records_are_isolated_between_users` | чужие записи недоступны | API |
| TC-DATA-04 | `test_visit_deletion_cascades_and_detaches` | каскад и отвязка анализов | API |
| TC-DATA-05 | `test_document_file_roundtrip` | сохранение и чтение вложения | API |
| TC-DATA-06 | `test_document_without_file` | документ без файла | API |
| TC-DATA-07 | `test_prescription_statuses` | статусы «активно/запланировано/завершено» | API |
| TC-DATA-08 | `test_dashboard_counts_and_sections` | счётчики и сводки | API |
| TC-DATA-09 | `test_doctor_in_use_cannot_be_deleted` | запрет удаления занятого врача | API |
| TC-DATA-10 | `test_medication_in_use_cannot_be_deleted` | запрет удаления занятого лекарства | API |
| TC-DATA-11 | `test_invalid_prescription_period_is_rejected` | некорректный период курса | API |
| TC-DATA-12 | `test_update_profile` | изменение профиля и валидация телефона | API |
| TC-DATA-13 | `test_doctor_update_and_delete` | изменение и удаление свободного врача | API |
| TC-DATA-14 | `test_medication_crud` | CRUD справочника лекарств | API |
| TC-DATA-15 | `test_upcoming_visits_and_visits_without_conclusion` | будущие приёмы и «без заключения» | API |
| TC-DATA-16 | `test_diagnosis_update_and_delete` | изменение/удаление диагноза | API |
| TC-DATA-17 | `test_analysis_update_and_isolation` | изменение анализа и изоляция | API |
| TC-DATA-18 | `test_document_update_replaces_file` | замена вложения при редактировании | API |
| TC-DATA-19 | `test_documents_are_isolated_between_users` | чужие документы недоступны | API |
| TC-DATA-20 | `test_prescription_update_and_isolation` | изменение назначения и изоляция | API |
| TC-DATA-21 | `test_recent_and_upcoming_events` | события главной страницы | API |
| TC-DATA-22 | `test_only_doctors_of_user_filters_foreign_visits` | только «свои» врачи | API |
| TC-DATA-23 | `test_dashboard_counts_are_user_scoped` | счётчики не смешивают пользователей | API |

## Задачи плана лечения (`test_plan_tasks.py`)

| ID | Тест | Проверяет | Тип |
|---|---|---|---|
| TC-TASK-01 | `test_add_and_list_task` | создание задачи и её поля | API |
| TC-TASK-02 | `test_task_title_and_date_are_validated` | обязательное название и формат срока | API |
| TC-TASK-03 | `test_tasks_are_isolated_between_users` | чужие задачи недоступны | API |
| TC-TASK-04 | `test_toggle_marks_task_done_and_back` | выполнение и возврат в работу | API |
| TC-TASK-05 | `test_update_task_changes_title_and_due_date` | изменение названия и срока | API |
| TC-TASK-06 | `test_delete_task` | удаление задачи и повторное удаление | API |
| TC-TASK-07 | `test_task_stats_count_overdue_done_and_nearest` | активные, выполненные, просрочка, процент | API |
| TC-TASK-08 | `test_tasks_are_sorted_by_due_date_without_date_last` | сортировка по сроку | API |
| TC-TASK-09 | `test_done_tasks_go_to_the_end` | выполненные уходят вниз | API |
| TC-TASK-10 | `test_task_stats_are_zero_without_tasks` | пустое состояние счётчиков | API |
| TC-TASK-11 | `test_recommendations_are_scoped_to_user` | рекомендации только своего пользователя | API |

## Напоминания о приёме лекарств (`test_reminders.py`)

| ID | Тест | Проверяет | Тип |
|---|---|---|---|
| TC-INTAKE-01 | `test_default_times_by_frequency` | время по кратности 1/2/3 раза | API |
| TC-INTAKE-02 | `test_explicit_times_have_priority` | явное время в тексте важнее | API |
| TC-INTAKE-03 | `test_unclear_frequency_means_one_morning_dose` | неясная кратность → 09:00 | API |
| TC-INTAKE-04 | `test_schedule_uses_course_period` | курсы вне периода не попадают | API |
| TC-INTAKE-05 | `test_schedule_statuses_during_day` | статусы «пора принять» и «ожидается» | API |
| TC-INTAKE-06 | `test_late_dose_becomes_missed` | просроченный приём | API |
| TC-INTAKE-07 | `test_past_and_future_days` | расписание прошлых и будущих дней | API |
| TC-INTAKE-08 | `test_weekly_course_only_on_start_weekday` | курс «раз в неделю» | API |
| TC-INTAKE-09 | `test_mark_intake_is_idempotent` | повторная отметка без дублей | API |
| TC-INTAKE-10 | `test_toggle_intake_marks_and_unmarks` | отметка и её снятие | API |
| TC-INTAKE-11 | `test_invalid_slot_is_rejected` | неверное время приёма | API |
| TC-INTAKE-12 | `test_foreign_prescription_is_not_accessible` | чужие назначения недоступны | API |
| TC-INTAKE-13 | `test_deleting_prescription_removes_intake_log` | каскадное удаление отметок | API |
| TC-INTAKE-14 | `test_intake_stats_counts_and_next_time` | счётчики и ближайший приём | API |
| TC-INTAKE-15 | `test_intake_stats_are_empty_without_prescriptions` | пустое состояние сводки | API |
| TC-INTAKE-16 | `test_due_intakes_returns_only_due_slots` | только приёмы, которые пора принять | API |

## База данных и справочники (`test_database_demo.py`)

| ID | Тест | Проверяет | Тип |
|---|---|---|---|
| TC-DB-01 | `test_db_path_can_be_overridden` | путь к БД через `MEDARCHVE_DB` | API |
| TC-DB-02 | `test_connect_creates_parent_directories` | создание папки для файла БД | API |
| TC-DB-03 | `test_open_database_creates_file_and_demo_profile` | создание БД и демо-профиля | API |
| TC-DB-04 | `test_demo_profile_is_not_added_to_non_empty_database` | демо не добавляется в занятую БД | API |
| TC-DB-05 | `test_medication_reference_is_seeded_once` | справочник не дублируется | API |
| TC-DB-06 | `test_init_db_is_idempotent` | повторная инициализация безопасна | API |
| TC-DB-07 | `test_demo_profile_contains_plan_tasks` | в демо-профиле есть задачи плана | API |

## Ресурсы интерфейса (`test_ui_assets.py`)

| ID | Тест | Проверяет | Тип |
|---|---|---|---|
| TC-UI-01 | `test_every_interface_icon_has_rendered_png` | для каждой иконки есть PNG | UI |
| TC-UI-02 | `test_circle_backgrounds_are_rendered` | круглые подложки нужных размеров | UI |
| TC-UI-03 | `test_manual_file_is_available` | встроенное руководство на месте | UI |

## Тестовая инфраструктура (`test_test_infrastructure.py`)

| ID | Тест | Проверяет | Тип |
|---|---|---|---|
| TC-INFRA-01 | `test_test_database_is_created_without_demo_data` | в тестовой БД нет демо-пользователя | INFRA |
| TC-INFRA-02 | `test_foreign_keys_are_enabled` | `PRAGMA foreign_keys = ON` | INFRA |
| TC-INFRA-03 | `test_databases_are_isolated` | базы разных тестов не пересекаются | INFRA |
| TC-INFRA-04 | `test_demo_profile_is_seeded_only_when_requested` | демо-данные только по флагу | INFRA |

## Итог прогона

```
91 passed in 10.80s
TOTAL 620 statements, 22 missed, 95% coverage (бизнес-логика)
```

Покрытие считается по модулям `auth`, `validators`, `repository`,
`database`, `reference_data`, `demo_data`. Tkinter-интерфейс исключён из
процентного покрытия и проверяется смоук-тестами и вручную.
