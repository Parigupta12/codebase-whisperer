from src.verify.verifier import verify_claim

REAL = "src/marshmallow/schema.py:815-838"
IDS = {REAL, "src/marshmallow/nofile.py:1-5", "src/marshmallow/schema.py:9000-9100"}


def label(cid, quote):
    return verify_claim({"text": "x", "chunk_id": cid, "quote": quote}, IDS)[0]


assert label(REAL, "return {}") == "Verified"
assert label("[" + REAL + "]", "return {}") == "Verified"
assert label(REAL, "self._do_load(data,many=many,partial=partial,postprocess=False)") == "Verified"
assert label(REAL, "try: ... return {}") == "Verified"
assert label(REAL, "return {} ... try:") == "Inferred"
assert label(REAL, "self._do_load(data, many=many, banana=1)") == "Inferred"
assert label(REAL, "this line is made up") == "Inferred"
assert label(REAL, "x") == "Inferred"
assert label("src/marshmallow/fields.py:1-5", "return {}") == "Unknown"
assert label("src/marshmallow/nofile.py:1-5", "x") == "Unknown"
assert label("src/marshmallow/schema.py:9000-9100", "x") == "Unknown"
print("all verifier tests passed")