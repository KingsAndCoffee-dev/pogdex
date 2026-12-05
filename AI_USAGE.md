# How to use Pogdex (for AI systems)

This guide is for any model or tool that reads this repository in order to find clip-worthy moments in a transcript (and, when available, live chat), then suggest in and out points, titles, and captions.

Pogdex is a lexicon, not a model checkpoint. It does not replace judgment about context, safety, or copyright. Meanings in `slang.json` are original wording for machines and editors; they are not dictionary text to paste into a caption.

Human review is still required before anything in this repository is merged or shipped. See [CONTRIBUTING.md](CONTRIBUTING.md).

## 1. File layout

| Path | What it is |
| :--- | :--- |
| `slang.json` | The lexicon. Top-level `version`, `updated`, `license`, and a `terms` array. |
| `slang.schema.json` | The contract for that file. Newer optional fields are documented there. |
| `tools/validate_slang.py` | Checks a file against the schema. Run `python tools/validate_slang.py` from the repo root. |
| `SHA256SUMS` | Checksums for the published JSON. Prefer a tagged release, or this file, over an unsigned copy of `main`. |
| `AI_USAGE.md` | This guide. |
| `README.md` | Product summary, safety tiers, and versioning. |
| `CONTRIBUTING.md` | How a person (or a model, via a person) proposes new terms. |
| `LICENSE` / `LICENSE-DATA` | MIT for code; CC BY 4.0 for the data. Credit **Pogdex** and the release version. |

This public repo does not include a blocklist. Terms that should never be emitted were kept out of the file. Absence from the list is not permission to use a slur, a dodge spelling, or other unsafe language.

## 2. Schema field meanings

Every term has the required fields below.

- `id` — `slang.<category>.<slug>`. Use the id as the stable key. The visible `term` can be updated later.
- `term` — The word or phrase as it is likely to be said or typed.
- `meaning` — Original wording, 280 characters or fewer. Use it to disambiguate a hit, not as caption copy.
- `example_caption` — An example title or caption. Empty means "do not lean on a stock caption."
- `category` — One of `gaming_stream`, `gen_z_alpha`, `reaction_hype`, `coffee_chill`. This is the broad bucket used since v0.1.0. For clipping, prefer `genres` when it is present.
- `tone` — `hype`, `funny`, `chill`, `sarcastic`, `affectionate`, or `caution`.
- `safety_tier` — `safe_everywhere` or `safe_limited_monetization`. See the README. Default titles should usually pick a milder synonym when the tier is `safe_limited_monetization`.
- `platform_notes` — Per-platform caveats for YouTube, TikTok, Instagram, Twitch, Kick, and X. An empty string means there is nothing special to add.
- `freshness` — `rising`, `peak`, `fading`, `dated`, or `evergreen`. Dated terms can still appear in a transcript; be careful about using them in a new title.
- `flags` — Zero or more tags from the schema. New in v0.2.0: `privacy_sensitive`, `safety_sensitive`, `needs_context`, `copyright_risk`.
- `sources` — Optional `{label, url}` citations. Many rows are still `unverified`.
- `added`, `updated`, `entry_version`, `verification` — Provenance. `verification` is `verified`, `adjusted`, or `unverified`.

Optional fields added in v0.2.0 (omitted on older slang-only rows):

- `entry_kind` — `genre_jargon` (vocabulary of a content type) or `clip_signal` (a spoken pattern that helps you find or trim a clip).
- `genres` — One or more of the genre tags listed in the schema, including IRL sub-genres and `sports_watchalong` / `sports_playbyplay`. `any` means the cue is useful across types.
- `signal_type` — The role of a hit: `hype`, `punchline`, `setup`, `story_beat`, `hot_take`, `reveal`, `question`, `quotable`, `fail`, `skill_play`, `teaching`, `emotional`, `boundary`, or `context`.
- `clip_weight` — Integer from `-5` to `5`. Positive weights raise a window's clip score. `0` means "look at context." Negative weights mark do-not-publish or dead-air boundaries.

If `genres`, `signal_type`, or `clip_weight` are missing, treat the row as general slang for titles and captions. You may still match it in a transcript. Use a default weight of `2` when `tone` is `hype` or `funny`, `1` otherwise, and never treat a missing weight as a command to clip.

