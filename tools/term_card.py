"""Lossless Markdown record-card codec for Pogdex slang terms (stdlib only)."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

CATEGORIES: tuple[str, ...] = (
    "gaming_stream",
    "gen_z_alpha",
    "coffee_chill",
    "reaction_hype",
)

TOP_LEVEL_KEYS: tuple[str, ...] = (
    "version",
    "updated",
    "license",
    "terms",
)

TERM_KEYS: tuple[str, ...] = (
    "id",
    "term",
    "meaning",
    "example_caption",
    "category",
    "tone",
    "safety_tier",
    "platform_notes",
    "freshness",
    "flags",
    "sources",
    "added",
    "updated",
    "entry_version",
    "verification",
)

PLATFORM_KEYS: tuple[str, ...] = (
    "youtube",
    "tiktok",
    "instagram",
    "twitch",
    "kick",
    "x",
)

CARD_FRONTMATTER_KEYS: tuple[str, ...] = (
    "order",
    "id",
    "term",
    "category",
    "tone",
    "safety_tier",
    "freshness",
    "flags",
    "added",
    "updated",
    "entry_version",
    "verification",
)

META_FRONTMATTER_KEYS: tuple[str, ...] = (
    "version",
    "updated",
    "license",
    "keep_out_slugs",
    "keep_out_terms",
)

REQUIRED_SECTIONS: tuple[str, ...] = (
    "Meaning",
    "Example Caption",
    "Platform Notes",
    "Sources",
)

_FM_KEY_RE = re.compile(r"^([a-zA-Z0-9_]+):(?:\s*(.*))?$")
_FM_LIST_ITEM_RE = re.compile(r"^\s*-\s+(.*)$")
_PLATFORM_LINE_RE = re.compile(r"^-\s+([a-z0-9_]+):(?:\s*(.*))?$")
_SOURCE_LINE_RE = re.compile(r"^-\s+\[(?P<label>(?:\\.|[^\]])+)\]\((?P<url>.*)\)$")
_ORDER_RE = re.compile(r"^[0-9]+$")
_SLUG_RE = re.compile(r"^[a-z0-9_]+$")


class CardFormatError(ValueError):
    """Raised when a term card or _meta.md violates the record-card syntax."""


@dataclass(frozen=True)
class ParsedCard:
    path: Path
    order: int
    order_raw: str
    term: dict[str, Any]


@dataclass(frozen=True)
class LexiconMeta:
    version: str
    updated: str
    license: str
    keep_out_slugs: list[str]
    keep_out_terms: list[str]


def find_repo_root(start: Path | None = None) -> Path:
    """Resolve the Pogdex repository root containing slang.schema.json."""
    candidates: list[Path] = []
    if start is not None:
        resolved = start.resolve()
        candidates.append(resolved if resolved.is_dir() else resolved.parent)
    here = Path(__file__).resolve().parent
    candidates.extend([here.parent, here, Path.cwd()])
    for cand in candidates:
        if (cand / "slang.schema.json").is_file():
            return cand
    return candidates[0] if candidates else Path.cwd()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def serialize_slang_json(lexicon: dict[str, Any]) -> str:
    """Serialize slang.json with exact key order, UTF-8, and NO trailing newline."""
    ordered_terms = [canonicalize_term(t) for t in lexicon["terms"]]
    ordered_top = {
        "version": lexicon["version"],
        "updated": lexicon["updated"],
        "license": lexicon["license"],
        "terms": ordered_terms,
    }
    return json.dumps(ordered_top, indent=2, ensure_ascii=False)


def canonicalize_term(term: dict[str, Any]) -> dict[str, Any]:
    """Return a term dict with keys in the exact canonical slang.json order."""
    pn = term["platform_notes"]
    ordered_pn = {plat: pn[plat] for plat in PLATFORM_KEYS}
    ordered_sources = [
        {"label": src["label"], "url": src["url"]} for src in term["sources"]
    ]
    return {
        "id": term["id"],
        "term": term["term"],
        "meaning": term["meaning"],
        "example_caption": term["example_caption"],
        "category": term["category"],
        "tone": term["tone"],
        "safety_tier": term["safety_tier"],
        "platform_notes": ordered_pn,
        "freshness": term["freshness"],
        "flags": list(term["flags"]),
        "sources": ordered_sources,
        "added": term["added"],
        "updated": term["updated"],
        "entry_version": term["entry_version"],
        "verification": term["verification"],
    }


def term_card_relpath(term: dict[str, Any]) -> Path:
    """Compute terms/<category>/<slug>.md from a term's category and id."""
    category = term.get("category")
    tid = term.get("id")
    if not isinstance(category, str) or category not in CATEGORIES:
        raise CardFormatError(f"unsupported category {category!r} for id {tid!r}")
    prefix = f"slang.{category}."
    if not isinstance(tid, str) or not tid.startswith(prefix):
        raise CardFormatError(
            f"term id {tid!r} does not start with expected prefix {prefix!r}"
        )
    slug = tid[len(prefix) :]
    if not _SLUG_RE.fullmatch(slug):
        raise CardFormatError(f"invalid slug {slug!r} derived from id {tid!r}")
    return Path("terms") / category / f"{slug}.md"


