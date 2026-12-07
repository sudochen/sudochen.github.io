#!/usr/bin/env python3
"""Import cnblogs SQLite backup into Hugo content/posts/<category>/<title>.md."""

from __future__ import annotations

import argparse
import html
import re
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
OUT_DIR = ROOT / "content" / "posts"

SKIP_TITLES = {"test"}
DEFAULT_CATEGORY = "未分类"

# First matching rule wins. Patterns are case-insensitive regex against title+autodesc.
CATEGORY_RULES: list[tuple[str, str]] = [
    ("Linux0.11", r"linux\s*0\.11|linux0\.11"),
    ("OpenWRT", r"openwrt|qsdk|procd|dnsmasq|ipq\d|ipq40|ipq95|haserl|chaos\s*calmer|rootfs_data|ax3000|刷机"),
    ("MTD", r"\bmtd\b|ubi|ubifs|\bnand\b"),
    ("Linux驱动", r"gobinet|qmi-wwan|驱动模型|设备树|netlink|work线程|模块编译|bottom\s*half|\bbh\(|内核定时器|spi协议|i2c协议|i2ctools|并发控制"),
    ("WLAN", r"\bwlan\b|wifi|802\.11|mac80211|hostapd|wpa_?supplicant|radiotap|\bdfs\b|csma|dtim|rssi|\bdmg\b|\bdpp\b|\b11w\b|\b11ad\b|mlme|无线|信道|fem介绍|四部握手|帧聚合|帧间|载波|powersave|wmm|qos\s*cw|ieee80211"),
    ("IPv6", r"ipv6|icmpv6|ia-pd|ia-na|ia-ta"),
    ("Makefile", r"makefile|makfile|\bkbuild\b|双冒号"),
    ("bootloader", r"bootloader|u-?boot|redboot|bootsect"),
    ("CPU及汇编", r"\barm\b|\bmips\b|\bx86\b|汇编|ldr|adr|swi|iret|\bret\b|描述符|mmu|keil|满栈|空栈|递增栈|虚拟地址|逻辑地址|线性地址|物理地址|vga|bochs|qemu"),
    ("加密算法", r"openssl|国密|证书|csr|p10|wapi|加密|密码算法"),
    ("编译链接", r"链接脚本|动态库|静态库|符号表|符号导出|dlopen|\belf\b|bin文件|分散加载|busybox编译"),
    ("VIM", r"\bvim\b|notepad"),
    ("Lua", r"\blua\b"),
    ("Shell", r"\bshell\b|bash|2>&1|tab替换|useradd|adduser|ssh使用|公网\s*ip"),
    ("版本控制", r"\bgit\b|\brepo\b|多用户管理"),
    ("硬件", r"单片机|硬件|sfp|id卡|ic卡|\bmii\b|smp启动|调制|串口|光模块"),
    ("Linux网络", r"iptables|ebtables|bridge|\btcp\b|dhcp|\bdns\b|ppp|pppoe|\barp\b|route|tcpdump|以太网|llc|snap|tos|dscp|socket|端口号|转发|三次握手|数据包|ip发展|链路交换|免费arp|ip优先级"),
    ("Linux应用", r"ubuntu|samba|meminfo|cpuinfo|文件权限|用户与组|lib32|lib64|utf-8|文件的时间|延时关机|开源协议"),
    ("生活", r"疫情|母亲|腐败|真正想做|教训|研发管理|青春|^树$"),
]


@dataclass
class LocalPost:
    path: Path
    title: str
    categories: list[str]
    tags: list[str]
    cnblogs_id: int | None


def normalize_title(s: str) -> str:
    s = html.unescape(s or "").strip().lower()
    s = re.sub(r"[\s\-_/\\|,:;，。、·．.！!？?（）()【】\[\]“”\"']+", "", s)
    return s


