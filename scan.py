#!/usr/bin/env python3
"""Inventory source files for incremental Blood migration. Heuristic, not a transpiler."""
import argparse
import ast
import json
import os
from pathlib import Path
import re

LANGUAGES = {".py":"Python", ".js":"JavaScript", ".mjs":"JavaScript", ".ts":"TypeScript", ".tsx":"TypeScript", ".go":"Go", ".rs":"Rust"}
SKIP = {".git",".hg",".svn","node_modules","vendor","target","dist","build",".venv","venv","__pycache__"}
MAX_FILE = 256_000
MAX_FILES = 10_000
PATTERNS = {
    "network": r"\b(fetch|requests|httpx|urllib|http|reqwest|net|socket|TcpStream)\b",
    "filesystem": r"\b(open|readFile|writeFile|read_to_string|File|fs|os\.ReadFile)\b",
    "concurrency": r"\b(async|await|threading|asyncio|tokio|goroutine|go\s+func|spawn)\b",
    "native": r"\b(unsafe|cgo|ctypes|cffi|extern\s+\"C\"|ffi)\b",
    "database": r"\b(sqlite3|psycopg|redis|sqlx|database/sql|mongo|postgres)\b",
}

def analyze(text, language):
    if language == "Python":
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return {"wave":3,"signals":["parse-error"],"functions":0}
        functions = sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(tree))
        # Strip docstrings/comments/string literals so documentation does not trigger most patterns.
        names = []
        for n in ast.walk(tree):
            if isinstance(n,ast.Name): names.append(n.id)
            elif isinstance(n,ast.Attribute): names.append(n.attr)
            elif isinstance(n,ast.alias): names.append(n.name)
            elif isinstance(n,ast.AsyncFunctionDef): names.append("async")
            elif isinstance(n,ast.Await): names.append("await")
    else:
        # Lightweight lexical approximation; does not parse non-Python syntax.
        clean = re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[`](?:\\.|[^`\\])*[`]', ' ', text, flags=re.S)
        names = [clean]
        functions = len(re.findall(r"\b(?:function|fn|func)\s+[A-Za-z_][A-Za-z_0-9]*",clean))
    joined = " ".join(names)
    signals = [key for key,pattern in PATTERNS.items() if re.search(pattern,joined,re.I)]
    wave = 3 if "native" in signals or "concurrency" in signals else 2 if signals else 1
    return {"wave":wave,"signals":signals,"functions":functions}

def scan(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir(): raise ValueError("root must be a directory")
    files, skipped = [], 0
    for folder, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not (Path(folder)/d).is_symlink())
        for name in sorted(names):
            path = Path(folder)/name
            lang = LANGUAGES.get(path.suffix.lower())
            if not lang: continue
            if len(files) >= MAX_FILES: raise ValueError("file limit reached; scan smaller subdirectories")
            try:
                if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_FILE:
                    skipped += 1
                    continue
                with path.open("rb") as f:
                    data = f.read(MAX_FILE+1)
                if len(data)>MAX_FILE:
                    skipped+=1
                    continue
                text = data.decode("utf-8")
            except (OSError, UnicodeError):
                skipped += 1
                continue
            files.append({"path":path.relative_to(root).as_posix(),"language":lang,"lines":len(text.splitlines()),**analyze(text,lang)})
    files.sort(key=lambda r:(r["wave"],r["path"]))
    return {"schema_version":1,"meaning":{"1":"candidate for pure-function parity tests","2":"review I/O and effect boundaries","3":"review concurrency, native code or parse failures"},"files":files,"skipped":skipped}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root")
    args=p.parse_args()
    print(json.dumps(scan(args.root),indent=2))
if __name__=="__main__":
    main()
