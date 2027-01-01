#!/usr/bin/env python3
"""从上游开源/自制 NES 清单下载 ROM 到 roms/，校验 SHA256 并生成 games.json。

用法：python tools/build_catalog.py [源清单路径]
默认读取 tools/upstream-catalog.json。所有 ROM 均为上游开源/自制项目产物，
版权与许可归各自作者所有，本仓库只做自持分发与校验。
"""
import concurrent.futures
import hashlib
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROMS = os.path.join(ROOT, "roms")
SOURCE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "tools", "upstream-catalog.json")
OUTPUT = os.path.join(ROOT, "games.json")


def fetch_one(game):
    gid = game["id"]
    target = os.path.join(ROMS, gid + ".nes")
    expected = game.get("sha256", "").lower()
    if os.path.isfile(target):
        data = open(target, "rb").read()
        if not expected or hashlib.sha256(data).hexdigest() == expected:
            return gid, "cached", len(data)
    url = game["romUrl"]
    for candidate in [url] + list(game.get("mirrors", [])):
        try:
            req = urllib.request.Request(candidate, headers={"User-Agent": "hongguoTV-games-builder/1.0"})
            with urllib.request.urlopen(req, timeout=40) as resp:
                data = resp.read()
            if expected and hashlib.sha256(data).hexdigest() != expected:
                continue
            if game.get("size") and len(data) != game["size"]:
                continue
            with open(target, "wb") as f:
                f.write(data)
            return gid, "downloaded", len(data)
        except Exception:
            continue
    return gid, "FAILED", 0


def main():
    os.makedirs(ROMS, exist_ok=True)
    source = json.load(open(SOURCE, encoding="utf-8"))
    games = source["games"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(fetch_one, games))
    failed = [gid for gid, status, _ in results if status == "FAILED"]
    if failed:
        print("FAILED:", ", ".join(failed))
        return 1

    out = []
    for g in games:
        data = open(os.path.join(ROMS, g["id"] + ".nes"), "rb").read()
        entry = {
            "id": g["id"],
            "title": g["title"],
            "platform": g.get("platform", "fc"),
            "players": g.get("players", 1),
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "romUrl": "roms/" + g["id"] + ".nes",
            "mirrors": [],
            "cover": "",
            "desc": g.get("desc", ""),
        }
        out.append(entry)
    catalog = {
        "version": 1,
        "note": "红果TV 配套远程游戏库：开源/自制 NES 游戏，ROM 与目录同仓自持分发，版权归各自原作者所有。",
        "games": out,
    }
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("OK: %d games, %d bytes catalog" % (len(out), os.path.getsize(OUTPUT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
