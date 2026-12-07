#!/usr/bin/env python3
"""Audit markdown code fences: language tags vs content, breakage patterns."""

from __future__ import annotations

import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "content" / "posts"
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"

FENCE_RE = re.compile(r"(?m)^```([^\n]*)\n([\s\S]*?)^```\s*$")

ASM_RE = re.compile(
    r"(?m)^\s*(?:movl|pushl|popl|movw|movb|jmp|call|iret|lldt|cli|sti|"
    r"incl|decl|cmpl|xchgl|addl|subl|andl|orl|xorl|leal|ret|leave|"
    r"\.align|\.globl|\.section|\.byte|\.word|\.long|ENTRY\(|ENDPROC\()"
)
SHELL_RE = re.compile(
    r"(?m)^\s*(?:#!/usr/bin/(?:env )?(?:ba)?sh|#!/bin/(?:ba)?sh|"
    r"uci |opkg |export |echo |mkdir |sudo |apt[- ]|yum |"
    r"ifconfig |iptables |ip route|ip addr|cat <<|chmod |chown |"
    r"systemctl |service |mount |umount |wget |curl )"
)
MAKE_RE = re.compile(
    r"(?m)^(?:\.PHONY:|ifeq\s*\(|ifneq\s*\(|ifdef\s+|ifndef\s+|"
    r"include\s+|\$\(call |obj-[ym]\s*[+:]?=|ccflags-y|EXTRA_CFLAGS)"
)
C_RE = re.compile(
    r"(?m)^\s*(?:#include\s*[<\"]|#define |#ifdef |#ifndef |#endif\b|"
    r"typedef\s|struct\s+\w+|enum\s+\w+|union\s+\w+|"
    r"(?:static\s+)?(?:inline\s+)?(?:const\s+)?(?:unsigned\s+)?"
    r"(?:void|int|char|long|short|float|double|size_t|ssize_t|bool)\b)"
)
BROKEN_ASSIGN = re.compile(r"=\s*\n\s*;")
BROKEN_MOVL = re.compile(r"(?m)^\s*movl\s*$|^\(%e[abcd]x\)")
BROKEN_DOLLAR = re.compile(r"\$\s*\n|,\$\w|\baddl \$,")
MISSING_OFFSET = re.compile(r"(?m)movl\s+\(%ebp\)")  # often should be N(%ebp)


def split_fm(text: str) -> str:
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    return text[end + 4 :] if end >= 0 else text


def score(code: str) -> dict[str, int]:
    return {
        "asm": len(ASM_RE.findall(code)),
        "shell": len(SHELL_RE.findall(code)),
        "make": len(MAKE_RE.findall(code)),
        "c": len(C_RE.findall(code)),
    }


def guess_lang(code: str, scores: dict[str, int]) -> str | None:
    # strong signals first
    if re.search(r"(?m)^#!/(?:usr/)?bin/(?:env )?(?:ba)?sh", code):
        return "bash"
    if scores["asm"] >= 3 and scores["asm"] > scores["c"]:
        return "asm"
    if scores["make"] >= 3 and scores["make"] >= scores["c"]:
        return "makefile"
    if scores["shell"] >= 3 and scores["shell"] >= scores["c"]:
        return "bash"
    if scores["c"] >= 2:
        return "c"
    # asm with # comments and %regs even if few opcodes matched
    if re.search(r"%[er]?[abcd]x|%e[sb]p|%e[sd]i|%e[is]p", code) and re.search(
        r"(?m)^\s*\w+\s+%", code
    ):
        return "asm"
    return None


