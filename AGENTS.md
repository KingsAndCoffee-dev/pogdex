# Pogdex — Agent & Maintainer Router

Shared rules: read ~/AI-RULES.md and ~/FOLDER-MAP.md first.

Public slang lexicon for **Crema Clip** (`terms/` cards compiled deterministically into `slang.json` and `SHA256SUMS`).

## Where Things Live
- [CONTEXT.md](CONTEXT.md) — Root catalog and release contract.
- [icm/INDEX.md](icm/INDEX.md) · [_shared/plan.md](_shared/plan.md) — Stages and decisions.
- [terms/CONTEXT.md](terms/CONTEXT.md) · [terms/_meta.md](terms/_meta.md) · [terms/_templates/term.md](terms/_templates/term.md) — Term cards, metadata, template.
- [tools/CONTEXT.md](tools/CONTEXT.md) — Stdlib Python tools; detailed walkthrough in [docs/COMMANDS.md](docs/COMMANDS.md).
- [docs/icm-changes.md](docs/icm-changes.md) — ICM migration log.

## Verify & Build
- `python3 tools/split_terms.py` (sync cards from `slang.json`)
- `python3 tools/build_slang.py` / `python3 tools/build_slang.py --check`
- `python3 tools/validate_terms.py` & `python3 tools/validate_slang.py`

## Non-Negotiable Rules
- Never hand-edit `slang.json` or `SHA256SUMS`; edit `terms/` and run `build_slang.py`.
- Human review required ([CONTRIBUTING.md](CONTRIBUTING.md)); original wording only; no blocklists in releases; stdlib only in `tools/`.