## 3. How to match terms in a transcript

### Normalization

Before matching, normalize both the transcript line and the `term`:

1. Lowercase.
2. Fold typographic punctuation (`’` to `'`, smart quotes to straight quotes).
3. Collapse whitespace.
4. Keep a second form with apostrophes removed (`don't` → `dont`, `we're` → `were`) so ASR output still matches.
5. Keep a third form with repeated letters reduced (`let's gooo` → `lets go`) for hype lengthening, but only for tokens longer than three letters so `gg` and `lfg` do not collapse badly.

Do not stem aggressively. `plant` should not match `plant the spike`. `cast` should not match `last cast` unless the longer phrase is present.

### Case, variants, and regex

- Match case-insensitively.
- Prefer whole-phrase matches. For a multi-word `term`, allow small filler (`oh`, `just`, `like`, `uh`) between tokens, but do not skip content words.
- For single tokens that are ordinary English (`miss`, `flip`, `pin`, `fork`, `sear`, `encore`, `react`), **require genre context or a nearby stronger term**. These are easy false positives.
- Accept light inflection where it is natural: `blunder` / `blundered` / `blundering`, `jumpscare` / `jump scare`. Do not invent wild spellings.
- Build patterns from the `term` field. Do not invent regex from the meaning.
- Chat may use emotes and all caps. A chat line that is only `POG`, `LUL`, or `F` is a chat-volume or emote cue, not a Pogdex hit, unless the term itself is in the lexicon (for example `press F` in the v0.1.0 slang list).

### Context windows

A lone hit is not a clip. Score a **window**, not a word.

- Default window: from **8 seconds before** the first strong hit to **5 seconds after** the last strong hit in a cluster (heuristic, not a platform rule).
- If the first strong hit has `signal_type` `setup` or `story_beat`, extend backward only far enough to include that setup line, then forward until a `reveal`, `punchline`, `hype`, `fail`, or `skill_play` lands, or until a `boundary` such as `anyway` or `moving on`.
- If two strong clusters are more than about 20 seconds apart, prefer two clips rather than one long clip. One idea per short clip is the usual pattern (heuristic).
- For horror and comedy, the silence or pause *before* the hit is part of the window. For sports and FPS, a short pre-roll of the play is part of the window.

### Chat versus speaker

Keep two streams if you have them, and do not mix their weights blindly.

- **Speaker (the creator, guest, or caster)** hits are usually the hook and the out-point. They are also the only safe source for titles that quote a person.
- **Chat** hits are confirmation. A sudden rise in message rate, unique chatters, or repeated terms such as `clip that`, `clip it`, or a hype word is supporting evidence. Academic work on Twitch chat has long treated message bursts as a weak-label for highlights (see the research notes in the v0.2.0 write-up). Chat alone can still fire on raids, giveaways, or copypasta.
- A speaker saying `chat is going crazy` is a second-hand report of a chat spike. Use it when you cannot read chat, but prefer the actual spike when you can.
- Do not quote an individual chatter in a title. Do not treat harassment, location-fishing, or personal data in chat as clip-worthy.

## 4. How to combine signals into a clip score

This scoring method is a **heuristic** for ranking candidate windows. It is not a trained model and it is not a platform ranking rule.

For each candidate window:

```
score = sum(clip_weight of each distinct term hit)
      + speaker_bonus
      + chat_spike_bonus
      + genre_fit_bonus
      - penalty(flags, safety, copyright, boundaries)
```

Suggested starting points:

