#!/usr/bin/env python3
"""Retag markdown fences whose language does not match content."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "content" / "posts"

FENCE_RE = re.compile(r"(?m)^(```)([^\n]*)\n([\s\S]*?)(^```\s*$)")

ASM_RE = re.compile(
    r"(?m)^\s*(?:movl|pushl|popl|movw|movb|jmp|je\b|jne\b|jz\b|jnz\b|"
    r"call\b|iret|lldt|cli|sti|incl|decl|cmpl|xchgl|addl|subl|"
    r"andl|orl|xorl|leal|ret\b|leave\b|int\s+\$|"
    r"\.align|\.globl|\.section|\.byte|\.word|\.long|"
    r"ENTRY\(|ENDPROC\(|SWITCH_TO)"
)
SHELL_RE = re.compile(
    r"(?m)^\s*(?:#!/usr/bin/(?:env )?(?:ba)?sh|#!/bin/(?:ba)?sh|"
    r"uci |opkg |export |echo |mkdir |sudo |apt[- ]|yum |"
    r"ifconfig |iptables |ip route|ip addr|cat <<|chmod |chown |"
    r"systemctl |service |wget |curl |busybox )"
)
MAKE_RE = re.compile(
    r"(?m)^(?:\.PHONY:|ifeq\s*\(|ifneq\s*\(|ifdef\s+|ifndef\s+|"
    r"include\s+|\$\(call |obj-[ym]\s*[+:]?=|ccflags-y|"
    r"define\s+\w+|endef\b|PKG_\w+\s*[?:]?=)"
)
C_RE = re.compile(
    r"(?m)^\s*(?:#include\s*[<\"]|#define |#ifdef |#ifndef |"
    r"typedef\s|struct\s+\w+|"
    r"(?:static\s+)?(?:inline\s+)?(?:const\s+)?"
    r"(?:void|int|char|long|short|size_t|ssize_t)\b)"
)
DIFF_RE = re.compile(r"(?m)^(?:diff --git |index [0-9a-f]+\.\.|--- a/|\+\+\+ b/)")
PYTHON_RE = re.compile(r"(?m)^\s*(?:import |from \w+ import |def |class |if __name__)")


def split_fm(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    if end < 0:
        return "", text
    return text[: end + 4], text[end + 4 :]


def guess(code: str) -> str | None:
    if DIFF_RE.search(code):
        return "diff"
    if (
        PYTHON_RE.search(code)
        and code.count("def ") + code.count("import ") >= 2
        and "#include" not in code
        and "struct " not in code
        and "#define" not in code
        and "#ifndef" not in code
        and "class " in code
        and ("self." in code or "def __init__" in code or "import " in code)
    ):
        return "python"
    if re.search(r"(?m)^#!/(?:usr/)?bin/(?:env )?(?:ba|a)?sh", code):
        return "bash"

    asm_n = len(ASM_RE.findall(code))
    shell_n = len(SHELL_RE.findall(code))
    make_n = len(MAKE_RE.findall(code))
    c_n = len(C_RE.findall(code))
    dollar_paren = len(re.findall(r"\$\(", code))

    # Makefile: $(...) dense, or classic make directives
    if re.search(r"(?m)^(?:ifeq|ifneq|ifdef|ifndef|include)\b", code) and dollar_paren >= 1:
        return "makefile"
    if make_n >= 1 and dollar_paren >= 5 and dollar_paren > asm_n:
        return "makefile"
    if make_n >= 2 and dollar_paren >= 3 and make_n + dollar_paren > asm_n:
        return "makefile"
    if make_n >= 4 and make_n >= c_n:
        return "makefile"

    if asm_n >= 3 and asm_n > c_n and dollar_paren < asm_n:
        return "asm"
    # AT&T asm with %reg and # comments
    if (
        len(re.findall(r"%[er]?[abcd]x|%[er]?[sd]i|%[er]?[sb]p", code)) >= 4
        and asm_n >= 1
        and c_n <= 2
    ):
        return "asm"

    if shell_n >= 3 and shell_n >= c_n:
        return "bash"
    if c_n >= 2:
        return "c"
    return None


def should_retag(current: str, guessed: str) -> bool:
    cur = current.strip().lower()
    if not cur:
        return True
    if cur in {"c", "cpp", "c++"} and guessed in {"asm", "bash", "makefile", "diff", "python"}:
        return True
    if cur == "asm" and guessed == "c":
        # fork C blocks mistakenly asm — allow
        return True
    return False


def main() -> int:
    changed_files = 0
    retags = 0
    for p in sorted(POSTS.rglob("*.md")):
        if p.name == "_index.md":
            continue
        text = p.read_text(encoding="utf-8")
        fm, body = split_fm(text)

        def repl(m: re.Match[str]) -> str:
            nonlocal retags
            ticks, lang, code, close = m.group(1), m.group(2), m.group(3), m.group(4)
            guessed = guess(code)
            if not guessed:
                return m.group(0)
            if should_retag(lang, guessed):
                retags += 1
                print(f"  {p.relative_to(POSTS)}: {lang.strip() or '(none)'} -> {guessed}")
                return f"{ticks}{guessed}\n{code}{close}"
            return m.group(0)

        new_body = FENCE_RE.sub(repl, body)
        if new_body != body:
            p.write_text(fm.rstrip() + "\n\n" + new_body.lstrip("\n"), encoding="utf-8", newline="\n")
            changed_files += 1

    print(f"done files={changed_files} retags={retags}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
