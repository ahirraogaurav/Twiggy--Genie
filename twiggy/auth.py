import hashlib
import secrets
import uuid

from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher

from argon2.exceptions import (
    VerificationError,
    InvalidHashError
)

from psycopg.errors import UniqueViolation
from psycopg.types.json import Jsonb

from .models import Profile
from .store import connect


password_hasher = PasswordHasher()

TOKEN_LIFETIME_HOURS = 24


class AuthError(Exception):

    def __init__(self, message, status_code=401):

        super().__init__(message)

        self.status_code = status_code


def hash_password(password):

    return password_hasher.hash(password)


def verify_password(password, encoded_hash):

    if not encoded_hash:
        return False

    try:

        return password_hasher.verify(
            encoded_hash,
            password
        )

    except (VerificationError, InvalidHashError):

        return False


def hash_token(token):

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def issue_token(conn, user_id):

    token = secrets.token_urlsafe(32)

    expires_at = datetime.now(
        timezone.utc
    ) + timedelta(hours=TOKEN_LIFETIME_HOURS)

    conn.execute(
        """
        INSERT INTO tokens
        (token_hash, user_id, expires_at)
        VALUES (%s, %s, %s)
        """,
        (
            hash_token(token),
            user_id,
            expires_at
        )
    )

    return token


def create_user(
    profile: Profile,
    email=None,
    password=None,
    name="Demo user"
):

    user_id = uuid.uuid4().hex

    if (email is None) != (password is None):

        raise AuthError(
            "Email and password are required together",
            400
        )

    if password is not None:

        if not 12 <= len(password) <= 128:

            raise AuthError(
                "Password must contain 12 to 128 characters",
                400
            )

    email = email.strip().lower() if email else None

    encoded_password = (
        hash_password(password)
        if password is not None
        else None
    )

    profile_data = profile.model_dump(
        include=set(Profile.model_fields)
    )

    try:

        with connect() as conn:

            conn.execute(
                """
                INSERT INTO users
                (id, email, password_hash, name, profile)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    user_id,
                    email,
                    encoded_password,
                    name.strip() or "Food explorer",
                    Jsonb(profile_data)
                )
            )

            token = issue_token(conn, user_id)

    except UniqueViolation:

        raise AuthError(
            "An account with this email already exists",
            409
        ) from None

    return {
        "token": token,
        "user_id": user_id
    }


# Used to reduce timing differences for unknown accounts
DUMMY_PASSWORD_HASH = hash_password(
    secrets.token_urlsafe(32)
)


def login(email, password):

    with connect() as conn:

        user = conn.execute(
            """
            SELECT id, password_hash
            FROM users
            WHERE email = %s
            """,
            (email.strip().lower(),)
        ).fetchone()

        encoded_hash = (
            user["password_hash"]
            if user and user["password_hash"]
            else DUMMY_PASSWORD_HASH
        )

        valid_password = verify_password(
            password,
            encoded_hash
        )

        if not user or not user["password_hash"] or not valid_password:

            raise AuthError(
                "Invalid email or password"
            )

        token = issue_token(conn, user["id"])

        return {
            "token": token,
            "user_id": user["id"]
        }


def authenticate(token):

    if not token or len(token) > 256:

        raise AuthError("Invalid or expired token")

    with connect() as conn:

        user = conn.execute(
            """
            SELECT
                u.id,
                u.email,
                u.name,
                u.profile
            FROM users u
            JOIN tokens t
                ON t.user_id = u.id
            WHERE t.token_hash = %s
              AND t.expires_at > NOW()
            """,
            (hash_token(token),)
        ).fetchone()

    if not user:

        raise AuthError("Invalid or expired token")

    return user

def update_profile(user_id, profile: Profile):

    with connect() as conn:

        user = conn.execute(
            """
            UPDATE users
            SET profile = %s,
                cart_version = cart_version + 1
            WHERE id = %s
            RETURNING id, email, name, profile
            """,
            (
                Jsonb(profile.model_dump()),
                user_id
            )
        ).fetchone()

        if not user:

            raise AuthError("User not found")

        conn.execute(
            "DELETE FROM cart WHERE user_id = %s",
            (user_id,)
        )

        conn.execute(
            "DELETE FROM chat_state WHERE user_id = %s",
            (user_id,)
        )

    return user