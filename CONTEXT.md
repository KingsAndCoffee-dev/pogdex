# Pogdex — Root Context Catalog

Pogdex publishes a versioned
CC-BY-4.0 creator and streamer slang lexicon consumed by the Crema Clip on-device title/caption pipeline.

## Inputs

- **Term cards:** `terms/<category>/<slug>.md`
- one Markdown record card per lexicon term across the four allowed categories (`gaming_stream`, `gen_z_alpha`, `coffee_chill`
- `reaction_hype`).
- See [terms/CONTEXT.md](terms/CONTEXT.md).
- **Lexicon metadata & keep-out config:** [terms/_meta.md](terms/_meta.md)
- authoritative top-level `version`, `updated`, `license`, plus optional `keep_out_slugs` / `keep_out_terms` gates.
- **Schema contract:** [slang.schema.json](slang.schema.json) — JSON Schema (draft 2020-12) governing `slang.json`.
- **Editorial policy:** [CONTRIBUTING.md](CONTRIBUTING.md) and [README.md](README.md).

## Process

All transformations are deterministic Python 3 stdlib scripts in [tools/CONTEXT.md](tools/CONTEXT.md):

1. **Seed cards (bootstrap / sync):** `python3 tools/split_terms.py` reads `slang.json`
- writes one lossless Markdown card per term under `terms/<category>/<slug>.md` (preserving exact array order via a
- 4-digit zero-padded `order` index)
- and seeds `terms/_meta.md`.
2. **Author / review:** Maintainers add or edit cards under `terms/` using [terms/_templates/term.md](terms/_templates/term.md).
3. **Validate (Monday weekly-refresh gate):** `python3 tools/validate_terms.py` enforces **SCHEMA**, **SOURCE**
- and **KEEP-OUT** checks on every card before compilation.
4. **Compile & checksum:** `python3 tools/build_slang.py` reads `terms/_meta.md` and all term cards sorted by `order`
- serializes `slang.json` (`json.dumps(..., indent=2, ensure_ascii=False)`, UTF-8, LF, **no trailing newline**)
- and rewrites `SHA256SUMS` for both `slang.json` and `slang.schema.json`.

## Outputs

- [slang.json](slang.json)
- Compiled public slang lexicon (exact key order: `version`, `updated`, `license`, `terms`;
- exact term and `platform_notes` key order;
- no trailing newline).
- [SHA256SUMS](SHA256SUMS) — Authoritative SHA-256 digests for `slang.json` and `slang.schema.json` (two-space `sha256sum` format).
- [CHANGELOG.md](CHANGELOG.md) — Human-maintained release notes for tagged versions.

### Crema Clip Updater Contract

The downstream updater (`worker/app/pogdex_update.py` in Crema Clip) fetches `slang.json` and `slang.schema.json`
verifies **both** files against `SHA256SUMS`, and validates `slang.json` against `slang.schema.json`.
Any drift in serialization, key ordering, trailing newline, or checksums breaks downstream verification.

## Check

Run all three gates before opening or merging a PR:

```bash
python3 tools/validate_terms.py      # SCHEMA, SOURCE, KEEP-OUT gate on terms/
python3 tools/build_slang.py --check # In-memory rebuild matches on-disk SHA256SUMS
python3 tools/validate_slang.py      # Compiled slang.json passes slang.schema.json
```

## Subfolder Catalogs

- [terms/CONTEXT.md](terms/CONTEXT.md) — Record library layout and lossless card format.
- [tools/CONTEXT.md](tools/CONTEXT.md) — Deterministic script inventory and contracts.
- [docs/icm-changes.md](docs/icm-changes.md) — ICM architecture change record.
