from uuid import UUID, uuid4

from fastapi import Cookie, FastAPI, HTTPException, Response
from itsdangerous import BadSignature, Signer

from models import LoginData

app = FastAPI(title="Task 5.2")

VALID_USERNAME = "user123"
VALID_PASSWORD = "password123"
SECRET_KEY = "student-secret-key"
signer = Signer(SECRET_KEY)

profiles: dict[str, dict] = {}


def unauthorized():
    raise HTTPException(status_code=401, detail={"message": "Unauthorized"})


@app.post("/login")
def login(data: LoginData, response: Response):
    if data.username != VALID_USERNAME or data.password != VALID_PASSWORD:
        unauthorized()

    user_id = str(uuid4())
    profiles[user_id] = {
        "user_id": user_id,
        "username": data.username,
        "name": "Test User",
    }

    session_token = signer.sign(user_id).decode("utf-8")

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=300,
    )

    return {"message": "Login successful"}


def read_user_id(session_token: str | None) -> str:
    if session_token is None:
        unauthorized()

    try:
        user_id = signer.unsign(session_token).decode("utf-8")
        UUID(user_id)
    except (BadSignature, ValueError):
        unauthorized()

    if user_id not in profiles:
        unauthorized()

    return user_id


@app.get("/profile")
def profile(session_token: str | None = Cookie(default=None)):
    user_id = read_user_id(session_token)
    return profiles[user_id]


@app.get("/user")
def user(session_token: str | None = Cookie(default=None)):
    user_id = read_user_id(session_token)
    return profiles[user_id]
