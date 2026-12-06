#!/usr/bin/env python3
"""Validate slang.json against slang.schema.json (no third-party deps)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
SEMVER_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
PLATFORMS = ("youtube", "tiktok", "instagram", "twitch", "kick", "x")
BLOCKED_TIERS = frozenset({"avoid", "do_not_emit", "blocked"})
BLOCKED_CATS = frozenset({"do_not_emit", "avoid", "blocked"})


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


def validate_term(
    t: Any,
    schema: dict[str, Any],
    *,
    seen: set[str] | None = None,
    prefix: str | None = None,
) -> list[str]:
    """Validate a single term object against slang.schema.json $defs.term."""
    term_schema = schema["$defs"]["term"]
    props = term_schema["properties"]
    required = term_schema["required"]
    id_re = re.compile(props["id"]["pattern"])
    allowed_flags = set(props["flags"]["items"]["enum"])
    errors: list[str] = []

    if prefix is None:
        prefix = t.get("id", "term") if isinstance(t, dict) else "term"

    if not isinstance(t, dict):
        return [f"{prefix}: not an object"]

    miss = [k for k in required if k not in t]
    more = set(t) - set(props)
    if miss:
        errors.append(f"{prefix}: missing {miss}")
    if more:
        errors.append(f"{prefix}: extra {sorted(more)}")

    tid = t.get("id", "")
    if not isinstance(tid, str) or not id_re.match(tid):
        errors.append(f"{prefix}: bad id")
    elif seen is not None:
        if tid in seen:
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
    if str(t.get("safety_tier", "")).lower() in BLOCKED_TIERS:
        errors.append(f"{prefix}: blocklist safety_tier is not allowed in this repo")
    if str(t.get("category", "")).lower() in BLOCKED_CATS:
        errors.append(f"{prefix}: blocklist category is not allowed in this repo")

    pn = t.get("platform_notes")
    if (
        not isinstance(pn, dict)
        or set(pn) != set(PLATFORMS)
        or any(not isinstance(v, str) for v in pn.values())
    ):
        errors.append(f"{prefix}: bad platform_notes")

    flags = t.get("flags")
    if (
        not isinstance(flags, list)
        or any(not isinstance(f, str) or f not in allowed_flags for f in flags)
        or len(flags) != len(set(flags))
    ):
        errors.append(f"{prefix}: bad flags")

    sources = t.get("sources")
    if not isinstance(sources, list):
        errors.append(f"{prefix}: bad sources")
    else:
        for s in sources:
            if (
                not isinstance(s, dict)
                or set(s) != {"label", "url"}
                or not isinstance(s.get("label"), str)
                or not s["label"]
                or not isinstance(s.get("url"), str)
            ):
                errors.append(f"{prefix}: bad source entry")
                break

    added = t.get("added")
    updated = t.get("updated")
    if (
        not isinstance(added, str)
        or not DATE_RE.match(added)
        or not isinstance(updated, str)
        or not DATE_RE.match(updated)
    ):
        errors.append(f"{prefix}: bad added/updated")

    entry_version = t.get("entry_version")
    if not isinstance(entry_version, str) or not SEMVER_RE.match(entry_version):
        errors.append(f"{prefix}: bad entry_version")

    return errors


def validate_lexicon(data: Any, schema: dict[str, Any]) -> list[str]:
    """Validate a full slang.json document against slang.schema.json."""
    if not isinstance(data, dict):
        return ["top level must be an object"]

    errors: list[str] = []
    extra = set(data) - set(schema["properties"])
    missing = set(schema["required"]) - set(data)
    if extra:
        errors.append(f"top-level extra keys: {sorted(extra)}")
    if missing:
        errors.append(f"top-level missing keys: {sorted(missing)}")

    version = data.get("version")
    if not isinstance(version, str) or not SEMVER_RE.match(version):
        errors.append("invalid version")

    updated = data.get("updated")
    if not isinstance(updated, str) or not DATE_RE.match(updated):
        errors.append("invalid updated date")

    if not isinstance(data.get("license"), str):
        errors.append("license must be a string")

    terms = data.get("terms")
    if not isinstance(terms, list) or not terms:
        errors.append("terms must be a non-empty array")
        return errors

    seen: set[str] = set()
    for i, t in enumerate(terms):
        prefix = t.get("id", f"index {i}") if isinstance(t, dict) else f"index {i}"
        errors.extend(validate_term(t, schema, seen=seen, prefix=prefix))

    return errors


def main() -> int:
    cli = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    root = find_root(cli)
    schema_path = root / "slang.schema.json"
    data_path = cli if (cli is not None and cli.is_file()) else root / "slang.json"

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    data = json.loads(data_path.read_text(encoding="utf-8"))

    errors = validate_lexicon(data, schema)
    if errors:
        _report(errors)
        return 1
    print(f"OK {len(data['terms'])} terms in {data_path}")
    return 0


def _report(errors: list[str]) -> None:
    print(f"FAILED ({len(errors)} errors)", file=sys.stderr)
    for e in errors[:80]:
        print(f" - {e}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
