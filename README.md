# МедАрхив — проект тестов

Отдельный проект с автоматическими тестами для приложения
[«МедАрхив»](https://github.com/Laay-Z1/medarchive). Тесты не входят в
репозиторий приложения: они устанавливают его как зависимость и проверяют
публичное поведение слоёв `auth`, `validators`, `repository` и `database`.

## Структура

```
medarchive-tests/
├── conftest.py                  # фикстуры: временная БД, пользователи, врач, посещение
├── test_auth.py                 # регистрация, вход, хеши, смена пароля
├── test_validators.py           # даты, телефон, логин, пароль, период
├── test_repository.py           # CRUD, изоляция пользователей, каскады, вложения
├── test_plan_tasks.py           # задачи плана лечения: CRUD, прогресс, просрочки
├── test_reminders.py            # напоминания: расписание, отметки, сводки
├── test_ui_assets.py            # иконки и встроенное руководство
├── test_test_infrastructure.py  # проверки самой тестовой базы
├── TEST_CASES.md                # таблица тест-кейсов для отчёта
└── .github/workflows/tests.yml  # запуск на GitHub Actions
```

## Установка приложения

Тестам нужен пакет `medarchve`. В репозитории приложения есть
`pyproject.toml`, поэтому оно ставится в режиме разработки:

```bash
git clone https://github.com/Laay-Z1/medarchive.git app
pip install -e ./app
```

Если приложение лежит рядом с тестами в папке `../medarchive`:

```bash
pip install -e ../medarchive
```

## Запуск

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
pytest
```

Покрытие выводится автоматически (`pytest-cov`). HTML-отчёт:

```bash
pytest --cov-report=html
start htmlcov/index.html      # Windows
```

## Тестовая база

Каждый тест получает **свой временный файл SQLite** в `tmp_path` и
инициализируется через `init_db(seed_demo=False)`. Это значит, что:

- рабочая база `data/medarchve.db` не затрагивается;
- тесты не зависят друг от друга и от порядка запуска;
- демонстрационный профиль `demo/demo123` в тесты не попадает;
- внешние ключи включены так же, как в приложении.

Проверки самой инфраструктуры вынесены в `test_test_infrastructure.py`.

## Непрерывная интеграция

Workflow `.github/workflows/tests.yml` клонирует приложение, ставит его
в режиме разработки и прогоняет тесты на Python 3.10, 3.12 и 3.13
в Windows-окружении (Tkinter входит в поставку Python для Windows).

## Результат прогона

Актуальный лог прикладывается к отчёту и хранится в описании CI-сборки.
