# Pogdex

Pogdex is an open stream and Gen Z slang index used by Crema Clip. It helps a local, on-device model write titles and captions that sound current, and it helps a clipping system spot moments in transcripts and chat, without copying dictionary text and without sending your videos or transcripts to a cloud AI.

This repository publishes the public word list, its schema, a small validator, and a guide for AI systems that read the lexicon. It is not the Crema Clip app.

## What's in v0.2.0

- `slang.json` — 487 terms (203 from v0.1.0, plus 284 genre jargon and transcript clip-signal entries). 486 `safe_everywhere`, 1 new `safe_limited_monetization` row (`he's out cold`) on top of the five limited rows from v0.1.0.
- `slang.schema.json` — the shape of that file, including optional v0.2.0 fields: `entry_kind`, `genres`, `signal_type`, and `clip_weight`, plus flags `privacy_sensitive`, `safety_sensitive`, `needs_context`, and `copyright_risk`.
- `tools/validate_slang.py` — checks a file against the schema (no extra Python packages).
- [AI_USAGE.md](AI_USAGE.md) — how an AI should read the lexicon, match terms in a transcript, score a clip window by genre, pick in and out points, and handle safety flags.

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

Optional on v0.2.0 rows (and valid to omit on older rows):

- `entry_kind` — `genre_jargon` or `clip_signal`
- `genres` — content types such as `chess`, `cooking`, `sports_watchalong`, or IRL tags like `irl_outdoors_fishing`
- `signal_type` — the role of a hit (`hype`, `punchline`, `setup`, `story_beat`, `hot_take`, `reveal`, and others)
- `clip_weight` — integer from -5 to 5; negative values mark do-not-publish or dead-air boundaries

Meanings in this list are original wording. They are not copied from dictionaries.

If you are an AI using this list to clip from a transcript, start with [AI_USAGE.md](AI_USAGE.md).

## Safety tiers

- **safe_everywhere** — Fine for typical titles and captions, including monetized posts, when used in the ordinary sense.
- **safe_limited_monetization** — Usable in some contexts, but the term can be contested, harsh, graphic, or more likely to limit ads. Prefer a milder synonym in a title unless it already fits the clip.

This public list does not include a blocklist. Terms that should not be published are kept out of the repo and its releases.

## Versioning

Releases follow semver, tagged like `v0.2.0`:

- **MAJOR** — a breaking schema change, or a change to what a safety tier means
- **MINOR** — new terms, new flags, or a new optional field
- **PATCH** — typo fixes, clearer wording, or freshness / platform-note updates that do not change the tier

Checksums for the published JSON live in `SHA256SUMS`. Prefer a tagged release (or that checksum file) over an unsigned copy of `main`.

## License

- Data (`slang.json` and `slang.schema.json`): [CC BY 4.0](LICENSE-DATA). Credit **Pogdex** and the release version, for example "Pogdex slang lexicon v0.2.0".
- Code (the validator and workflows): [MIT](LICENSE).

## Contributing

Human review is required. Nothing is auto-merged, including suggestions from an app or a bot. See [CONTRIBUTING.md](CONTRIBUTING.md).
