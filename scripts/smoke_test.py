import json
import os
from urllib.request import Request, urlopen

BASE = os.environ.get("BASE", "http://localhost:8000")


def ask(question):
    req = Request(
        f"{BASE}/ask",
        data=json.dumps({"question": question}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(req, timeout=120) as r:
        return json.loads(r.read())


with urlopen(f"{BASE}/health", timeout=120) as r:
    print("health:", json.loads(r.read()))

checks = [
    ("How does Schema.validate work?", True),
    ("How do I turn an object into a JSON string?", True),
    ("What does the Schema.to_sql method do?", False),
]

failed = 0
for question, answerable in checks:
    res = ask(question)
    labels = [c["label"] for c in res["claims"]]
    if answerable:
        ok = "Verified" in labels and not res["unknown"]
    else:
        ok = res["unknown"]
    failed += not ok
    print("PASS" if ok else "FAIL", "|", question, "|", labels, "| unknown =", res["unknown"])
    if not ok:
        for c in res["claims"]:
            print("    ", c["label"], c["chunk_id"], "|", c["reason"])

print("\nALL PASSED" if not failed else f"\n{failed} CHECK(S) FAILED")