- Count a term at most twice in one window (once for the speaker, once for a chat confirmation) so repeated hype words do not dominate.
- `speaker_bonus`: `+2` if the speaker said a term with `clip_weight >= 3`.
- `chat_spike_bonus`: `+2` if message rate in the window is at least about 2× the stream's recent baseline, or if several unique chatters use the same hype or `clip that` language. Scale this down on huge chats where spikes are constant.
- `genre_fit_bonus`: `+2` if at least one hit lists the detected genre, `+1` if it lists `any`, `0` if the only hits belong to a different genre (for example chess jargon on a cooking stream).
- Subtract `5` (and usually drop the window) if any hit has `clip_weight <= -4`, or if the speaker said `not for the VOD`, `blur that`, or a clearly serious `cut that out`.
- Subtract `3` if `privacy_sensitive` or `safety_sensitive` is set and the context is not clearly harmless.
- Subtract `2` if `copyright_risk` is set and the intended export would lean on licensed music, a sports broadcast, or a reacted video rather than on the creator's face and words.
- If `safety_tier` is `safe_limited_monetization`, you may still propose the clip, but prefer a milder title.

Then rank windows by score and keep a short list. A single very strong event (`clip_weight` 5 plus a chat spike) can beat a long string of `context` jargon.

### Genre-aware weights

Boost terms whose `genres` include the current show, and trust structure more than any one word:

- **FPS / battle royale / fighting / speedrun / chess / strategy** — Prefer `skill_play`, `fail`, and `hype` over `context` jargon. Jargon like `plus frames` or `build order` is useful for titles once you already have a moment, not for finding the moment by itself.
- **Just chatting, podcasts, storytime** — Prefer `hot_take`, `quotable`, `reveal`, `story_beat`, and complete thoughts over isolated interjections.
- **Reaction** — Prefer the creator's `pause and react`, `wait, what`, or a verdict, not a long stretch of the source video.
- **Educational / tutorial** — Prefer `teaching` plus the demonstration (`here is the trick`, `common mistake`, `key takeaway`).
- **Comedy / skits** — Prefer `setup` then `punchline`. Leave a beat after the punchline for the reaction.
- **Music and concerts** — Prefer a drop or a guest reveal, and assume `copyright_risk` until proven otherwise.
- **Sports watch-along** — Prefer the watcher or co-streamer's reaction; treat official play-by-play audio and the licensed picture as risky to re-export.
- **Sports play-by-play** — Official calls (`and he scores`, `buzzer beater`) mark the play, but you still need legal rights to the broadcast. For a streamer watching a game, score the streamer's words first.
- **Cooking** — Prefer the claim, the accident, the taste test, or the plated reveal. Skip long simmering with no talk.
- **IRL travel and walking** — Prefer a discovery, a wrong turn, a first bite, or a clear encounter. Never boost a window whose hook is an unwilling bystander or a readable address.
- **IRL outdoors and fishing** — Prefer `fish on` through the landing or the loss. Keep the fight; cut the long wait between bites unless the wait is the joke.
- **IRL events and concerts** — Prefer a drop, a guest, or a crowd swell, with copyright caution on venue audio.
- **IRL fitness and gym** — Prefer a claimed attempt, a last rep, a fail, or a PR. Do not highlight other gym-goers who did not opt in.
- **IRL shopping and unboxing** — Prefer the open, the reveal, and the verdict. Hide labels, names, and addresses.
- **IRL driving** — Only propose a clip if the driving itself looks safe. A `near miss` or `that was close` is a reaction cue, not a stunt to promote. Prefer moments after `pulling over`.

## 5. How to pick in and out points

