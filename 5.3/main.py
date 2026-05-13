import time
from uuid import UUID, uuid4

from fastapi import Cookie, FastAPI, HTTPException, Response
from itsdangerous import BadSignature, Signer

from models import LoginData

app = FastAPI(title="Task 5.3")

VALID_USERNAME = "user123"
VALID_PASSWORD = "password123"
SECRET_KEY = "student-secret-key"
SESSION_LIFETIME_SECONDS = 300
REFRESH_AFTER_SECONDS = 180

signer = Signer(SECRET_KEY)
profiles: dict[str, dict] = {}


def make_token(user_id: str, timestamp: int) -> str:
    value = f"{user_id}.{timestamp}"
    return signer.sign(value).decode("utf-8")


def invalid_session():
    raise HTTPException(status_code=401, detail={"message": "Invalid session"})


def session_expired():
    raise HTTPException(status_code=401, detail={"message": "Session expired"})


@app.post("/login")
def login(data: LoginData, response: Response):
    if data.username != VALID_USERNAME or data.password != VALID_PASSWORD:
        invalid_session()

    user_id = str(uuid4())
    now = int(time.time())
    profiles[user_id] = {
        "user_id": user_id,
        "username": data.username,
        "name": "Test User",
    }

    response.set_cookie(
        key="session_token",
        value=make_token(user_id, now),
        httponly=True,
        secure=False,
        max_age=SESSION_LIFETIME_SECONDS,
    )

    return {"message": "Login successful"}


@app.get("/profile")
def profile(response: Response, session_token: str | None = Cookie(default=None)):
    if session_token is None:
        invalid_session()

    try:
        unsigned_value = signer.unsign(session_token).decode("utf-8")
        user_id, timestamp_text = unsigned_value.rsplit(".", 1)
        UUID(user_id)
        last_activity = int(timestamp_text)
    except (BadSignature, ValueError):
        invalid_session()

    if user_id not in profiles:
        invalid_session()

    now = int(time.time())

    if last_activity > now + 5:
        invalid_session()

    elapsed = now - last_activity

    if elapsed > SESSION_LIFETIME_SECONDS:
        session_expired()

    refreshed = False

    if REFRESH_AFTER_SECONDS <= elapsed <= SESSION_LIFETIME_SECONDS:
        response.set_cookie(
            key="session_token",
            value=make_token(user_id, now),
            httponly=True,
            secure=False,
            max_age=SESSION_LIFETIME_SECONDS,
        )
        refreshed = True

    return {
        "profile": profiles[user_id],
        "session_refreshed": refreshed,
        "seconds_from_last_activity": elapsed,
    }
