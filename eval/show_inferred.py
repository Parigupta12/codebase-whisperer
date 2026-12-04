import json
from pathlib import Path

rows = json.loads(Path("eval/results/e2e_dev_gpt-5-nano.json").read_text(encoding="utf-8"))
for r in rows:
    for claim, label in zip(r.get("claims", []), r.get("labels", [])):
        if label != "Verified":
            print(r["id"], label)
            print("  claim:", claim["text"])
            print("  cite :", claim["chunk_id"])
            print("  quote:", repr(claim["quote"]))
            print()