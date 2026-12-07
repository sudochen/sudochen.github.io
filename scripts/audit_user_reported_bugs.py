#!/usr/bin/env python3
"""Audit local posts for user-reported conversion bugs vs cnblogs import DB.

Focus:
1) Unfenced shell/dmesg/log lines → Hugo soft-breaks collapse newlines
2) Excess blank lines inside fences (teal LN → '\\n' double spacing)
3) Very long lines outside fences (newline collapse)
4) Backup has <pre>/code but local body looks collapsed
"""

from __future__ import annotations

import html as html_lib
import re
import sqlite3
from collections import defaultdict
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "import" / "cnblogs_blog_sudochen.20261207103022.db"
POSTS = ROOT / "content" / "posts"

DMESG = re.compile(r"^\[\s*\d+\.\d+\]")
PROMPT = re.compile(
    r"^(?:root@|\$ |# |>>> |\(.*\)\s*# |OpenWrt|BusyBox|/[\w./-]+:)"
)
SHELLISH = re.compile(
    r"^(?:"
    r"bootargs=|bootcmd=|export |unset |alias |"
    r"ubi |ubinfo|ubiblock|mtdinfo|cat |ls |cd |mount |umount |"
    r"insmod |rmmod |modprobe |dmesg|ifconfig |ip |brctl |"
    r"fw_printenv|fw_setenv|nand |sf |tftp |"
    r"make |cmake |gcc |ld |objdump |readelf |"
    r"git |svn |wget |curl |scp |ssh |"
    r"\[?\s*\d+\.\d+\s*\]"  # soft dmesg
    r")"
)


