#!/usr/bin/env python3
"""Re-convert posts whose cnblogs Highlighter code blocks were flattened."""

from __future__ import annotations

import html as html_lib
import re
import sqlite3
import subprocess
import tempfile
from pathlib import Path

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


def preprocess_html(body: str) -> str:
    from bs4 import BeautifulSoup  # local import keeps script light if unused

    soup = BeautifulSoup(body, "html.parser")

    for node in soup.select(
        "div.cnblogs_Highlighter pre, pre[class*=brush], div.cnblogs_code, pre.cnblogs_code"
    ):
        code_text = node.get_text("\n", strip=False)
        # Highlighter often wraps everything in one span; normalize newlines
        code_text = code_text.replace("\r\n", "\n").replace("\r", "\n")
        code_text = re.sub(r"\n{3,}", "\n\n", code_text)
        lang = ""
        cls = " ".join(node.get("class") or [])
        m = re.search(r"brush:([a-z0-9#+]+)", cls, re.I)
        if m:
            lang = m.group(1)
            if lang.lower() == "csharp":
                lang = "c"  # cnblogs mis-tag; usually C for these posts
        pre = soup.new_tag("pre")
        code = soup.new_tag("code")
        if lang:
            code["class"] = [f"language-{lang}"]
        code.string = code_text.strip("\n") + "\n"
        pre.append(code)
        # replace outermost highlighter wrapper if present
        target = node
        parent = node.parent
        if parent and parent.name == "div" and "cnblogs_Highlighter" in " ".join(
            parent.get("class") or []
        ):
            target = parent
        target.replace_with(pre)

    for tag in soup.select("span, font"):
        tag.unwrap()

    return str(soup)


def html_to_markdown(body: str) -> str:
    prepared = preprocess_html(body)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.html"
        dst = Path(tmp) / "out.md"
        src.write_text(prepared, encoding="utf-8")
        subprocess.run(
            ["pandoc", str(src), "-f", "html", "-t", "gfm", "--wrap=none", "-o", str(dst)],
            check=True,
            capture_output=True,
        )
        md = dst.read_text(encoding="utf-8")

    # light cleanup shared with residue cleaner
    md = re.sub(r"<br\s*/?>", "\n", md, flags=re.I)
    lines = [ln[:-1].rstrip() if ln.endswith("\\") else ln for ln in md.splitlines()]
    md = "\n".join(lines)
    for ch in "$", "*", "[", "]", "#", "_", "<", ">":
        md = md.replace("\\" + ch, ch)
    md = html_lib.unescape(md).replace("\u00a0", " ")
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def find_local(cnblogs_id: int) -> Path | None:
    needle = f"cnblogsId: {cnblogs_id}"
    for p in POSTS.rglob("*.md"):
        if needle in p.read_text(encoding="utf-8", errors="replace"):
            return p
    return None


def main() -> int:
    con = sqlite3.connect(DB)
    rows = con.execute(
        """
        SELECT Id, Title, Body FROM blog_Content
        WHERE Body LIKE '%cnblogs_Highlighter%'
           OR Body LIKE '%brush:%'
        ORDER BY Id
        """
    ).fetchall()
    con.close()

    for pid, title, body in rows:
        local = find_local(int(pid))
        if not local:
            print(f"MISS {pid} {title}")
            continue
        html_body = html_lib.unescape(body or "").replace("\r\n", "\n")
        md_body = html_to_markdown(html_body)
        # wrap bare #define lines as code if still plain
        fm, _ = split_front_matter(local.read_text(encoding="utf-8"))
        out = fm.rstrip() + "\n\n" + md_body
        local.write_text(out, encoding="utf-8", newline="\n")
        print(f"FIX {local.relative_to(POSTS)} ({title})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
