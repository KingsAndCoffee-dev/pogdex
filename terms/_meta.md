---
version: 0.1.0
updated: 2026-12-03
license: "CC-BY-4.0 (data); accompanying repo code should be MIT"
keep_out_slugs: []
keep_out_terms: []
---

# Pogdex Lexicon Metadata

Authoritative top-level header fields for `slang.json` (`version`, `updated`, `license`) plus the local Monday-review keep-out configuration.

## Keep-Out Policy

- `keep_out_slugs`: optional list of banned slugs or full IDs (case-insensitive, e.g. `example_slug` or `slang.category.example_slug`) rejected by `tools/validate_terms.py`.
- `keep_out_terms`: optional list of banned surface term strings (case-insensitive) rejected by `tools/validate_terms.py`.
- Keep both lists empty in the public repository unless a maintainer intentionally configures local review gates. This public repo never publishes a blocklist into `slang.json`.
