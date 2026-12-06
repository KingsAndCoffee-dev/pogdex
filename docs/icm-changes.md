# ICM Architecture Restructuring Changes

Summary of the restructuring of Pogdex into **ICM (Interpretable Context Methodology)** architecture on branch `icm-pogdex`, preserving the byte-exact `slang.json` / `slang.schema.json` / `SHA256SUMS` contract with Crema Clip (`worker/app/pogdex_update.py`).

## Files Added

| File | Purpose |
| --- | --- |
| `AGENTS.md` | Thin root router describing the repo, directory layout, maintainer commands (seed, add/edit, build, validate), and non-negotiable rules. |
| `CONTEXT.md` | Root ICM catalog structured by Inputs / Process / Outputs / Check and documenting the Crema Clip updater contract. |
| `terms/CONTEXT.md` | Record-library catalog specifying the `terms/<category>/<slug>.md` layout and the lossless card-to-JSON field mapping. |
| `terms/_templates/term.md` | Copy-ready canonical Markdown card template for adding new terms. |
| `terms/_meta.md` | Top-level lexicon metadata (`version`, `updated`, `license`) seeded from `slang.json`, plus empty `keep_out_slugs` and `keep_out_terms` blocklists wired into `tools/validate_terms.py`. |
| `tools/CONTEXT.md` | ICM catalog for the deterministic Python stdlib script layer. |
| `tools/term_card.py` | Shared stdlib-only codec: YAML frontmatter + Markdown body parser/serializer, `_meta.md` parser/formatter, card discovery, canonical key-order serializer, and `SHA256SUMS` helper. |
| `tools/split_terms.py` | Deterministic, idempotent splitter: reads `slang.json`, writes all 203 term cards under `terms/<category>/<slug>.md` with 1-based 4-digit `order` indices, seeds/updates `terms/_meta.md` (preserving keep-out lists), and verifies lossless round-trip per card. |
| `tools/build_slang.py` | Deterministic compiler: reads `terms/_meta.md` and all term cards sorted by `(order, id)`, serializes `slang.json` with `json.dumps(..., indent=2, ensure_ascii=False)` and **no trailing newline**, and rewrites `SHA256SUMS`. Includes `--check` to rebuild in memory and assert SHA-256 identity against `SHA256SUMS` without modifying files. |
| `tools/validate_terms.py` | Monday weekly-refresh validation gate running three checks (**SCHEMA**, **SOURCE**, **KEEP-OUT**), failing loudly with offending card paths. |
| `docs/icm-changes.md` | This change record. |

## Files Modified

| File | Change |
| --- | --- |
| `tools/validate_slang.py` | Refactored internal validation into reusable `validate_term()` and `validate_lexicon()` functions (plus shared regex/enum constants) so `tools/validate_terms.py` reuses the exact same dependency-free schema validator. Standalone CLI behavior (`python3 tools/validate_slang.py`) is unchanged. |

## Files Preserved Unchanged

- `slang.json`, `slang.schema.json`, `SHA256SUMS`
- `README.md`, `LICENSE`, `LICENSE-DATA`, `CHANGELOG.md`, `CONTRIBUTING.md`
- `.github/workflows/validate.yml`

Note: The 203 individual term cards under `terms/<category>/<slug>.md` were intentionally **not** hand-written; they are generated deterministically by running `python3 tools/split_terms.py`.

## Record Card Format

Each card lives at `terms/<category>/<slug>.md` (where `<category>` is one of `gaming_stream`, `gen_z_alpha`, `coffee_chill`, `reaction_hype` and `<slug>` is the suffix after `slang.<category>.`):

