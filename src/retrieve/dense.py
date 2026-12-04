import json
import sys
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from src.index.embed import embed_texts

load_dotenv()
_client = OpenAI(timeout=30.0, max_retries=4)
_chunks = json.loads(Path("data/chunks.json").read_text(encoding="utf-8"))
_vecs = np.load("data/embeddings.npy")
_vecs = _vecs / np.linalg.norm(_vecs, axis=1, keepdims=True)


def search(query, k=5):
    q = embed_texts(_client, [query])[0]
    q = q / np.linalg.norm(q)
    sims = _vecs @ q
    top = np.argsort(-sims)[:k]
    return [(float(sims[i]), _chunks[i]) for i in top]


if __name__ == "__main__":
    for score, c in search(" ".join(sys.argv[1:])):
        print(f"{score:.3f}  {c['id']}  {c['kind']} {c['name']}")