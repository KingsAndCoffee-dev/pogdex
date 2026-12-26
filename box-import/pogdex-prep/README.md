# Pogdex

Pogdex is an open stream and Gen Z slang index used by Crema Clip. It helps a local, on-device model write titles and captions that sound current, without copying dictionary text and without sending your videos or transcripts to a cloud AI.

This repository publishes the public word list, its schema, and a small validator. It is not the Crema Clip app.

## What's in v0.1.0

- `slang.json` — 203 terms (198 `safe_everywhere`, 5 `safe_limited_monetization`)
- `slang.schema.json` — the shape of that file
- `tools/validate_slang.py` — checks a file against the schema (no extra Python packages)

Run the validator from the repo root:

```bash
python tools/validate_slang.py
```

## Schema summary

The top-level file has `version`, `updated`, `license`, and a `terms` array. Each term includes:

- `id` — `slang.<category>.<slug>`
- `term` and an original `meaning` (280 characters or fewer)
- `example_caption`
- `category` — `gaming_stream`, `gen_z_alpha`, `reaction_hype`, or `coffee_chill`
- `tone`, `freshness`, `flags`, `platform_notes` (YouTube, TikTok, Instagram, Twitch, Kick, and X)
- `safety_tier`
- `sources`, `added`, `updated`, `entry_version`, and `verification`

Meanings in this list are original wording. They are not copied from dictionaries.

## Safety tiers

- **safe_everywhere** — Fine for typical titles and captions, including monetized posts, when used in the ordinary sense.
- **safe_limited_monetization** — Usable in some contexts, but the term can be contested, harsh, or more likely to limit ads. Prefer a milder synonym in a title unless it already fits the clip.

This public list does not include a blocklist. Terms that should not be published are kept out of the repo and its releases.

## Versioning

Releases follow semver, tagged like `v0.1.0`:

- **MAJOR** — a breaking schema change, or a change to what a safety tier means
- **MINOR** — new terms, new flags, or a new optional field
- **PATCH** — typo fixes, clearer wording, or freshness / platform-note updates that do not change the tier

Checksums for the published JSON live in `SHA256SUMS`. Prefer a tagged release (or that checksum file) over an unsigned copy of `main`.

## License

- Data (`slang.json` and `slang.schema.json`): [CC BY 4.0](LICENSE-DATA). Credit **Pogdex** and the release version, for example "Pogdex slang lexicon v0.1.0".
- Code (the validator and workflows): [MIT](LICENSE).

## Contributing

Human review is required. Nothing is auto-merged, including suggestions from an app or a bot. See [CONTRIBUTING.md](CONTRIBUTING.md).
