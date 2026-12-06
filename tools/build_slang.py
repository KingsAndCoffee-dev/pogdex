#!/usr/bin/env python3
"""Compile Markdown term cards under terms/ into slang.json and SHA256SUMS."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import term_card  # noqa: E402


def load_cards(root: Path) -> tuple[term_card.LexiconMeta, list[term_card.ParsedCard]]:
    terms_dir = root / "terms"
    meta_path = terms_dir / "_meta.md"
    if not meta_path.is_file():
        raise term_card.CardFormatError(
            f"missing {meta_path}; run 'python3 tools/split_terms.py' first"
        )
    meta = term_card.parse_meta_file(meta_path)

    card_paths = term_card.discover_card_paths(terms_dir)
    if not card_paths:
        raise term_card.CardFormatError(
            "no term cards found under terms/; run 'python3 tools/split_terms.py' first"
        )

    cards: list[term_card.ParsedCard] = []
    seen_orders: dict[int, Path] = {}
    seen_ids: dict[str, Path] = {}

    for path in card_paths:
        rel = path.relative_to(root).as_posix()
        try:
            card = term_card.parse_term_card(path)
        except term_card.CardFormatError as exc:
            raise term_card.CardFormatError(f"{rel}: {exc}") from exc

        if card.order in seen_orders:
            other = seen_orders[card.order].relative_to(root).as_posix()
            raise term_card.CardFormatError(
                f"duplicate order {card.order:04d} in {rel} and {other}"
            )
        seen_orders[card.order] = path

        tid = card.term["id"]
        if tid in seen_ids:
            other = seen_ids[tid].relative_to(root).as_posix()
            raise term_card.CardFormatError(
                f"duplicate id {tid!r} in {rel} and {other}"
            )
        seen_ids[tid] = path

        cards.append(card)

    # Sort strictly by recorded order index (never rely on filesystem glob order).
    cards.sort(key=lambda c: (c.order, c.term["id"]))
    return meta, cards


def build_slang(root: Path, *, check: bool = False) -> int:
    schema_path = root / "slang.schema.json"
    slang_path = root / "slang.json"
    sums_path = root / "SHA256SUMS"

    if not schema_path.is_file():
        print(f"ERROR: missing {schema_path}", file=sys.stderr)
        return 1

    meta, cards = load_cards(root)

    lexicon = {
        "version": meta.version,
        "updated": meta.updated,
        "license": meta.license,
        "terms": [card.term for card in cards],
    }

    # Exact contract: json.dumps(..., indent=2, ensure_ascii=False), NO trailing newline.
    serialized = term_card.serialize_slang_json(lexicon)
    rebuilt_bytes = serialized.encode("utf-8")
    rebuilt_sha = term_card.sha256_bytes(rebuilt_bytes)
    schema_sha = term_card.sha256_bytes(schema_path.read_bytes())

    if check:
        if not sums_path.is_file():
            print(f"ERROR: missing {sums_path}", file=sys.stderr)
            return 1
        sums = term_card.parse_sha256sums(sums_path)
        errors: list[str] = []

        expected_slang = sums.get("slang.json")
        expected_schema = sums.get("slang.schema.json")

        if expected_slang is None:
            errors.append("SHA256SUMS is missing an entry for slang.json")
        elif rebuilt_sha != expected_slang:
            errors.append(
                f"rebuilt slang.json SHA256 mismatch: expected {expected_slang}, got {rebuilt_sha}"
            )

        if slang_path.is_file():
            disk_slang_sha = term_card.sha256_bytes(slang_path.read_bytes())
            if expected_slang is not None and disk_slang_sha != expected_slang:
                errors.append(
                    f"on-disk slang.json SHA256 mismatch: expected {expected_slang}, got {disk_slang_sha}"
                )
        else:
            errors.append(f"on-disk {slang_path} is missing")

        if expected_schema is None:
            errors.append("SHA256SUMS is missing an entry for slang.schema.json")
        elif schema_sha != expected_schema:
            errors.append(
                f"slang.schema.json SHA256 mismatch: expected {expected_schema}, got {schema_sha}"
            )

        if errors:
            print(f"FAILED ({len(errors)} checksum errors)", file=sys.stderr)
            for err in errors:
                print(f" - {err}", file=sys.stderr)
            return 1

        print(f"OK {len(cards)} terms match SHA256SUMS ({rebuilt_sha})")
        return 0

    slang_path.write_bytes(rebuilt_bytes)
    sums_text = term_card.format_sha256sums(rebuilt_sha, schema_sha)
    sums_path.write_bytes(sums_text.encode("utf-8"))

    print(
        f"OK built {slang_path} ({len(cards)} terms, sha256={rebuilt_sha}) and updated {sums_path}"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build slang.json and SHA256SUMS deterministically from terms/ cards."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Rebuild in memory and assert SHA256 matches on-disk SHA256SUMS without writing.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Repository root directory (defaults to auto-detected root).",
    )
    args = parser.parse_args(argv)
    root = term_card.find_repo_root(args.root)
    try:
        return build_slang(root, check=args.check)
    except term_card.CardFormatError as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
