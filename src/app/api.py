from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.answer.answer import answer_question
from src.verify.verifier import REPO, parse_id, verify_answer

app = FastAPI(title="Codebase Whisperer")

# allow the React dev server to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str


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
    data, results, usage = answer_question(req.question)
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