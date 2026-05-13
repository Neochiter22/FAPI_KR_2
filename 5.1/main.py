from uuid import uuid4

from fastapi import Cookie, FastAPI, HTTPException, Response

from models import LoginData

app = FastAPI(title="Task 5.1")

VALID_USERNAME = "user123"
VALID_PASSWORD = "password123"

sessions: dict[str, dict] = {}


@app.post("/login")
def login(data: LoginData, response: Response):
    if data.username != VALID_USERNAME or data.password != VALID_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    session_token = str(uuid4())
    sessions[session_token] = {
        "username": data.username,
        "name": "Test User",
    }

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=3600,
    )

    return {"message": "Login successful"}


@app.get("/user")
def get_user(session_token: str | None = Cookie(default=None)):
    if session_token is None or session_token not in sessions:
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})

    return {
        "username": sessions[session_token]["username"],
        "name": sessions[session_token]["name"],
    }
