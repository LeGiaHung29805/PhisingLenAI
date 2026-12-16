from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="PhisingLenAI", version="0.1.0")


class Status(BaseModel):
    status: str


@app.get("/api/v1/phishing/health")
def health() -> Status:
    return Status(status="ok")