def yaml_quote(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def yaml_list(items: list[str]) -> str:
    return "[" + ", ".join(yaml_quote(x) for x in items) + "]"


def parse_cnblogs_dt(value: str) -> datetime:
    value = (value or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    raise ValueError(f"bad datetime: {value!r}")


def format_hugo_dt(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S+08:00")


def safe_filename(title: str) -> str:
    name = html.unescape(title or "").strip()
    for ch in '<>:"/\\|?*':
        name = name.replace(ch, "_")
    name = re.sub(r"\s+", " ", name).strip(" .")
    if not name:
        name = "untitled"
    # Keep paths reasonable on Windows.
    return name[:90]


def guess_category(title: str, extra: str = "") -> str:
    # Use ASCII-only word edges so "git多用户" still matches "git".
    text = f"{title}\n{extra}"
    for cat, pattern in CATEGORY_RULES:
        if re.search(pattern, text, re.I | re.ASCII):
            return cat
    return DEFAULT_CATEGORY


def parse_yaml_list(raw: str) -> list[str]:
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        parts = re.findall(r'"((?:\\.|[^"\\])*)"|\'((?:\\.|[^\'\\])*)\'|([^,\]]+)', inner)
        out = []
        for a, b, c in parts:
            val = a or b or c
            val = val.strip().strip('"').strip("'").strip()
            if val:
                out.append(val)
        return out
    return [raw.strip('"').strip("'")] if raw else []


def scan_local_posts(out_dir: Path) -> list[LocalPost]:
    posts: list[LocalPost] = []
    for path in out_dir.rglob("*.md"):
        if path.name == "_index.md":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        m_title = re.search(r'^title:\s*"(.*)"\s*$', text, re.M) or re.search(
            r"^title:\s*(.+)\s*$", text, re.M
        )
        if not m_title:
            continue
        title = m_title.group(1).strip().strip('"')
        m_cats = re.search(r"^categories:\s*(.+)\s*$", text, re.M)
        m_tags = re.search(r"^tags:\s*(.+)\s*$", text, re.M)
        m_id = re.search(r"^cnblogsId:\s*(\d+)\s*$", text, re.M)
        posts.append(
            LocalPost(
                path=path,
                title=title,
                categories=parse_yaml_list(m_cats.group(1)) if m_cats else [],
                tags=parse_yaml_list(m_tags.group(1)) if m_tags else [],
                cnblogs_id=int(m_id.group(1)) if m_id else None,
            )
        )
    return posts


def remove_previous_imports(out_dir: Path, dry_run: bool) -> int:
    removed = 0
    for post in scan_local_posts(out_dir):
        if post.cnblogs_id is None:
            continue
        print(f"{'DRY ' if dry_run else ''}DEL {post.path.relative_to(out_dir)}")
        if not dry_run:
            post.path.unlink(missing_ok=True)
        removed += 1
    # Drop empty category dirs left behind.
    if not dry_run:
        for d in sorted(out_dir.rglob("*"), reverse=True):
            if d.is_dir() and d != out_dir and not any(d.iterdir()):
                d.rmdir()
    return removed


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem, suffix = path.stem, path.suffix
    n = 2
    while True:
        cand = path.with_name(f"{stem}-{n}{suffix}")
        if not cand.exists():
            return cand
        n += 1


def build_markdown(
    row: sqlite3.Row,
    categories: list[str],
    tags: list[str] | None = None,
) -> str:
    title = html.unescape((row["Title"] or "").strip())
    body = html.unescape(row["Body"] or "").replace("\r\n", "\n").replace("\r", "\n")
    date = format_hugo_dt(parse_cnblogs_dt(row["DateAdded"]))
    updated_raw = row["DateUpdated"] or row["DateAdded"]
    lastmod = format_hugo_dt(parse_cnblogs_dt(updated_raw))
    pid = int(row["Id"])
    is_md = int(row["IsMarkdown"] or 0) == 1
    private = (row["AccessPermission"] or "") != "Anonymous"
    source = f"https://www.cnblogs.com/sudochen/p/{pid}.html"
    body = body.strip() + "\n"

    fm = [
        "---",
        f"title: {yaml_quote(title)}",
        f"date: {date}",
        f"lastmod: {lastmod}",
        f"draft: {'true' if private else 'false'}",
        f"categories: {yaml_list(categories)}",
    ]
    if tags:
        fm.append(f"tags: {yaml_list(tags)}")
    fm.extend(
        [
            f"cnblogsId: {pid}",
            f"cnblogsUrl: {yaml_quote(source)}",
            f"cnblogsMarkdown: {'true' if is_md else 'false'}",
            "---",
            "",
            body,
        ]
    )
    return "\n".join(fm)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument(
        "--clean",
        action="store_true",
        help="Delete previously imported cnblogs posts before import",
    )
    ap.add_argument(
        "--include-private",
        action="store_true",
        help="Import OwnerByUser posts as draft:true",
    )
    ap.add_argument(
        "--replace-local",
        action="store_true",
        default=True,
        help="Replace local same-title posts with backup body (default on)",
    )
    ap.add_argument(
        "--no-replace-local",
        action="store_false",
        dest="replace_local",
    )
    args = ap.parse_args()

    if not args.db.is_file():
        raise SystemExit(f"db not found: {args.db}")

    args.out.mkdir(parents=True, exist_ok=True)

    if args.clean:
        n = remove_previous_imports(args.out, args.dry_run)
        print(f"cleaned previous imports: {n}")

    locals_ = scan_local_posts(args.out)
    by_title = {normalize_title(p.title): p for p in locals_ if p.cnblogs_id is None}
    by_id = {p.cnblogs_id: p for p in locals_ if p.cnblogs_id is not None}

    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT * FROM blog_Content WHERE PostType = 'BlogPost' ORDER BY DateAdded, Id"
    ).fetchall()
    con.close()

    written = skipped = replaced = 0
    used_names: set[str] = set()

    for row in rows:
        pid = int(row["Id"])
        title = html.unescape((row["Title"] or "").strip())
        private = (row["AccessPermission"] or "") != "Anonymous"
        nt = normalize_title(title)

        if title.lower() in SKIP_TITLES:
            print(f"SKIP {pid}\tskip-title\t{title}")
            skipped += 1
            continue
        if private and not args.include_private:
            print(f"SKIP {pid}\tprivate\t{title}")
            skipped += 1
            continue

        local = by_id.get(pid) or by_title.get(nt)
        tags: list[str] | None = None
        replace_path: Path | None = None
        # Classify by title only; AutoDesc is too noisy.
        guessed = guess_category(title)

        if local and local.cnblogs_id is None:
            if not args.replace_local:
                print(f"SKIP {pid}\ttitle-match-local\t{title}")
                skipped += 1
                continue
            # Keep local taxonomy labels; folder prefers guess, else local.
            categories = local.categories or [guessed]
            tags = local.tags or None
            replace_path = local.path
        else:
            categories = [guessed]

        cat = guessed if guessed != DEFAULT_CATEGORY else (categories[0] if categories else DEFAULT_CATEGORY)
        fname = safe_filename(title) + ".md"
        key = f"{cat}/{fname}".lower()
        if key in used_names:
            fname = f"{safe_filename(title)}-{pid}.md"
            key = f"{cat}/{fname}".lower()
        used_names.add(key)

        dest = args.out / cat / fname
        if dest.exists() and replace_path and dest.resolve() != replace_path.resolve():
            dest = unique_path(dest)

        text = build_markdown(row, categories=categories, tags=tags)
        rel = dest.relative_to(args.out)
        action = "REPLACE" if replace_path else "WRITE"
        print(f"{'DRY ' if args.dry_run else ''}{action} {rel}\t{title}")

        if not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8", newline="\n")
            if replace_path and replace_path.resolve() != dest.resolve():
                replace_path.unlink(missing_ok=True)
                print(f"  removed local {replace_path.relative_to(args.out)}")
                replaced += 1
            by_id[pid] = LocalPost(dest, title, categories, tags or [], pid)
            by_title[nt] = by_id[pid]
        written += 1

    print(
        f"done written={written} replaced={replaced} skipped={skipped} total={len(rows)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
