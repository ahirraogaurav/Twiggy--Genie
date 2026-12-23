from typing import Annotated

import psycopg

from fastapi import FastAPI, Depends

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from pydantic import BaseModel

from . import auth

from .models import Profile, Signup, Login

from .store import (
    DatabaseConfigError,
    DatabaseUnavailableError
)


app = FastAPI(title="Twiggy Genie")


security = HTTPBearer(auto_error=False)


class EvalTokenResponse(BaseModel):

    token: str


class AuthTokenResponse(EvalTokenResponse):

    user_id: str


class ProfileResponse(Profile):

    user_id: str
    name: str
    email: str | None


@app.exception_handler(auth.AuthError)
async def auth_error_handler(request, error):

    headers = {}

    if error.status_code == 401:

        headers["WWW-Authenticate"] = "Bearer"

    return JSONResponse(
        status_code=error.status_code,
        content={"detail": str(error)},
        headers=headers
    )


@app.exception_handler(DatabaseConfigError)
@app.exception_handler(DatabaseUnavailableError)
@app.exception_handler(psycopg.OperationalError)
async def database_error_handler(request, error):

    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database temporarily unavailable"
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, error):

    details = [
        {
            "loc": list(item["loc"]),
            "msg": item["msg"],
            "type": item["type"]
        }
        for item in error.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": details}
    )


def current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(security)
    ]
):

    if credentials is None:

        raise auth.AuthError(
            "Bearer token required"
        )

    return auth.authenticate(
        credentials.credentials
    )


Auth = Annotated[dict, Depends(current_user)]


def public_profile(user):

    profile_data = Profile.model_validate(
        user["profile"]
    ).model_dump()

    return {
        **profile_data,
        "user_id": user["id"],
        "email": user["email"],
        "name": user["name"]
    }


@app.get("/health")
def health():

    return {"status": "ok"}


@app.post(
    "/api/eval/token",
    response_model=EvalTokenResponse
)
def eval_token(profile: Profile):

    result = auth.create_user(profile)

    return {"token": result["token"]}


@app.post(
    "/api/auth/signup",
    response_model=AuthTokenResponse
)
def signup(data: Signup):

    return auth.create_user(
        profile=data,
        email=data.email,
        password=data.password,
        name=data.name
    )


@app.post(
    "/api/auth/login",
    response_model=AuthTokenResponse
)
def login(data: Login):

    return auth.login(
        data.email,
        data.password
    )


@app.get(
    "/api/profile",
    response_model=ProfileResponse
)
def get_profile(user: Auth):

    return public_profile(user)


@app.put(
    "/api/profile",
    response_model=ProfileResponse
)
def update_profile(data: Profile, user: Auth):

    updated_user = auth.update_profile(
        user["id"],
        data
    )

    return public_profile(updated_user)