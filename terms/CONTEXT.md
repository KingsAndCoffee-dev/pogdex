# Terms — Record Library Catalog

This directory holds the **Record library** for the Pogdex slang lexicon: one human-readable, diff-friendly Markdown card per term, plus top-level metadata and the canonical card template.

## Inputs

- Existing release artifact [../slang.json](../slang.json) when bootstrapping via `python3 tools/split_terms.py`.
- Maintainer edits and PRs based on [_templates/term.md](_templates/term.md) and [_meta.md](_meta.md).
- Allowed enums and field constraints in [../slang.schema.json](../slang.schema.json).

## Process

### Directory & Naming Contract

Every term card lives at:

```text
terms/<category>/<slug>.md
```

- `<category>` MUST be one of exactly:
  - `gaming_stream`
  - `gen_z_alpha`
  - `coffee_chill`
  - `reaction_hype`
- `<slug>` MUST equal the `id` suffix after `slang.<category>.` (lowercase `[a-z0-9_]+`). Example: `slang.gaming_stream.w` lives at `terms/gaming_stream/w.md`.
- Files and directories prefixed with `_` (`_meta.md`, `_templates/`) and `CONTEXT.md` are structural metadata, not term cards.

### Lossless Record Card Format

Every card carries **all 15 `slang.json` term fields** plus a zero-padded 4-digit `order` index (`"0001"`, `"0002"`, ...) that preserves the exact array position in `slang.json` without relying on filesystem glob order.

| Location in Card | Field | Notes |
| --- | --- | --- |
| Frontmatter | `order` | 4-digit zero-padded string (e.g. `"0001"`). Must be unique across all cards. |
| Frontmatter | `id` | `slang.<category>.<slug>` matching folder and filename. |
| Frontmatter | `term` | JSON-quoted string (preserves commas, apostrophes, punctuation). |
| Frontmatter | `category` | One of the 4 schema category enums. |
| Frontmatter | `tone` | One of `hype`, `funny`, `chill`, `sarcastic`, `affectionate`, `caution`. |
| Frontmatter | `safety_tier` | `safe_everywhere` or `safe_limited_monetization`. |
| Frontmatter | `freshness` | `rising`, `peak`, `fading`, `dated`, or `evergreen`. |
| Frontmatter | `flags` | `[]` when empty, or YAML bullet list (`  - <flag>`) preserving order. |
| Frontmatter | `added` | `YYYY-MM-DD` date string. |
| Frontmatter | `updated` | `YYYY-MM-DD` date string. |
| Frontmatter | `entry_version` | Semver string (`X.Y.Z`). |
| Frontmatter | `verification` | `verified`, `adjusted`, or `unverified`. |
| Body `## Meaning` | `meaning` | Original definition text (1–280 chars). |
| Body `## Example Caption` | `example_caption` | Caption text (0–160 chars). Leave section empty for `""`. |
| Body `## Platform Notes` | `platform_notes` | All 6 platforms in exact order (`youtube`, `tiktok`, `instagram`, `twitch`, `kick`, `x`), JSON-quoted (`""` when empty). |
| Body `## Sources` | `sources` | `_None._` when empty, or `- [label](url)` bullet lines (`label` + `url` preserved verbatim). |

### Adding a New Term

1. Copy [_templates/term.md](_templates/term.md) to `terms/<category>/<slug>.md`.
2. Set `order` to the next unused 4-digit number (e.g. `"0204"`).
3. Fill every required field with original wording and cite sources when marking `verified` or `adjusted`.
4. Run `python3 tools/validate_terms.py` and `python3 tools/build_slang.py`.

## Outputs

- Deterministic input stream to `tools/build_slang.py`, which compiles all cards plus [_meta.md](_meta.md) into `slang.json` and `SHA256SUMS`.

## Check

```bash
python3 tools/validate_terms.py
python3 tools/build_slang.py --check
```

- `validate_terms.py` fails loudly with the offending card path on any **SCHEMA**, **SOURCE**, or **KEEP-OUT** violation.
- `build_slang.py --check` guarantees unchanged cards reproduce `slang.json` byte-for-byte against `SHA256SUMS`.