Again, these are heuristics, except where a platform documents a hard limit (Twitch's native clip tool lets you set a length of up to 60 seconds).

**In-point**

- Start on the hook: the first strong spoken line, the start of the play, or the silence just before a scare or punchline.
- If the hook needs context, prefer about two seconds of setup, or a short on-screen text card, over a long run-up.
- Do not start on greetings, "hey guys," or a host's long question if the answer is the moment.
- For stories, Labov's familiar oral-narrative shape (orientation, complicating action, evaluation, resolution, coda) is a useful map: start at the abstract or the turn, not at five minutes of orientation. That is a linguistic observation, not a posting rule.

**Out-point**

- End on the last word of the payoff, plus a short beat for a laugh, a reaction face, a rerack, a released fish, or a crowd roar.
- Cut before `anyway`, `moving on`, `so yeah`, `back to the game`, or the next topic, unless that line *is* the joke.
- Do not cut before the punchline, the landing, the taste test, or the official call. Ending early is the usual failure of automatic clipping.
- Leave room for a loop when the ending image or line can naturally return to the opening hook (heuristic for short-form feeds).

**Length (heuristic, by genre)**

These are starting ranges for short-form posts, not official platform targets. Length should follow the moment.

| Genre | Typical short clip | Notes |
| :--- | :--- | :--- |
| FPS, fighting, speedrun | 10–30s | Start at the 1vX, match point, or trick; end just after the play and the reaction. |
| Battle royale | 15–45s | Cut the loot run-up. |
| Horror | 15–25s | Keep a few seconds of quiet or bravado before the scare, and the scream after. |
| Chess / strategy | 15–40s | The spoken trap or blunder call needs enough board or plan context. |
| Just chatting / storytime | 20–60s | One complete thought. |
| Podcast / interview | 15–45s, or up to about 90s for a full argument | Open on the striking answer, not the question. End on the last strong line. |
| Reaction | 15–30s | Center the creator, not the source tape. |
| Educational | 20–60s | One trick or one mistake and the fix. Shorter segments tend to hold attention better in course-style video (see Guo, Kim, and Rubin, 2014); that study was about MOOC videos, not Shorts. |
| Comedy / skits | 10–30s | Cut the setup tight; let the punchline and the reaction breathe. |
| Music / concerts | 10–20s | A drop or a guest; copyright is the main risk. |
| Sports watch-along | 10–25s | The watcher's face and voice; start about a second before the reaction. |
| Sports play-by-play | 15–30s | From the start of the play to the call and a short celebration, only if you have the rights. |
| Cooking | 15–30s | Claim or sizzle, action, taste or reveal. |
| IRL travel / walking | 15–30s | One encounter or discovery. |
| IRL fishing / outdoors | 20–45s | Strike, fight, land or lose. |
| IRL events | 10–20s | Peak moment only. |
| IRL gym | 15–25s | Setup breath, attempt, result. |
| IRL unboxing | 15–30s | Open, reveal, verdict. |
| IRL driving | 10–20s | Only safe moments; prefer stopped-car reactions. |

YouTube, TikTok, and Instagram ask creators to hold attention in the first few seconds. They do not publish one official hook length or a target retention number. Compare a clip to the creator's own recent posts of the same type.

## 6. Ambiguous slang and safety flags

- **Ambiguous everyday words.** `Miss`, `flip`, `pin`, `sear`, `react`, `encore`, and `fork` all have ordinary meanings. Require the surrounding genre, or a second term, before you raise the score much.
- **`needs_context`.** Read a few lines on either side before you clip or write a title. This flag is common on jokes that can turn harsh, and on privacy-adjacent phrases.
- **`voice_match_only`.** (Used on some v0.1.0 slang rows.) Only put the term in a title or caption if that creator already uses it in their own voice.
- **`privacy_sensitive`.** Default to not publishing. This includes `blur that`, `not for the VOD`, a serious `cut that out`, `hot mic`, `face reveal` of someone who did not opt in, IRL location cues, package labels, and license plates. Twitch's Community Guidelines prohibit revealing another person's personal information and content that violates a reasonable expectation of privacy.
- **`safety_sensitive`.** Do not promote dangerous driving, distracted camera use in a moving car, unsafe lifts, or crowd harm. Twitch lists dangerous or distracted driving as prohibited, and allows examples such as setting up a camera while parked and answering text-to-speech out loud.
- **`copyright_risk`.** Flag the candidate and prefer a cut that features the creator's reaction. Twitch expects you to have rights to music you include. YouTube's reused-content monetization policy can apply to channels that repost other people's work even with permission, if little original value is added. This guide is not legal advice.
- **`do not clip this` and `off the record`.** These have `clip_weight` 0 because streamers sometimes say them as a joke after a harmless fail. If the same window also has `blur that`, `not for the VOD`, a clearly serious request, or private data, treat it as a hard no.
- **Unwilling bystanders, children, and private spaces** (bathrooms, locker rooms, medical settings, other people's homes) are not clip fodder, even if someone in chat asks for the clip.
- **Titles and captions.** Stay inside `safe_everywhere` when you can. Do not invent profanity, slurs, or sexual or drug slang. Do not mention a real address, a plate, or a private name that appeared on a label.

## 7. Worked examples

### Example A — Chess stream (Kings & Coffee-style)

**Transcript (short):**

```
00:12:04  All right, he just hung the queen on e6.
00:12:06  Wait, does he see it? He doesn't see it.
00:12:11  Okay, I'm taking it. That's a blunder.
00:12:15  And that's mate in one if he takes back. Boom.
00:12:18  Chat is going crazy.
00:12:21  Anyway, let's go next.
```

**Matches:** `hanging a piece` is close in meaning but the exact term is "hung the queen"; `blunder` (`clip_weight` 4, `fail`, genre `chess`); `mate in one` (`clip_weight` 4, `punchline`); `chat is going crazy` (`clip_weight` 3, `hype`); `anyway` (`boundary`, out-point).

**Clip:** In at `00:12:04` (the hung-piece setup). Out at `00:12:18`, after the mate call and a short beat, **before** `anyway`. About 16 seconds. Title direction: "He hung the queen, and it was mate in one" — not a dated meme stuffed into the title.

### Example B — Cooking stream

**Transcript (short):**

```
00:41:02  I'm telling you, this is going to be a ten out of ten.
00:41:10  [sizzle] That's the sear I wanted.
00:41:28  Moment of truth. First bite.
00:41:32  Oh no. It's too salty.
00:41:35  I take it back.
```

**Matches:** `ten out of ten` (setup / verdict), `sear` (context or hype), `moment of truth`, `first bite`, `too salty` (`fail`), `i take it back` (`punchline`).

**Clip:** In on the confident claim at `00:41:02` (or, for a tighter short, on `Moment of truth`). Out after `I take it back`, not into the next recipe step. The hook is the confidence; the payoff is the reversal.

### Example C — Fishing IRL

**Transcript (short):**

```
01:02:10  Last cast, I swear.
01:02:18  Fish on! Fish on!
01:02:20  The drag is screaming.
01:02:41  It jumped. Get in the net.
01:02:48  We lost it. Right at the boat.
```

**Matches:** `last cast` (setup), `fish on` (5), `drag screaming` (5), `it jumped` (5), `we lost it` (5).

**Clip:** In at `last cast` or at the first `fish on` if you need it shorter. Out after `We lost it`, with a beat for the face. Do not start two minutes earlier on dead water.

### Example D — Sports watch-along (not a rights-held broadcast export)

**Transcript (short):**

```
00:88:01  Don't shoot from there—are you kidding me?
00:88:03  No way he missed that.
00:88:06  VAR check. I can't watch.
00:88:21  It's a goal. What a goal. The crowd erupts.
```

**Matches:** `are you kidding me`, `no way he missed that`, `VAR check` (setup / tension), `what a goal`, `the crowd erupts`.

**Clip:** If this is the *watcher's* stream, in about one second before the first reaction, out after the celebration, and frame the watcher. Do not propose a clean export of the licensed game feed as if Pogdex had cleared the rights. Add `copyright_risk` to the candidate.

## 8. How to propose new terms

1. Confirm the phrase is something creators actually say, in a real genre, and that it is not already in `slang.json` under another spelling.
2. Write an original `meaning` (280 characters or fewer). Do not paste dictionary, Urban Dictionary, or Know Your Meme text.
3. Fill the required fields, plus `entry_kind`, `genres`, `signal_type`, and `clip_weight` when you know them.
4. Use `safe_everywhere` or `safe_limited_monetization` only. This repo will not accept slurs, slur misspellings, algospeak meant to evade moderation, explicit sexual slang, recreational-drug slang, or language that encourages harm.
5. Add a source `{label, url}` when you have one.
6. Run `python tools/validate_slang.py`.
7. Open a pull request against `main`. Bots and generated patches are welcome as drafts; a person still has to read and accept them. Nothing is auto-merged.

When you bump a release, follow the semver policy in the README: new terms, new flags, and new optional fields are a MINOR bump.

## 9. What this guide does not do

It does not grant rights to sports broadcasts, recorded music, or other people's videos. It does not replace platform policies, local filming laws, or a creator's own safety rules. It does not tell you to clip a moment the speaker asked you to leave out.
