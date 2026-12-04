import ast
import json
import sys
from collections import Counter
from pathlib import Path

from src.ingest.loader import list_python_files

FUNC_TYPES = (ast.FunctionDef, ast.AsyncFunctionDef)


def _start(node):
    # include decorator lines such as @property
    return min([node.lineno] + [d.lineno for d in node.decorator_list])


def chunk_file(repo, path):
    repo = Path(repo)
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    rel = path.relative_to(repo).as_posix()
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []

    chunks = []

    def add(kind, name, start, end):
        body = "\n".join(lines[start - 1:end])
        if not body.strip():
            return
        chunks.append({
            "id": f"{rel}:{start}-{end}",
            "path": rel,
            "start_line": start,
            "end_line": end,
            "kind": kind,
            "name": name,
            "text": body,
        })

    for node in tree.body:
        if isinstance(node, FUNC_TYPES):
            add("function", node.name, _start(node), node.end_lineno)
        elif isinstance(node, ast.ClassDef):
            methods = [n for n in node.body if isinstance(n, FUNC_TYPES)]
            if methods:
                add("class", node.name, _start(node), _start(methods[0]) - 1)
                for m in methods:
                    add("method", f"{node.name}.{m.name}", _start(m), m.end_lineno)
            else:
                add("class", node.name, _start(node), node.end_lineno)

    if not chunks and lines:
        add("module", rel, 1, len(lines))
    return chunks


def chunk_repo(repo):
    all_chunks = []
    for f in list_python_files(repo):
        all_chunks.extend(chunk_file(repo, f))
    return all_chunks


if __name__ == "__main__":
    repo = sys.argv[1]
    chunks = chunk_repo(repo)
    Path("data").mkdir(exist_ok=True)
    Path("data/chunks.json").write_text(json.dumps(chunks, indent=1), encoding="utf-8")
    print("chunks:", len(chunks))
    print("by kind:", dict(Counter(c["kind"] for c in chunks)))
    biggest = max(chunks, key=lambda c: c["end_line"] - c["start_line"])
    print("biggest:", biggest["id"], biggest["end_line"] - biggest["start_line"] + 1, "lines")
    for c in chunks[:3]:
        print(" ", c["id"], c["kind"], c["name"])