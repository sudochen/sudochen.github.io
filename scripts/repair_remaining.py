#!/usr/bin/env python3
"""Repair remaining audit issues: chrome wrappers, layout divs, collapsed
pre newlines, and remote cnblogs images."""

from __future__ import annotations

import hashlib
import html as html_lib
import re
import sqlite3
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from bs4 import BeautifulSoup, NavigableString

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POSTS = ROOT / "content" / "posts"
IMG_ROOT = ROOT / "static" / "images" / "cnblogs"
IMG_URL_PREFIX = "/images/cnblogs"

SESSION = requests.Session()
SESSION.headers.update(
    {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        ),
        "Referer": "https://www.cnblogs.com/",
    }
)


def split_fm(text: str) -> tuple[str, str]:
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


def extract_cnblogs_code_text(block_html: str) -> str:
    block = re.sub(
        r'<div class="cnblogs_code_toolbar"[^>]*>.*?</div>',
        "",
        block_html,
        flags=re.S | re.I,
    )
    block = re.sub(
        r'<span[^>]*color:\s*#008080[^>]*>\s*\d+\s*</span>\s*',
        "",
        block,
        flags=re.I,
    )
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
    block = html_lib.unescape(block).replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.rstrip() for ln in block.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    # drop leftover leading line numbers if any
    cleaned: list[str] = []
    for ln in lines:
        ln = re.sub(r"^\s*\d{1,4}( |$)", "", ln)
        cleaned.append(ln)
    out: list[str] = []
    blank = 0
    for ln in cleaned:
        if not ln.strip():
            blank += 1
            if blank <= 1:
                out.append("")
        else:
            blank = 0
            out.append(ln)
    return "\n".join(out) + "\n"


def replace_cnblogs_code(raw_html: str) -> str:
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
        code = extract_cnblogs_code_text(raw_html[m.end() : end])
        escaped = (
            code.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        )
        out.append(f'<pre><code class="language-c">{escaped}</code></pre>')
        pos = end + len("</div>")
    out.append(raw_html[pos:])
    return "".join(out)


def core_html(raw: str) -> str:
    """Strip page chrome / layout wrappers; keep article body."""
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    soup = BeautifulSoup(raw, "html.parser")

    for sel in (
        "#cnblogs_post_body",
        ".postBody",
        "#post_detail .post",
        ".Blog_con2",
        ".Blog_wz1",
        ".p-content",
    ):
        el = soup.select_one(sel)
        if el and len(el.get_text(strip=True)) > 80:
            soup = BeautifulSoup(str(el), "html.parser")
            break

    # Drop empty chrome leftovers
    for sel in (
        "#home",
        "#main",
        "#mainContent",
        ".forFlow",
        "#topics",
        ".article-head",
        ".box",
        ".Blog_contain",
        ".Blog_right1",
        ".Blog_right1_1",
        ".Blog_right1_2",
        ".Blog_right1_11",
    ):
        for el in soup.select(sel):
            # If this still wraps everything, unwrap instead of delete
            if el.parent is None:
                continue
            el.unwrap()

    # Normalize pre text newlines + convert plain <pre> to <pre><code>
    for pre in list(soup.find_all("pre")):
        if pre.find_parent(class_="cnblogs_code"):
            continue
        text = pre.get_text("\n")
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        # If the pre only had <br> as breaks, get_text already handled; ensure
        # collapsed single-line with many ` # ` markers stays as-is from source.
        escaped = (
            text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        )
        new = BeautifulSoup(
            f'<pre><code>{escaped}</code></pre>', "html.parser"
        )
        pre.replace_with(new)

    # Unwrap layout-ish divs/spans/fonts so pandoc does not emit raw HTML
    for tag in soup.find_all(["span", "font"]):
        tag.unwrap()
    for div in list(soup.find_all("div")):
        classes = " ".join(div.get("class") or [])
        did = div.get("id") or ""
        if classes.startswith("level") or classes in {
            "li",
            "p-content",
            "article-head",
            "box",
            "Blog_contain",
            "Blog_con2",
            "Blog_wz1",
            "forFlow",
            "post",
            "postBody",
        }:
            div.unwrap()
            continue
        if did in {
            "home",
            "main",
            "mainContent",
            "post_detail",
            "topics",
            "cnblogs_post_body",
            "transmark",
        }:
            div.unwrap()
            continue
        # generic leftover wrappers with no semantic role
        if not classes and not did:
            div.unwrap()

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
    # Drop residual layout tags pandoc kept
    md = re.sub(r"</?(?:div|span|font)[^>]*>", "", md, flags=re.I)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def local_name_for(url: str) -> str:
    parsed = urlparse(url)
    base = Path(unquote(parsed.path)).name or "image"
    base = re.sub(r"[^\w.\-]+", "_", base, flags=re.ASCII)
    digest = hashlib.sha1(url.encode("utf-8")).hexdigest()[:10]
    stem = Path(base).stem[:60]
    suffix = Path(base).suffix.lower() or ".img"
    return f"{stem}-{digest}{suffix}"


