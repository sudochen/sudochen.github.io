#!/usr/bin/env python3
"""Rebuild Linux 内核定时器 with preserved / brace-normalized indentation."""

from __future__ import annotations

import html as html_lib
import re
import sqlite3
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POST = ROOT / "content" / "posts" / "Linux驱动" / "Linux 内核定时器.md"
PID = 15949798

CODEISH = re.compile(
    r"^(?:"
    r"//|"
    r"[{}]|"
    r"(?:void|int|char|long|struct|static|extern|return|if|else|for|while)\b|"
    r"(?:DEFINE_|setup_|init_|add_|del_|mod_|lock_|detach_|spin_|open_|call_|cpu_)|"
    r"base\s*=|new_base|timer\.|ret\s*=|"
    r"\w+\s*\([^;]*\)\s*\{?|"
    r"\w+->\w+"
    r")"
)


def normalize_spaces(s: str) -> str:
    s = html_lib.unescape(s)
    # Chinese blog indents often use nbsp / em / ideographic spaces
    s = s.replace("\xa0", " ")
    s = s.replace("\u2002", "  ")
    s = s.replace("\u2003", "    ")
    s = s.replace("\u3000", "    ")
    s = s.replace("\u200b", "")
    s = s.replace("；", ";").replace("（", "(").replace("）", ")")
    return s


def is_code_line(ln: str) -> bool:
    s = ln.strip()
    if not s:
        return True
    if CODEISH.match(s):
        return True
    if s.endswith(("{", "}", ";", ",")):
        return True
    if any(c in s for c in "(){};=->") and re.match(
        r"^[a-zA-Z_][\w\s\->*().&=|!+\-/%\"']+;?$", s
    ):
        return True
    return False


def reindent_c(code: str) -> str:
    """Brace-driven 4-space indent; dangling if/for/else get +1 for next line."""
    lines_out: list[str] = []
    depth = 0
    dangling = False  # previous line was if/for/while/else without {
    for raw in code.splitlines():
        ln = raw.rstrip()
        if not ln.strip():
            lines_out.append("")
            continue
        stripped = ln.strip()
        close_n = 0
        i = 0
        while i < len(stripped) and stripped[i] == "}":
            close_n += 1
            i += 1
            while i < len(stripped) and stripped[i].isspace():
                i += 1
        if close_n:
            depth = max(0, depth - close_n)
            dangling = False

        extra = 1 if dangling else 0
        lines_out.append(("    " * (depth + extra)) + stripped)
        dangling = False

        code_part = stripped.split("//", 1)[0]
        rest = code_part.lstrip("} \t")
        opens = rest.count("{")
        closes = rest.count("}")
        depth = max(0, depth + opens - closes)
        # if / for / while / else without trailing { → next line indents once
        head = rest.rstrip()
        if opens == 0 and re.match(
            r"^(?:if\s*\(.*\)|for\s*\(.*\)|while\s*\(.*\)|else)\s*$", head
        ):
            dangling = True
    while lines_out and not lines_out[-1].strip():
        lines_out.pop()
    return "\n".join(lines_out) + "\n"


def lines_from_fragment(nodes: list) -> list[str]:
    buf: list[str] = []
    cur = ""

    def flush() -> None:
        nonlocal cur
        raw = normalize_spaces(cur).replace("\r", "")
        for piece in raw.split("\n"):
            if piece.strip():
                # keep leading spaces (already normalized)
                lead = len(piece) - len(piece.lstrip(" "))
                # snap to 4-space grid based on original
                level = (lead + 1) // 4
                buf.append(("    " * level) + piece.lstrip(" "))
            else:
                buf.append("")
        cur = ""

    for n in nodes:
        if isinstance(n, NavigableString):
            cur += str(n)
            continue
        if not isinstance(n, Tag):
            continue
        if n.name == "br":
            flush()
            continue
        for br in n.find_all("br"):
            br.replace_with("\n")
        cur += n.get_text("", strip=False)
    flush()
    while buf and not buf[0].strip():
        buf.pop(0)
    while buf and not buf[-1].strip():
        buf.pop()
    cleaned: list[str] = []
    blank = 0
    for ln in buf:
        if not ln.strip():
            blank += 1
            if blank <= 1:
                cleaned.append("")
        else:
            blank = 0
            cleaned.append(ln)
    return cleaned


