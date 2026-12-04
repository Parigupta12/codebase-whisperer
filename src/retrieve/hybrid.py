import re
import sys

from rank_bm25 import BM25Okapi

from src.retrieve.dense import search as dense_search, _chunks

STOP = {
    "a", "an", "the", "is", "are", "was", "were", "be", "do", "does", "did",
    "what", "how", "where", "which", "who", "why", "when", "of", "in", "on",
    "to", "for", "from", "by", "with", "and", "or", "it", "its", "this",
    "that", "can", "i", "my", "me", "we", "you", "your", "as", "at", "if",
    "not", "self",
}


def tokenize(text):
    # split camelCase so "ValidationError" becomes "validation error"
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    tokens = [t.lower() for t in re.findall(r"[A-Za-z0-9]+", text)]
    return [t for t in tokens if t not in STOP]


_bm25 = BM25Okapi([tokenize(f"{c['path']} {c['name']} {c['text']}") for c in _chunks])


def bm25_search(query, k=50):
    scores = _bm25.get_scores(tokenize(query))
    top = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
    return [_chunks[i] for i in top]


def path_weight(path):
    # tests, docs and examples stay searchable but count half
    if path.startswith(("tests/", "docs/", "examples/", "performance/")):
        return 0.5
    return 1.0


def hybrid_search(query, k=5, pool=50, rrf_k=60):
    dense = [c for _, c in dense_search(query, pool)]
    sparse = bm25_search(query, pool)
    fused = {}
    for ranking in (dense, sparse):
        for rank, c in enumerate(ranking, 1):
            fused.setdefault(c["id"], [0.0, c])[0] += 1 / (rrf_k + rank)
    best = sorted(fused.values(), key=lambda x: -x[0] * path_weight(x[1]["path"]))
    return [(s * path_weight(c["path"]), c) for s, c in best[:k]]


if __name__ == "__main__":
    for score, c in hybrid_search(" ".join(sys.argv[1:])):
        print(f"{score:.4f}  {c['id']}  {c['kind']} {c['name']}")