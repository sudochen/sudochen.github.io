#!/usr/bin/env python3
"""Find posts whose code was authored as <p>/<br> (like 内核定时器), not pre/cnblogs_code."""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POSTS = ROOT / "content" / "posts"

CODE_LINE = re.compile(
    r"^\s*(?:"
    r"//|/\*|\*/|#include\b|#define\b|"
    r"(?:void|int|char|long|static|struct|typedef|return|if|else|for|while)\b|"
    r"[{}]|"
    r"\w+\s*\([^;]*\)\s*\{?\s*$|"
    r"(?:movl|pushl|popl|jmp|call|\.align|\.globl)\b|"
    r"(?:ifeq|ifneq|include)\s|\.PHONY:|"
    r"#!/bin/|#!/usr/bin/"
    r")"
)


def split_fm(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    return (text[: end + 4], text[end + 4 :]) if end >= 0 else ("", text)


def find_locals() -> dict[int, Path]:
    out: dict[int, Path] = {}
    for p in POSTS.rglob("*.md"):
        if p.name == "_index.md":
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^cnblogsId:\s*(\d+)\s*$", t, re.M)
        if m:
            out[int(m.group(1))] = p
    return out


def para_code_stats(html: str) -> dict:
    soup = BeautifulSoup(html or "", "html.parser")
    has_pre = bool(soup.find("pre") or soup.select(".cnblogs_code") or soup.select("ol.hljs-ln"))
    code_paras = 0
    code_lines = 0
    prose_paras = 0
    strong_in_code_para = 0
    samples: list[str] = []

    for p in soup.find_all("p"):
        for br in p.find_all("br"):
            br.replace_with("\n")
        text = p.get_text("\n")
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if len(lines) < 3:
            continue
        hits = sum(1 for ln in lines if CODE_LINE.match(ln))
        ratio = hits / len(lines)
        if ratio >= 0.45 and hits >= 3:
            code_paras += 1
            code_lines += len(lines)
            if p.find(["strong", "b"]):
                strong_in_code_para += 1
            if len(samples) < 2:
                samples.append(" | ".join(lines[:3])[:120])
        elif len(lines) >= 3:
            prose_paras += 1

    return {
        "has_pre": has_pre,
        "code_paras": code_paras,
        "code_lines": code_lines,
        "strong_in_code_para": strong_in_code_para,
        "samples": samples,
    }


def local_issues(md_body: str) -> list[str]:
    flags: list[str] = []
    fences = list(re.finditer(r"(?m)^```[^\n]*\n([\s\S]*?)^```", md_body))
    fence_code = "\n".join(m.group(1) for m in fences)
    # Code-like lines outside fences
    body_nofence = re.sub(r"(?m)^```[^\n]*\n[\s\S]*?^```", "", md_body)
    outside = []
    for ln in body_nofence.splitlines():
        s = ln.strip()
        if CODE_LINE.match(s) and not s.startswith("# ") and not s.startswith("##"):
            # skip markdown headings already
            if s.startswith("#"):
                continue
            outside.append(s)
    if len(outside) >= 8:
        flags.append(f"code-outside-fence×{len(outside)}")

    # Broken indent: many `{\n` followed by sibling depth (line after { has same/less indent)
    bad_indent = 0
    for m in fences:
        lines = m.group(1).splitlines()
        for i, ln in enumerate(lines[:-1]):
            if ln.rstrip().endswith("{") and lines[i + 1].strip() and lines[i + 1].strip() != "}":
                lead = len(lines[i + 1]) - len(lines[i + 1].lstrip(" "))
                cur = len(ln) - len(ln.lstrip(" "))
                if lead <= cur and not lines[i + 1].lstrip().startswith("//"):
                    # next line should usually be deeper
                    if lines[i + 1].strip() not in {"}", "};"}:
                        bad_indent += 1
    if bad_indent >= 5:
        flags.append(f"flat-indent-after-brace×{bad_indent}")

    # **heading** stuck inside what looks like code context
    if re.search(r"(?m)^(?:void |int |struct |//).*\n\*\*[^*]+\*\*", md_body):
        flags.append("bold-heading-after-code")
    if re.search(r"(?m)^```[^\n]*\n(?:(?!```)[\s\S])*?^## ", md_body):
        flags.append("heading-inside-fence")

    return flags


def main() -> int:
    locals_ = find_locals()
    con = sqlite3.connect(DB)
    rows = con.execute(
        """
        SELECT Id, Title, Body, AccessPermission
        FROM blog_Content WHERE PostType='BlogPost' ORDER BY Id
        """
    ).fetchall()
    con.close()

    suspects: list[tuple] = []
    for pid, title, body, perm in rows:
        if (perm or "") != "Anonymous":
            continue
        st = para_code_stats(body or "")
        # Candidate: substantial br-code paragraphs, especially without real pre blocks
        if st["code_paras"] < 2 and st["code_lines"] < 15:
            continue
        path = locals_.get(int(pid))
        local_flags: list[str] = []
        rel = ""
        if path:
            rel = str(path.relative_to(POSTS))
            _, md = split_fm(path.read_text(encoding="utf-8", errors="replace"))
            local_flags = local_issues(md)
        score = st["code_paras"] * 10 + st["code_lines"]
        if not st["has_pre"]:
            score += 50
        if st["strong_in_code_para"]:
            score += 20
        if local_flags:
            score += 30
        suspects.append(
            (
                score,
                int(pid),
                title,
                rel,
                st,
                local_flags,
            )
        )

    suspects.sort(reverse=True)
    print(f"suspects={len(suspects)} (br/p code-like paragraphs)\n")
    print("=== high priority (no pre/cnblogs_code, or local layout flags) ===")
    for score, pid, title, rel, st, flags in suspects:
        if st["has_pre"] and not flags and st["code_paras"] < 3:
            continue
        if not st["has_pre"] or flags or st["code_paras"] >= 3:
            mark = "NEED-FIX" if (not st["has_pre"] or flags) else "check"
            print(
                f"{mark}\t{pid}\tparas={st['code_paras']}\tlines={st['code_lines']}\t"
                f"pre={st['has_pre']}\tstrong={st['strong_in_code_para']}\t{title}"
            )
            print(f"\tlocal={rel or 'MISSING'}")
            if flags:
                print(f"\tflags={flags}")
            if st["samples"]:
                print(f"\tsample={st['samples'][0]}")
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
