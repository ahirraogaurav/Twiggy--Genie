import os
import uuid

import pytest

from psycopg.types.json import Jsonb

from psycopg.errors import (
    ForeignKeyViolation,
    CheckViolation,
    UniqueViolation
)

from twiggy.store import connect
from twiggy.models import Profile


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="Database integration tests disabled"
)


@pytest.fixture
def db():

    conn = connect()

    try:
        yield conn

    finally:
        conn.rollback()
        conn.close()


def create_test_user(db):

    user_id = uuid.uuid4().hex

    db.execute(
        """
        INSERT INTO users (id, name, profile)
        VALUES (%s, %s, %s)
        """,
        (
            user_id,
            "Test user",
            Jsonb(Profile().model_dump())
        )
    )

    return user_id


def test_tables_exist(db):

    rows = db.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = %s
        """,
        ("public",)
    ).fetchall()

    tables = {
        row["table_name"] for row in rows
    }

    expected = {
        "users",
        "tokens",
        "cart",
        "confirmations",
        "orders",
        "chat_state"
    }

    assert expected.issubset(tables)


def test_invalid_cart_user(db):

    with pytest.raises(ForeignKeyViolation):

        db.execute(
            """
            INSERT INTO cart
            (user_id, dish_id, quantity)
            VALUES (%s, %s, %s)
            """,
            (uuid.uuid4().hex, "D0001", 1)
        )


def test_invalid_cart_quantity(db):

    user_id = create_test_user(db)

    with pytest.raises(CheckViolation):

        db.execute(
            """
            INSERT INTO cart
            (user_id, dish_id, quantity)
            VALUES (%s, %s, %s)
            """,
            (user_id, "D0001", 0)
        )


def test_duplicate_cart_item(db):

    user_id = create_test_user(db)

    query = """
        INSERT INTO cart
        (user_id, dish_id, quantity)
        VALUES (%s, %s, %s)
    """

    db.execute(query, (user_id, "D0001", 1))

    with pytest.raises(UniqueViolation):

        db.execute(query, (user_id, "D0001", 1))


def test_separate_user_carts(db):

    first_user = create_test_user(db)

    second_user = create_test_user(db)

    query = """
        INSERT INTO cart
        (user_id, dish_id, quantity)
        VALUES (%s, %s, %s)
    """

    db.execute(query, (first_user, "D0001", 1))
    db.execute(query, (second_user, "D0001", 2))

    first_cart = db.execute(
        """
        SELECT quantity FROM cart
        WHERE user_id = %s
        """,
        (first_user,)
    ).fetchone()

    second_cart = db.execute(
        """
        SELECT quantity FROM cart
        WHERE user_id = %s
        """,
        (second_user,)
    ).fetchone()

    assert first_cart["quantity"] == 1
    assert second_cart["quantity"] == 2