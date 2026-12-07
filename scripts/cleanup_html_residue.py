#!/usr/bin/env python3
"""Strip leftover HTML tags and pandoc escape artifacts from imported posts."""

from __future__ import annotations

import argparse
import html as html_lib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "content" / "posts"

UNWRAP_TAGS = (
    "span",
    "font",
    "o:p",
    "article",
    "section",
)
BLOCK_UNWRAP = ("div",)


def split_front_matter(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    if end < 0:
        return "", text
    return text[: end + 4], text[end + 4 :].lstrip("\n")


def protect_fences(body: str) -> tuple[str, list[str]]:
    chunks: list[str] = []

    def repl(m: re.Match[str]) -> str:
        chunks.append(m.group(0))
        return f"\n@@FENCE{len(chunks) - 1}@@\n"

    return re.sub(r"```.*?```", repl, body, flags=re.S), chunks


def restore_fences(body: str, chunks: list[str]) -> str:
    def repl(m: re.Match[str]) -> str:
        return chunks[int(m.group(1))]

    return re.sub(r"@@FENCE(\d+)@@", repl, body)


def unwrap_tag(text: str, tag: str) -> str:
    text = re.sub(rf"<{tag}\b[^>]*>", "", text, flags=re.I)
    text = re.sub(rf"</{tag}\s*>", "", text, flags=re.I)
    return text


def clean_body(body: str) -> str:
    body, fences = protect_fences(body)

    # Line breaks
    body = re.sub(r"<br\s*/?>", "\n", body, flags=re.I)

    # Presentation wrappers
    for tag in UNWRAP_TAGS:
        body = unwrap_tag(body, tag)
    for tag in BLOCK_UNWRAP:
        # Keep a paragraph break around blocky divs that had content
        body = re.sub(rf"<{tag}\b[^>]*>", "\n", body, flags=re.I)
        body = re.sub(rf"</{tag}\s*>", "\n", body, flags=re.I)

    # Common leftover empty/paragraph tags with only style
    body = unwrap_tag(body, "p")

    # Prefer markdown emphasis where pandoc left HTML
    body = re.sub(r"<strong\b[^>]*>(.*?)</strong>", r"**\1**", body, flags=re.I | re.S)
    body = re.sub(r"<b\b[^>]*>(.*?)</b>", r"**\1**", body, flags=re.I | re.S)
    body = re.sub(r"<em\b[^>]*>(.*?)</em>", r"*\1*", body, flags=re.I | re.S)
    body = re.sub(r"<i\b[^>]*>(.*?)</i>", r"*\1*", body, flags=re.I | re.S)

    # Drop empty anchors / style-only leftovers
    body = re.sub(r"<a\b[^>]*>\s*</a>", "", body, flags=re.I)
    # <a href="url">text</a> -> [text](url)
    body = re.sub(
        r'<a\b[^>]*\bhref\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>',
        r"[\2](\1)",
        body,
        flags=re.I | re.S,
    )
    body = html_lib.unescape(body)
    body = body.replace("\u00a0", " ")

    # [https://x](https://x "https://x") -> <https://x>
    body = re.sub(
        r"\[(https?://[^\]\s]+)\]\(\1(?:\s+\"[^\"]*\")?\)",
        r"<\1>",
        body,
    )

    # Shell prompt false mailto: [user@host$](mailto:user@host$) -> `user@host$`
    body = re.sub(
        r"\[([^\]]+@[^\]\s]+)\]\(mailto:[^)]+\)",
        r"`\1`",
        body,
    )

    # Pandoc hard line breaks: "text\" at EOL -> "text"
    lines = []
    for line in body.splitlines():
        if line.endswith("\\"):
            line = line[:-1].rstrip()
        lines.append(line)
    body = "\n".join(lines)

    # Broken ordered/bullet lists: "1.\n\n    text" -> "1. text"
    body = re.sub(r"(?m)^(\d+)\.\s*\n+\s+", r"\1. ", body)
    body = re.sub(r"(?m)^-\s*\n+\s+", r"- ", body)

    # Pandoc over-escaped punctuation common in code-like prose
    # Keep <https://...> autolinks intact: only unescape when backslash-prefixed.
    for ch in "$", "*", "[", "]", "#", "_", "%", "&", "<", ">", "|":
        body = body.replace("\\" + ch, ch)

    # Collapse excessive blank lines
    body = re.sub(r"[ \t]+\n", "\n", body)
    body = re.sub(r"\n{3,}", "\n\n", body)

    # Headings like "#  简述" tidy
    body = re.sub(r"^(#{1,6})\s+", r"\1 ", body, flags=re.M)

    body = restore_fences(body, fences)
    return body.strip() + "\n"


def needs_clean(body: str) -> bool:
    if re.search(r"</?(?:span|font|div|br|strong|em|b|i|o:p)\b", body, re.I):
        return True
    # Trailing hard-break backslash, or escaped punctuation outside fences
    probe, _ = protect_fences(body)
    if re.search(r"\\$", probe, re.M):
        return True
    if re.search(r"\\[\$\*\[\]#_|]", probe):
        return True
    if re.search(r"(?m)^\d+\.\s*$", probe) or re.search(r"(?m)^-\s*$", probe):
        return True
    if re.search(r"<a\b[^>]*\bhref\s*=", probe, re.I):
        return True
    return False



def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--posts", type=Path, default=POSTS)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    changed = skipped = 0
    for path in sorted(args.posts.rglob("*.md")):
        if path.name == "_index.md":
            continue
        text = path.read_text(encoding="utf-8")
        fm, body = split_front_matter(text)
        if not needs_clean(body):
            skipped += 1
            continue
        new_body = clean_body(body)
        if new_body == body:
            skipped += 1
            continue
        print(f"{'DRY ' if args.dry_run else ''}CLEAN {path.relative_to(args.posts)}")
        if not args.dry_run:
            out = fm.rstrip() + "\n\n" + new_body
            path.write_text(out, encoding="utf-8", newline="\n")
        changed += 1

    print(f"done changed={changed} skipped={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
