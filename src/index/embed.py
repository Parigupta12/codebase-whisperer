import json
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

MODEL = "text-embedding-3-small"


def embed_texts(client, texts, batch=100):
    vecs = []
    for i in range(0, len(texts), batch):
        resp = client.embeddings.create(model=MODEL, input=texts[i:i + batch])
        vecs.extend(d.embedding for d in resp.data)
    return np.array(vecs, dtype=np.float32)


def chunk_to_text(c):
    # path and name help the search find the right place
    return f"{c['path']} | {c['kind']} {c['name']}\n{c['text']}"[:8000]


if __name__ == "__main__":
    load_dotenv()
    chunks = json.loads(Path("data/chunks.json").read_text(encoding="utf-8"))
    client = OpenAI()
    vecs = embed_texts(client, [chunk_to_text(c) for c in chunks])
    np.save("data/embeddings.npy", vecs)
    print("embedded:", vecs.shape)