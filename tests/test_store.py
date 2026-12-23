import pytest
import psycopg

from twiggy.store import (
    connect,
    get_database_url,
    DatabaseConfigError,
    DatabaseUnavailableError
)


def test_missing_database_url(monkeypatch):

    monkeypatch.delenv(
        "DATABASE_URL",
        raising=False
    )

    with pytest.raises(
        DatabaseConfigError,
        match="DATABASE_URL is not configured"
    ):
        get_database_url()


def test_database_unavailable(monkeypatch):

    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://test:test@localhost/test"
    )

    def failed_connection(*args, **kwargs):

        raise psycopg.OperationalError(
            "Simulated connection failure"
        )

    monkeypatch.setattr(
        psycopg,
        "connect",
        failed_connection
    )

    with pytest.raises(
        DatabaseUnavailableError,
        match="Database connection unavailable"
    ):
        connect()