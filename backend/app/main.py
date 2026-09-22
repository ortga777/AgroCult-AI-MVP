from fastapi import FastAPI

app = FastAPI(title="AgroCult AI", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok", "service": "agrocult-ai"}
