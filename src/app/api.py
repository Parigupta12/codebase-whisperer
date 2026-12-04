import logging
import os
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.answer.answer import answer_question
from src.verify.verifier import REPO, parse_id, verify_answer

app = FastAPI(title="Codebase Whisperer")

# allow the React dev server to call this API during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "300"))
_usage = {"day": "", "count": 0}


def count_request():
    today = time.strftime("%Y-%m-%d")
    if _usage["day"] != today:
        _usage["day"] = today
        _usage["count"] = 0
    _usage["count"] += 1
    if _usage["count"] > DAILY_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Daily demo limit reached. Please try again tomorrow.",
        )


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=300)


def clean_id(cid):
    return cid.strip().strip("[]").strip()


def read_code(cid):
    path, start, end = parse_id(cid)
    lines = (Path(REPO) / path).read_text(encoding="utf-8", errors="ignore").splitlines()
    return "\n".join(lines[start - 1:end])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(req: AskRequest):
    count_request()
    try:
        data, results, usage = answer_question(req.question)
    except Exception:
        logging.exception("answer_question failed")
        raise HTTPException(
            status_code=503,
            detail="The language model is unavailable right now (the demo's API credits may have run out).",
        )
    retrieved_ids = {c["id"] for _, c in results}
    labels = verify_answer(data, retrieved_ids)

    claims = []
    for claim, (label, why) in zip(data["claims"], labels):
        cid = clean_id(claim["chunk_id"])
        claims.append({
            "text": claim["text"],
            "label": label,
            "reason": why,
            "chunk_id": cid,
            "quote": claim["quote"],
            "code": read_code(cid) if label != "Unknown" else None,
        })

    return {
        "question": req.question,
        "unknown": bool(data["unknown"] or not data["claims"]),
        "claims": claims,
        "retrieved": [
            {"id": c["id"], "kind": c["kind"], "name": c["name"], "score": round(s, 4)}
            for s, c in results
        ],
        "tokens": {"input": usage.input_tokens, "output": usage.output_tokens},
    }


# Serve the built React app at "/". This block must stay LAST, after the API routes.
DIST = Path("frontend/dist")
if DIST.is_dir():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="web")