def localize_images(md: str) -> tuple[str, int, int]:
    img_re = re.compile(
        r"(https?://[^\s\"'\)\]]+?\.(?:png|jpe?g|gif|webp|bmp)(?:\?[^\s\"'\)\]]*)?)",
        re.I,
    )
    ok = fail = 0
    IMG_ROOT.mkdir(parents=True, exist_ok=True)

    def repl(m: re.Match[str]) -> str:
        nonlocal ok, fail
        url = m.group(1)
        if "openwrt.org/lib/images/smileys" in url:
            return url
        if not re.search(r"cnblogs\.com|zhimg\.com|csdnimg\.cn", url, re.I):
            return url
        name = local_name_for(url)
        dest = IMG_ROOT / name
        if not (dest.exists() and dest.stat().st_size > 0):
            try:
                r = SESSION.get(url, timeout=30, allow_redirects=True)
                if r.status_code != 200 or not r.content:
                    fail += 1
                    print(f"  IMG FAIL {url} -> http {r.status_code}")
                    return url
                dest.write_bytes(r.content)
            except Exception as e:  # noqa: BLE001
                fail += 1
                print(f"  IMG FAIL {url} -> {e}")
                return url
        ok += 1
        return f"{IMG_URL_PREFIX}/{name}"

    md2 = img_re.sub(repl, md)
    return md2, ok, fail


# Table-as-code posts need repair_residual.py, not this chrome rebuild.
SKIP_PIDS = {
    15930973,  # Linux驱动模型
    15931000,  # Linux设备树
}


def needs_repair(md_body: str, raw_html: str, pid: int) -> list[str]:
    if pid in SKIP_PIDS:
        return []
    reasons: list[str] = []
    if re.search(r"<div\b", md_body, re.I):
        reasons.append("local-div")
    if re.search(r'id="home"|Blog_contain|article-head', raw_html):
        reasons.append("backup-chrome")
    if sum(1 for ln in md_body.splitlines() if len(ln) > 1200):
        reasons.append("very-long-line")
    if re.search(r"https?://img\d*\.cnblogs\.com/", md_body, re.I):
        reasons.append("remote-img")
    return reasons


def rebuild(pid: int, title: str, body: str, path: Path) -> None:
    raw = body or ""
    html_body = raw
    if "cnblogs_code" in html_body:
        html_body = replace_cnblogs_code(html_body)
    html_body = core_html(html_body)
    md_body = html_to_markdown(html_body)
    md_body, img_ok, img_fail = localize_images(md_body)

    old = path.read_text(encoding="utf-8")
    fm, _ = split_fm(old)
    if re.search(r"^cnblogsMarkdown:\s*", fm, re.M):
        fm = re.sub(
            r"^cnblogsMarkdown:\s*.*$",
            "cnblogsMarkdown: true",
            fm,
            flags=re.M,
        )
    elif fm.endswith("---"):
        fm = fm[:-3] + "cnblogsMarkdown: true\n---"

    path.write_text(fm.rstrip() + "\n\n" + md_body, encoding="utf-8", newline="\n")
    print(
        f"FIX {path.relative_to(POSTS)} ({title}) "
        f"img_ok={img_ok} img_fail={img_fail}"
    )


def main() -> int:
    con = sqlite3.connect(DB)
    rows = con.execute(
        """
        SELECT Id, Title, Body FROM blog_Content
        WHERE PostType='BlogPost'
        ORDER BY Id
        """
    ).fetchall()
    con.close()

    fixed = 0
    skipped = 0
    for pid, title, body in rows:
        path = find_local(int(pid))
        if not path:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        _, md_body = split_fm(text)
        reasons = needs_repair(md_body, body or "", int(pid))
        if not reasons:
            skipped += 1
            continue
        print(f"REPAIR {pid} {title} :: {', '.join(reasons)}")
        rebuild(int(pid), title, body or "", path)
        fixed += 1

    print(f"done fixed={fixed} clean_skipped={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
