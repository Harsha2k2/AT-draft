"""FastAPI backend (MVP).

Endpoints:
- POST /analyze { lang?, code } -> runs generator + runner and returns results
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from .utils.language_detector import detect_language
from .generators.python_generator import generate_tests_from_code
from .runners.python_runner import run_code_and_tests

app = FastAPI(title="auto-test-multilang (MVP)")

# allow calls from local VS Code extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://127.0.0.1"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    lang: str | None = None
    code: str


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/analyze")
async def analyze(req: AnalyzeRequest):
    lang = (req.lang or detect_language(code=req.code)).lower()

    if lang != "python":
        raise HTTPException(status_code=501, detail="Only 'python' is supported in the MVP")

    test_code, tests_generated = generate_tests_from_code(req.code)
    results = run_code_and_tests(req.code, test_code)

    results.update({"language": "python", "tests_generated": tests_generated})
    return results


# for local development you can run:
# uvicorn backend.server:app --reload --host 127.0.0.1 --port 8000
