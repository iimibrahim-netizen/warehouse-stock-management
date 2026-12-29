from fastapi import FastAPI

app = FastAPI(title="Warehouse Stock Management API")

@app.get("/health")
def health():
    return {"status": "ok"}
