#!/usr/bin/env python3
"""Convert imported HTML posts to Markdown and localize remote images."""

from __future__ import annotations

import argparse
import hashlib
import html as html_lib
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "content" / "posts"
IMG_ROOT = ROOT / "static" / "images" / "cnblogs"
IMG_URL_PREFIX = "/images/cnblogs"

IMG_URL_RE = re.compile(
    r"""(?P<url>https?://[^\s"'<>\)]+\.(?:png|jpe?g|gif|webp|bmp|svg)(?:\?[^\s"'<>\)]*)?)""",
    re.I,
)
MD_IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_IMG_SRC_RE = re.compile(
    r"""(<img\b[^>]*?\bsrc\s*=\s*)(["'])([^"']+)\2""",
    re.I,
)

SESSION = requests.Session()
SESSION.headers.update(
    {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
    }
)


def split_front_matter(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    if end < 0:
        return "", text
    fm = text[: end + 4]
    body = text[end + 4 :].lstrip("\n")
    return fm, body


def collect_image_urls(text: str) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()

    def add(raw: str) -> None:
        u = html_lib.unescape(raw.strip().strip('"').strip("'"))
        u = u.split()[0].rstrip(".,);]")
        if "#" in u and "cnblogs" not in u:
            # keep zhimg/csdn hashes before fragment if fragment is not pic_center only
            pass
        # strip markdown title / html fragments like #pic_center
        if "#pic_center" in u:
            u = u.split("#", 1)[0]
        if not u.startswith("http"):
            return
        if u not in seen:
            seen.add(u)
            urls.append(u)

    for m in HTML_IMG_SRC_RE.finditer(text):
        add(m.group(3))
    for m in MD_IMG_RE.finditer(text):
        add(m.group(2))
    for m in IMG_URL_RE.finditer(text):
        add(m.group("url"))
    return urls


def local_name_for(url: str) -> str:
    parsed = urlparse(url)
    base = Path(unquote(parsed.path)).name or "image"
    base = re.sub(r"[^\w.\-]+", "_", base, flags=re.ASCII)
    if not Path(base).suffix:
        base += ".img"
    digest = hashlib.sha1(url.encode("utf-8")).hexdigest()[:10]
    stem = Path(base).stem[:60]
    suffix = Path(base).suffix.lower() or ".img"
    return f"{stem}-{digest}{suffix}"


def referer_for(url: str) -> str | None:
    host = urlparse(url).netloc.lower()
    if "cnblogs" in host:
        return "https://www.cnblogs.com/"
    if "csdnimg" in host or "csdn.net" in host:
        return "https://blog.csdn.net/"
    if "zhimg" in host or "zhihu" in host:
        return "https://www.zhihu.com/"
    return None


def download_one(url: str, dest: Path) -> tuple[str, bool, str]:
    if dest.exists() and dest.stat().st_size > 0:
        return url, True, "cached"
    headers = {}
    ref = referer_for(url)
    if ref:
        headers["Referer"] = ref
    try:
        r = SESSION.get(url, headers=headers, timeout=30, allow_redirects=True)
        if r.status_code != 200 or not r.content:
            return url, False, f"http {r.status_code}"
        ctype = (r.headers.get("content-type") or "").lower()
        if "html" in ctype and len(r.content) < 5000:
            return url, False, f"got html ({ctype})"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(r.content)
        return url, True, f"ok {len(r.content)}"
    except Exception as e:  # noqa: BLE001
        return url, False, str(e)


def _extract_cnblogs_code_text(block_html: str) -> str:
    # Teal #008080 digit spans = line numbers (keep existing newlines in HTML).
    block = re.sub(
        r'<span[^>]*color:\s*#008080[^>]*>\s*\d+\s*</span>\s*',
        "",
        block_html,
        flags=re.I,
    )
    # Purple #800080 + trailing whitespace = line number; abutting token = literal.
    # Keep leading whitespace so removing the LN span does not join lines.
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
    block = html.unescape(block)
    lines = []
    for ln in block.replace("\r", "").split("\n"):
        if ln.startswith(" "):
            ln = ln[1:]
        lines.append(ln.rstrip())
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines) + "\n"


def preprocess_html(body: str) -> str:
    # Replace cnblogs_code from raw HTML first so <stdio.h> is not eaten by the parser.
    def code_repl(m: re.Match[str]) -> str:
        code = _extract_cnblogs_code_text(m.group(1))
        escaped = code.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return f'<pre><code class="language-c">{escaped}</code></pre>'

    body = re.sub(
        r'<div class="cnblogs_code"[^>]*>(.*?</pre>)\s*</div>',
        code_repl,
        body,
        flags=re.S | re.I,
    )

    soup = BeautifulSoup(body, "html.parser")

    # hljs line-number lists (e.g. ARM MMU)
    for ol in soup.select("ol.hljs-ln"):
        lines = []
        for li in ol.find_all("li", recursive=False):
            line = li.get_text("", strip=False)
            line = re.sub(r"[ \t]+", " ", line).strip()
            lines.append(line)
        code = "\n".join(lines) + "\n"
        escaped = code.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        repl = BeautifulSoup(
            f'<pre><code class="language-c">{escaped}</code></pre>', "html.parser"
        )
        ol.replace_with(repl)

    for node in soup.select("div.cnblogs_Highlighter pre, pre[class*=brush]"):
        code_text = node.get_text("\n", strip=False).replace("\r\n", "\n").replace("\r", "\n")
        lang = "c"
        cls = " ".join(node.get("class") or [])
        m = re.search(r"brush:([a-z0-9#+]+)", cls, re.I)
        if m and m.group(1).lower() != "csharp":
            lang = m.group(1)
        pre = soup.new_tag("pre")
        code = soup.new_tag("code")
        code["class"] = [f"language-{lang}"]
        code.string = code_text.strip("\n") + "\n"
        pre.append(code)
        target = node
        parent = node.parent
        if parent and parent.name == "div" and "cnblogs_Highlighter" in " ".join(
            parent.get("class") or []
        ):
            target = parent
        target.replace_with(pre)

    for p in soup.find_all("p"):
        if p.get_text(strip=True) in {"", "\xa0"} and not p.find("img"):
            p.decompose()

    return str(soup)


