import os
import uuid

import pytest

from fastapi.testclient import TestClient

from twiggy.main import app
from twiggy import auth
from twiggy.store import connect, DatabaseUnavailableError


client = TestClient(app)


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="Database integration tests disabled"
)


@pytest.fixture
def register():

    user_ids = []

    def create(path, payload):

        response = client.post(
            path,
            json=payload
        )

        assert response.status_code == 200

        data = response.json()

        token = data["token"]

        user = auth.authenticate(token)

        user_ids.append(user["id"])

        return data

    yield create

    if user_ids:

        with connect() as conn:

            for user_id in user_ids:

                conn.execute(
                    "DELETE FROM users WHERE id = %s",
                    (user_id,)
                )


def signup_data():

    return {
        "email": f"twiggy-{uuid.uuid4().hex}@example.com",
        "password": "TestPassword123",
        "name": "Test user",
        "city": "Pune",
        "diet": "veg",
        "budget": 500
    }


def headers(token):

    return {
        "Authorization": f"Bearer {token}"
    }


def test_missing_token():

    response = client.get("/api/profile")

    assert response.status_code == 401


def test_invalid_token():

    response = client.get(
        "/api/profile",
        headers=headers("invalid-token")
    )

    assert response.status_code == 401


def test_signup_login_and_storage(register):

    payload = signup_data()

    account = register(
        "/api/auth/signup",
        payload
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"]
        }
    )

    assert response.status_code == 200

    assert response.json()["user_id"] == account["user_id"]

    with connect() as conn:

        user = conn.execute(
            """
            SELECT password_hash, profile
            FROM users
            WHERE id = %s
            """,
            (account["user_id"],)
        ).fetchone()

        assert user["password_hash"] != payload["password"]

        assert "password" not in user["profile"]

        assert "email" not in user["profile"]

        token_row = conn.execute(
            """
            SELECT token_hash FROM tokens
            WHERE token_hash = %s
            """,
            (auth.hash_token(account["token"]),)
        ).fetchone()

        assert token_row is not None

        assert token_row["token_hash"] != account["token"]


def test_wrong_login_password(register):

    payload = signup_data()

    register("/api/auth/signup", payload)

    response = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": "incorrect"
        }
    )

    assert response.status_code == 401


def test_duplicate_email(register):

    payload = signup_data()

    register("/api/auth/signup", payload)

    response = client.post(
        "/api/auth/signup",
        json=payload
    )

    assert response.status_code == 409


def test_eval_users_are_isolated(register):

    first = register(
        "/api/eval/token",
        {
            "diet": "veg",
            "city": "Pune",
            "budget": 500,
            "allergens": ["peanut"]
        }
    )

    second = register(
        "/api/eval/token",
        {
            "diet": "jain",
            "city": "Mumbai",
            "budget": 800
        }
    )

    assert set(first) == {"token"}

    assert first["token"] != second["token"]

    first_profile = client.get(
        "/api/profile",
        headers=headers(first["token"])
    ).json()

    second_profile = client.get(
        "/api/profile",
        headers=headers(second["token"])
    ).json()

    assert first_profile["user_id"] != second_profile["user_id"]

    assert first_profile["diet"] == "veg"

    assert second_profile["diet"] == "jain"

    response = client.put(
        "/api/profile",
        headers=headers(first["token"]),
        json={
            "city": "Pune",
            "diet": "veg",
            "budget": 300,
            "allergens": ["peanut"]
        }
    )

    assert response.status_code == 200

    assert response.json()["budget"] == 300

    unchanged_profile = client.get(
        "/api/profile",
        headers=headers(second["token"])
    ).json()

    assert unchanged_profile["budget"] == 800


def test_expired_token(register):

    account = register(
        "/api/eval/token",
        {"city": "Pune"}
    )

    with connect() as conn:

        conn.execute(
            """
            UPDATE tokens
            SET expires_at = NOW() - INTERVAL '1 second'
            WHERE token_hash = %s
            """,
            (auth.hash_token(account["token"]),)
        )

    response = client.get(
        "/api/profile",
        headers=headers(account["token"])
    )

    assert response.status_code == 401


def test_invalid_eval_profile():

    response = client.post(
        "/api/eval/token",
        json={"budget": -500}
    )

    assert response.status_code == 422


def test_database_unavailable(monkeypatch):

    def failed_connection():

        raise DatabaseUnavailableError(
            "Simulated database outage"
        )

    monkeypatch.setattr(
        auth,
        "connect",
        failed_connection
    )

    response = client.get(
        "/api/profile",
        headers=headers("sample-token")
    )

    assert response.status_code == 503