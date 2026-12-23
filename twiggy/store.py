import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


class DatabaseConfigError(RuntimeError):
    pass


class DatabaseUnavailableError(RuntimeError):
    pass


def get_database_url():

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise DatabaseConfigError(
            "DATABASE_URL is not configured"
        )

    return database_url


def connect():

    database_url = get_database_url()

    try:

        return psycopg.connect(
            database_url,
            row_factory=dict_row,
            connect_timeout=15
        )

    except psycopg.OperationalError:

        raise DatabaseUnavailableError(
            "Database connection unavailable"
        ) from None
def init_db():

    schema_path = BASE_DIR / "twiggy" / "schema.sql"

    schema = schema_path.read_text(
        encoding="utf-8"
    )

    with connect() as conn:

        conn.execute(schema)