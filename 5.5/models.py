import re

from fastapi import Header, HTTPException
from pydantic import BaseModel, field_validator

ACCEPT_LANGUAGE_PATTERN = r"^[a-zA-Z]{2}(-[a-zA-Z]{2})?(,[a-zA-Z]{2}(-[a-zA-Z]{2})?(;q=0(\.\d+)?|;q=1(\.0)?)?)*$"


class CommonHeaders(BaseModel):
    user_agent: str
    accept_language: str

    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, value: str) -> str:
        if not re.match(ACCEPT_LANGUAGE_PATTERN, value):
            raise ValueError("Invalid Accept-Language format")
        return value


def get_common_headers(
    user_agent: str | None = Header(default=None, alias="User-Agent"),
    accept_language: str | None = Header(default=None, alias="Accept-Language"),
) -> CommonHeaders:
    if not user_agent:
        raise HTTPException(status_code=400, detail="User-Agent header is required")

    if not accept_language:
        raise HTTPException(status_code=400, detail="Accept-Language header is required")

    try:
        return CommonHeaders(user_agent=user_agent, accept_language=accept_language)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid Accept-Language format")
