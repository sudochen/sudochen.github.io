#!/usr/bin/env python3
"""Repair posts whose code was authored as <p> + <br> (no pre/cnblogs_code)."""

from __future__ import annotations

import html as html_lib
import re
import sqlite3
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POSTS = ROOT / "content" / "posts"

# (cnblogsId, default fence lang)
TARGETS = [
    (15930393, "ld"),  # 链接脚本三篇博客
]

CODEISH = re.compile(
    r"^(?:"
    r"//|/\*|\*/|"
    r"[{}]|"
    r"(?:void|int|char|long|static|struct|typedef|return|if|else|for|while|"
    r"OUTPUT_|ENTRY|SECTIONS|MEMORY|KEEP|ALIGN|PROVIDE|EXTERN)\b|"
    r"\.text|\.data|\.bss|\.rodata|"
    r"SECTIONS\s*\{|"
    r"[.#]\w+|ldr\b|adr\b|cmp\b|mov\b|b\s+\w+|bl\s+\w+|"
    r"\w+\s*\([^;]*\)\s*\{?\s*$|"
    r"\w+\s*=\s*."
    r")"
)


def find_local(pid: int) -> Path | None:
    needle = f"cnblogsId: {pid}"
    for p in POSTS.rglob("*.md"):
        if needle in p.read_text(encoding="utf-8", errors="replace"):
            return p
    return None


def normalize_spaces(s: str) -> str:
    s = html_lib.unescape(s)
    s = s.replace("\xa0", " ")
    s = s.replace("\u2002", "  ")
    s = s.replace("\u2003", "    ")
    s = s.replace("\u3000", "    ")
    s = s.replace("\u200b", "")
    return s


def is_code_line(ln: str) -> bool:
    s = ln.strip()
    if not s:
        return True
    if CODEISH.match(s):
        return True
    if s.endswith(("{", "}", ";", ",", ":")):
        return True
    if re.match(r"^[.\w][\w.\-]*\s+\S+", s) and any(c in s for c in "{}();=*"):
        return True
    # linker script regions / assignments
    if re.match(r"^\.\s*=", s) or re.match(r"^\w[\w.]*\s*:", s):
        return True
    return False


def reindent(code: str, width: int = 4) -> str:
    lines_out: list[str] = []
    depth = 0
    dangling = False
    for raw in code.splitlines():
        if not raw.strip():
            lines_out.append("")
            continue
        stripped = raw.strip()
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
        lines_out.append((" " * width * (depth + extra)) + stripped)
        dangling = False
        # Strip // comments only — do NOT cut on ';' (breaks for-loops).
        code_part = stripped.split("//", 1)[0]
        rest = code_part.lstrip("} \t")
        opens = rest.count("{")
        closes = rest.count("}")
        depth = max(0, depth + opens - closes)
        head = rest.rstrip()
        if opens == 0 and re.match(
            r"^(?:if\s*\(.*\)|for\s*\(.*\)|while\s*\(.*\)|else)\s*$", head
        ):
            dangling = True
    while lines_out and not lines_out[-1].strip():
        lines_out.pop()
    return "\n".join(lines_out) + "\n"


def lines_from_nodes(nodes: list) -> list[str]:
    buf: list[str] = []
    cur = ""

    def flush() -> None:
        nonlocal cur
        raw = normalize_spaces(cur).replace("\r", "")
        for piece in raw.split("\n"):
            if piece.strip():
                lead = len(piece) - len(piece.lstrip(" "))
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
    if len(nonempty) < 2:
        return len(nonempty) == 1 and is_code_line(nonempty[0]) and any(
            c in nonempty[0] for c in "(){};=."
        )
    hits = sum(1 for ln in nonempty if is_code_line(ln))
    return hits / len(nonempty) >= 0.45


def emit(lines: list[str], parts: list[str], lang: str) -> None:
    if not lines:
        return
    if should_fence(lines):
        body = reindent("\n".join(lines))
        # linker scripts: prefer ld; C-looking get c
        use = lang
        if re.search(r"(?m)^(?:SECTIONS|OUTPUT_FORMAT|OUTPUT_ARCH|ENTRY)\b", body):
            use = "ld"
        elif re.search(r"(?m)^(?:void|int|#include)\b", body):
            use = "c"
        elif re.search(r"(?m)^\s*(?:ldr|adr|mov|cmp|b |bl )\b", body):
            use = "asm"
        parts.append(f"```{use}\n{body}```\n")
    else:
        text = " ".join(ln.strip() for ln in lines if ln.strip())
        if text:
            parts.append(text + "\n")