- **YAML frontmatter:** `order` (4-digit zero-padded string, e.g. `"0001"`), `id`, `term` (JSON-quoted), `category`, `tone`, `safety_tier`, `freshness`, `flags` (`[]` or YAML bullet list preserving order), `added`, `updated`, `entry_version`, `verification`.
- **Markdown body:** optional `# <term>` H1 followed by four required `##` sections:
  - `## Meaning` — verbatim original definition text.
  - `## Example Caption` — verbatim example caption (empty section compiles to `""`, preserving terms like `looksmaxxing`, `sigma`, and `based`).
  - `## Platform Notes` — six bullet lines in canonical order (`youtube`, `tiktok`, `instagram`, `twitch`, `kick`, `x`), JSON-quoted (`""` when empty) to preserve colons, quotes, and punctuation losslessly.
  - `## Sources` — `_None._` when empty, or `- [label](url)` lines (escaping `]` in labels if needed, preserving parentheses and query parameters in URLs).

## Judgment Calls

1. **Shared stdlib codec (`tools/term_card.py`):** Centralizing the frontmatter/section parser, canonical key ordering, and JSON/SHA256SUMS serialization avoids drift between `split_terms.py`, `build_slang.py`, and `validate_terms.py` while keeping zero third-party dependencies.
2. **JSON-quoted strings for arbitrary text fields:** Because JSON strings are a strict subset of YAML 1.2 and Python's `json.loads()` is in the standard library, quoting `term`, `license`, and `platform_notes` values guarantees lossless round-tripping for strings containing colons, apostrophes, commas, parentheses, and UTF-8 em dashes (`—`). Human edits using unquoted scalars are still accepted by the parser.
3. **1-based zero-padded `order` strings (`"0001"`..`"0203"`):** Quoted strings prevent YAML 1.1 octal misinterpretation of leading zeros, preserve the exact `slang.json` array order independent of filesystem globbing, and let `build_slang.py` / `validate_terms.py` reject duplicate order indices loudly.
4. **SOURCE gate covers both `verified` and `adjusted`:** All 10 `verified` terms and the 1 `adjusted` term (`slang.reaction_hype.lfg`) in `slang.json` already have `>= 1` `http(s)` source, while `unverified` terms may have zero or more source hints (e.g. `slang.gen_z_alpha.l_rizz`). Requiring `>= 1` `http(s)` source for both `verified` and `adjusted` matches the dataset and prevents unsourced verification upgrades.
5. **Keep-out list preserved across `split_terms.py` runs:** `terms/_meta.md` carries `keep_out_slugs: []` and `keep_out_terms: []` by default, and `split_terms.py` preserves existing keep-out entries if re-run so idempotent re-splits never wipe maintainer configuration.
6. **Added `tools/CONTEXT.md`:** Added a concise ICM catalog for `tools/` alongside root `CONTEXT.md` and `terms/CONTEXT.md` so every meaningful folder has an Inputs / Process / Outputs / Check catalog.
7. **Binary LF writes:** All writers (`split_terms.py`, `build_slang.py`) write UTF-8 via `write_bytes(...)` with LF endings, ensuring `slang.json` ends with `}` and no trailing newline on every OS.

## Human Verification Commands

> **Note:** Shell execution was disabled during this write pass, so these commands were **not** executed by the agent and must be run locally to generate the 203 term cards and verify byte-exact compilation.

Run from the repository root (`/Users/stephenkimball/Developer/pogdex`):

```bash
python3 tools/split_terms.py
python3 tools/build_slang.py --check
python3 tools/validate_terms.py
```

Optional additional checks:

```bash
# Confirm compiled slang.json still passes the standalone schema validator
python3 tools/validate_slang.py

# Confirm split_terms.py is idempotent (no git diff on second run)
python3 tools/split_terms.py

# Confirm build_slang.py reproduces the exact expected SHA256:
# d67422d8b649fb69faf804e2b07ee4baba3c7bda7fed976d9f4755945faa0d7c  slang.json
# 39149d17000ca72855622633a60c76fb8ce56c62acd806b7029043d07ea5830a  slang.schema.json
python3 tools/build_slang.py
shasum -a 256 -c SHA256SUMS
```
