from fastapi import FastAPI

app = FastAPI(title="Document Manager AI")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}