def split_p(p: Tag, parts: list[str], lang: str) -> None:
    seg: list = []

    def flush() -> None:
        nonlocal seg
        if seg:
            emit(lines_from_nodes(seg), parts, lang)
            seg = []

    for n in p.children:
        if isinstance(n, Tag) and n.name in {"strong", "b"}:
            flush()
            title = n.get_text(" ", strip=True)
            if title:
                parts.append("## " + title + "\n")
            continue
        seg.append(n)
    flush()


def rebuild(pid: int, default_lang: str) -> None:
    con = sqlite3.connect(DB)
    row = con.execute(
        "SELECT Title, Body FROM blog_Content WHERE Id=?", (pid,)
    ).fetchone()
    con.close()
    if not row:
        print("MISS DB", pid)
        return
    title, body = row
    local = find_local(pid)
    if not local:
        print("MISS local", pid, title)
        return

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
            split_p(el, parts, default_lang)
        elif name in {"strong", "b"}:
            parts.append("## " + el.get_text(" ", strip=True) + "\n")
        elif name in {"ul", "ol"}:
            for li in el.find_all("li", recursive=False):
                parts.append("- " + li.get_text(" ", strip=True) + "\n")
        else:
            t = el.get_text("\n", strip=True)
            if t:
                parts.append(t + "\n")

    md = "\n".join(parts)
    # merge adjacent same-lang fences
    while True:
        merged = re.sub(
            r"```(\w+)\n([\s\S]*?)```\n\n```\1\n",
            r"```\1\n\2",
            md,
        )
        if merged == md:
            break
        md = merged

    def reindent_fence(m: re.Match[str]) -> str:
        return f"```{m.group(1)}\n{reindent(m.group(2))}```"

    md = re.sub(r"```(\w+)\n([\s\S]*?)```", reindent_fence, md)
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"

    old = local.read_text(encoding="utf-8")
    end = old.find("\n---", 3) if old.startswith("---") else -1
    fm = old[: end + 4] if end >= 0 else "---\n---"
    if "cnblogsMarkdown:" in fm:
        fm = re.sub(r"^cnblogsMarkdown:\s*.*$", "cnblogsMarkdown: true", fm, flags=re.M)
    else:
        fm = fm[:-3] + "cnblogsMarkdown: true\n---"

    local.write_text(fm.rstrip() + "\n\n" + md, encoding="utf-8", newline="\n")
    print(f"OK {local.relative_to(POSTS)} ({title}) fences={md.count('```')//2}")


def reindent_existing_fences(rel: str) -> None:
    path = POSTS / rel
    text = path.read_text(encoding="utf-8")
    end = text.find("\n---", 3)
    fm, body = text[: end + 4], text[end + 4 :]

    def fix(m: re.Match[str]) -> str:
        lang, code = m.group(1), m.group(2)
        return f"```{lang}\n{reindent(code)}```"

    new_body = re.sub(r"(?m)^```([^\n]*)\n([\s\S]*?)^```", fix, body)
    path.write_text(fm.rstrip() + "\n\n" + new_body.lstrip("\n"), encoding="utf-8", newline="\n")
    print(f"REINDENT {rel}")


def fence_leading_defines(rel: str) -> None:
    path = POSTS / rel
    text = path.read_text(encoding="utf-8")
    end = text.find("\n---", 3)
    fm, body = text[: end + 4], text[end + 4 :]
    # wrap consecutive #define lines near top
    new_body, n = re.subn(
        r"(?ms)((?:^#define[^\n]*\n){3,})",
        r"\n```c\n\1```\n\n",
        body,
        count=1,
    )
    if n:
        path.write_text(
            fm.rstrip() + "\n\n" + new_body.lstrip("\n"), encoding="utf-8", newline="\n"
        )
        print(f"DEFINE-FENCE {rel}")
    else:
        print(f"SKIP defines {rel}")


def main() -> int:
    for pid, lang in TARGETS:
        rebuild(pid, lang)
    reindent_existing_fences(r"CPU及汇编\ARM MMU.md")
    fence_leading_defines(r"Linux0.11\Linux0.11 Not owner.md")
    # reindent Not owner non-diff fences
    path = POSTS / r"Linux0.11\Linux0.11 Not owner.md"
    text = path.read_text(encoding="utf-8")
    end = text.find("\n---", 3)
    fm, body = text[: end + 4], text[end + 4 :]

    def fix(m: re.Match[str]) -> str:
        lang, code = m.group(1).strip(), m.group(2)
        if lang.lower() in {"diff", "patch"}:
            return m.group(0)
        return f"```{lang or 'c'}\n{reindent(code)}```"

    new_body = re.sub(r"(?m)^```([^\n]*)\n([\s\S]*?)^```", fix, body)
    path.write_text(fm.rstrip() + "\n\n" + new_body.lstrip("\n"), encoding="utf-8", newline="\n")
    print("REINDENT Not owner non-diff fences")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
