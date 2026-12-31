# blood-migrate — Workspace assessment and restricted Python-to-Blood arithmetic migration

**Workspace assessment and restricted Python-to-Blood arithmetic migration.** Independent community project maintained by [@CodesbyFebin](https://github.com/CodesbyFebin). Part of the [Blood Programming Language organization](https://github.com/blood-programming-language), not an official upstream project.

Status: experimental community project; Blood compiler 0.0.28. This v0.2.1 change is a review candidate until merged and CI passes.

## Verify

```sh
python3 -m unittest discover -v
```

## Migrate a workspace

```sh
python3 scan.py /path/to/workspace
python3 migrate.py /path/to/workspace /new/output-directory --compiler blood
```

The generator does not execute the input module. It emits separate packages and deterministic generated test vectors, checks/tests/lints each generated package with the real compiler, and produces a migration report. Review skipped files and independently compare real application behavior before replacing anything.

## When to use

| Question | Answer |
|---|---|
| What does this project do? | Workspace assessment and restricted Python-to-Blood arithmetic migration. |
| Where is the implementation? | [migrate.py](migrate.py). |
| Is this production-ready? | No. Scans multiple languages. Converts only typed, pure integer arithmetic functions with signed 16-bit inputs; no whole-app conversion. |

## Reference

- [Extended usage guide](GUIDE.md)
- [Agent instructions](skills/blood-migrate/SKILL.md)
- [Machine-readable index](llms.txt)
- [Security policy](SECURITY.md)
- [Upstream Blood](https://github.com/anomalyco/blood)
- [Support the maintainer](https://github.com/sponsors/CodesbyFebin)

MIT license; upstream vendored components keep their original notices.

## Related projects

- [Blood Programming Language community](https://github.com/blood-programming-language)
- [Documentation](https://blood-programming-language.github.io/libraries-blood-migrate.html)
- [blood-mcp](https://github.com/blood-programming-language/blood-mcp)
- [blood-sandbox](https://github.com/blood-programming-language/blood-sandbox)

## Blood toolchain

Manifest: [package.blood](package.blood). Check with Blood 0.0.28: `blood check && blood test && blood lint`. The pinned shared CI also checks the build.
[example.blood](example.blood) is a small Blood-domain example, not a native rewrite of the host-language tool.
