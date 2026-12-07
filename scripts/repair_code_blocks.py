#!/usr/bin/env python3
"""Repair cnblogs_code / hljs-ln blocks that were flattened or numbered."""

from __future__ import annotations

import html as html_lib
import re
import sqlite3
import subprocess
import tempfile
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POSTS = ROOT / "content" / "posts"


def split_front_matter(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    if end < 0:
        return "", text
    return text[: end + 4], text[end + 4 :].lstrip("\n")


def find_local(cnblogs_id: int) -> Path | None:
    needle = f"cnblogsId: {cnblogs_id}"
    for p in POSTS.rglob("*.md"):
        if needle in p.read_text(encoding="utf-8", errors="replace"):
            return p
    return None


def strip_line_number_prefixes(text: str) -> str:
    lines: list[str] = []
    for ln in text.replace("\r", "").split("\n"):
        # "12 #define ..." — drop the number + one separator space, keep indent.
        ln = re.sub(r"^\s*\d{1,4}( |$)", "", ln)
        lines.append(ln.rstrip())
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    out: list[str] = []
    blank = 0
    for ln in lines:
        if not ln.strip():
            blank += 1
            if blank <= 1:
                out.append("")
        else:
            blank = 0
            out.append(ln)
    return "\n".join(out) + "\n"


def extract_cnblogs_code_text(block_html: str) -> str:
    block = block_html
    block = re.sub(r'<div class="cnblogs_code_toolbar"[^>]*>.*?</div>', "", block, flags=re.S | re.I)
    # Teal #008080 digit-only spans are always line numbers.
    # Replace with "" (not "\n") — source HTML already has newlines between lines.
    block = re.sub(
        r'<span[^>]*color:\s*#008080[^>]*>\s*\d+\s*</span>\s*',
        "",
        block,
        flags=re.I,
    )
    # Purple #800080: line numbers are followed by whitespace then code
    # ("1 #include"). Literals abut the next token ("8(%ebp)", "4096,%ebx")
    # and must be kept. Keep leading whitespace/newlines so lines do not join.
    block = re.sub(
        r"(?<=>)(\s*)<span[^>]*color:\s*#800080[^>]*>\s*\d+\s*</span>(?=\s)",
        r"\1",
        block,
        flags=re.I,
    )
    block = re.sub(r"<br\s*/?>", "\n", block, flags=re.I)
    block = re.sub(r"<span[^>]*>", "", block, flags=re.I)
    block = re.sub(r"</span>", "", block, flags=re.I)
    block = re.sub(r"</?pre[^>]*>", "", block, flags=re.I)
    block = re.sub(r"</?code[^>]*>", "", block, flags=re.I)
    block = html_lib.unescape(block)
    return strip_line_number_prefixes(block)


def detect_lang(code: str) -> str:
    if re.search(r"(?m)^(?:diff --git |--- a/|\+\+\+ b/)", code):
        return "diff"
    if re.search(r"(?m)^#!/(?:usr/)?bin/(?:env )?(?:ba)?sh", code):
        return "bash"
    if re.search(r"(?m)^(?:ifeq|ifneq|ifdef|ifndef|include)\b", code) and "$(" in code:
        return "makefile"
    if re.search(
        r"(?m)^\s*(?:movl|pushl|popl|\.align|\.globl|cli|sti|iret)\b", code
    ):
        return "asm"
    if len(re.findall(r"%[er]?[abcd]x|%[er]?[sd]i|%[er]?[sb]p", code)) >= 4:
        return "asm"
    if code.count("$(call ") + code.count("obj-y") + code.count(".PHONY:") >= 2:
        return "makefile"
    return "c"


def pre_code_html(code: str, lang: str | None = None) -> str:
    lang = lang or detect_lang(code)
    escaped = (
        code.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    )
    return f'<pre><code class="language-{lang}">{escaped}</code></pre>'


def replace_cnblogs_code(raw_html: str) -> str:
    """Replace every div.cnblogs_code using raw HTML so <stdio.h> survives."""
    out: list[str] = []
    pos = 0
    lower = raw_html.lower()
    for m in re.finditer(r'<div class="cnblogs_code"[^>]*>', raw_html, re.I):
        out.append(raw_html[pos : m.start()])
        i = m.end()
        depth = 1
        end = None
        while i < len(raw_html) and depth:
            next_open = lower.find("<div", i)
            next_close = lower.find("</div>", i)
            if next_close < 0:
                break
            if next_open >= 0 and next_open < next_close:
                depth += 1
                i = next_open + 4
            else:
                depth -= 1
                if depth == 0:
                    end = next_close
                    break
                i = next_close + 6
        if end is None:
            out.append(raw_html[m.start() : m.end()])
            pos = m.end()
            continue
        inner = raw_html[m.end() : end]
        out.append(pre_code_html(extract_cnblogs_code_text(inner)))
        pos = end + len("</div>")
    out.append(raw_html[pos:])
    return "".join(out)


def replace_hljs_lists(html_body: str) -> str:
    soup = BeautifulSoup(html_body, "html.parser")
    for ol in soup.select("ol.hljs-ln"):
        lines = []
        for li in ol.find_all("li", recursive=False):
            # strip=False keeps spaces inside nested hljs spans ("unsigned int")
            line = li.get_text("", strip=False)
            line = re.sub(r"[ \t]+", " ", line).strip()
            lines.append(line)
        code = "\n".join(lines) + "\n"
        ol.replace_with(BeautifulSoup(pre_code_html(code), "html.parser"))
    return str(soup)


def unwrap_presentation(html_body: str) -> str:
    soup = BeautifulSoup(html_body, "html.parser")
    for tag in soup.select("span, font"):
        if tag.find_parent("pre"):
            continue
        tag.unwrap()
    for p in soup.find_all("p"):
        if p.find_parent("pre"):
            continue
        if p.get_text(strip=True) in {"", "\xa0"} and not p.find("img"):
            p.decompose()
    return str(soup)


def html_to_markdown(html_body: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.html"
        dst = Path(tmp) / "out.md"
        src.write_text(html_body, encoding="utf-8")
        subprocess.run(
            [
                "pandoc",
                str(src),
                "-f",
                "html",
                "-t",
                "gfm",
                "--wrap=none",
                "-o",
                str(dst),
            ],
            check=True,
            capture_output=True,
        )
        md = dst.read_text(encoding="utf-8")

    lines = [ln[:-1].rstrip() if ln.endswith("\\") else ln for ln in md.splitlines()]
    md = "\n".join(lines)
    for ch in "$", "*", "[", "]", "#", "_", "<", ">", "|":
        md = md.replace("\\" + ch, ch)
    md = html_lib.unescape(md).replace("\u00a0", " ")
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def relocalize_images(new_body: str, old_body: str) -> str:
    old_locals = re.findall(r"!\[([^\]]*)\]\((/images/cnblogs/[^)]+)\)", old_body)
    new_remotes = re.findall(
        r"!\[([^\]]*)\]\((https?://[^)]+)\)",
        new_body,
        flags=re.I,
    )
    if not new_remotes:
        return new_body
    if old_locals and len(old_locals) == len(new_remotes):
        for (_a, remote), (_b, local_url) in zip(new_remotes, old_locals):
            new_body = new_body.replace(remote, local_url)
        return new_body
    # basename heuristic
    for _alt, remote in new_remotes:
        base = Path(re.sub(r"[?#].*$", "", remote)).name
        stem = Path(base).stem[:24]
        for _a, loc in old_locals:
            if stem and stem in loc:
                new_body = new_body.replace(remote, loc)
                break
    return new_body


def main() -> int:
    con = sqlite3.connect(DB)
    rows = con.execute(
        """
        SELECT Id, Title, Body FROM blog_Content
        WHERE Body LIKE '%cnblogs_code%'
           OR Body LIKE '%hljs-ln%'
        ORDER BY Id
        """
    ).fetchall()
    con.close()

    fixed = 0
    for pid, title, body in rows:
        local = find_local(int(pid))
        if not local:
            print(f"MISS {pid} {title}")
            continue

        raw = body or ""
        html_body = raw
        if "cnblogs_code" in html_body:
            html_body = replace_cnblogs_code(html_body)
        if "hljs-ln" in raw:
            html_body = replace_hljs_lists(html_body)
        html_body = unwrap_presentation(html_body)

        md_body = html_to_markdown(html_body)
        old = local.read_text(encoding="utf-8")
        fm, old_body = split_front_matter(old)
        md_body = relocalize_images(md_body, old_body)

        if re.search(r"^cnblogsMarkdown:\s*", fm, re.M):
            fm = re.sub(
                r"^cnblogsMarkdown:\s*.*$",
                "cnblogsMarkdown: true",
                fm,
                flags=re.M,
            )
        elif fm.endswith("---"):
            fm = fm[:-3] + "cnblogsMarkdown: true\n---"

        local.write_text(fm.rstrip() + "\n\n" + md_body, encoding="utf-8", newline="\n")
        print(f"FIX {local.relative_to(POSTS)} ({title})")
        fixed += 1

    print(f"done fixed={fixed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
