import sys
from pathlib import Path

from src.answer.answer import answer_question

REPO = "data/marshmallow"


def norm(s):
    return " ".join(s.split())


def parse_id(chunk_id):
    path, _, rng = chunk_id.rpartition(":")
    start, _, end = rng.partition("-")
    return path, int(start), int(end)


def verify_claim(claim, retrieved_ids, repo=REPO):
    cid = claim["chunk_id"].strip().strip("[]").strip()
    if cid not in retrieved_ids:
        return "Unknown", "chunk was not retrieved"
    try:
        path, start, end = parse_id(cid)
    except ValueError:
        return "Unknown", "bad chunk id"
    f = Path(repo) / path
    if not f.is_file():
        return "Unknown", "file does not exist"
    lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
    if not (1 <= start <= end <= len(lines)):
        return "Unknown", "line range is invalid"
    cited = norm("\n".join(lines[start - 1:end]))
    quote = norm(claim["quote"])
    if quote and quote in cited:
        return "Verified", "quote found in cited lines"
    return "Inferred", "citation is real but the quote was not found in it"


def verify_answer(data, retrieved_ids, repo=REPO):
    return [verify_claim(c, retrieved_ids, repo) for c in data["claims"]]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:])
    data, results, usage = answer_question(question)
    retrieved_ids = {c["id"] for _, c in results}
    print("QUESTION:", question)
    if data["unknown"] or not data["claims"]:
        print("UNKNOWN: the retrieved code does not answer this.")
    for claim, (label, why) in zip(data["claims"], verify_answer(data, retrieved_ids)):
        print(f"[{label}] {claim['text']}")
        print(f"    {claim['chunk_id']}  ({why})")