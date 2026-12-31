# blood-migrate — migration inventory and planning for Blood

A zero-dependency Python reference scanner for incremental migration to Blood. It inventories Python, JavaScript, TypeScript, Go and Rust files and suggests review waves using conservative heuristics. This scanner alone is not a converter, semantic analyzer or proof of purity. The separate migrate.py command supports a restricted arithmetic subset.

```sh
python3 scan.py /path/to/your/project > migration-inventory.json
python3 -m unittest discover -v
```

| Wave | Suggested review |
| --- | --- |
| 1 | Candidate for pure-function parity tests |
| 2 | Inspect I/O and effect boundaries |
| 3 | Inspect concurrency, native code or parse errors |

Python uses AST names and ignores documentation strings; other languages use approximate lexical patterns. False positives and false negatives remain possible. Files larger than 256 KB, symlinks, generated and vendor directories are skipped; at most 10,000 recognized files are inventoried. Source isn't rewritten, executed or transmitted by the scanner. Always use real parity tests before porting.

[Source](scan.py) · [Agent skill](skills/blood-migrate/SKILL.md) · [LLM index](llms.txt) · [Security](SECURITY.md)

Independent [Blood Programming Language community](https://github.com/blood-programming-language) project maintained by [@CodesbyFebin](https://github.com/CodesbyFebin).
