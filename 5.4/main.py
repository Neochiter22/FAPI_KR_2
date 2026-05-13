import re

from fastapi import FastAPI, Header, HTTPException

app = FastAPI(title="Task 5.4")

ACCEPT_LANGUAGE_PATTERN = r"^[a-zA-Z]{2}(-[a-zA-Z]{2})?(,[a-zA-Z]{2}(-[a-zA-Z]{2})?(;q=0(\.\d+)?|;q=1(\.0)?)?)*$"


@app.get("/headers")
def get_headers(
    user_agent: str | None = Header(default=None, alias="User-Agent"),
    accept_language: str | None = Header(default=None, alias="Accept-Language"),
):
    if not user_agent:
        raise HTTPException(status_code=400, detail="User-Agent header is required")

    if not accept_language:
        raise HTTPException(status_code=400, detail="Accept-Language header is required")

    if not re.match(ACCEPT_LANGUAGE_PATTERN, accept_language):
        raise HTTPException(status_code=400, detail="Invalid Accept-Language format")

    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language,
    }
