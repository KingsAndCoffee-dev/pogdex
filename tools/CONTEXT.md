# Tools — Deterministic Steps Catalog

Deterministic Python 3 standard-library scripts that split, compile, and validate the Pogdex lexicon.
Zero third-party dependencies.

## Inputs

- [../slang.json](../slang.json) and [../slang.schema.json](../slang.schema.json)
- [../SHA256SUMS](../SHA256SUMS)
- Record cards under [../terms/CONTEXT.md](../terms/CONTEXT.md) and [../terms/_meta.md](../terms/_meta.md)

## Process

| Script | Role | Command |
| --- | --- | --- |
| [split_terms.py](split_terms.py) | Deterministically split `slang.json` into `terms/<category>/<slug>.md` cards and seed `terms/_meta.md` (idempotent; verifies lossless round-trip per card). | `python3 tools/split_terms.py` |
| [build_slang.py](build_slang.py) | Compile `terms/` cards + `terms/_meta.md` into `slang.json` (exact key order, `indent=2`, `ensure_ascii=False`, no trailing newline) and rewrite `SHA256SUMS`. Use `--check` to assert byte-identity in memory without writing. | `python3 tools/build_slang.py` / `python3 tools/build_slang.py --check` |
| [validate_terms.py](validate_terms.py) | Monday weekly-refresh gate on `terms/` cards: **SCHEMA** (reuses `validate_slang.py`), **SOURCE** (`verification`/`sources` consistency), and **KEEP-OUT** (strict schema enums + `terms/_meta.md` blocklist). | `python3 tools/validate_terms.py` |
| [validate_slang.py](validate_slang.py) | Dependency-free JSON Schema validator for compiled `slang.json` (run by CI and imported by `validate_terms.py`). | `python3 tools/validate_slang.py` |
| [term_card.py](term_card.py) | Shared stdlib Markdown card codec, `_meta.md` parser/formatter, card discovery, and canonical JSON/SHA256SUMS serializers. | Imported by the scripts above |

## Outputs

- `split_terms.py` -> `terms/<category>/<slug>.md` + `terms/_meta.md`
- `build_slang.py` -> `slang.json` + `SHA256SUMS`
- `validate_terms.py` / `validate_slang.py` -> exit code `0` on pass
- `1` with offending paths on `stderr` on failure

## Check

```bash
python3 tools/split_terms.py
python3 tools/build_slang.py --check
python3 tools/validate_terms.py
python3 tools/validate_slang.py
```
