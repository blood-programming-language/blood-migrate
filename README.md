# blood-migrate — Workspace assessment and restricted Python-to-Blood arithmetic migration

**Workspace assessment and restricted Python-to-Blood arithmetic migration.** Independent community project maintained by [@CodesbyFebin](https://github.com/CodesbyFebin). Part of the [Blood Programming Language organization](https://github.com/blood-programming-language), not an official upstream project.

Status: experimental local v0.2.0 upgrade candidate. Blood-native code targets compiler 0.0.28. GitHub publication and remote CI are separate gates.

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