def split_fm(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    end = text.find("\n---", 3)
    if end < 0:
        return "", text
    return text[: end + 4], text[end + 4 :]


def strip_fences(md: str) -> str:
    return re.sub(r"(?ms)^```.*?^```", "\n", md)


def fence_iter(md: str):
    yield from re.finditer(r"(?ms)^```([^\n]*)\n(.*?)^```", md)


def is_log_line(s: str) -> bool:
    s = s.rstrip()
    if not s:
        return False
    if DMESG.match(s):
        return True
    if PROMPT.match(s):
        return True
    if SHELLISH.match(s):
        return True
    # kernel/boot continuation style without timestamp sometimes
    if re.match(r"^\s{0,4}(?:CPU\d|pci |PCI |NET: |UBI|UBIFS|mtd:|spi-)", s):
        return True
    return False


def scan_unfenced_logs(body: str) -> dict:
    plain = strip_fences(body)
    lines = plain.splitlines()
    runs: list[tuple[int, int, list[str]]] = []
    i = 0
    while i < len(lines):
        if not is_log_line(lines[i].strip()):
            i += 1
            continue
        j = i
        samples = []
        while j < len(lines) and (
            is_log_line(lines[j].strip()) or (j > i and not lines[j].strip())
        ):
            if lines[j].strip():
                samples.append(lines[j].strip()[:100])
            j += 1
        # trim trailing blanks already skipped by strip check via samples
        nonempty = sum(1 for k in range(i, j) if lines[k].strip())
        if nonempty >= 5:
            runs.append((i, nonempty, samples[:3]))
        i = max(j, i + 1)
    best = max((n for _, n, _ in runs), default=0)
    return {"runs": len(runs), "best": best, "details": runs[:5]}


def scan_fence_blanks(body: str) -> dict:
    bad = []
    total_extra = 0
    for m in fence_iter(body):
        content = m.group(2)
        lines = content.splitlines()
        if len(lines) < 8:
            continue
        blanks = sum(1 for ln in lines if not ln.strip())
        ratio = blanks / max(len(lines), 1)
        # classic LN→\n damage: nearly every other line blank
        pairs = 0
        for a, b in zip(lines, lines[1:]):
            if a.strip() and not b.strip():
                pairs += 1
        pair_ratio = pairs / max(sum(1 for ln in lines if ln.strip()), 1)
        if ratio >= 0.35 or pair_ratio >= 0.55:
            snippet = next((ln.strip() for ln in lines if ln.strip()), "")[:80]
            bad.append(
                {
                    "lines": len(lines),
                    "blanks": blanks,
                    "ratio": round(ratio, 2),
                    "pair_ratio": round(pair_ratio, 2),
                    "lang": (m.group(1) or "").strip(),
                    "snippet": snippet,
                }
            )
            total_extra += blanks
    return {"bad_fences": len(bad), "details": bad, "extra_blanks": total_extra}


def scan_very_long(body: str) -> dict:
    plain = strip_fences(body)
    longs = [ln for ln in plain.splitlines() if len(ln) > 800]
    # dmesg collapsed into one paragraph often > 2k and contains many timestamps
    collapsed = []
    for ln in longs:
        stamps = len(re.findall(r"\[\s*\d+\.\d+\]", ln))
        if stamps >= 5 or len(ln) > 2000:
            collapsed.append({"len": len(ln), "stamps": stamps, "head": ln[:100]})
    return {
        "long_lines": len(longs),
        "collapsed_logs": collapsed[:5],
        "max_len": max((len(x) for x in longs), default=0),
    }


def backup_pre_line_count(html: str) -> dict:
    soup = BeautifulSoup(html_lib.unescape(html or ""), "html.parser")
    # strip teal line numbers
    for span in soup.find_all("span"):
        style = span.get("style") or ""
        txt = span.get_text(strip=True)
        if re.search(r"#008080", style, re.I) and re.fullmatch(r"\d+", txt):
            span.decompose()
    pre_lines = 0
    pre_blocks = 0
    for pre in soup.find_all("pre"):
        text = pre.get_text("\n")
        n = sum(1 for ln in text.splitlines() if ln.strip())
        if n >= 3:
            pre_blocks += 1
            pre_lines += n
    # cnblogs_code / hljs
    for sel in (".cnblogs_code", "ol.hljs-ln", "div.highlight"):
        for node in soup.select(sel):
            if node.find_parent("pre"):
                continue
            text = node.get_text("\n")
            n = sum(1 for ln in text.splitlines() if ln.strip())
            if n >= 3:
                pre_blocks += 1
                pre_lines += n
    return {"pre_blocks": pre_blocks, "pre_lines": pre_lines}


def local_fence_nonempty(body: str) -> int:
    n = 0
    for m in fence_iter(body):
        n += sum(1 for ln in m.group(2).splitlines() if ln.strip())
    return n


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

    issues = []
    by = defaultdict(int)

    for pid, path in sorted(locals_map.items()):
        raw = path.read_text(encoding="utf-8", errors="replace")
        _, body = split_fm(raw)
        logs = scan_unfenced_logs(body)
        blanks = scan_fence_blanks(body)
        longs = scan_very_long(body)

        bak = {"pre_blocks": 0, "pre_lines": 0}
        title = path.stem
        if pid in rows:
            title = html_lib.unescape(rows[pid][1] or "")
            bak = backup_pre_line_count(rows[pid][2] or "")

        local_code_lines = local_fence_nonempty(body)
        flags = []
        if logs["best"] >= 8:
            flags.append(f"unfenced-log(best={logs['best']},runs={logs['runs']})")
        if blanks["bad_fences"]:
            d0 = blanks["details"][0]
            flags.append(
                f"fence-extra-blanks(n={blanks['bad_fences']},ratio={d0['ratio']},pair={d0['pair_ratio']})"
            )
        if longs["collapsed_logs"]:
            c0 = longs["collapsed_logs"][0]
            flags.append(
                f"collapsed-log-line(len={c0['len']},stamps={c0['stamps']})"
            )
        elif longs["long_lines"] >= 1 and longs["max_len"] >= 1500:
            flags.append(f"very-long-line(max={longs['max_len']})")
        # backup had substantial pre but local fenced lines are much fewer
        if bak["pre_lines"] >= 40 and local_code_lines < bak["pre_lines"] * 0.35:
            flags.append(
                f"backup-pre-vs-fence(bak={bak['pre_lines']},local={local_code_lines})"
            )

        if not flags:
            continue
        for f in flags:
            by[re.split(r"[×(]", f)[0]] += 1
        sample = []
        if logs["details"]:
            sample = logs["details"][0][2]
        elif blanks["details"]:
            sample = [blanks["details"][0]["snippet"]]
        elif longs["collapsed_logs"]:
            sample = [longs["collapsed_logs"][0]["head"]]
        issues.append(
            (
                100 * len(flags)
                + logs["best"]
                + blanks["extra_blanks"]
                + longs["max_len"] // 100,
                pid,
                title,
                str(path.relative_to(POSTS)),
                flags,
                sample,
            )
        )

    issues.sort(reverse=True)
    print(f"scanned_local_posts={len(locals_map)}")
    print(f"flagged_posts={len(issues)}\n")
    print("=== flag counts ===")
    for k, v in sorted(by.items(), key=lambda x: -x[1]):
        print(f"{v}\t{k}")
    print("\n=== details ===")
    for score, pid, title, rel, flags, sample in issues:
        print(f"{pid}\t{rel}")
        print(f"  title={title}")
        print(f"  flags={flags}")
        if sample:
            print(f"  sample={sample}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