def main() -> int:
    lang_counts: Counter[str] = Counter()
    wrong_lang: list[tuple[str, str, str, dict[str, int]]] = []
    broken: dict[str, list[str]] = defaultdict(list)
    bare: list[str] = []
    weird_lang: list[tuple[str, str]] = []

    for p in sorted(POSTS.rglob("*.md")):
        if p.name == "_index.md":
            continue
        body = split_fm(p.read_text(encoding="utf-8", errors="replace"))
        rel = str(p.relative_to(POSTS))
        for m in FENCE_RE.finditer(body):
            raw_lang = m.group(1)
            lang = raw_lang.strip()
            code = m.group(2)
            # detect BEL / corruption in lang tag
            if any(ord(c) < 32 for c in raw_lang):
                weird_lang.append((rel, repr(raw_lang)))
            key = lang or "(none)"
            lang_counts[key] += 1
            if not lang:
                bare.append(rel)
            sc = score(code)
            guessed = guess_lang(code, sc)
            if guessed and lang in {"c", "C", ""} and guessed != "c":
                wrong_lang.append((rel, lang or "(none)", guessed, sc))
            elif guessed and lang and guessed != lang and lang.lower() in {
                "c",
                "cpp",
                "c++",
            }:
                if guessed in {"asm", "bash", "makefile"}:
                    wrong_lang.append((rel, lang, guessed, sc))

            if BROKEN_ASSIGN.search(code):
                broken["broken-assign"].append(rel)
            if BROKEN_MOVL.search(code):
                broken["broken-movl-split"].append(rel)
            if BROKEN_DOLLAR.search(code):
                broken["broken-dollar"].append(rel)
            if MISSING_OFFSET.search(code) and "ebp" in code:
                # only flag if also has other offsets nearby suggesting AT&T asm
                if re.search(r"\d+\(%ebp\)", code) or "pushl" in code:
                    broken["mixed-missing-offset"].append(rel)
            # chroma-dangerous: asm with # comments labeled as c
            if lang.lower() in {"c", "cpp", "c++"} and sc["asm"] >= 2:
                if re.search(r"(?m)^\s*#\s+\S+", code) or re.search(
                    r"%[er]?[abcd]x.*#", code
                ):
                    broken["asm-hash-in-c-fence"].append(rel)

    print("=== fence language counts ===")
    for k, v in lang_counts.most_common():
        print(f"{v}\t{k}")

    print(f"\n=== bare fences (no language): {len(set(bare))} posts ===")
    for rel in sorted(set(bare))[:30]:
        print(rel)

    print(f"\n=== likely wrong language: {len(wrong_lang)} ===")
    by_guess: dict[str, list] = defaultdict(list)
    for item in wrong_lang:
        by_guess[item[2]].append(item)
    for guess, items in sorted(by_guess.items()):
        print(f"\n-- should be {guess} ({len(items)}) --")
        for rel, lang, g, sc in items[:40]:
            print(f"  {rel}\tnow={lang}\tscores={sc}")

    print("\n=== breakage patterns ===")
    for k, rels in broken.items():
        uniq = sorted(set(rels))
        print(f"{k}: {len(uniq)}")
        for rel in uniq[:20]:
            print(f"  {rel}")

    if weird_lang:
        print("\n=== corrupted language tags ===")
        for rel, rep in weird_lang:
            print(rel, rep)

    # Digit comparison for cnblogs_code posts (source vs md fences)
    print("\n=== digit loss vs backup (cnblogs_code, ratio<0.85) ===")
    if DB.exists():
        con = sqlite3.connect(DB)
        rows = con.execute(
            "SELECT Id, Title, Body FROM blog_Content WHERE Body LIKE '%cnblogs_code%'"
        ).fetchall()
        locals_map: dict[int, Path] = {}
        for p in POSTS.rglob("*.md"):
            t = p.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"^cnblogsId:\s*(\d+)\s*$", t, re.M)
            if m:
                locals_map[int(m.group(1))] = p

        import html as html_lib
        from bs4 import BeautifulSoup

        loss = []
        for pid, title, body in rows:
            path = locals_map.get(int(pid))
            if not path:
                continue
            soup = BeautifulSoup(html_lib.unescape(body or ""), "html.parser")
            src_chunks = []
            for tag in soup.select("div.cnblogs_code, pre"):
                src_chunks.append(tag.get_text(" ", strip=False))
            src = "\n".join(src_chunks)
            src_d = len(re.findall(r"\d+", src))
            md = split_fm(path.read_text(encoding="utf-8", errors="replace"))
            md_code = "\n".join(m.group(2) for m in FENCE_RE.finditer(md))
            if not md_code.strip():
                md_code = md
            md_d = len(re.findall(r"\d+", md_code))
            if src_d >= 30 and md_d / src_d < 0.85:
                loss.append(
                    (
                        md_d / src_d,
                        int(pid),
                        title,
                        src_d,
                        md_d,
                        str(path.relative_to(POSTS)),
                    )
                )
        for row in sorted(loss)[:40]:
            print(
                f"{row[0]:.2f}\t{row[1]}\tsrc={row[3]}\tmd={row[4]}\t{row[5]}"
            )
        print(f"digit_loss_count={len(loss)}")
        con.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
