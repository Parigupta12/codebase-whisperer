import json
from pathlib import Path

qs = json.loads(Path("eval/questions.json").read_text(encoding="utf-8"))
chunks = json.loads(Path("data/chunks.json").read_text(encoding="utf-8"))
have = {(c["path"], c["name"]) for c in chunks}

bad = 0
for q in qs:
    for g in q["gold"]:
        if (g["path"], g["name"]) not in have:
            bad += 1
            print("MISSING:", q["id"], g["path"], g["name"])
print(len(qs), "questions,", bad, "missing gold answers")