import json
from pathlib import Path


def load_questions():
    qs = []
    for f in sorted(Path("eval").glob("questions*.json")):
        qs.extend(json.loads(f.read_text(encoding="utf-8")))
    return qs