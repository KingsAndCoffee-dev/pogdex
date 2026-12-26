# Pogdex genre expansion (v0.2.0)

- **For:** Stephen Kimball / Crema Clip / Pogdex
- **Date:** 2026-12-05 (America/New_York)
- **Live repo:** [KingsAndCoffee-dev/pogdex](https://github.com/KingsAndCoffee-dev/pogdex) (public, MIT code / CC BY 4.0 data). Branch: `pogdex-genre-expansion`.
- **Gemini draft models:** `gemini-4-hydrogen` succeeded for batches B and E. Batches A, C, D, and both guide drafts fell back to `gemini-3.5-flash-lite` after Hydrogen 503 or a timeout (HTTP 0). `gemini-3.1-pro-preview` was not used. The API key was read from the environment and was never printed.
- **Status:** Curated terms were merged into the live schema, the validator passes, and `AI_USAGE.md` was added. Claims below are marked **Verified**, **Adjusted**, or **Unverified**.

## What shipped

| Item | Path / value |
| :--- | :--- |
| Lexicon | `slang.json` v0.2.0, updated 2026-12-05 |
| Previous count | 203 terms (v0.1.0) |
| Terms added | **284** (no duplicates of v0.1.0 ids or normalized spellings) |
| New total | **487** |
| Schema | Compatible MINOR extension: optional `entry_kind`, `genres`, `signal_type`, `clip_weight` (-5..5) |
| New flags | `privacy_sensitive`, `safety_sensitive`, `needs_context`, `copyright_risk` |
| AI guide | `AI_USAGE.md` (linked from `README.md`) |
| Validator | `tools/validate_slang.py` now checks optional fields when present; 487 terms OK |

New-term coverage (a term may belong to more than one genre):

- Gaming: FPS 9, battle royale 10, horror 6, speedrun 11, fighting 14, chess 20, strategy 7, gaming_general 13
- Talk and reaction: just chatting 38, podcast/interview 31, commentary/storytime 24, reaction 22, educational 15, comedy/skit 13, music 14, any 22
- Cooking: 28
- Sports watch-along: 39; sports play-by-play: 38
- IRL: general 18, travel/walking 13, outdoors/fishing 13, events/concerts 10, fitness/gym 12, shopping/unboxing 13, driving 12

Safety: almost all new rows are `safe_everywhere`. The only new `safe_limited_monetization` row is `he's out cold` (graphic KO footage). Negative `clip_weight` rows include `not for the VOD`, `blur that`, `cut that out`, `brb`, and `eyes on the road`. `do not clip this` and `off the record` are weight 0 with `needs_context`, because they are sometimes a joke and sometimes a real boundary.

Stated process: a Gemini draft produced candidate phrases, then humans (this pass) dropped weak or unsafe rows, rewrote fluffy meanings in original wording, attached official sources where they applied, and added a short hand-written set so each IRL sub-genre, cooking, and both sports modes had their own vocabulary.

## Schema changes (compatible)

No required field was removed or renamed. Existing v0.1.0 rows still validate. New optional fields are omitted on those older rows. The four original `category` values are unchanged; genre tagging lives in `genres` so a chess blunder can stay in `gaming_stream` while also being tagged `chess`.

## How clipping advice was checked

Perfect AI-free sourcing is not claimed. Official platform docs, named academic authors, and named practitioner essays were preferred. SEO-farm “viral clip” posts were used only as a map of common editor advice and were **not** treated as authorities.

### Platform rules — verified unless noted

1. **Twitch native clips are up to 60 seconds.** Twitch Help, “How to Create, Edit, and Share Clips,” documents adjusting clip length “up to 60 seconds.” **Verified.** https://help.twitch.tv/articles/en_US/Knowledge/how-to-use-clips
2. **Twitch music rights.** Twitch’s legal music page says you should only include music if you have the rights, and unauthorized music can lead to a DMCA takedown. **Verified.** https://legal.twitch.com/en/legal/music/20231407/
3. **Twitch driving and privacy.** Community Guidelines prohibit dangerous or distracted driving, including using a phone while driving, and give allowed examples (set up the camera while parked; answer text-to-speech out loud) and prohibited ones (reading chat or handling the device for a prolonged period while driving). They also prohibit revealing another person’s personal information and content that violates a reasonable expectation of privacy. **Verified.** https://safety.twitch.tv/articles/en_US/Knowledge/Community-Guidelines
4. **YouTube first seconds / Shorts “stayed to watch.”** YouTube’s official blog and Help language ask creators to capture attention in the first few seconds and define “stayed to watch” / engaged views as staying past the initial seconds, not including loops. YouTube does **not** publish a single official hook length or retention target. **Verified** as a first-seconds emphasis; **Adjusted** any claim of a hard “1 second” or “3 second” rule. https://support.google.com/youtube/answer/1311392 (monetization / reused content lives here too; hook wording also appears in YouTube’s official blog starter guides.)
5. **YouTube reused content.** YouTube Help describes reused content as repurposing work already on YouTube or elsewhere without adding significant original commentary, substantive modifications, or educational or entertainment value, and says the policy can apply even when permission exists, because it is a channel-level monetization rule. **Verified.** https://support.google.com/youtube/answer/1311392
6. **Chess move labels.** Chess.com Help explains classifications including Brilliant, Great, Miss, Inaccuracy, and Blunder, with Brilliant moves described as best or nearly best and special in some way (often a sound sacrifice). Pogdex meanings are original wording based on that page, not a paste of it. **Verified.** https://support.chess.com/en/articles/8572705-how-are-moves-classified-what-is-a-blunder-or-brilliant-etc

### Academic and named-author sources

7. **Fu, Lee, Bansal, and Berg, 2017 (EMNLP).** “Video Highlight Prediction Using Audience Chat Reactions.” Chat (with slang) plus video can predict highlights in League of Legends Twitch broadcasts. **Verified** as evidence that chat is a useful signal, not that Pogdex weights are optimal. https://arxiv.org/abs/1707.08559 — code/dataset: `chengyangfu/Pytorch-Twitch-LOL` (MIT, 38 stars, last push 2018-07-16).
8. **Chen, Lo, and Lin, 2022.** COHETS: highlight extraction for *conversation-oriented* streams from streamer discourse and viewer chat, not from visual features alone. **Verified** as support for scoring the speaker’s words, not only game footage. https://doi.org/10.1016/j.knosys.2022.110000
9. **Ringer, Nicolaou, and Walker, 2022.** Autohighlight: LoL esports highlight detection, noting prior chat-only work (Han, Huang, and Chen, 2019). **Verified** as related evidence. https://doi.org/10.1016/j.mlwa.2022.100338
10. **Lightor (arXiv:1910.12201).** Chat messages initialize highlight positions on Twitch VODs (Dota 2 and LoL), then user interactions refine them; the authors warn that chat is noisy. **Verified.** https://arxiv.org/abs/1910.12201
11. **Xu, Sarkar, Raj, and Gunawan, 2026 (ACM MMSports).** Audio-only baselines, especially commentary/vocal audio, are informative for sports highlight detection; fusion still does best. **Verified** as support for treating caster speech and crowd audio as first-class signals. https://arxiv.org/abs/2609.17923
12. **SVHighlights / TF-SELECTOR (arXiv:2606.06926).** On very long sports videos, adding transcripts improved highlight prediction over captions alone (HIT@1 up by 6.25 in their ablation). **Verified** as support for transcript cues in sports, not as a clip-length rule. https://arxiv.org/html/2606.06926v2
13. **EURASIP Journal on Advances in Signal Processing (2013), “Multi-modal highlight generation for sports videos using an information-theoretic excitability measure.”** The paper ranks sports segments using commentator-speech excitement along with crowd and replay-style cues. **Verified** at the paper level (title, venue, and approach); this write-up does not rely on a particular quoted passage. https://link.springer.com/article/10.1186/1687-6180-2013-173
14. **Guo, Kim, and Rubin, 2014 (ACM Learning at Scale).** “How Video Production Affects Student Engagement.” In edX MOOC videos, shorter segments were more engaging; they recommend planning for segments under about 6 minutes, and talking-head shots helped. **Verified** for educational video engagement; **Adjusted** if someone treats “under 6 minutes” as a Shorts or IRL clip rule. https://dl.acm.org/doi/10.1145/2556325.2566239
15. **Labov (and Labov and Waletzky, 1967; Labov 1972).** Oral narratives often have an abstract, orientation, complicating action, evaluation, resolution, and coda. **Verified** as a description of story shape; **Adjusted** as a clipping rule — it is a map for where the turn and payoff are, not a required length. https://www.ling.upenn.edu/~wlabov/uesn.pdf
16. **Roger Nygard, “Want to Edit Funnier?,” *CineMontage* (Motion Picture Editors Guild), 2 March 2022,** drawn from *Cut to the Monkey*. Faster comedy is often funnier; the rule of three; surprise; two frames can change a joke. **Verified** as named-editor craft advice, not a platform rule. https://cinemontage.org/want-to-edit-funnier-let-roger-nygard-show-you-how/
17. **Austen Menges, “How Professional Video Editors Cut Comedy Using Three Rules.”** Cut tight, use reaction shots, get the sound right; lingering can be deliberate. **Adjusted** (practitioner blog, named author, not a peer-reviewed or platform source). https://www.austenmenges.com/blog/professional-comedy-editing-rules
18. **Grayson Peil, “How to Clip a Podcast in 7 Steps,” Clipping Culture, 5 March 2026 (updated 30 September 2026).** Practitioner guidance: 12–35 seconds for discovery clips, hook in 1–2 seconds, open on the strong line, one idea per clip. **Adjusted** (named co-founder advice, not a platform rule). https://clippingculture.com/blog/podcast-clipping-workflow

### IRL and safety context

19. **Twitch Community Guidelines** (already #3) are the primary IRL rules for driving and privacy. Creator-education posts (for example Streamlabs on hiding addresses, plates, and landmarks, and other IRL safety checklists) repeat those themes but are secondary. **Verified** only where they rest on Twitch’s own rules; the rest is **Adjusted** practical caution (bystanders, children, delay, no location-fishing).

### Open-source clip / chat tools (reference only; not copied into Pogdex)

Pogdex data stays CC BY 4.0 with original wording. These repos are pointers for Crema Clip, not sources to paste.

| Repo | Stars | License | Last push (UTC, converted notes) | Role |
| :--- | ---: | :--- | :--- | :--- |
| [chengyangfu/Pytorch-Twitch-LOL](https://github.com/chengyangfu/Pytorch-Twitch-LOL) | 38 | MIT | 2018-07-16 | EMNLP 2017 chat+video highlight code/data |
| [hougesen/twitch-highlight-finder](https://github.com/hougesen/twitch-highlight-finder) | 9 | MIT | 2024-05-10 | Chat- and emote-rate highlight finder (thesis project) |
| [guleriaakshit/clipper](https://github.com/guleriaakshit/clipper) | 2 | MIT | 2026-11-17 | Local Twitch/YouTube/Kick chat- and voice-spike clipper |
| [DennisPing/Twitch-Autoclip](https://github.com/DennisPing/Twitch-Autoclip) | 2 | MIT | 2021-07-25 | Chat SVM + emote tracking; cites Lightor |
| [xurei/twitch-highlights-logger](https://github.com/xurei/twitch-highlights-logger) | (listed in earlier search; GPL-3.0) | GPL-3.0 | — | Chat-volume highlighter. **Do not combine GPL code into Pogdex.** Fine to read as an idea. |

## Genre clipping notes (short)

Full operational rules live in `AI_USAGE.md`. The short version:

- **Gaming (FPS, BR, horror, speedrun, fighting, chess, strategy).** Cut from the stake (1vX, match point, “does he see it,” “PB pace”) through the play and the face-cam reaction. Horror needs pre-scare quiet. Chess needs enough spoken board context for a non-player. Jargon alone (`plus frames`, `build order`) should not outrank a real swing.
- **Just chatting, podcasts, storytime, commentary.** One complete thought. Open on the striking line or the turn of the story, not the host’s long question. End before `anyway` / `moving on`.
- **Reaction.** The creator’s pause, gasp, or verdict is the clip. Source footage is a `copyright_risk`.
- **Educational.** One trick or one mistake and the fix. Guo et al. support shorter planned segments in course video; that is not a Shorts law.
- **Comedy.** Tight setup, then a beat for the punchline and the reaction (Nygard; Menges).
- **Music / concerts.** Drop, guest, or encore; assume venue audio may be claimed (**Verified** via Twitch’s music policy).
- **Sports watch-along.** Watcher reaction is the product; licensed picture and official booth audio are risky to re-export.
- **Sports play-by-play.** Official calls mark the play (and research supports commentary as a highlight signal) but rights still apply.
- **Cooking.** Claim or sizzle, action, taste test or plated reveal. Keep safety warnings in frame if the action is risky.
- **IRL travel / walking.** One encounter or discovery. No unwilling bystanders, no readable addresses, plates, or hotel details.
- **IRL outdoors / fishing.** `Fish on` through the land or the loss; skip the long dead water unless the wait is the joke.
- **IRL events / concerts.** Peak only; copyright on the set.
- **IRL gym.** Attempt, last rep, fail, or PR; do not feature other gym-goers who did not opt in; keep a safe rerack.
- **IRL shopping / unboxing.** Open, reveal, verdict; hide labels and names.
- **IRL driving.** Only safe operation. Prefer reactions after `pulling over`. Do not promote near misses or drifting on public roads (**Verified** against Twitch’s driving rules).

Ideal short-form lengths in the guide are **heuristics**, except Twitch’s documented 60-second native-clip cap.

## What was dropped from the Gemini drafts

About 550 raw candidates were cut down for duplicates of v0.1.0 terms, generic filler, unsafe or graphic framing, copyright-bait titles, and low-signal jargon. Meanings that sounded like marketing (“viral,” “elite clip in-point”) were rewritten in plain original wording. No slurs, sexual slang, drug slang, or algospeak were added.

## Limits

- Many new rows remain `verification: unverified` as language-in-use, not as dictionary entries.
- Clip scoring in `AI_USAGE.md` is a starting heuristic, not a trained highlight model.
- This write-up is not legal advice on fair use, DMCA, or filming in public.
