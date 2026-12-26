# Pogdex — Standard Commands

All scripts use Python 3 standard library only and run from the repository root:

## 1. Seed or re-sync term cards from `slang.json` (idempotent)
```bash
python3 tools/split_terms.py
```

## 2. Add or edit a term
1. Copy [../terms/_templates/term.md](../terms/_templates/term.md) to `terms/<category>/<slug>.md` (or edit an existing card).
   - Valid `<category>` folders: `gaming_stream`, `gen_z_alpha`, `coffee_chill`, `reaction_hype`.
   - `<slug>` must match the suffix after `slang.<category>.` in `id`.
   - Pick the next unused 4-digit zero-padded `order` for new cards.
2. If preparing a release, update `version` / `updated` in [../terms/_meta.md](../terms/_meta.md) and document changes in [../CHANGELOG.md](../CHANGELOG.md).
3. Rebuild and validate (steps 3 and 4 below).

## 3. Rebuild `slang.json` and `SHA256SUMS`
```bash
python3 tools/build_slang.py         # Write slang.json and SHA256SUMS from terms/ cards
python3 tools/build_slang.py --check # Verify cards match on-disk SHA256SUMS without writing
```

## 4. Validate (Monday weekly-refresh gate + compiled JSON check)
```bash
python3 tools/validate_terms.py      # SCHEMA, SOURCE, and KEEP-OUT checks on all term cards
python3 tools/validate_slang.py      # Validate compiled slang.json against slang.schema.json
```
