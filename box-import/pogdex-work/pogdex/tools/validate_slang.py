#!/usr/bin/env python3
"""Validate slang.json against slang.schema.json (no third-party deps)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def find_root(cli_json: Path | None = None) -> Path:
    """Resolve the directory that contains slang.json and slang.schema.json."""
    candidates: list[Path] = []
    if cli_json is not None:
        candidates.append(cli_json if cli_json.is_dir() else cli_json.parent)
    here = Path(__file__).resolve().parent
    candidates.extend([here.parent, here, Path.cwd()])
    for cand in candidates:
        if (cand / "slang.json").is_file() and (cand / "slang.schema.json").is_file():
            return cand
    return candidates[0] if candidates else Path.cwd()


def main() -> int:
    cli = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    root = find_root(cli)
    schema_path = root / "slang.schema.json"
    data_path = cli if (cli is not None and cli.is_file()) else root / "slang.json"

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    data = json.loads(data_path.read_text(encoding="utf-8"))
    term_schema = schema["$defs"]["term"]
    props = term_schema["properties"]
    required = term_schema["required"]
    errors: list[str] = []

    id_re = re.compile(props["id"]["pattern"])
    date_re = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
    semver_re = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
    plats = ("youtube", "tiktok", "instagram", "twitch", "kick", "x")
    blocked_tiers = {"avoid", "do_not_emit", "blocked"}
    blocked_cats = {"do_not_emit", "avoid", "blocked"}

    if not isinstance(data, dict):
        print("top level must be an object", file=sys.stderr)
        return 1
    extra = set(data) - set(schema["properties"])
    missing = set(schema["required"]) - set(data)
    if extra:
        errors.append(f"top-level extra keys: {sorted(extra)}")
    if missing:
        errors.append(f"top-level missing keys: {sorted(missing)}")
    if not semver_re.match(str(data.get("version", ""))):
        errors.append("invalid version")
    if not date_re.match(str(data.get("updated", ""))):
        errors.append("invalid updated date")
    if not isinstance(data.get("license", ""), str):
        errors.append("license must be a string")
    terms = data.get("terms")
    if not isinstance(terms, list) or not terms:
        errors.append("terms must be a non-empty array")
        _report(errors)
        return 1

    seen: set[str] = set()
    for i, t in enumerate(terms):
        prefix = t.get("id", f"index {i}") if isinstance(t, dict) else f"index {i}"
        if not isinstance(t, dict):
            errors.append(f"{prefix}: not an object")
            continue
        miss = [k for k in required if k not in t]
        more = set(t) - set(props)
        if miss:
            errors.append(f"{prefix}: missing {miss}")
        if more:
            errors.append(f"{prefix}: extra {sorted(more)}")
        tid = t.get("id", "")
        if not isinstance(tid, str) or not id_re.match(tid):
            errors.append(f"{prefix}: bad id")
        elif tid in seen:
            errors.append(f"{prefix}: duplicate id")
        else:
            seen.add(tid)
        term = t.get("term", "")
        if not isinstance(term, str) or not (1 <= len(term) <= 64):
            errors.append(f"{prefix}: bad term")
        meaning = t.get("meaning", "")
        if not isinstance(meaning, str) or not (1 <= len(meaning) <= 280):
            errors.append(f"{prefix}: bad meaning")
        example = t.get("example_caption", "")
        if not isinstance(example, str) or len(example) > 160:
            errors.append(f"{prefix}: bad example_caption")
        for field, enum_key in (
            ("category", "category"),
            ("tone", "tone"),
            ("safety_tier", "safety_tier"),
            ("freshness", "freshness"),
            ("verification", "verification"),
        ):
            if t.get(field) not in props[enum_key]["enum"]:
                errors.append(f"{prefix}: bad {field}")
        # Public dataset must never include a blocklist.
        if str(t.get("safety_tier", "")).lower() in blocked_tiers:
            errors.append(f"{prefix}: blocklist safety_tier is not allowed in this repo")
        if str(t.get("category", "")).lower() in blocked_cats:
            errors.append(f"{prefix}: blocklist category is not allowed in this repo")
        pn = t.get("platform_notes")
        if not isinstance(pn, dict) or set(pn) != set(plats) or any(not isinstance(v, str) for v in pn.values()):
            errors.append(f"{prefix}: bad platform_notes")
        flags = t.get("flags")
        allowed_flags = set(props["flags"]["items"]["enum"])
        if not isinstance(flags, list) or len(flags) != len(set(flags)) or any(f not in allowed_flags for f in flags):
            errors.append(f"{prefix}: bad flags")
        sources = t.get("sources")
        if not isinstance(sources, list):
            errors.append(f"{prefix}: bad sources")
        else:
            for s in sources:
                if not isinstance(s, dict) or set(s) != {"label", "url"} or not s.get("label") or not isinstance(s.get("url"), str):
                    errors.append(f"{prefix}: bad source entry")
                    break
        if not date_re.match(str(t.get("added", ""))) or not date_re.match(str(t.get("updated", ""))):
            errors.append(f"{prefix}: bad added/updated")
        if not semver_re.match(str(t.get("entry_version", ""))):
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

    if errors:
        _report(errors)
        return 1
    print(f"OK {len(terms)} terms in {data_path}")
    return 0


def _report(errors: list[str]) -> None:
    print(f"FAILED ({len(errors)} errors)", file=sys.stderr)
    for e in errors[:80]:
        print(f" - {e}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
