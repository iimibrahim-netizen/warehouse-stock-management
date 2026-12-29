from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import movements

app = FastAPI(
    title="Warehouse Stock Management API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {
        "message": "Warehouse Stock Management API"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }