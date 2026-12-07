#!/usr/bin/env python3
"""Broader layout audit: unfenced code, flat indent, br-code HTML, mixed bold."""

from __future__ import annotations

import re
import sqlite3
from collections import defaultdict
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POSTS = ROOT / "content" / "posts"

CODE_LINE = re.compile(
    r"^\s*(?:"
    r"//|/\*"
    r"|#include\b|#define\b|#ifdef\b|#ifndef\b|#endif\b|#if\b|#else\b"
    r"|(?:void|int|char|long|static|struct|typedef|return|if|else|for|while|switch|case)\b"
    r"|[{}]"
    r"|(?:movl|pushl|popl|jmp|call|iret|cli|sti|\.align|\.globl)\b"
    r"|(?:ifeq|ifneq|\.PHONY:)"
    r"|#!/bin/|#!/usr/bin/"
    r"|(?:DEFINE_|setup_|init_|add_timer|del_timer|spin_lock)"
    r"|\w+\([^;]*\)\s*\{?\s*$"
    r")"
)


def split_fm(text: str) -> str:
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    return text[end + 4 :] if end >= 0 else text


def local_scan(md: str) -> dict:
    fences = list(re.finditer(r"(?m)^```[^\n]*\n([\s\S]*?)^```", md))
    body_nofence = re.sub(r"(?m)^```[^\n]*\n[\s\S]*?^```", "\n", md)
    outside = [
        ln.strip()
        for ln in body_nofence.splitlines()
        if CODE_LINE.match(ln.strip())
        and not ln.strip().startswith("# ")  # md heading uses "# " with space after in some
        and not re.match(r"^#{1,6}\s", ln.strip())
    ]
    # filter markdown headings more carefully - "#include" is code
    outside = [x for x in outside if not re.match(r"^#{1,6}\s+\S", x)]

    flat = 0
    for m in fences:
        lines = m.group(1).splitlines()
        for i, ln in enumerate(lines[:-1]):
            if not ln.rstrip().endswith("{"):
                continue
            nxt = lines[i + 1]
            if not nxt.strip() or nxt.strip() in {"}", "};"}:
                continue
            if nxt.lstrip().startswith("//") or nxt.lstrip().startswith("/*"):
                continue
            lead = len(nxt) - len(nxt.lstrip(" "))
            cur = len(ln) - len(ln.lstrip(" "))
            if lead <= cur:
                flat += 1

    heading_in_fence = bool(
        re.search(r"(?m)^```[^\n]*\n(?:(?!```)[\s\S])*?^##\s+", md)
    )
    bold_amid_code = bool(
        re.search(
            r"(?m)^(?:\s*//|\s*void |\s*int |\s*struct ).{0,80}\n\*\*[^*]{2,40}\*\*",
            md,
        )
    )
    # many consecutive code-ish lines outside fence
    runs = 0
    best_run = 0
    for ln in body_nofence.splitlines():
        s = ln.strip()
        if CODE_LINE.match(s) and not re.match(r"^#{1,6}\s+\S", s):
            runs += 1
            best_run = max(best_run, runs)
        else:
            runs = 0

    return {
        "outside": len(outside),
        "outside_run": best_run,
        "flat": flat,
        "heading_in_fence": heading_in_fence,
        "bold_amid_code": bold_amid_code,
        "fences": len(fences),
        "outside_samples": outside[:5],
    }


def backup_br_code(html: str) -> dict:
    soup = BeautifulSoup(html or "", "html.parser")
    has_pre = bool(
        soup.find("pre")
        or soup.select_one(".cnblogs_code")
        or soup.select_one("ol.hljs-ln")
        or soup.select_one("table code")
    )
    br_code_paras = 0
    br_code_lines = 0
    for p in soup.find_all("p"):
        brs = p.find_all("br")
        if len(brs) < 2:
            continue
        for br in brs:
            br.replace_with("\n")
        lines = [ln.strip() for ln in p.get_text("\n").splitlines() if ln.strip()]
        if len(lines) < 3:
            continue
        hits = sum(1 for ln in lines if CODE_LINE.match(ln))
        if hits >= 3 and hits / len(lines) >= 0.4:
            br_code_paras += 1
            br_code_lines += len(lines)
    return {
        "has_pre": has_pre,
        "br_code_paras": br_code_paras,
        "br_code_lines": br_code_lines,
    }


def main() -> int:
    locals_map: dict[int, Path] = {}
    for p in POSTS.rglob("*.md"):
        if p.name == "_index.md":
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^cnblogsId:\s*(\d+)\s*$", t, re.M)
        if m:
            locals_map[int(m.group(1))] = p

    con = sqlite3.connect(DB)
    rows = {
        int(r[0]): r
        for r in con.execute(
            "SELECT Id, Title, Body, AccessPermission FROM blog_Content WHERE PostType='BlogPost'"
        )
    }
    con.close()

    issues: list[tuple] = []
    for pid, path in sorted(locals_map.items()):
        md = split_fm(path.read_text(encoding="utf-8", errors="replace"))
        loc = local_scan(md)
        bak = {"has_pre": True, "br_code_paras": 0, "br_code_lines": 0}
        title = path.stem
        if pid in rows:
            title = rows[pid][1]
            bak = backup_br_code(rows[pid][2] or "")

        flags = []
        if loc["outside_run"] >= 6 or loc["outside"] >= 12:
            flags.append(f"unfenced-code(run={loc['outside_run']},n={loc['outside']})")
        if loc["flat"] >= 8:
            flags.append(f"flat-indent×{loc['flat']}")
        if loc["heading_in_fence"]:
            flags.append("heading-inside-fence")
        if loc["bold_amid_code"]:
            flags.append("bold-amid-code")
        if bak["br_code_paras"] >= 2 and not bak["has_pre"]:
            flags.append(
                f"backup-br-code(paras={bak['br_code_paras']},lines={bak['br_code_lines']})"
            )
        elif bak["br_code_paras"] >= 3:
            flags.append(f"backup-br-code-with-pre(paras={bak['br_code_paras']})")

        if flags:
            issues.append(
                (
                    len(flags) * 100
                    + loc["outside"]
                    + loc["flat"]
                    + bak["br_code_lines"],
                    pid,
                    title,
                    str(path.relative_to(POSTS)),
                    flags,
                    loc,
                    bak,
                )
            )

    issues.sort(reverse=True)
    print(f"flagged_posts={len(issues)}\n")
    by = defaultdict(int)
    for *_, flags, __, ___ in issues:
        for f in flags:
            by[re.split(r"[×(]", f)[0]] += 1
    print("=== flag counts ===")
    for k, v in sorted(by.items(), key=lambda x: -x[1]):
        print(f"{v}\t{k}")

    print("\n=== details ===")
    for score, pid, title, rel, flags, loc, bak in issues:
        print(f"{pid}\t{rel}")
        print(f"  title={title}")
        print(f"  flags={flags}")
        if loc["outside_samples"]:
            print(f"  outside_sample={loc['outside_samples'][:3]}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
