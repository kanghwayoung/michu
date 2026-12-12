#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""역사 연재 원고(_yeosu*.py)의 외부 URL을 하나씩 열어 상태를 기록한다.

    python3 tools/check_links.py [-o tools/out/linkcheck.csv]

호스트별로는 한 번에 한 요청만 보낸다(같은 사이트에 몰아치지 않는다).
"""
import argparse
import csv
import re
import subprocess
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
FILES = ["_yeosu.py", "_yeosu3.py", "_yeosu4.py", "vol2-draft/_yeosu5.py"]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

host_locks = {}
locks_guard = threading.Lock()


def lock_for(host):
    with locks_guard:
        if host not in host_locks:
            host_locks[host] = threading.Lock()
        return host_locks[host]


def check(url):
    host = urlsplit(url).netloc
    lk = lock_for(host)
    with lk:
        out = subprocess.run(
            ["curl", "-sS", "-L", "-A", UA, "--max-time", "30",
             "-o", "/dev/null", "-w", "%{http_code} %{url_effective}",
             "-H", "Accept-Language: ko,en;q=0.8", url],
            capture_output=True, text=True)
        time.sleep(0.6)
    line = out.stdout.strip()
    code, _, eff = line.partition(" ")
    return code or "ERR", eff


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", dest="out", default="tools/out/linkcheck.csv")
    args = ap.parse_args()

    rows = []
    seen = {}
    for f in FILES:
        text = (ROOT / f).read_text(encoding="utf-8")
        for m in re.finditer(r"https?://[^\s'\"<>\])]+", text):
            u = m.group(0).rstrip(".,;")
            if u.endswith("…"):
                continue
            seen.setdefault(u, set()).add(f)

    urls = sorted(seen)
    results = {}

    def work(u):
        results[u] = check(u)

    threads = []
    for u in urls:
        t = threading.Thread(target=work, args=(u,))
        t.start()
        threads.append(t)
        while sum(1 for x in threads if x.is_alive()) >= 8:
            time.sleep(0.2)
    for t in threads:
        t.join()

    for u in urls:
        code, eff = results.get(u, ("ERR", ""))
        rows.append({"status": code, "url": u, "final": eff,
                     "files": ",".join(sorted(seen[u]))})

    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["status", "url", "final", "files"])
        w.writeheader()
        w.writerows(rows)

    bad = [r for r in rows if r["status"] != "200"]
    print(f"검사 {len(rows)}개 · 200 아닌 것 {len(bad)}개 → {out}")
    for r in bad:
        print(f'  {r["status"]:>4} {r["url"]}')


if __name__ == "__main__":
    main()
