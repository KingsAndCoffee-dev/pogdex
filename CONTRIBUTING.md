# Contributing to Pogdex

Thank you for helping keep this slang index useful and careful.

## Human review, no auto-merge

Every change needs a person to review it. Do not enable auto-merge. Pull requests from apps, bots, or generated patches are welcome as drafts, but a maintainer still has to read and accept them.

Open a pull request against `main`. Keep the change focused: one new term, or a small group of related typo / clarification fixes.

## What a new term needs

- An `id` of the form `slang.<category>.<slug>`
- The term itself
- An original meaning, written in your own words, 280 characters or fewer
- One example caption
- A category: `gaming_stream`, `gen_z_alpha`, `reaction_hype`, or `coffee_chill`
- A first-pass `safety_tier`: `safe_everywhere` or `safe_limited_monetization`
- Platform notes for all six platforms (use an empty string when there is nothing to say)
- At least a source hint when you have one (a label and URL)
- For genre jargon or transcript cues, also try to fill the optional v0.2.0 fields: `entry_kind` (`genre_jargon` or `clip_signal`), `genres`, `signal_type`, and `clip_weight` (-5 to 5)

If you are proposing a change so that an app or model can use the list more reliably, read [AI_USAGE.md](AI_USAGE.md) first.

Maintainers confirm the safety tier against current official platform guidelines before merge.

## What we will not accept

- Meanings copied from dictionaries or slang sites (Merriam-Webster, Dictionary.com, Urban Dictionary, Know Your Meme, and the like). Cite a source if you used one; do not paste its text.
- Slurs or slur misspellings, even in examples
- Algospeak meant to evade moderation
- Explicit sexual slang, recreational-drug slang, or language that encourages harm
- Blocklist or "do not emit" entries — this public repo does not publish a blocklist

## Checks

Before you open a pull request, run:

```bash
python tools/validate_slang.py
```

CI runs the same validator on pull requests. A green check is required, but it is not a substitute for human review.

## Versioning

See the README for the semver policy. Maintainers bump the dataset `version` and update `CHANGELOG.md` when a change is ready to release.