def should_fence(lines: list[str]) -> bool:
    nonempty = [ln for ln in lines if ln.strip()]
    if not nonempty:
        return False
    if len(nonempty) == 1:
        return is_code_line(nonempty[0]) and (
            nonempty[0].strip().startswith("//")
            or any(c in nonempty[0] for c in "(){};")
        )
    code_n = sum(1 for ln in nonempty if is_code_line(ln))
    return code_n / len(nonempty) >= 0.5


def emit_lines(lines: list[str], parts: list[str]) -> None:
    if not lines:
        return
    if should_fence(lines):
        body = reindent_c("\n".join(lines))
        parts.append("```c\n" + body + "```\n")
    else:
        text = " ".join(ln.strip() for ln in lines if ln.strip())
        if text:
            parts.append(text + "\n")


def split_paragraph(p: Tag, parts: list[str]) -> None:
    nodes = list(p.children)
    segment: list = []

    def flush_seg() -> None:
        nonlocal segment
        if segment:
            emit_lines(lines_from_fragment(segment), parts)
            segment = []

    for n in nodes:
        if isinstance(n, Tag) and n.name in {"strong", "b"}:
            flush_seg()
            title = n.get_text(" ", strip=True)
            if title:
                parts.append("## " + title + "\n")
            continue
        segment.append(n)
    flush_seg()


def main() -> int:
    con = sqlite3.connect(DB)
    body = con.execute("SELECT Body FROM blog_Content WHERE Id=?", (PID,)).fetchone()[0]
    con.close()

    soup = BeautifulSoup(body or "", "html.parser")
    for tag in soup.find_all(["span", "font"]):
        tag.unwrap()

    parts: list[str] = []
    for el in soup.children:
        if not isinstance(el, Tag):
            continue
        name = el.name.lower()
        if name in {"h1", "h2", "h3"}:
            parts.append("#" * int(name[1]) + " " + el.get_text(" ", strip=True) + "\n")
        elif name == "p":
            split_paragraph(el, parts)
        elif name in {"strong", "b"}:
            parts.append("## " + el.get_text(" ", strip=True) + "\n")
        else:
            t = el.get_text("\n", strip=True)
            if t:
                parts.append(t + "\n")

    md_body = "\n".join(parts)
    while True:
        merged = re.sub(
            r"```c\n([\s\S]*?)```\n\n```c\n",
            r"```c\n\1",
            md_body,
        )
        if merged == md_body:
            break
        md_body = merged
    # Re-indent after merge (depths must restart per fence)
    def reindent_fence(m: re.Match[str]) -> str:
        return "```c\n" + reindent_c(m.group(1)) + "```"

    md_body = re.sub(r"```c\n([\s\S]*?)```", reindent_fence, md_body)
    md_body = re.sub(
        r"(?m)^(```c\n(?:(?!```)[\s\S])*?)^函数分析\s*\n([\s\S]*?)^```",
        lambda m: m.group(1)
        + "```\n\n## 函数分析\n\n```c\n"
        + reindent_c(m.group(2))
        + "```",
        md_body,
    )
    md_body = re.sub(r"(?m)^函数分析\s*$", "## 函数分析", md_body)
    md_body = re.sub(r"\n{3,}", "\n\n", md_body).strip() + "\n"

    old = POST.read_text(encoding="utf-8")
    end = old.find("\n---", 3) if old.startswith("---") else -1
    fm = old[: end + 4] if end >= 0 else "---\n---"
    if "cnblogsMarkdown:" in fm:
        fm = re.sub(r"^cnblogsMarkdown:\s*.*$", "cnblogsMarkdown: true", fm, flags=re.M)
    else:
        fm = fm[:-3] + "cnblogsMarkdown: true\n---"

    POST.write_text(fm.rstrip() + "\n\n" + md_body, encoding="utf-8", newline="\n")
    print(f"wrote {POST.relative_to(ROOT)}")
    # show indented samples
    print(md_body[md_body.find("```c") : md_body.find("```c") + 500])
    print("---")
    i = md_body.find("## 函数分析")
    print(md_body[i : i + 700])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
