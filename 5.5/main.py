from datetime import datetime

from fastapi import Depends, FastAPI, Response

from models import CommonHeaders, get_common_headers

app = FastAPI(title="Task 5.5")


@app.get("/headers")
def headers(common_headers: CommonHeaders = Depends(get_common_headers)):
    return {
        "User-Agent": common_headers.user_agent,
        "Accept-Language": common_headers.accept_language,
    }


@app.get("/info")
def info(response: Response, common_headers: CommonHeaders = Depends(get_common_headers)):
    response.headers["X-Server-Time"] = datetime.now().isoformat(timespec="seconds")

    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": common_headers.user_agent,
            "Accept-Language": common_headers.accept_language,
        },
    }
