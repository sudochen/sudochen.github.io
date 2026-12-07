#!/usr/bin/env python3
"""Unify remaining code into fenced blocks.

1) Convert CommonMark 4-space indented code runs → ```lang fences
2) For posts still missing fences vs backup <pre>/cnblogs_code, recover
   collapsed single-line dumps into fences when compact text matches.
"""

from __future__ import annotations

import html as html_lib
import re
import sqlite3
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from retag_code_fences import guess  # noqa: E402

DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POSTS = ROOT / "content" / "posts"


def split_fm(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    if end < 0:
        return "", text
    return text[: end + 4], text[end + 4 :]


def compact(s: str) -> str:
    return re.sub(r"\s+", "", s)


def guess_lang(code: str) -> str:
    g = guess(code)
    if g:
        return g
    if re.search(r"(?m)^\s*\[.+\]\s*$", code) and (
        "openssl" in code.lower() or re.search(r"(?m)^\s*\w+\s*=", code)
    ):
        return "ini"
    if re.search(r"(?m)^\s*(?:MemTotal:|cpu MHz|processor\s*:)", code):
        return "text"
    if re.search(r"(?m)^\s*(?:\[[\w.-]+\]|config |option |uci )", code):
        return "text"
    if re.search(r"(?m)^\s*(?:\$ |# |root@|\/bin\/)", code):
        return "bash"
    if re.search(r"(?m)^\s*(?:SECTIONS|OUTPUT_FORMAT|ENTRY\()", code):
        return "ld"
    return "text"


def dedent_run(lines: list[str]) -> str:
    """Remove common leading indent (at least 4 spaces) from a code run."""
    nonempty = [ln for ln in lines if ln.strip()]
    if not nonempty:
        return ""
    # All code lines should start with >=4 spaces; blank lines may be empty
    indents = []
    for ln in nonempty:
        m = re.match(r"^( +)", ln)
        if not m:
            return "\n".join(lines).rstrip() + "\n"
        indents.append(len(m.group(1)))
    cut = min(indents)
    if cut < 4:
        cut = 4
    out = []
    for ln in lines:
        if not ln.strip():
            out.append("")
        elif ln.startswith(" " * cut):
            out.append(ln[cut:])
        else:
            out.append(ln.lstrip())
    return "\n".join(out).rstrip() + "\n"


def looks_like_code(dedented: str) -> bool:
    lines = [ln for ln in dedented.splitlines() if ln.strip()]
    if len(lines) < 3:
        return False
    # Avoid converting nested markdown lists / blockquotes that happen to be indented
    listish = sum(
        1
        for ln in lines
        if re.match(r"^\s*([-*+]|\d+\.)\s+\S", ln) or ln.lstrip().startswith("> ")
    )
    if listish >= max(3, len(lines) * 0.5):
        return False
    # Prefer code-ish signals
    hits = 0
    for ln in lines:
        s = ln.strip()
        if re.match(
            r"^(?:"
            r"[#/$]|//|/\*|\* |"
            r"#include\b|#define\b|"
            r"config |option |uci |export |"
            r"int |void |struct |return |"
            r"\.globl|\.text|ENTRY\(|"
            r"MemTotal:|processor|"
            r"\[.+\]|"
            r"\w+\s*=|"
            r"\{|\};?$"
            r")",
            s,
        ):
            hits += 1
        elif re.search(r"[;{}()=]|://|/\*|//", s):
            hits += 1
        elif re.match(r"^[A-Za-z_][\w()]*\s*:\s+\S", s):
            hits += 1
        elif re.match(r"^\[.+\]#", s):
            hits += 1
    return hits >= max(2, int(len(lines) * 0.2))


def convert_indented(body: str) -> tuple[str, int]:
    lines = body.splitlines()
    out: list[str] = []
    i = 0
    converted = 0
    in_fence = False
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            in_fence = not in_fence
            out.append(ln)
            i += 1
            continue
        if in_fence:
            out.append(ln)
            i += 1
            continue

        if re.match(r"^    \S", ln):
            j = i
            block: list[str] = []
            while j < len(lines):
                cur = lines[j]
                if cur.startswith("    "):
                    block.append(cur)
                    j += 1
                    continue
                if cur == "" and j + 1 < len(lines) and lines[j + 1].startswith("    "):
                    block.append(cur)
                    j += 1
                    continue
                break
            while block and not block[-1].strip():
                block.pop()
            nonempty = sum(1 for x in block if x.strip())
            dedented = dedent_run(block)
            if nonempty >= 3 and looks_like_code(dedented):
                lang = guess_lang(dedented)
                # Ensure blank line before fence if needed
                if out and out[-1].strip() and not out[-1].startswith("```"):
                    out.append("")
                out.append(f"```{lang}")
                out.extend(dedented.rstrip("\n").splitlines())
                out.append("```")
                converted += 1
                i = j
                # skip one following blank that was separator
                if i < len(lines) and lines[i] == "":
                    pass
                continue
            # not converted — emit as-is
            out.extend(block)
            i = j
            continue

        out.append(ln)
        i += 1

    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    if not text.endswith("\n"):
        text += "\n"
    return text, converted


def backup_pre_blocks(html: str) -> list[str]:
    soup = BeautifulSoup(html_lib.unescape(html or ""), "html.parser")
    for span in soup.find_all("span"):
        style = span.get("style") or ""
        txt = span.get_text(strip=True)
        if re.search(r"#008080", style, re.I) and re.fullmatch(r"\d+", txt):
            span.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    blocks: list[str] = []
    seen = set()
    nodes = list(soup.find_all("pre")) + list(soup.select(".cnblogs_code"))
    for node in nodes:
        if node.name != "pre" and node.find_parent("pre"):
            continue
        text = node.get_text("\n")
        lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").splitlines()]
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        if len([ln for ln in lines if ln.strip()]) < 3:
            continue
        block = "\n".join(lines).rstrip() + "\n"
        key = compact(block)[:120]
        if key in seen:
            continue
        seen.add(key)
        blocks.append(block)
    return blocks


def recover_collapsed_from_backup(body: str, blocks: list[str]) -> tuple[str, int]:
    """Replace long unfenced lines that compact-match a backup pre block."""
    if not blocks:
        return body, 0
    lines = body.splitlines()
    out: list[str] = []
    in_fence = False
    fixed = 0
    used = set()

    # Also handle multi-token single lines that are entire scripts
    for ln in lines:
        if ln.startswith("```"):
            in_fence = not in_fence
            out.append(ln)
            continue
        if in_fence:
            out.append(ln)
            continue

        replaced = False
        if len(ln) >= 200 or (len(ln) >= 80 and ("#!/bin" in ln or "#!/usr" in ln or "start_service()" in ln)):
            c = compact(ln)
            for bi, block in enumerate(blocks):
                if bi in used:
                    continue
                cb = compact(block)
                if len(cb) < 40:
                    continue
                # line is collapsed form of block (or contains most of it)
                if c == cb or (len(c) >= 80 and (c in cb or cb in c or c[:80] == cb[:80] and abs(len(c) - len(cb)) < max(40, len(cb) * 0.15))):
                    lang = guess_lang(block)
                    if out and out[-1].strip():
                        out.append("")
                    out.append(f"```{lang}")
                    out.extend(block.rstrip("\n").splitlines())
                    out.append("```")
                    used.add(bi)
                    fixed += 1
                    replaced = True
                    break
        if not replaced:
            out.append(ln)

    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    if not text.endswith("\n"):
        text += "\n"
    return text, fixed


def fence_count(body: str) -> int:
    return len(re.findall(r"(?m)^```", body)) // 2


def main() -> int:
    con = sqlite3.connect(DB)
    rows = {
        int(r[0]): r[1]
        for r in con.execute(
            "SELECT Id, Body FROM blog_Content WHERE PostType='BlogPost'"
        )
    }
    con.close()

    total_indent = 0
    total_backup = 0
    files = 0
    for path in sorted(POSTS.rglob("*.md")):
        if path.name == "_index.md":
            continue
        raw = path.read_text(encoding="utf-8")
        fm, body = split_fm(raw)
        new_body, n_indent = convert_indented(body)

        m = re.search(r"^cnblogsId:\s*(\d+)\s*$", fm, re.M)
        n_bak = 0
        if m and int(m.group(1)) in rows:
            blocks = backup_pre_blocks(rows[int(m.group(1))])
            # Only attempt backup recovery if still under-fenced relative to backup
            if blocks and fence_count(new_body) < len(blocks):
                new_body, n_bak = recover_collapsed_from_backup(new_body, blocks)

        if new_body != body:
            path.write_text(
                fm.rstrip() + "\n\n" + new_body.lstrip("\n"),
                encoding="utf-8",
                newline="\n",
            )
            files += 1
            total_indent += n_indent
            total_backup += n_bak
            print(
                f"OK {path.relative_to(POSTS)} indent_runs={n_indent} "
                f"backup_collapsed={n_bak} fences={fence_count(new_body)}"
            )

    print(f"\ndone files={files} indent_runs={total_indent} backup_collapsed={total_backup}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
