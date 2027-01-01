#!/usr/bin/env python3
"""下载拳皇系列 NeoGeo 测试 ROM 到 roms/neogeo/，并校验 ZIP 结构。

源：PIBSAS/NeoGeo（master），仅用于私有局域网测试；版权归各自权利人所有。
"""
import concurrent.futures
import os
import sys
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "roms", "neogeo")
RAW = "https://raw.githubusercontent.com/PIBSAS/NeoGeo/master/neogeo/"
PICKS = ["neogeo.zip", "kof94.zip", "kof95.zip", "kof96.zip", "kof97.zip", "kof98.zip"]


def fetch(url, timeout=180):
    req = urllib.request.Request(url, headers={"User-Agent": "hongguoTV-games-sync/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def one(fn):
    target = os.path.join(DEST, fn)
    if os.path.isfile(target) and zipfile.is_zipfile(target):
        return fn, "cached", os.path.getsize(target)
    data = fetch(RAW + fn)
    if not zipfile.is_zipfile(__import__("io").BytesIO(data)):
        return fn, "BAD_ZIP", len(data)
    with open(target, "wb") as f:
        f.write(data)
    return fn, "downloaded", len(data)


def main():
    os.makedirs(DEST, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(one, PICKS))
    bad = [r for r in results if r[1] not in ("cached", "downloaded")]
    if bad:
        print("FAILED:", bad, file=sys.stderr)
        return 1
    for fn, status, size in results:
        print("%-14s %-10s %9d" % (fn, status, size))
    print("OK: %d KOF ROMs" % len(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
