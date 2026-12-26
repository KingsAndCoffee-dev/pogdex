#!/usr/bin/env python3
"""Merge curated PogDex genre terms into the live repo files. Do not print secrets."""
from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path

REPO = Path("/workspace/pogdex-work/pogdex")
WORK = Path("/workspace/research/pogdex-genre-work")
TODAY = "2026-12-05"
VERSION = "0.2.0"
ENTRY_VER = "0.2.0"

EMPTY_PLAT = {
    "youtube": "",
    "tiktok": "",
    "instagram": "",
    "twitch": "",
    "kick": "",
    "x": "",
}

GAMING = {
    "gaming_general",
    "fps",
    "battle_royale",
    "horror",
    "speedrun",
    "fighting",
    "chess",
    "strategy",
}
REACTIONISH = {
    "reaction",
    "sports_watchalong",
    "sports_playbyplay",
    "comedy_skit",
    "music",
}
HOT_TAKE_TERMS = {
    "hot take",
    "unpopular opinion",
    "controversial opinion",
    "devil's advocate",
    "truth bomb",
    "mark my words",
    "hear me out",
}

GENRE_ENUM = [
    "any",
    "gaming_general",
    "fps",
    "battle_royale",
    "horror",
    "speedrun",
    "fighting",
    "chess",
    "strategy",
    "just_chatting",
    "irl_general",
    "irl_travel_walking",
    "irl_outdoors_fishing",
    "irl_events_concerts",
    "irl_fitness_gym",
    "irl_shopping_unboxing",
    "irl_driving",
    "podcast_interview",
    "reaction",
    "educational",
    "commentary_storytime",
    "comedy_skit",
    "music",
    "sports_watchalong",
    "sports_playbyplay",
    "cooking",
]

SIGNAL_ENUM = [
    "hype",
    "punchline",
    "setup",
    "story_beat",
    "hot_take",
    "reveal",
    "question",
    "quotable",
    "fail",
    "skill_play",
    "teaching",
    "emotional",
    "boundary",
    "context",
]

FLAG_ENUM = [
    "aave_origin",
    "contested",
    "sexual_undertone",
    "drug_adjacent",
    "algospeak",
    "appropriated_caution",
    "dated_cringe",
    "manosphere_adjacent",
    "harassment",
    "self_harm",
    "violent_extremist",
    "voice_match_only",
    "privacy_sensitive",
    "safety_sensitive",
    "needs_context",
    "copyright_risk",
]

# Official or named-author sources used on individual terms.
CHESS_SRC = {
    "label": "Chess.com Help: How are moves classified?",
    "url": "https://support.chess.com/en/articles/8572705-how-are-moves-classified-what-is-a-blunder-or-brilliant-etc",
}
TWITCH_CG = {
    "label": "Twitch Community Guidelines",
    "url": "https://safety.twitch.tv/articles/en_US/Knowledge/Community-Guidelines",
}
TWITCH_MUSIC = {
    "label": "Twitch Legal: Music",
    "url": "https://legal.twitch.com/en/legal/music/20231407/",
}
YT_REUSED = {
    "label": "YouTube Help: Channel monetization policies (reused content)",
    "url": "https://support.google.com/youtube/answer/1311392",
}
TWITCH_CLIPS = {
    "label": "Twitch Help: How to Create, Edit, and Share Clips",
    "url": "https://help.twitch.tv/articles/en_US/Knowledge/how-to-use-clips",
}

