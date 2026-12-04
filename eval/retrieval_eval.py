import json
import sys
from pathlib import Path

from src.retrieve.dense import search as dense_search
from src.retrieve.hybrid import bm25_search, hybrid_search

qs = json.loads(Path("eval/questions.json").read_text(encoding="utf-8"))


def is_gold(chunk, gold):
    return any(chunk["path"] == g["path"] and chunk["name"] == g["name"] for g in gold)


METHODS = {
    "dense": lambda q: [c for _, c in dense_search(q, 10)],
    "bm25": lambda q: bm25_search(q, 10),
    "hybrid": lambda q: [c for _, c in hybrid_search(q, 10)],
}

split = sys.argv[1] if len(sys.argv) > 1 else "dev"
items = [q for q in qs if q["answerable"] and q["split"] == split]
print(f"{len(items)} answerable questions, split = {split}\n")

results = {}
for name, fn in METHODS.items():
    hit5, rr, misses = 0, 0.0, []
    for q in items:
        ranked = fn(q["question"])
        rank = next((i for i, c in enumerate(ranked, 1) if is_gold(c, q["gold"])), None)
        if rank and rank <= 5:
            hit5 += 1
        else:
            misses.append(q["id"])
        if rank:
            rr += 1 / rank
    results[name] = {"hit@5": hit5 / len(items), "mrr@10": rr / len(items), "missed": misses}
    print(f"{name:7s} Hit@5 = {hit5 / len(items):.2f}   MRR@10 = {rr / len(items):.2f}   missed: {misses}")

Path("eval/results").mkdir(parents=True, exist_ok=True)
Path(f"eval/results/retrieval_{split}.json").write_text(json.dumps(results, indent=1), encoding="utf-8")