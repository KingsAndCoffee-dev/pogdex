#!/usr/bin/env python3
"""Split slang.json deterministically into Markdown term cards under terms/."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import term_card  # noqa: E402


def split_terms(root: Path) -> int:
    slang_path = root / "slang.json"
    if not slang_path.is_file():
        print(f"ERROR: {slang_path} does not exist", file=sys.stderr)
        return 1

    data = json.loads(slang_path.read_text(encoding="utf-8"))
    terms = data.get("terms")
    if not isinstance(terms, list) or not terms:
        print(f"ERROR: {slang_path} has no terms array", file=sys.stderr)
        return 1

    terms_dir = root / "terms"
    meta_path = terms_dir / "_meta.md"

    keep_out_slugs: list[str] = []
    keep_out_terms: list[str] = []
    if meta_path.is_file():
        existing_meta = term_card.parse_meta_file(meta_path)
        keep_out_slugs = existing_meta.keep_out_slugs
        keep_out_terms = existing_meta.keep_out_terms

    meta = term_card.LexiconMeta(
        version=data["version"],
        updated=data["updated"],
        license=data["license"],
        keep_out_slugs=keep_out_slugs,
        keep_out_terms=keep_out_terms,
    )
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.write_bytes(term_card.format_meta_file(meta).encode("utf-8"))

    seen_paths: set[Path] = set()
    for idx, term in enumerate(terms, start=1):
        rel_path = term_card.term_card_relpath(term)
        if rel_path in seen_paths:
            print(f"ERROR: duplicate card path {rel_path}", file=sys.stderr)
            return 1
        seen_paths.add(rel_path)

        full_path = root / rel_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        rendered = term_card.format_term_card(term, order=idx)
        full_path.write_bytes(rendered.encode("utf-8"))

        # Verify lossless round-trip immediately after writing.
        parsed = term_card.parse_term_card(full_path)
        expected = term_card.canonicalize_term(term)
        if parsed.order != idx or parsed.term != expected:
            print(
                f"ERROR: round-trip verification failed for {rel_path}",
                file=sys.stderr,
            )
            return 1

    print(f"OK wrote {len(terms)} term cards and terms/_meta.md from {slang_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministically split slang.json into Markdown cards under terms/."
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
        return split_terms(root)
    except term_card.CardFormatError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
