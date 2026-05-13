from fastapi import FastAPI

from models import UserCreate

app = FastAPI(title="Task 3.1")


@app.post("/create_user")
def create_user(user: UserCreate):
    return user
