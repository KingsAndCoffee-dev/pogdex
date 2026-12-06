#!/usr/bin/env python3
"""Monday weekly-refresh validation gate for Pogdex term cards (stdlib only).

Runs three checks, failing loudly with the offending card path:
  1. SCHEMA   - every card compiles to a term passing slang.schema.json
  2. SOURCE   - verification / sources consistency
  3. KEEP-OUT - strict schema enum enforcement + configurable terms/_meta.md keep-out list
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import term_card  # noqa: E402
import validate_slang  # noqa: E402

_HTTP_PREFIXES = ("http://", "https://")


def _validate_meta(meta: term_card.LexiconMeta) -> list[str]:
    errors: list[str] = []
    if not validate_slang.SEMVER_RE.match(meta.version):
        errors.append(
            f"[SCHEMA] terms/_meta.md: invalid version {meta.version!r} (expected semver)"
        )
    if not validate_slang.DATE_RE.match(meta.updated):
        errors.append(
            f"[SCHEMA] terms/_meta.md: invalid updated {meta.updated!r} (expected YYYY-MM-DD)"
        )
    if not isinstance(meta.license, str) or not meta.license.strip():
        errors.append("[SCHEMA] terms/_meta.md: license must be a non-empty string")
    return errors


def _check_card_path(card: term_card.ParsedCard, root: Path) -> list[str]:
    rel = card.path.relative_to(root).as_posix()
    rel_from_terms = card.path.relative_to(root / "terms")
    parts = rel_from_terms.parts
    if len(parts) != 2:
        return [
            f"[SCHEMA] {rel}: card must live at terms/<category>/<slug>.md"
        ]
    dir_cat, filename = parts
    slug = Path(filename).stem
    term = card.term
    errors: list[str] = []
    if term.get("category") != dir_cat:
        errors.append(
            f"[SCHEMA] {rel}: frontmatter category {term.get('category')!r} does not match folder {dir_cat!r}"
        )
    expected_id = f"slang.{dir_cat}.{slug}"
    if term.get("id") != expected_id:
        errors.append(
            f"[SCHEMA] {rel}: id {term.get('id')!r} does not match path-derived id {expected_id!r}"
        )
    return errors


def _check_source(card: term_card.ParsedCard, rel: str) -> list[str]:
    errors: list[str] = []
    term = card.term
    verification = term.get("verification")
    sources = term.get("sources")

    if not isinstance(sources, list):
        return [f"[SOURCE] {rel}: sources must be a list"]

    if verification in {"verified", "adjusted"}:
        if len(sources) < 1:
            errors.append(
                f"[SOURCE] {rel}: verification={verification!r} requires at least 1 source"
            )
        else:
            for idx, src in enumerate(sources, start=1):
                url = src.get("url", "") if isinstance(src, dict) else ""
                if not isinstance(url, str) or not url.startswith(_HTTP_PREFIXES):
                    errors.append(
                        f"[SOURCE] {rel}: verification={verification!r} source #{idx} must have an http(s) URL"
                    )

    seen_sources: set[tuple[str, str]] = set()
    for idx, src in enumerate(sources, start=1):
        if not isinstance(src, dict):
            errors.append(f"[SOURCE] {rel}: source #{idx} is not an object")
            continue
        label = src.get("label", "")
        url = src.get("url", "")
        if not isinstance(label, str) or not label.strip():
            errors.append(f"[SOURCE] {rel}: source #{idx} has an empty label")
        if isinstance(url, str) and url and not url.startswith(_HTTP_PREFIXES):
            errors.append(
                f"[SOURCE] {rel}: source #{idx} URL {url!r} must start with http:// or https://"
            )
        pair = (str(label).strip(), str(url).strip())
        if pair in seen_sources:
            errors.append(f"[SOURCE] {rel}: duplicate source entry {label!r}")
        else:
            seen_sources.add(pair)

    return errors


def _check_keep_out(
    card: term_card.ParsedCard,
    rel: str,
    root: Path,
    schema: dict[str, Any],
    keep_out_slugs: set[str],
    keep_out_terms: set[str],
) -> list[str]:
    errors: list[str] = []
    props = schema["$defs"]["term"]["properties"]
    allowed_categories = set(props["category"]["enum"])
    allowed_tones = set(props["tone"]["enum"])
    allowed_tiers = set(props["safety_tier"]["enum"])

    term = card.term
    category = term.get("category")
    tone = term.get("tone")
    safety_tier = term.get("safety_tier")

    rel_parts = card.path.relative_to(root / "terms").parts
    if len(rel_parts) >= 2 and rel_parts[0] not in allowed_categories:
        errors.append(
            f"[KEEP-OUT] {rel}: folder category {rel_parts[0]!r} is not in allowed enum {sorted(allowed_categories)}"
        )

    if category not in allowed_categories:
        errors.append(
            f"[KEEP-OUT] {rel}: category {category!r} is not in allowed enum {sorted(allowed_categories)}"
        )
    if str(category or "").lower() in validate_slang.BLOCKED_CATS:
        errors.append(
            f"[KEEP-OUT] {rel}: blocklist category {category!r} is prohibited"
        )

    if tone not in allowed_tones:
        errors.append(
            f"[KEEP-OUT] {rel}: tone {tone!r} is not in allowed enum {sorted(allowed_tones)}"
        )

    if safety_tier not in allowed_tiers:
        errors.append(
            f"[KEEP-OUT] {rel}: safety_tier {safety_tier!r} is not in allowed enum {sorted(allowed_tiers)}"
        )
    if str(safety_tier or "").lower() in validate_slang.BLOCKED_TIERS:
        errors.append(
            f"[KEEP-OUT] {rel}: blocklist safety_tier {safety_tier!r} is prohibited"
        )

    file_slug = card.path.stem.strip().lower()
    term_id = str(term.get("id", "")).strip().lower()
    id_slug = term_id.split(".")[-1] if "." in term_id else ""
    for candidate in (file_slug, id_slug, term_id):
        if candidate and candidate in keep_out_slugs:
            errors.append(
                f"[KEEP-OUT] {rel}: slug/id {candidate!r} is banned by terms/_meta.md keep_out_slugs"
            )
            break

    surface_term = str(term.get("term", "")).strip().lower()
    if surface_term and surface_term in keep_out_terms:
        errors.append(
            f"[KEEP-OUT] {rel}: term {term.get('term')!r} is banned by terms/_meta.md keep_out_terms"
        )

    return errors


def validate_terms(root: Path) -> int:
    schema_path = root / "slang.schema.json"
    terms_dir = root / "terms"
    meta_path = terms_dir / "_meta.md"

    if not schema_path.is_file():
        print(f"FAILED: missing {schema_path}", file=sys.stderr)
        return 1
    if not meta_path.is_file():
        print(
            f"FAILED: missing {meta_path}; run 'python3 tools/split_terms.py' first",
            file=sys.stderr,
        )
        return 1

    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    errors: list[str] = []
    try:
        meta = term_card.parse_meta_file(meta_path)
    except term_card.CardFormatError as exc:
        print(f"FAILED: [SCHEMA] terms/_meta.md: {exc}", file=sys.stderr)
        return 1

    errors.extend(_validate_meta(meta))

    keep_out_slugs = {s.strip().lower() for s in meta.keep_out_slugs if s.strip()}
    keep_out_terms = {t.strip().lower() for t in meta.keep_out_terms if t.strip()}

    card_paths = term_card.discover_card_paths(terms_dir)
    if not card_paths:
        print(
            "FAILED: [SCHEMA] no term cards found under terms/; run 'python3 tools/split_terms.py' first",
            file=sys.stderr,
        )
        return 1

    parsed_cards: list[tuple[str, term_card.ParsedCard]] = []
    seen_ids: set[str] = set()
    seen_orders: dict[int, str] = {}

    for path in card_paths:
        rel = path.relative_to(root).as_posix()
        try:
            card = term_card.parse_term_card(path)
        except term_card.CardFormatError as exc:
            errors.append(f"[SCHEMA] {rel}: {exc}")
            # Still check filename slug against keep-out list even if card fails to parse.
            file_slug = path.stem.strip().lower()
            if file_slug in keep_out_slugs:
                errors.append(
                    f"[KEEP-OUT] {rel}: slug {file_slug!r} is banned by terms/_meta.md keep_out_slugs"
                )
            continue

        parsed_cards.append((rel, card))

        # Check (a): SCHEMA (path contract, unique order, slang.schema.json via validate_slang)
        errors.extend(_check_card_path(card, root))
        if card.order in seen_orders:
            errors.append(
                f"[SCHEMA] {rel}: duplicate order {card.order:04d} (already used by {seen_orders[card.order]})"
            )
        else:
            seen_orders[card.order] = rel

        term_schema_errors = validate_slang.validate_term(
            card.term, schema, seen=seen_ids, prefix=rel
        )
        for err in term_schema_errors:
            errors.append(f"[SCHEMA] {err}")

        # Check (b): SOURCE
        errors.extend(_check_source(card, rel))

        # Check (c): KEEP-OUT
        errors.extend(
            _check_keep_out(card, rel, root, schema, keep_out_slugs, keep_out_terms)
        )

    # Full-lexicon schema sanity check when all cards parsed cleanly.
    if parsed_cards and not any(e.startswith("[SCHEMA]") for e in errors):
        ordered_cards = sorted(parsed_cards, key=lambda item: (item[1].order, item[1].term["id"]))
        compiled = {
            "version": meta.version,
            "updated": meta.updated,
            "license": meta.license,
            "terms": [c.term for _, c in ordered_cards],
        }
        for err in validate_slang.validate_lexicon(compiled, schema):
            errors.append(f"[SCHEMA] compiled lexicon: {err}")

    if errors:
        print(f"FAILED ({len(errors)} errors across SCHEMA / SOURCE / KEEP-OUT)", file=sys.stderr)
        for err in errors:
            print(f" - {err}", file=sys.stderr)
        return 1

    print(
        f"OK {len(parsed_cards)} term cards passed SCHEMA, SOURCE, and KEEP-OUT checks"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the Pogdex Monday-review gate (SCHEMA, SOURCE, KEEP-OUT) on terms/ cards."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Repository root directory (defaults to auto-detected root).",
    )
    args = parser.parse_args(argv)
    root = term_card.find_repo_root(args.root)
    return validate_terms(root)


if __name__ == "__main__":
    raise SystemExit(main())
