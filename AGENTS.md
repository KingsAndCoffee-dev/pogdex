# Pogdex — Agent & Maintainer Router

Shared rules for every AI: read /Users/stephenkimball/AI-RULES.md and /Users/stephenkimball/FOLDER-MAP.md first.

Pogdex is the public slang lexicon for the **Crema Clip** app. The authoritative release artifacts are `slang.json`, `slang.schema.json`, and `SHA256SUMS`. The lexicon is maintained in ICM (Interpretable Context Methodology) layout as one Markdown record card per term under `terms/`, compiled deterministically into `slang.json` and `SHA256SUMS`.

## Where Things Live

- [CONTEXT.md](CONTEXT.md) — Root catalog (Inputs / Process / Outputs / Check) and release contract.
- [terms/CONTEXT.md](terms/CONTEXT.md) — Record-library catalog and lossless card format spec.
- [terms/_meta.md](terms/_meta.md) — Top-level lexicon header (`version`, `updated`, `license`) and keep-out blocklists.
- [terms/_templates/term.md](terms/_templates/term.md) — Canonical template for new term cards.
- [tools/CONTEXT.md](tools/CONTEXT.md) — Deterministic Python stdlib scripts (no third-party packages).
- `slang.json`, `slang.schema.json`, `SHA256SUMS` — Compiled release artifacts fetched and verified by Crema Clip's updater (`worker/app/pogdex_update.py`).
- [docs/icm-changes.md](docs/icm-changes.md) — ICM architecture migration log and verification commands.

## Standard Commands

All scripts use Python 3 standard library only and run from the repository root:

### 1. Seed or re-sync term cards from `slang.json` (idempotent)

```bash
python3 tools/split_terms.py
```

### 2. Add or edit a term

1. Copy [terms/_templates/term.md](terms/_templates/term.md) to `terms/<category>/<slug>.md` (or edit an existing card).
   - Valid `<category>` folders: `gaming_stream`, `gen_z_alpha`, `coffee_chill`, `reaction_hype`.
   - `<slug>` must match the suffix after `slang.<category>.` in `id`.
   - Pick the next unused 4-digit zero-padded `order` for new cards.
2. If preparing a release, update `version` / `updated` in [terms/_meta.md](terms/_meta.md) and document changes in [CHANGELOG.md](CHANGELOG.md).
3. Rebuild and validate (steps 3 and 4 below).

### 3. Rebuild `slang.json` and `SHA256SUMS`

```bash
# Write slang.json and SHA256SUMS from terms/ cards
python3 tools/build_slang.py

# Verify cards deterministically match on-disk SHA256SUMS without writing
python3 tools/build_slang.py --check
```

### 4. Validate (Monday weekly-refresh gate + compiled JSON check)

```bash
# Run SCHEMA, SOURCE, and KEEP-OUT checks on all term cards
python3 tools/validate_terms.py

# Validate compiled slang.json directly against slang.schema.json
python3 tools/validate_slang.py
```

## Non-Negotiable Rules

- **Byte-exact contract:** Never hand-edit `slang.json` or `SHA256SUMS` directly once cards exist; always edit cards under `terms/` and run `python3 tools/build_slang.py`.
- **Human review required:** No auto-merge. Every PR requires maintainer review (see [CONTRIBUTING.md](CONTRIBUTING.md)).
- **Original wording only:** Never copy definitions from dictionaries or slang sites.
- **No public blocklist in releases:** Keep prohibited terms out of `terms/` and `slang.json`.
- **Stdlib only:** Do not add third-party Python dependencies to `tools/`.
