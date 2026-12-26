# Changelog

All notable changes to the Pogdex slang index are documented here. Versions follow the semver policy in the README.

## 0.2.0 — 2026-12-05

### Added

- 284 terms for genre jargon and transcript clip signals, including gaming sub-genres (FPS, battle royale, horror, speedrun, fighting, chess, strategy), just chatting, podcasts and interviews, reaction, educational, commentary and storytime, comedy, music, cooking, sports watch-alongs, sports play-by-play, and IRL sub-genres (travel and walking, outdoors and fishing, events and concerts, fitness and gym, shopping and unboxing, driving).
- Optional term fields: `entry_kind`, `genres`, `signal_type`, `clip_weight` (from -5 to 5). Older rows may omit them.
- New flags: `privacy_sensitive`, `safety_sensitive`, `needs_context`, `copyright_risk`.
- `AI_USAGE.md`, a guide for any AI reading the repository: matching, scoring, in and out points, safety, worked examples, and how to propose terms.
- Validator checks for the optional fields when they are present.

### Safety

- One new `safe_limited_monetization` term (`he's out cold`) for graphic combat-sports knockouts. Negative `clip_weight` rows mark do-not-publish or dead-air boundaries such as `not for the VOD`, `blur that`, and `eyes on the road`.

## 0.1.0 — 2026-12-03

### Added

- First public release of the Pogdex lexicon: 203 terms (198 `safe_everywhere`, 5 `safe_limited_monetization`).
- JSON Schema for `slang.json`.
- Validator at `tools/validate_slang.py`, run on pull requests.