def discover_card_paths(terms_dir: Path) -> list[Path]:
    """Find all term card Markdown files under terms/, excluding _* and CONTEXT.md."""
    if not terms_dir.is_dir():
        return []
    cards: list[Path] = []
    for path in sorted(terms_dir.rglob("*.md")):
        rel = path.relative_to(terms_dir)
        parts = rel.parts
        if any(part.startswith("_") for part in parts):
            continue
        if path.name == "CONTEXT.md":
            continue
        cards.append(path)
    return cards


def _parse_scalar(raw: str) -> str:
    s = raw.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        try:
            val = json.loads(s)
        except json.JSONDecodeError as exc:
            raise CardFormatError(f"invalid quoted string {s!r}: {exc}") from exc
        if not isinstance(val, str):
            raise CardFormatError(f"expected string value, got {type(val).__name__}")
        return val
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        return s[1:-1].replace("''", "'")
    return s


def _parse_inline_list(raw: str) -> list[str]:
    inner = raw[1:-1].strip()
    if not inner:
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parts = [p.strip() for p in inner.split(",")]
        return [_parse_scalar(p) for p in parts if p]
    if not isinstance(parsed, list) or any(not isinstance(x, str) for x in parsed):
        raise CardFormatError(f"inline list must contain strings: {raw!r}")
    return parsed


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse simple YAML frontmatter (scalars and string lists) and return (data, body)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise CardFormatError("missing opening YAML frontmatter delimiter '---'")

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise CardFormatError("missing closing YAML frontmatter delimiter '---'")

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])

    data: dict[str, Any] = {}
    current_list_key: str | None = None

    for idx, line in enumerate(fm_lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        list_match = _FM_LIST_ITEM_RE.match(line)
        if list_match is not None:
            if current_list_key is None:
                raise CardFormatError(f"unexpected list item in frontmatter: {line!r}")
            data[current_list_key].append(_parse_scalar(list_match.group(1)))
            continue

        current_list_key = None
        key_match = _FM_KEY_RE.match(line)
        if key_match is None:
            raise CardFormatError(f"invalid frontmatter line: {line!r}")

        key = key_match.group(1)
        raw_val = (key_match.group(2) or "").strip()
        if key in data:
            raise CardFormatError(f"duplicate frontmatter key: {key!r}")

        if raw_val == "":
            next_is_list = False
            for look_idx in range(idx + 1, len(fm_lines)):
                look_stripped = fm_lines[look_idx].strip()
                if not look_stripped or look_stripped.startswith("#"):
                    continue
                next_is_list = _FM_LIST_ITEM_RE.match(fm_lines[look_idx]) is not None
                break
            if next_is_list:
                data[key] = []
                current_list_key = key
            else:
                data[key] = ""
        elif raw_val.startswith("[") and raw_val.endswith("]"):
            data[key] = _parse_inline_list(raw_val)
        else:
            data[key] = _parse_scalar(raw_val)

    return data, body


def _escape_md_label(label: str) -> str:
    return label.replace("\\", "\\\\").replace("]", "\\]")


def _unescape_md_label(label: str) -> str:
    return re.sub(r"\\([\\\]])", r"\1", label)


def _parse_body_sections(body: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    saw_h1 = False

    for line in body.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            if heading in sections:
                raise CardFormatError(f"duplicate section heading '## {heading}'")
            sections[heading] = []
            current = heading
            continue

        if current is None:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("# ") and not saw_h1:
                saw_h1 = True
                continue
            raise CardFormatError(
                f"unexpected content before first '##' section: {line!r}"
            )

        sections[current].append(line)

    missing = [name for name in REQUIRED_SECTIONS if name not in sections]
    extra = [name for name in sections if name not in REQUIRED_SECTIONS]
    if missing:
        raise CardFormatError(f"missing required sections: {missing}")
    if extra:
        raise CardFormatError(f"unexpected sections: {extra}")

    return {name: "\n".join(sections[name]).strip() for name in REQUIRED_SECTIONS}


def _parse_platform_notes(section_text: str) -> dict[str, str]:
    raw_notes: dict[str, str] = {}
    for line in section_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        m = _PLATFORM_LINE_RE.match(stripped)
        if m is None:
            raise CardFormatError(f"invalid platform_notes entry: {line!r}")
        plat = m.group(1)
        val_raw = (m.group(2) or "").strip()
        if plat in raw_notes:
            raise CardFormatError(f"duplicate platform_notes key: {plat!r}")
        raw_notes[plat] = _parse_scalar(val_raw) if val_raw else ""

    missing = [p for p in PLATFORM_KEYS if p not in raw_notes]
    extra = [p for p in raw_notes if p not in PLATFORM_KEYS]
    if missing:
        raise CardFormatError(f"missing platform_notes keys: {missing}")
    if extra:
        raise CardFormatError(f"extra platform_notes keys: {extra}")

    return {p: raw_notes[p] for p in PLATFORM_KEYS}


def _parse_sources(section_text: str) -> list[dict[str, str]]:
    sources: list[dict[str, str]] = []
    for line in section_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped in {"_None._", "_None_", "None"}:
            continue
        m = _SOURCE_LINE_RE.match(stripped)
        if m is None:
            raise CardFormatError(
                f"invalid source entry (expected '- [label](url)'): {line!r}"
            )
        sources.append(
            {
                "label": _unescape_md_label(m.group("label")),
                "url": m.group("url"),
            }
        )
    return sources


def format_term_card(term: dict[str, Any], order: int) -> str:
    """Render a canonical term dict + 1-based order index to Markdown."""
    ordered = canonicalize_term(term)
    lines: list[str] = [
        "---",
        f'order: "{order:04d}"',
        f'id: {ordered["id"]}',
        f'term: {json.dumps(ordered["term"], ensure_ascii=False)}',
        f'category: {ordered["category"]}',
        f'tone: {ordered["tone"]}',
        f'safety_tier: {ordered["safety_tier"]}',
        f'freshness: {ordered["freshness"]}',
    ]
    flags = ordered["flags"]
    if flags:
        lines.append("flags:")
        for flag in flags:
            lines.append(f"  - {flag}")
    else:
        lines.append("flags: []")

    lines.extend(
        [
            f'added: {ordered["added"]}',
            f'updated: {ordered["updated"]}',
            f'entry_version: {ordered["entry_version"]}',
            f'verification: {ordered["verification"]}',
            "---",
            "",
            f'# {ordered["term"]}',
            "",
            "## Meaning",
            "",
            ordered["meaning"],
            "",
            "## Example Caption",
            "",
        ]
    )

    if ordered["example_caption"]:
        lines.append(ordered["example_caption"])
        lines.append("")

    lines.append("## Platform Notes")
    lines.append("")
    pn = ordered["platform_notes"]
    for plat in PLATFORM_KEYS:
        lines.append(f"- {plat}: {json.dumps(pn[plat], ensure_ascii=False)}")

    lines.append("")
    lines.append("## Sources")
    lines.append("")
    sources = ordered["sources"]
    if sources:
        for src in sources:
            esc_label = _escape_md_label(src["label"])
            lines.append(f'- [{esc_label}]({src["url"]})')
    else:
        lines.append("_None._")
    lines.append("")
    return "\n".join(lines)


def parse_term_card(path: Path) -> ParsedCard:
    """Parse a Markdown term card file into a ParsedCard."""
    text = path.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)

    missing_fm = [k for k in CARD_FRONTMATTER_KEYS if k not in fm]
    extra_fm = [k for k in fm if k not in CARD_FRONTMATTER_KEYS]
    if missing_fm:
        raise CardFormatError(f"missing frontmatter keys: {missing_fm}")
    if extra_fm:
        raise CardFormatError(f"extra frontmatter keys: {extra_fm}")

    order_raw = fm["order"]
    if not isinstance(order_raw, str) or not _ORDER_RE.fullmatch(order_raw):
        raise CardFormatError(
            f"frontmatter 'order' must be a non-negative integer string, got {order_raw!r}"
        )
    order = int(order_raw, 10)

    flags = fm["flags"]
    if not isinstance(flags, list) or any(not isinstance(f, str) for f in flags):
        raise CardFormatError(f"frontmatter 'flags' must be a list of strings, got {flags!r}")

    for scalar_key in (
        "id",
        "term",
        "category",
        "tone",
        "safety_tier",
        "freshness",
        "added",
        "updated",
        "entry_version",
        "verification",
    ):
        if not isinstance(fm[scalar_key], str):
            raise CardFormatError(f"frontmatter {scalar_key!r} must be a string")

    sections = _parse_body_sections(body)
    platform_notes = _parse_platform_notes(sections["Platform Notes"])
    sources = _parse_sources(sections["Sources"])

    term: dict[str, Any] = {
        "id": fm["id"],
        "term": fm["term"],
        "meaning": sections["Meaning"],
        "example_caption": sections["Example Caption"],
        "category": fm["category"],
        "tone": fm["tone"],
        "safety_tier": fm["safety_tier"],
        "platform_notes": platform_notes,
        "freshness": fm["freshness"],
        "flags": list(flags),
        "sources": sources,
        "added": fm["added"],
        "updated": fm["updated"],
        "entry_version": fm["entry_version"],
        "verification": fm["verification"],
    }

    return ParsedCard(path=path, order=order, order_raw=order_raw, term=term)


def format_meta_file(meta: LexiconMeta) -> str:
    """Render terms/_meta.md deterministically."""
    lines: list[str] = [
        "---",
        f"version: {meta.version}",
        f"updated: {meta.updated}",
        f"license: {json.dumps(meta.license, ensure_ascii=False)}",
    ]
    if meta.keep_out_slugs:
        lines.append("keep_out_slugs:")
        for item in meta.keep_out_slugs:
            lines.append(f"  - {json.dumps(item, ensure_ascii=False)}")
    else:
        lines.append("keep_out_slugs: []")

    if meta.keep_out_terms:
        lines.append("keep_out_terms:")
        for item in meta.keep_out_terms:
            lines.append(f"  - {json.dumps(item, ensure_ascii=False)}")
    else:
        lines.append("keep_out_terms: []")

    lines.extend(
        [
            "---",
            "",
            "# Pogdex Lexicon Metadata",
            "",
            "Authoritative top-level header fields for `slang.json` (`version`, `updated`, `license`) plus the local Monday-review keep-out configuration.",
            "",
            "## Keep-Out Policy",
            "",
            "- `keep_out_slugs`: optional list of banned slugs or full IDs (case-insensitive, e.g. `example_slug` or `slang.category.example_slug`) rejected by `tools/validate_terms.py`.",
            "- `keep_out_terms`: optional list of banned surface term strings (case-insensitive) rejected by `tools/validate_terms.py`.",
            "- Keep both lists empty in the public repository unless a maintainer intentionally configures local review gates. This public repo never publishes a blocklist into `slang.json`.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_meta_file(path: Path) -> LexiconMeta:
    """Parse terms/_meta.md into a LexiconMeta object."""
    text = path.read_text(encoding="utf-8")
    fm, _ = parse_frontmatter(text)

    required = ("version", "updated", "license")
    missing = [k for k in required if k not in fm]
    extra = [k for k in fm if k not in META_FRONTMATTER_KEYS]
    if missing:
        raise CardFormatError(f"terms/_meta.md missing keys: {missing}")
    if extra:
        raise CardFormatError(f"terms/_meta.md extra keys: {extra}")

    for key in required:
        if not isinstance(fm[key], str):
            raise CardFormatError(f"terms/_meta.md {key!r} must be a string")

    keep_out_slugs = fm.get("keep_out_slugs", [])
    keep_out_terms = fm.get("keep_out_terms", [])
    if not isinstance(keep_out_slugs, list) or any(
        not isinstance(x, str) for x in keep_out_slugs
    ):
        raise CardFormatError("terms/_meta.md 'keep_out_slugs' must be a list of strings")
    if not isinstance(keep_out_terms, list) or any(
        not isinstance(x, str) for x in keep_out_terms
    ):
        raise CardFormatError("terms/_meta.md 'keep_out_terms' must be a list of strings")

    return LexiconMeta(
        version=fm["version"],
        updated=fm["updated"],
        license=fm["license"],
        keep_out_slugs=list(keep_out_slugs),
        keep_out_terms=list(keep_out_terms),
    )


def parse_sha256sums(path: Path) -> dict[str, str]:
    """Parse standard sha256sum file ('<hex>  <filename>')."""
    entries: dict[str, str] = {}
    for line_no, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 2 or not re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
            raise CardFormatError(f"invalid SHA256SUMS line {line_no}: {raw_line!r}")
        digest, filename = parts[0].lower(), parts[1]
        entries[filename] = digest
    return entries


def format_sha256sums(slang_sha: str, schema_sha: str) -> str:
    """Format SHA256SUMS matching the authoritative two-line format."""
    return f"{slang_sha}  slang.json\n{schema_sha}  slang.schema.json\n"
