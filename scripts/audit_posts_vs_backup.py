#!/usr/bin/env python3
"""Audit local Hugo posts against cnblogs SQLite backup."""

from __future__ import annotations

import html as html_lib
import re
import sqlite3
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POSTS = ROOT / "content" / "posts"
SKIP_TITLES = {"test"}


def compact(s: str) -> str:
    return re.sub(r"\s+", "", s)


def split_fm(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    if end < 0:
        return "", text
    return text[: end + 4], text[end + 4 :]


def plain_from_html(raw: str) -> str:
    soup = BeautifulSoup(html_lib.unescape(raw or ""), "html.parser")
    for span in soup.find_all("span"):
        style = span.get("style") or ""
        txt = span.get_text(strip=True)
        if re.search(r"#008080", style, re.I) and re.fullmatch(r"\d+", txt):
            span.decompose()
    return soup.get_text("\n", strip=True)


def plain_from_md(body: str) -> str:
    body = re.sub(r"```[\w+-]*\n", "", body)
    body = body.replace("```", "")
    body = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", body)
    body = re.sub(r"\[([^\]]*)\]\([^)]+\)", r"\1", body)
    # Only strip real HTML tags, not C bitshifts like <<30
    body = re.sub(r"</?[A-Za-z][A-Za-z0-9:-]*\b[^>]*>", " ", body)
    return body


def structural_issues(body: str) -> list[str]:
    found: list[str] = []
    if re.search(r"</?(?:span|font)\b", body, re.I):
        found.append("html-span/font")
    if any(x in body for x in ("\\|", "\\$", "\\>", "\\<")):
        found.append("escaped-punct")
    if sum(1 for ln in body.splitlines() if ln.endswith("\\")) >= 5:
        found.append("trailing-backslash")
    if len(re.findall(r"(?m)^\d+\.\s*$", body)) >= 8:
        found.append("orphan-line-numbers")
    if len(re.findall(r"(?m)^\s*\d{1,4}\s*$", body)) >= 15:
        found.append("lone-number-lines")
    if sum(1 for ln in body.splitlines() if len(ln) > 1200):
        found.append("very-long-lines")
    if re.search(
        r"(?<![A-Za-z])unsignedint(?![A-Za-z])|(?<![A-Za-z])void[A-Z][A-Za-z]+?\(",
        body,
    ):
        found.append("missing-spaces-in-code")
    remote = [
        u
        for u in re.findall(
            r"https?://[^\s\"')]+?\.(?:png|jpe?g|gif|webp|bmp)", body, flags=re.I
        )
        if "openwrt.org/lib/images/smileys" not in u
    ]
    if remote:
        found.append(f"remote-img×{len(remote)}")
    return found


def find_locals() -> dict[int, Path]:
    out: dict[int, Path] = {}
    for p in POSTS.rglob("*.md"):
        if p.name == "_index.md":
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^cnblogsId:\s*(\d+)\s*$", text, re.M)
        if m:
            out[int(m.group(1))] = p
    return out


def main() -> int:
    con = sqlite3.connect(DB)
    rows = con.execute(
        """
        SELECT Id, Title, Body, AccessPermission
        FROM blog_Content WHERE PostType='BlogPost' ORDER BY Id
        """
    ).fetchall()
    con.close()

    locals_ = find_locals()
    missing: list[tuple[int, str]] = []
    private: list[tuple[int, str, str, bool]] = []
    truncated: list[tuple] = []
    bloated: list[tuple] = []
    structural: list[tuple] = []
    ok = 0

    for pid, title, body, perm in rows:
        pid = int(pid)
        title = html_lib.unescape(title or "").strip()
        if title.lower() in SKIP_TITLES:
            continue
        if (perm or "") != "Anonymous":
            private.append((pid, title, perm or "", pid in locals_))
            if pid not in locals_:
                continue

        path = locals_.get(pid)
        if path is None:
            missing.append((pid, title))
            continue

        text = path.read_text(encoding="utf-8", errors="replace")
        _, md_body = split_fm(text)
        src_plain = plain_from_html(body or "")
        md_plain = plain_from_md(md_body)
        src_n = len(compact(src_plain))
        md_n = len(compact(md_plain))
        ratio = (md_n / src_n) if src_n else (1.0 if md_n == 0 else 99.0)
        flags = structural_issues(md_body)
        local_imgs = len(re.findall(r"/images/cnblogs/", md_body))

        if src_n >= 300 and ratio < 0.85:
            flags.append(f"truncated({ratio:.2f})")
            truncated.append(
                (ratio, pid, title, md_n, src_n, str(path.relative_to(POSTS)))
            )
        if src_n >= 200 and ratio > 1.6:
            flags.append(f"bloated({ratio:.2f})")
            bloated.append(
                (ratio, pid, title, md_n, src_n, str(path.relative_to(POSTS)))
            )
        if src_n >= 80 and md_n < 30 and local_imgs == 0:
            flags.append("near-empty")

        if flags:
            structural.append(
                (pid, title, str(path.relative_to(POSTS)), flags, ratio, md_n, src_n)
            )
        else:
            ok += 1

    print("=== coverage ===")
    print(f"backup_posts={len(rows)}")
    print(f"imported={len(locals_)}")
    print(f"missing={len(missing)}")
    print(f"private={len(private)}")
    print(f"clean={ok}")
    print(f"flagged={len(structural)}")
    print(f"truncated<0.85={len(truncated)}")
    print(f"bloated>1.6={len(bloated)}")

    if missing:
        print("\n=== MISSING ===")
        for pid, title in missing:
            print(f"{pid}\t{title}")

    print("\n=== private ===")
    for pid, title, perm, have in private:
        print(f"{pid}\t{perm}\t{'local' if have else 'no-local'}\t{title}")

    if truncated:
        print("\n=== truncated ===")
        for ratio, pid, title, md_n, src_n, rel in sorted(truncated):
            print(f"{ratio:.2f}\t{pid}\tmd={md_n}\tsrc={src_n}\t{rel}")

    if bloated:
        print("\n=== bloated ===")
        for ratio, pid, title, md_n, src_n, rel in sorted(bloated, reverse=True):
            print(f"{ratio:.2f}\t{pid}\tmd={md_n}\tsrc={src_n}\t{rel}")

    counts: Counter[str] = Counter()
    for _pid, _t, _rel, flags, *_rest in structural:
        for f in flags:
            counts[re.split(r"[×(]", f)[0]] += 1
    print("\n=== flag counts ===")
    for k, v in counts.most_common():
        print(f"{v}\t{k}")

    print("\n=== other structural issues ===")
    for pid, title, rel, flags, ratio, md_n, src_n in structural:
        other = [
            f
            for f in flags
            if not f.startswith("truncated") and not f.startswith("bloated")
        ]
        if not other:
            continue
        print(f"{pid}\t{rel}")
        print(f"  {', '.join(flags)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
