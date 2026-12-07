#!/usr/bin/env python3
"""Repair residual migration junk: polluted git post, fragmented <code>, raw tables."""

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


def split_fm(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    if end < 0:
        return "", text
    return text[: end + 4], text[end + 4 :].lstrip("\n")


def find_local(pid: int) -> Path | None:
    needle = f"cnblogsId: {pid}"
    for p in POSTS.rglob("*.md"):
        if needle in p.read_text(encoding="utf-8", errors="replace"):
            return p
    return None


def html_to_md(html_body: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.html"
        dst = Path(tmp) / "out.md"
        src.write_text(html_body, encoding="utf-8")
        subprocess.run(
            ["pandoc", str(src), "-f", "html", "-t", "gfm", "--wrap=none", "-o", str(dst)],
            check=True,
            capture_output=True,
        )
        md = dst.read_text(encoding="utf-8")
    lines = [ln[:-1].rstrip() if ln.endswith("\\") else ln for ln in md.splitlines()]
    md = "\n".join(lines)
    for ch in "$", "*", "[", "]", "#", "_", "<", ">", "|":
        md = md.replace("\\" + ch, ch)
    md = html_lib.unescape(md).replace("\u00a0", " ")
    md = re.sub(r"</?(?:div|span|font)[^>]*>", "", md, flags=re.I)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def preprocess_fragmented(raw: str) -> str:
    from bs4 import BeautifulSoup

    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    soup = BeautifulSoup(raw, "html.parser")

    # Prefer article body over page chrome (cnblogs / 163 / generic blog skins).
    for sel in (
        "#cnblogs_post_body",
        ".postBody",
        ".Blog_con2",
        ".Blog_wz1",
        ".nbw-blog",
        ".bct",
        ".p-content",
    ):
        el = soup.select_one(sel)
        if el and len(el.get_text(strip=True)) > 80:
            soup = BeautifulSoup(str(el), "html.parser")
            break

    for span in soup.find_all("span"):
        span.unwrap()
    for font in soup.find_all("font"):
        font.unwrap()
    # 163.com / some skins use leaf <div> as lines — turn those into <p>
    # before unwrapping remaining layout wrappers.
    for div in list(soup.find_all("div")):
        if div.find("div"):
            continue
        div.name = "p"
    for div in list(soup.find_all("div")):
        div.unwrap()

    # Table cells holding highlighter output (many <code> tokens, or one <code> with <br>).
    for td in soup.find_all("td"):
        codes = td.find_all("code")
        if not codes:
            continue
        parts: list[str] = []
        if len(codes) == 1 and codes[0].find("br"):
            # single <code> with <br> line breaks
            node = codes[0]
            for child in node.children:
                if getattr(child, "name", None) == "br":
                    parts.append("\n")
                elif getattr(child, "name", None):
                    parts.append(child.get_text("", strip=False))
                else:
                    parts.append(str(child))
        elif len(codes) >= 3:
            for child in td.children:
                if getattr(child, "name", None) == "code":
                    parts.append(child.get_text("", strip=False))
                elif getattr(child, "name", None) == "br":
                    parts.append("\n")
                elif isinstance(child, str):
                    parts.append(child)
        else:
            continue
        text = "".join(parts)
        text = html_lib.unescape(text).replace("\xa0", " ")
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip("\n") + "\n"
        if not re.search(r"[{};#]|struct |#include|return |void |int ", text):
            continue
        pre = soup.new_tag("pre")
        code = soup.new_tag("code")
        code["class"] = ["language-c"]
        code.string = text
        pre.append(code)
        # Replace whole table with pre when the table is a single code cell
        table = td.find_parent("table")
        if table and len(table.find_all("td")) == 1:
            table.replace_with(pre)
        else:
            td.clear()
            td.append(pre)

    # Remaining lone code tags -> plain text
    for code in soup.find_all("code"):
        if code.find_parent("pre"):
            continue
        code.unwrap()

    return str(soup)


def clean_git_multiuser(body: str) -> str:
    lines = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s:
            lines.append("")
            continue
        # Drop leaked CSS / chat UI fragments
        if "div:not(:has" in s or "--dbx-radius" in s or "webkit-font-smoothing" in s:
            continue
        if s in {"bash", "运行", "plaintext"}:
            continue
        if s.startswith("```"):
            # normalize ``` bash -> ```bash
            lang = s[3:].strip()
            lines.append(f"```{lang}" if lang else "```")
            continue
        lines.append(ln)
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"(?m)^-{5,}\s*$", "---", text)
    return text.strip() + "\n"


def repair_pid(pid: int, title_hint: str = "") -> bool:
    from bs4 import BeautifulSoup  # noqa: F401

    local = find_local(pid)
    if not local:
        print(f"MISS {pid} {title_hint}")
        return False
    con = sqlite3.connect(DB)
    row = con.execute("SELECT Title, Body FROM blog_Content WHERE Id=?", (pid,)).fetchone()
    con.close()
    if not row:
        print(f"NO-DB {pid}")
        return False
    title, body = row
    html_body = preprocess_fragmented(body or "")
    md_body = html_to_md(html_body)
    # localize images if previous local had them
    old = local.read_text(encoding="utf-8")
    fm, old_body = split_fm(old)
    old_locals = re.findall(r"!\[([^\]]*)\]\((/images/cnblogs/[^)]+)\)", old_body)
    new_remotes = re.findall(r"!\[([^\]]*)\]\((https?://[^)]+)\)", md_body, flags=re.I)
    if old_locals and new_remotes and len(old_locals) == len(new_remotes):
        for (_a, remote), (_b, local_url) in zip(new_remotes, old_locals):
            md_body = md_body.replace(remote, local_url)
    if "cnblogsMarkdown:" in fm:
        fm = re.sub(r"^cnblogsMarkdown:\s*.*$", "cnblogsMarkdown: true", fm, flags=re.M)
    local.write_text(fm.rstrip() + "\n\n" + md_body, encoding="utf-8", newline="\n")
    print(f"FIX {local.relative_to(POSTS)} ({title})")
    return True


def main() -> int:
    # 1) fragmented code / table posts
    for pid in (
        15930973,  # Linux驱动模型
        15931000,  # Linux设备树 (may be similar)
    ):
        repair_pid(pid)

    # 2) clean polluted git post in place
    git = find_local(20039018)
    if git:
        text = git.read_text(encoding="utf-8")
        fm, body = split_fm(text)
        new_body = clean_git_multiuser(body)
        git.write_text(fm.rstrip() + "\n\n" + new_body, encoding="utf-8", newline="\n")
        print(f"CLEAN {git.relative_to(POSTS)}")

    # 3) unwrap leftover fragmented <code> sequences already in markdown
    changed = 0
    for p in POSTS.rglob("*.md"):
        if p.name == "_index.md":
            continue
        text = p.read_text(encoding="utf-8")
        fm, body = split_fm(text)
        if "<code>" not in body.lower():
            continue
        # Join adjacent token codes: <code>a</code><code>b</code> -> ab
        new_body = re.sub(
            r"(?:<code>(.*?)</code>)+",
            lambda m: re.sub(r"</?code>", "", m.group(0), flags=re.I),
            body,
            flags=re.I | re.S,
        )
        # If a table cell / paragraph became a long code-ish blob, leave as text.
        new_body = re.sub(r"</?code>", "", new_body, flags=re.I)
        if new_body != body:
            # Also convert simple HTML tables leftover? leave for now
            p.write_text(fm.rstrip() + "\n\n" + new_body.lstrip("\n"), encoding="utf-8", newline="\n")
            print(f"UNCODE {p.relative_to(POSTS)}")
            changed += 1
    print(f"uncode_files={changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