def html_to_markdown(body: str) -> str:
    prepared = preprocess_html(body)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.html"
        dst = Path(tmp) / "out.md"
        src.write_text(prepared, encoding="utf-8")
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

    def simple_img(m: re.Match[str]) -> str:
        tag = m.group(0)
        sm = re.search(r"""\bsrc\s*=\s*(["'])([^"']+)\1""", tag, re.I)
        if not sm:
            return tag
        am = re.search(r"""\balt\s*=\s*(["'])(.*?)\1""", tag, re.I)
        alt = am.group(2) if am else ""
        return f"![{alt}]({sm.group(2)})"

    md = re.sub(r"<img\b[^>]*>", simple_img, md, flags=re.I)
    return md.strip() + "\n"


def rewrite_urls(text: str, mapping: dict[str, str]) -> str:
    # Longest first to avoid partial replacements
    for remote in sorted(mapping.keys(), key=len, reverse=True):
        local = mapping[remote]
        text = text.replace(remote, local)
        # also http/https twin
        if remote.startswith("https://"):
            text = text.replace("http://" + remote[len("https://") :], local)
        elif remote.startswith("http://"):
            text = text.replace("https://" + remote[len("http://") :], local)
        # csdn #pic_center variant
        text = text.replace(remote + "#pic_center", local)
    return text


def set_markdown_flag(fm: str, is_md: bool = True) -> str:
    val = "true" if is_md else "false"
    if re.search(r"^cnblogsMarkdown:\s*", fm, re.M):
        return re.sub(r"^cnblogsMarkdown:\s*.*$", f"cnblogsMarkdown: {val}", fm, flags=re.M)
    if fm.endswith("---"):
        return fm[:-3] + f"cnblogsMarkdown: {val}\n---"
    return fm


def should_convert_html(fm: str, body: str) -> bool:
    if "cnblogsMarkdown: false" in fm:
        return True
    if "cnblogsId:" in fm and "cnblogsMarkdown: true" not in fm:
        head = body.lstrip()[:200].lower()
        return head.startswith("<") or "<p>" in head or "<div" in head
    return False


def process_post(path: Path, mapping: dict[str, str], convert_html: bool) -> str:
    original = path.read_text(encoding="utf-8")
    fm, body = split_front_matter(original)
    did_convert = False

    if convert_html and should_convert_html(fm, body):
        body = html_to_markdown(body)
        fm = set_markdown_flag(fm, True)
        did_convert = True

    new_body = rewrite_urls(body, mapping)
    new_fm = rewrite_urls(fm, mapping) if fm else fm
    urls_rewritten = new_body != body or new_fm != fm
    body, fm = new_body, new_fm

    if not did_convert and not urls_rewritten:
        return "skip"

    out = fm.rstrip() + "\n\n" + body.lstrip("\n")
    if not out.endswith("\n"):
        out += "\n"
    path.write_text(out, encoding="utf-8", newline="\n")
    return "converted" if did_convert else "rewrote"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--posts", type=Path, default=POSTS)
    ap.add_argument("--img-dir", type=Path, default=IMG_ROOT)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-download", action="store_true")
    ap.add_argument("--skip-convert", action="store_true")
    args = ap.parse_args()

    posts = [p for p in args.posts.rglob("*.md") if p.name != "_index.md"]
    all_urls: list[str] = []
    seen: set[str] = set()
    for p in posts:
        text = p.read_text(encoding="utf-8", errors="replace")
        for u in collect_image_urls(text):
            if u not in seen:
                seen.add(u)
                all_urls.append(u)

    print(f"posts={len(posts)} images={len(all_urls)}")
    args.img_dir.mkdir(parents=True, exist_ok=True)

    mapping: dict[str, str] = {}
    for url in all_urls:
        name = local_name_for(url)
        mapping[url] = f"{IMG_URL_PREFIX}/{name}"

    if not args.skip_download and not args.dry_run:
        ok = fail = 0
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {
                ex.submit(download_one, url, args.img_dir / local_name_for(url)): url
                for url in all_urls
            }
            for fut in as_completed(futs):
                url, success, msg = fut.result()
                status = "OK" if success else "FAIL"
                if success:
                    ok += 1
                else:
                    fail += 1
                print(f"{status}\t{msg}\t{url[:100]}")
        print(f"download done ok={ok} fail={fail}")
    elif args.dry_run:
        for url in all_urls[:20]:
            print(f"DRY IMG {mapping[url]} <= {url}")
        if len(all_urls) > 20:
            print(f"... and {len(all_urls) - 20} more")

    converted = rewrote = skipped = 0
    for p in posts:
        if args.dry_run:
            fm, body = split_front_matter(p.read_text(encoding="utf-8", errors="replace"))
            will_convert = should_convert_html(fm, body)
            urls = collect_image_urls(fm + "\n" + body)
            print(
                f"DRY {'CONVERT' if will_convert else 'REWRITE' if urls else 'SKIP'} "
                f"{p.relative_to(args.posts)} imgs={len(urls)}"
            )
            continue

        result = process_post(p, mapping, convert_html=not args.skip_convert)
        if result == "converted":
            converted += 1
        elif result == "rewrote":
            rewrote += 1
        else:
            skipped += 1

    if not args.dry_run:
        print(f"posts converted={converted} rewrote={rewrote} skipped={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