# Per-term overrides: meaning, caption, flags, sources, verification, safety, notes, genres, signal, weight, tone, kind.
PATCH: dict[str, dict] = {
    "crosshair placement": {
        "meaning": "Keeping the aiming reticle at head height where an enemy is likely to appear, so the first shot is already lined up.",
        "example_caption": "Crosshair placement wins that mid-range duel.",
    },
    "spray transfer": {
        "meaning": "Moving a burst of automatic fire from one target to the next without letting the recoil reset.",
        "example_caption": "Spray transfer through two in the site hit.",
    },
    "wall bang": {
        "meaning": "A kill made by shooting through a wall or other surface the bullets can pierce.",
        "example_caption": "Wall bang through mid doors.",
    },
    "gulag win": {
        "meaning": "Winning the 1v1 redemption fight in Warzone so the player can drop back into the match.",
        "example_caption": "Gulag win on one health.",
    },
    "potato aim": {
        "meaning": "Missing a lot of easy shots, often at a still or wide-open target.",
        "example_caption": "Potato aim on a standing target.",
        "tone": "funny",
    },
    "fact check": {
        "meaning": "Pausing a conversation to check whether a claim is actually true, live on air or with a producer.",
        "example_caption": "Live fact check on that claim.",
    },
    "first time watching": {
        "meaning": "Watching a well-known movie, show, or video on camera for the first time, so the surprise is genuine.",
        "example_caption": "First time watching this finale, no spoilers.",
        "flags": ["copyright_risk", "needs_context"],
        "sources": [YT_REUSED],
        "verification": "adjusted",
        "platform_notes": {
            "youtube": "Reaction clips of other people's videos can run into the reused-content monetization policy if the channel adds little original commentary.",
            "tiktok": "",
            "instagram": "",
            "twitch": "",
            "kick": "",
            "x": "",
        },
    },
    "never told anyone this": {
        "meaning": "A confession opener that promises a story the speaker says they have not shared before.",
        "example_caption": "",
        "flags": ["needs_context", "privacy_sensitive"],
        "tone": "chill",
    },
    "mic drop": {
        "meaning": "A closing line so sharp that the conversation can end there. A natural out-point after the line lands.",
        "example_caption": "That closing line was a mic drop.",
    },
    "key takeaway": {
        "meaning": "The one point the speaker wants you to remember from a longer explanation.",
        "example_caption": "The key takeaway from that whole rant.",
    },
    "improv save": {
        "meaning": "A quick pivot after a joke or bit stalls, used to get the scene back on track.",
        "example_caption": "Improv save after the bit went quiet.",
    },
    "and that is exactly when": {
        "meaning": "A story turn that points at the exact moment something went wrong or changed. Keep the clip through the payoff.",
        "example_caption": "And that is exactly when the door swung open.",
    },
    "so here is the thing": {
        "meaning": "A conversational opener used before an explanation, often of something messy or ridiculous. A natural in-point.",
        "example_caption": "So here is the thing about yesterday.",
    },
    "let me set the scene": {
        "meaning": "A storytelling opener that asks the listener to picture the setup before the main event.",
        "example_caption": "Let me set the scene for you all.",
    },
    "cheese pull": {
        "meaning": "Melted cheese stretching between two halves of a bite, often used as the opening visual in a food clip.",
        "example_caption": "The cheese pull on that grilled sandwich.",
    },
    "did you see what that driver did": {
        "meaning": "A passenger or streamer reacting to another driver's move. Clip the reaction, and do not treat unsafe driving as the hook to promote.",
        "flags": ["safety_sensitive", "needs_context"],
        "sources": [TWITCH_CG],
        "verification": "adjusted",
        "platform_notes": {
            "youtube": "",
            "tiktok": "",
            "instagram": "",
            "twitch": "Twitch prohibits dangerous or distracted driving, including handling a device for prolonged periods while driving.",
            "kick": "",
            "x": "",
        },
        "safety_tier": "safe_everywhere",
        "tone": "caution",
    },
    "are you serious right now": {
        "meaning": "Disbelief at something that just happened, often in traffic, sports, or a live fail. Context decides whether it is funny or a safety issue.",
        "flags": ["needs_context", "safety_sensitive"],
        "tone": "funny",
    },
    "near miss": {
        "meaning": "A close call that almost became a collision or a serious mistake. On a driving stream, clip only if the broadcast itself was handled safely; do not celebrate reckless driving.",
        "flags": ["safety_sensitive"],
        "sources": [TWITCH_CG],
        "verification": "adjusted",
        "tone": "caution",
        "platform_notes": {
            "youtube": "",
            "tiktok": "",
            "instagram": "",
            "twitch": "Dangerous or distracted driving is not allowed. Setting up a camera while parked, and answering text-to-speech out loud, are the examples Twitch lists as acceptable.",
            "kick": "",
            "x": "",
        },
    },
    "drift session": {
        "meaning": "A planned drifting run, usually on a closed course or track. Do not use this as a title for sliding a car on a public road.",
        "flags": ["safety_sensitive"],
        "tone": "caution",
        "sources": [TWITCH_CG],
        "verification": "adjusted",
        "clip_weight": 2,
    },
    "cut off": {
        "meaning": "In traffic, another vehicle moves into the lane and forces a sudden brake or swerve. A reaction cue, not a stunt to highlight.",
        "flags": ["safety_sensitive"],
        "tone": "caution",
    },
    "he's out cold": {
        "meaning": "A combat-sports reaction when a fighter is knocked unconscious. A peak knockout cue, but the footage can be graphic.",
        "safety_tier": "safe_limited_monetization",
        "flags": ["needs_context"],
        "tone": "hype",
        "platform_notes": {
            "youtube": "Graphic knockouts can be sensitive under advertiser-friendly and violent-content rules, especially near the start of a video.",
            "tiktok": "Graphic fight footage may be restricted or age-gated.",
            "instagram": "Graphic fight footage may be restricted or age-gated.",
            "twitch": "",
            "kick": "",
            "x": "",
        },
    },
    "open up this pit": {
        "meaning": "A crowd-energy shout at a concert or show, often about a mosh pit. Treat it as a transcript cue, not a prompt to start a pit in a title.",
        "flags": ["safety_sensitive", "copyright_risk"],
        "tone": "hype",
        "clip_weight": 3,
        "sources": [TWITCH_MUSIC],
        "verification": "adjusted",
    },
    "listen to this drop": {
        "meaning": "A cue that a beat, bass, or lighting drop is about to hit. Strong in-point, but venue or track audio may be copyrighted.",
        "flags": ["copyright_risk"],
        "sources": [TWITCH_MUSIC],
        "verification": "adjusted",
    },
    "they are playing my favorite song": {
        "meaning": "The speaker recognizes a song at a live show or listen-along. Good reaction cue; the recording of the song itself may be claimed.",
        "flags": ["copyright_risk"],
        "sources": [TWITCH_MUSIC],
        "verification": "adjusted",
    },
    "stage lights drop": {
        "meaning": "The stage lighting changes just before a song or drop. A visual and verbal setup cue at concerts.",
        "flags": ["copyright_risk"],
    },
    "special guest appearance": {
        "meaning": "An unannounced or surprise performer walks out. High-value reveal; still watch the audio for copyright claims.",
        "flags": ["copyright_risk"],
    },
    "what a crowd": {
        "meaning": "A comment on how loud, packed, or energetic the audience is. Better as color than as the whole clip.",
        "clip_weight": 2,
    },
    "do not clip this": {
        "meaning": "A request not to save the moment. Sometimes a joke after a harmless fail, and sometimes a real boundary. If privacy or safety is involved, do not publish.",
        "clip_weight": 0,
        "flags": ["needs_context", "privacy_sensitive"],
        "tone": "caution",
        "signal_type": "boundary",
    },
    "off the record": {
        "meaning": "A marker that the speaker does not want the next lines treated as public. On a live stream this can be a joke or a real request; default to not publishing.",
        "clip_weight": 0,
        "flags": ["needs_context", "privacy_sensitive"],
        "tone": "caution",
    },
    "DMCA": {
        "meaning": "Shorthand for a copyright takedown risk, usually when unauthorized music or video is in the stream. Treat nearby moments as copyright-sensitive.",
        "flags": ["copyright_risk"],
        "sources": [TWITCH_MUSIC],
        "verification": "adjusted",
        "tone": "caution",
        "clip_weight": 1,
    },
    "copyright strike": {
        "meaning": "A formal penalty on a channel for using protected audio or video without permission. A caution cue, not a hype cue.",
        "flags": ["copyright_risk"],
        "sources": [TWITCH_MUSIC, YT_REUSED],
        "verification": "adjusted",
        "tone": "caution",
        "clip_weight": 1,
    },
    "fair use": {
        "meaning": "A legal idea people cite when they use part of someone else's work for commentary or education. It is not a guarantee that a clip is safe to post.",
        "flags": ["copyright_risk", "needs_context"],
        "sources": [YT_REUSED],
        "verification": "adjusted",
        "tone": "caution",
        "clip_weight": 1,
    },
    "react": {
        "meaning": "Watching someone else's video or event on stream and talking over it. The creator's face and comments are the clip; the source footage may be claimed or treated as reused content.",
        "flags": ["copyright_risk", "needs_context"],
        "sources": [YT_REUSED],
        "verification": "adjusted",
    },
    "watch party": {
        "meaning": "A group watch of a game, show, or stream, with live reactions. Fun for clips of the watchers, risky if the licensed broadcast fills the frame.",
        "flags": ["copyright_risk"],
        "sources": [YT_REUSED],
        "verification": "adjusted",
    },
    "blind reaction": {
        "meaning": "A first watch with no preview or spoilers, so the surprise is the point of the clip.",
        "flags": ["copyright_risk"],
    },
    "pause and react": {
        "meaning": "Stopping the source video to talk about what just happened. A natural in-point for a reaction clip.",
        "flags": ["copyright_risk"],
    },
    "crowd singalong": {
        "meaning": "The audience sings the track with the performer. High energy, and the recorded song is often copyrighted.",
        "flags": ["copyright_risk"],
        "sources": [TWITCH_MUSIC],
        "verification": "adjusted",
    },
    "drop the beat": {
        "meaning": "A cue that the rhythm or bass is about to hit, in a DJ set, cover, or live show.",
        "flags": ["copyright_risk"],
    },
    "set closer": {
        "meaning": "The last song or number in a set. A natural end-point for a music clip.",
        "flags": ["copyright_risk"],
    },
    "personal best": {
        "genres": ["speedrun", "irl_outdoors_fishing", "irl_fitness_gym"],
        "meaning": "The speaker's best result so far in a category, lift, or catch, even if it is not a world record.",
        "example_caption": "New personal best on the last attempt.",
        "signal_type": "reveal",
        "clip_weight": 5,
        "tone": "hype",
    },
    "that's a toad": {
        "meaning": "Fishing slang for a very large fish, especially a big bass. A landing or hookset reveal.",
        "example_caption": "Look at the size of that one. That's a toad.",
        "tone": "hype",
    },
    "drag screaming": {
        "meaning": "The reel's drag is peeling line fast, usually because a fish is running. Mid-fight hype; keep the clip through the landing or the loss.",
        "example_caption": "The drag is screaming, fish on.",
    },
    "is that a misprint": {
        "tone": "chill",
        "meaning": "A question during an unboxing or card opening when a print error might make the item unusual or valuable.",
        "example_caption": "Wait, is that a misprint?",
    },
    "to make a long story short": {
        "signal_type": "story_beat",
        "clip_weight": 4,
        "meaning": "A pivot that skips the long version and jumps toward the result. Start here if you want the payoff, or start earlier if the setup is the joke.",
    },
    "don't try this at home": {
        "signal_type": "teaching",
        "clip_weight": 3,
        "tone": "caution",
        "flags": ["safety_sensitive", "needs_context"],
        "meaning": "A warning before a risky demonstration, often in cooking or stunts. Keep the warning in the clip if you show the action.",
    },
    "backseating": {
        "signal_type": "context",
        "clip_weight": 2,
        "tone": "sarcastic",
        "meaning": "Viewers telling the creator how to play, cook, or run the stream without being asked. Often leads to a rant or a boundary joke.",
    },
    "stream sniper": {
        "flags": ["privacy_sensitive", "safety_sensitive"],
        "tone": "caution",
        "meaning": "Someone uses the live broadcast to find the streamer in the real world, or appears in game after watching the stream. A tension cue; be careful with location details in titles.",
        "sources": [TWITCH_CG],
        "verification": "adjusted",
    },
    "face reveal": {
        "flags": ["privacy_sensitive", "needs_context"],
        "meaning": "The moment a creator, guest, or surprise person is shown on camera for the first time in that context. Only clip it if it was clearly meant to be public.",
    },
    "hot mic": {
        "flags": ["privacy_sensitive", "needs_context"],
        "tone": "caution",
        "clip_weight": 2,
        "meaning": "A microphone is live when the speaker did not mean to be heard. Do not publish if it exposes a private conversation or personal data.",
    },
    "blur that": {
        "flags": ["privacy_sensitive"],
        "tone": "caution",
        "clip_weight": -4,
        "meaning": "A request to hide something on screen, such as a name, address, or license plate. Skip the window, or blur it before any clip leaves the app.",
        "sources": [TWITCH_CG],
        "verification": "adjusted",
    },
    "not for the VOD": {
        "flags": ["privacy_sensitive"],
        "tone": "caution",
        "clip_weight": -5,
        "meaning": "The speaker marks the moment as off limits for recordings and clips. Do not clip or publish it.",
    },
    "cut that out": {
        "flags": ["privacy_sensitive", "needs_context"],
        "tone": "caution",
        "clip_weight": -4,
        "meaning": "A request to remove something from the recording. If it is a real privacy or safety ask, do not publish the preceding seconds.",
    },
    "pulling over": {
        "flags": ["safety_sensitive"],
        "tone": "chill",
        "meaning": "A driving streamer is stopping the vehicle. A natural cut point after a tense moment, and a safer place to handle chat or the camera.",
        "sources": [TWITCH_CG],
        "verification": "adjusted",
    },
    "VAR check": {
        "meaning": "A video-assistant-referee review in soccer, usually of a goal, penalty, or red card. Tension builds until the call is announced.",
        "example_caption": "Late VAR check in stoppage time.",
    },
    "plant the spike": {
        "meaning": "Placing the objective device in a tactical shooter, which starts a timer and forces the other side to retake or defuse.",
        "example_caption": "Last-second spike plant under pressure.",
    },
    "jumpscare": {
        "meaning": "A sudden fright in a horror game or video, often after a quiet stretch. Start the clip in the silence before it, and keep the reaction after it.",
        "example_caption": "Jumpscare right after he said it was safe.",
    },
    "anyway": {
        "meaning": "A pivot word used to close a tangent and move on. A strong out-point: end the clip just before it, on the finished thought.",
        "tone": "chill",
        "clip_weight": 2,
    },
    "I had to pause": {
        "term_fix": None,
    },
}

