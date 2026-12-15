"Проверка, что модули импортируются, а публичные функции на месте."
import medarchve.validators as validators
import medarchve.repository as repository


def test_validators_functions_exist():
    for name in (
        "validate_login",
        "validate_password",
        "normalize_phone",
        "parse_date",
        "validate_period",
    ):
        assert callable(getattr(validators, name))


def test_repository_functions_exist():
    for name in (
        "parse_intake_times",
        "today_schedule",
        "mark_intake",
        "unmark_intake",
        "toggle_intake",
    ):
        assert callable(getattr(repository, name))


if __name__ == "__main__":
    test_validators_functions_exist()
    test_repository_functions_exist()
    print("OK: модули импортируются, функции на месте")
