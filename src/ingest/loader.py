from pathlib import Path

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist", ".tox"}


def list_python_files(repo_path):
    repo = Path(repo_path)
    files = []
    for p in repo.rglob("*.py"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        files.append(p)
    return sorted(files)


if __name__ == "__main__":
    import sys

    repo = sys.argv[1]
    files = list_python_files(repo)
    total_lines = 0
    for f in files:
        total_lines += len(f.read_text(encoding="utf-8", errors="ignore").splitlines())
    print("python files:", len(files))
    print("total lines:", total_lines)
    for f in files[:5]:
        print(" ", f.relative_to(repo))