# Light cleanup applied when no full meaning override exists.
FLUFF_SUBS = [
    (re.compile(r", making chat go wild\.?", re.I), "."),
    (re.compile(r" for a mind-blowing multi-kill clip", re.I), ""),
    (re.compile(r", often with high-stakes screaming", re.I), ""),
    (re.compile(r", causing chat laughter", re.I), "."),
    (re.compile(r", vital for instant-kill clips", re.I), ""),
    (re.compile(r"\bviral\s+", re.I), ""),
    (re.compile(r"\bviral\b", re.I), ""),
    (re.compile(r"Perfect transcript trigger for clipping the climax of a story\.", re.I), "Often marks the turn of a story; keep the clip through the payoff."),
    (re.compile(r"Ideal setup signal for beginning a clip\.", re.I), "A natural in-point; keep the clip through what follows."),
    (re.compile(r"Elite clip in-point\.", re.I), "A natural in-point for a story clip."),
    (re.compile(r"\s{2,}", re.I), " "),
]


def clean_meaning(text: str) -> str:
    s = text.strip()
    for pat, rep in FLUFF_SUBS:
        s = pat.sub(rep, s)
    s = re.sub(r"\s+\.", ".", s)
    s = re.sub(r"\.\.+", ".", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    if s and s[-1] not in ".!?":
        s += "."
    return s


def clean_caption(text: str) -> str:
    s = text.strip()
    s = s.replace("God tier ", "").replace("Disgusting ", "").replace("Illegal ", "")
    s = s.replace("The ultimate ", "").replace("Unreal ", "").replace(" in 4K", "")
    s = s.replace("An elite ", "An ")
    if len(s) > 160:
        s = s[:157].rstrip() + "."
    return s


def slugify(term: str) -> str:
    s = term.lower()
    s = s.replace("'", "").replace("’", "")
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s or "term"


def map_category(item: dict) -> str:
    genres = item.get("genres") or ["any"]
    primary = genres[0]
    if item.get("term") in HOT_TAKE_TERMS or item.get("signal_type") == "hot_take":
        return "gen_z_alpha"
    if primary in GAMING or (set(genres) & GAMING and not (set(genres) & REACTIONISH) and primary != "any"):
        if primary in GAMING:
            return "gaming_stream"
    if primary in REACTIONISH:
        return "reaction_hype"
    if primary == "any":
        if item.get("signal_type") in {"hype", "punchline", "reveal", "fail", "quotable"}:
            return "reaction_hype"
        if item.get("signal_type") == "hot_take":
            return "gen_z_alpha"
        return "coffee_chill"
    if set(genres) & GAMING and item.get("signal_type") in {"skill_play", "fail", "setup", "hype"}:
        return "gaming_stream"
    return "coffee_chill"


def plat_notes(override: dict | None) -> dict:
    if override and override.get("platform_notes"):
        return dict(override["platform_notes"])
    return dict(EMPTY_PLAT)


HAND_NEW = [
    {
        "term": "we're lost",
        "meaning": "The speaker admits they no longer know where they are on a walk or trip. Funny or slightly tense; start a few seconds earlier to catch the wrong turn.",
        "example_caption": "We were confident, and now we're lost.",
        "category_kind": "clip_signal",
        "genres": ["irl_travel_walking"],
        "signal_type": "fail",
        "clip_weight": 4,
        "tone": "funny",
        "freshness": "evergreen",
    },
    {
        "term": "wrong turn",
        "meaning": "They took a path or exit they did not mean to take. Often the setup for getting lost, or for finding something unexpected.",
        "example_caption": "One wrong turn and the whole route changed.",
        "category_kind": "clip_signal",
        "genres": ["irl_travel_walking", "irl_driving"],
        "signal_type": "setup",
        "clip_weight": 3,
        "tone": "funny",
        "freshness": "evergreen",
    },
    {
        "term": "street food",
        "meaning": "A stop for food from a stall, cart, or window. Clip the order, the first bite, and the verdict, not the long walk-up.",
        "example_caption": "Street food stop, first bite reaction.",
        "category_kind": "genre_jargon",
        "genres": ["irl_travel_walking", "cooking"],
        "signal_type": "reveal",
        "clip_weight": 3,
        "tone": "chill",
        "freshness": "evergreen",
    },
    {
        "term": "the line is around the block",
        "meaning": "The wait or crowd is much bigger than expected. Works as a hook if the payoff is getting in, giving up, or a surprise at the front.",
        "example_caption": "The line is around the block for this place.",
        "category_kind": "clip_signal",
        "genres": ["irl_travel_walking", "irl_events_concerts", "irl_shopping_unboxing"],
        "signal_type": "setup",
        "clip_weight": 3,
        "tone": "hype",
        "freshness": "evergreen",
    },
    {
        "term": "is this even open",
        "meaning": "Uncertainty at a door, shutter, or gate. A short awkward beat that often pays off with a yes, a no, or a confusing sign.",
        "example_caption": "Walked up to the door and... is this even open?",
        "category_kind": "clip_signal",
        "genres": ["irl_travel_walking", "irl_shopping_unboxing"],
        "signal_type": "question",
        "clip_weight": 3,
        "tone": "funny",
        "freshness": "evergreen",
    },
    {
        "term": "catch and release",
        "meaning": "The fish is going back in the water after the landing. End the clip after a clean release, and do not linger on rough handling.",
        "example_caption": "Personal best, then a clean catch and release.",
        "category_kind": "genre_jargon",
        "genres": ["irl_outdoors_fishing"],
        "signal_type": "story_beat",
        "clip_weight": 3,
        "tone": "chill",
        "freshness": "evergreen",
    },
    {
        "term": "it jumped",
        "meaning": "The fish left the water during the fight. High-energy mid-fight cue; keep the hookset or the landing in the same clip.",
        "example_caption": "It jumped and the whole boat lost it.",
        "category_kind": "clip_signal",
        "genres": ["irl_outdoors_fishing"],
        "signal_type": "hype",
        "clip_weight": 5,
        "tone": "hype",
        "freshness": "evergreen",
    },
    {
        "term": "we lost it",
        "meaning": "The fish came off the line, or a catch got away at the net. A strong fail payoff; include a few seconds of the fight first.",
        "example_caption": "Right at the boat, and we lost it.",
        "category_kind": "clip_signal",
        "genres": ["irl_outdoors_fishing"],
        "signal_type": "fail",
        "clip_weight": 5,
        "tone": "funny",
        "freshness": "evergreen",
    },
    {
        "term": "last cast",
        "meaning": "A final attempt, usually after a slow stretch. Treat it as a setup; the clip needs whatever that cast produces.",
        "example_caption": "Last cast of the day, and it happened.",
        "category_kind": "genre_jargon",
        "genres": ["irl_outdoors_fishing"],
        "signal_type": "setup",
        "clip_weight": 4,
        "tone": "hype",
        "freshness": "evergreen",
    },
    {
        "term": "encore",
        "meaning": "The crowd wants another song, or the performer comes back out. A natural in-point; venue audio may still be copyrighted.",
        "example_caption": "The encore no one was ready for.",
        "category_kind": "genre_jargon",
        "genres": ["irl_events_concerts", "music"],
        "signal_type": "setup",
        "clip_weight": 4,
        "tone": "hype",
        "freshness": "evergreen",
        "flags": ["copyright_risk"],
        "sources": [TWITCH_MUSIC],
        "verification": "adjusted",
    },
    {
        "term": "they're coming back out",
        "meaning": "The act is returning to the stage, usually for an encore or a guest. Setup for the first notes that follow.",
        "example_caption": "They're coming back out for one more.",
        "category_kind": "clip_signal",
        "genres": ["irl_events_concerts"],
        "signal_type": "setup",
        "clip_weight": 4,
        "tone": "hype",
        "freshness": "evergreen",
        "flags": ["copyright_risk"],
    },
    {
        "term": "the drop is coming",
        "meaning": "A warning that a beat, bass, or lighting change is about to hit. Start just before it, and watch copyright on the track.",
        "example_caption": "Wait for it, the drop is coming.",
        "category_kind": "clip_signal",
        "genres": ["irl_events_concerts", "music"],
        "signal_type": "setup",
        "clip_weight": 5,
        "tone": "hype",
        "freshness": "evergreen",
        "flags": ["copyright_risk"],
        "sources": [TWITCH_MUSIC],
        "verification": "adjusted",
    },
    {
        "term": "rack it",
        "meaning": "A call to put the bar back on the supports, often at the end of a hard set or a failed lift. A natural out-point.",
        "example_caption": "Last rep, then rack it.",
        "category_kind": "genre_jargon",
        "genres": ["irl_fitness_gym"],
        "signal_type": "boundary",
        "clip_weight": 3,
        "tone": "hype",
        "freshness": "evergreen",
    },
    {
        "term": "last rep",
        "meaning": "The speaker is on the final repetition of a set. Keep the clip through the lockout or the fail.",
        "example_caption": "Last rep, and it still went up.",
        "category_kind": "genre_jargon",
        "genres": ["irl_fitness_gym"],
        "signal_type": "setup",
        "clip_weight": 4,
        "tone": "hype",
        "freshness": "evergreen",
    },
    {
        "term": "failed the lift",
        "meaning": "The weight did not go up. Include the attempt and a safe rerack, not only the drop.",
        "example_caption": "Failed the lift at the lockout.",
        "category_kind": "clip_signal",
        "genres": ["irl_fitness_gym"],
        "signal_type": "fail",
        "clip_weight": 4,
        "tone": "funny",
        "freshness": "evergreen",
        "flags": ["safety_sensitive"],
    },
    {
        "term": "form check",
        "meaning": "A request or offer to look at lifting technique. Usually a calmer teaching clip, not a max-effort highlight.",
        "example_caption": "Form check on the first warm-up set.",
        "category_kind": "genre_jargon",
        "genres": ["irl_fitness_gym"],
        "signal_type": "teaching",
        "clip_weight": 2,
        "tone": "chill",
        "freshness": "evergreen",
    },
    {
        "term": "look at the price",
        "meaning": "A shock at the cost of an item, high or low. A good hook if the item itself is shown right after.",
        "example_caption": "Look at the price on this thing.",
        "category_kind": "clip_signal",
        "genres": ["irl_shopping_unboxing", "irl_travel_walking"],
        "signal_type": "reveal",
        "clip_weight": 4,
        "tone": "hype",
        "freshness": "evergreen",
    },
    {
        "term": "recalculating",
        "meaning": "The GPS is rerouting, usually after a missed exit or a wrong turn. A low-stakes comedy cue, not a driving stunt.",
        "example_caption": "Missed the exit, and now it's recalculating.",
        "category_kind": "clip_signal",
        "genres": ["irl_driving", "irl_travel_walking"],
        "signal_type": "punchline",
        "clip_weight": 3,
        "tone": "funny",
        "freshness": "evergreen",
    },
    {
        "term": "that was close",
        "meaning": "A brief scare in traffic, on a walk, or during a catch. Clip the reaction, and do not present unsafe driving as the highlight.",
        "example_caption": "That was close, but we were already stopped.",
        "category_kind": "clip_signal",
        "genres": ["irl_driving", "irl_travel_walking", "irl_outdoors_fishing"],
        "signal_type": "fail",
        "clip_weight": 3,
        "tone": "caution",
        "freshness": "evergreen",
        "flags": ["safety_sensitive"],
        "sources": [TWITCH_CG],
        "verification": "adjusted",
    },
    {
        "term": "eyes on the road",
        "meaning": "A reminder, often from a passenger or the streamer, to watch the road. A safety cue, not entertainment.",
        "example_caption": "",
        "category_kind": "clip_signal",
        "genres": ["irl_driving"],
        "signal_type": "boundary",
        "clip_weight": -1,
        "tone": "caution",
        "freshness": "evergreen",
        "flags": ["safety_sensitive"],
        "sources": [TWITCH_CG],
        "verification": "adjusted",
        "platform_notes": {
            "youtube": "",
            "tiktok": "",
            "instagram": "",
            "twitch": "Reading chat or handling a device for a prolonged period while driving is not allowed on Twitch.",
            "kick": "",
            "x": "",
        },
    },
]


def normalize_item(raw: dict) -> dict:
    term = raw["term"]
    p = PATCH.get(term, {})
    meaning = p.get("meaning", clean_meaning(raw["meaning"]))
    caption = p.get("example_caption", clean_caption(raw.get("example_caption") or ""))
    if len(meaning) > 280:
        meaning = meaning[:277].rstrip() + "."
    flags = list(p.get("flags", raw.get("flags") or []))
    # de-dupe flags, keep order
    seen_f = set()
    flags = [f for f in flags if not (f in seen_f or seen_f.add(f))]
    sources = p.get("sources", raw.get("sources") or [])
    # raw sources may already be {label,url}
    clean_src = []
    for s in sources:
        if isinstance(s, dict) and s.get("label") and isinstance(s.get("url"), str):
            clean_src.append({"label": s["label"], "url": s["url"]})
    genres = list(p.get("genres", raw.get("genres") or ["any"]))
    # unique, stable
    gseen = set()
    genres = [g for g in genres if g in GENRE_ENUM and not (g in gseen or gseen.add(g))]
    if not genres:
        genres = ["any"]
    item = {
        "term": term,
        "meaning": meaning,
        "example_caption": caption,
        "entry_kind": raw.get("category") if raw.get("category") in {"genre_jargon", "clip_signal"} else raw.get("category_kind", "genre_jargon"),
        "genres": genres,
        "signal_type": p.get("signal_type", raw.get("signal_type", "context")),
        "clip_weight": int(p.get("clip_weight", raw.get("clip_weight", 2))),
        "tone": p.get("tone", raw.get("tone", "chill")),
        "freshness": p.get("freshness", raw.get("freshness", "evergreen")),
        "flags": flags,
        "sources": clean_src,
        "verification": p.get("verification", raw.get("verification", "unverified")),
        "safety_tier": p.get("safety_tier", "safe_everywhere"),
        "platform_notes": plat_notes(p),
    }
    if item["tone"] not in {"hype", "funny", "chill", "sarcastic", "affectionate", "caution"}:
        item["tone"] = "chill"
    if item["signal_type"] not in SIGNAL_ENUM:
        item["signal_type"] = "context"
    if not -5 <= item["clip_weight"] <= 5:
        item["clip_weight"] = max(-5, min(5, item["clip_weight"]))
    item["pog_category"] = map_category(item)
    return item


def to_term_record(item: dict, used_ids: set[str]) -> dict:
    cat = item["pog_category"]
    base = slugify(item["term"])
    tid = f"slang.{cat}.{base}"
    n = 2
    while tid in used_ids:
        tid = f"slang.{cat}.{base}_{n}"
        n += 1
    used_ids.add(tid)
    rec = {
        "id": tid,
        "term": item["term"],
        "meaning": item["meaning"],
        "example_caption": item["example_caption"],
        "category": cat,
        "tone": item["tone"],
        "safety_tier": item["safety_tier"],
        "platform_notes": item["platform_notes"],
        "freshness": item["freshness"],
        "flags": item["flags"],
        "sources": item["sources"],
        "added": TODAY,
        "updated": TODAY,
        "entry_version": ENTRY_VER,
        "verification": item["verification"],
        "entry_kind": item["entry_kind"] if item["entry_kind"] in {"genre_jargon", "clip_signal"} else "genre_jargon",
        "genres": item["genres"],
        "signal_type": item["signal_type"],
        "clip_weight": item["clip_weight"],
    }
    return rec


def extend_schema(schema: dict) -> dict:
    s = copy.deepcopy(schema)
    s["description"] = (
        "Versioned lexicon of creator and streamer slang, plus genre jargon and transcript clip signals, "
        "for on-device title writing and highlight detection. Pogdex is an open stream and Gen Z slang index used by Crema Clip. "
        "Definitions must be original wording, not copied from dictionaries."
    )
    term = s["$defs"]["term"]
    term["properties"]["flags"]["items"]["enum"] = FLAG_ENUM
    term["properties"]["entry_kind"] = {
        "type": "string",
        "enum": ["genre_jargon", "clip_signal"],
        "description": "Optional. genre_jargon is vocabulary for a content type; clip_signal is a spoken phrase or pattern that helps find or trim a clip. Omitted on older slang-only rows.",
    }
    term["properties"]["genres"] = {
        "type": "array",
        "uniqueItems": True,
        "items": {"type": "string", "enum": GENRE_ENUM},
        "description": "Optional. Content types where the term is most useful. Omit on older general slang rows, or use any.",
    }
    term["properties"]["signal_type"] = {
        "type": "string",
        "enum": SIGNAL_ENUM,
        "description": "Optional. The role of a hit in clip scoring and in/out point selection.",
    }
    term["properties"]["clip_weight"] = {
        "type": "integer",
        "minimum": -5,
        "maximum": 5,
        "description": "Optional. How strongly a transcript or chat hit should move a clip score. Negative weights mark do-not-publish or dead-air boundaries.",
    }
    # still additionalProperties false; new fields are listed above and are not required
    return s


def patch_validator(src: str) -> str:
    # Extend flag handling is automatic because flags come from schema props.
    # Add validation for optional fields after the flags/sources block.
    needle = '        if not semver_re.match(str(t.get("entry_version", ""))):\n            errors.append(f"{prefix}: bad entry_version")\n'
    insert = '''        if not semver_re.match(str(t.get("entry_version", ""))):
            errors.append(f"{prefix}: bad entry_version")
        # Optional v0.2 fields: validate only when present.
        if "entry_kind" in t:
            if t.get("entry_kind") not in props.get("entry_kind", {}).get("enum", ()):
                errors.append(f"{prefix}: bad entry_kind")
        if "genres" in t:
            allowed_g = set(props.get("genres", {}).get("items", {}).get("enum", ()))
            genres = t.get("genres")
            if (
                not isinstance(genres, list)
                or len(genres) != len(set(genres))
                or any(g not in allowed_g for g in genres)
            ):
                errors.append(f"{prefix}: bad genres")
        if "signal_type" in t:
            if t.get("signal_type") not in props.get("signal_type", {}).get("enum", ()):
                errors.append(f"{prefix}: bad signal_type")
        if "clip_weight" in t:
            w = t.get("clip_weight")
            if not isinstance(w, int) or isinstance(w, bool) or w < -5 or w > 5:
                errors.append(f"{prefix}: bad clip_weight")
'''
    if needle not in src:
        raise SystemExit("validator needle not found")
    return src.replace(needle, insert, 1)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    existing = json.loads((REPO / "slang.json").read_text(encoding="utf-8"))
    raw = json.loads((WORK / "final_terms_raw.json").read_text(encoding="utf-8"))
    exist_norm = {re.sub(r"[^a-z0-9]+", " ", t["term"].lower()).strip() for t in existing["terms"]}

    merged_items = []
    seen = set(exist_norm)
    for row in raw:
        item = normalize_item(row)
        key = re.sub(r"[^a-z0-9]+", " ", item["term"].lower()).strip()
        if key in seen:
            continue
        seen.add(key)
        merged_items.append(item)
    for row in HAND_NEW:
        item = normalize_item(row)
        key = re.sub(r"[^a-z0-9]+", " ", item["term"].lower()).strip()
        if key in seen:
            continue
        seen.add(key)
        merged_items.append(item)

    used_ids = {t["id"] for t in existing["terms"]}
    new_records = [to_term_record(i, used_ids) for i in merged_items]

    out = {
        "version": VERSION,
        "updated": TODAY,
        "license": existing["license"],
        "terms": existing["terms"] + new_records,
    }

    schema = json.loads((REPO / "slang.schema.json").read_text(encoding="utf-8"))
    new_schema = extend_schema(schema)
    (REPO / "slang.schema.json").write_text(json.dumps(new_schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (REPO / "slang.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    val_path = REPO / "tools" / "validate_slang.py"
    val_src = val_path.read_text(encoding="utf-8")
    val_path.write_text(patch_validator(val_src), encoding="utf-8")

    sums = (
        f"{sha256(REPO / 'slang.json')}  slang.json\n"
        f"{sha256(REPO / 'slang.schema.json')}  slang.schema.json\n"
    )
    (REPO / "SHA256SUMS").write_text(sums, encoding="utf-8")

    # stats sidecar for the write-up
    from collections import Counter

    stats = {
        "existing": len(existing["terms"]),
        "added": len(new_records),
        "total": len(out["terms"]),
        "by_genre": dict(Counter(g for t in new_records for g in t.get("genres", []))),
        "by_entry_kind": dict(Counter(t["entry_kind"] for t in new_records)),
        "by_signal": dict(Counter(t["signal_type"] for t in new_records)),
        "by_category": dict(Counter(t["category"] for t in new_records)),
        "by_safety": dict(Counter(t["safety_tier"] for t in out["terms"])),
        "new_limited": [t["term"] for t in new_records if t["safety_tier"] != "safe_everywhere"],
        "negative_weight": [t["term"] for t in new_records if t["clip_weight"] < 0],
        "terms": [t["term"] for t in new_records],
    }
    (WORK / "merge_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"existing={stats['existing']} added={stats['added']} total={stats['total']}")
    print("genres", stats["by_genre"])
    print("limited", stats["new_limited"])
    print("neg", stats["negative_weight"])


if __name__ == "__main__":
    main()
