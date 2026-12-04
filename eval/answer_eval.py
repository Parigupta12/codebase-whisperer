import json
import sys
from pathlib import Path

from src.answer.answer import MODEL, answer_question
from src.verify.verifier import verify_answer

qs = json.loads(Path("eval/questions.json").read_text(encoding="utf-8"))
chunks = json.loads(Path("data/chunks.json").read_text(encoding="utf-8"))
by_id = {c["id"]: c for c in chunks}

split = sys.argv[1] if len(sys.argv) > 1 else "dev"
items = [q for q in qs if q["split"] == split]
print(f"model = {MODEL}, split = {split}, questions = {len(items)}\n")


def clean(cid):
    return cid.strip().strip("[]").strip()


def cites_gold(claims, gold):
    for cl in claims:
        c = by_id.get(clean(cl["chunk_id"]))
        if c and any(c["path"] == g["path"] and c["name"] == g["name"] for g in gold):
            return True
    return False


rows = []
for q in items:
    try:
        data, results, usage = answer_question(q["question"])
    except Exception as e:
        print(q["id"], "ERROR:", e)
        rows.append({"id": q["id"], "answerable": q["answerable"], "error": str(e)})
        continue
    ids = {c["id"] for _, c in results}
    labels = [l for l, _ in verify_answer(data, ids)]
    abstained = bool(data["unknown"] or not data["claims"])
    row = {
        "id": q["id"],
        "answerable": q["answerable"],
        "abstained": abstained,
        "labels": labels,
        "gold_cited": cites_gold(data["claims"], q["gold"]) if q["answerable"] else None,
        "tokens": usage.input_tokens + usage.output_tokens,
        "claims": data["claims"],
    }
    rows.append(row)
    print(q["id"], "abstained" if abstained else "answered", labels)

ok = [r for r in rows if "error" not in r]
ans = [r for r in ok if r["answerable"]]
una = [r for r in ok if not r["answerable"]]
all_labels = [l for r in ok for l in r["labels"]]


def pct(a, b):
    return f"{a}/{b} = {a / b:.2f}" if b else "n/a"


print("\n=== SUMMARY ===")
print("errors:", len(rows) - len(ok))
print("answerable answered :", pct(sum(not r["abstained"] for r in ans), len(ans)))
print("gold chunk cited    :", pct(sum(bool(r["gold_cited"]) for r in ans), len(ans)))
print("citation validity   :", pct(all_labels.count("Verified"), len(all_labels)))
print("unanswerable refused:", pct(sum(r["abstained"] for r in una), len(una)))
print("total tokens        :", sum(r["tokens"] for r in ok))

Path("eval/results").mkdir(parents=True, exist_ok=True)
Path(f"eval/results/e2e_{split}_{MODEL}.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")