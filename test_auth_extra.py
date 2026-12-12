"""Проверки авторизации, не вошедшие в основной набор."""

from __future__ import annotations

import pytest

from medarchve import auth
from medarchve.auth import AuthError
from medarchve.validators import ValidationError


def test_authenticate_strips_surrounding_spaces(conn, user):
    authenticated = auth.authenticate(conn, "  test_user  ", "secret1")
    assert int(authenticated["id"]) == int(user["id"])


def test_malformed_password_hash_is_rejected():
    assert not auth.verify_password("secret1", "not-a-hash")
    assert not auth.verify_password("secret1", "md5$1$00$00")


def test_change_password_for_unknown_user(conn):
    with pytest.raises(AuthError):
        auth.change_password(conn, 999, "secret1", "secret2", "secret2")


def test_change_password_checks_new_password(conn, user):
    with pytest.raises(ValidationError):
        auth.change_password(conn, int(user["id"]), "secret1", "123", "123")
    with pytest.raises(ValidationError):
        auth.change_password(conn, int(user["id"]), "secret1", "secret2", "secret3")


def test_registered_password_is_not_stored_in_plain_text(conn, user):
    stored = user["password_hash"]
    assert stored.startswith("pbkdf2_sha256$")
    assert "secret1" not in stored
