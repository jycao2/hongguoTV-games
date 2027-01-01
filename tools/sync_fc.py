#!/usr/bin/env python3
"""下载一批中文 FC/NES 测试 ROM 到 roms/fc/，并校验 iNES 头与大小。"""
import concurrent.futures
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "roms", "fc")
API = "https://api.github.com/repos/tomiaa12/nesRoms/git/trees/main?recursive=1"
RAW = "https://raw.githubusercontent.com/tomiaa12/nesRoms/main/"
# 源路径 → 目标 id（中文标题与英文原名统一在 game_titles.FC_META 中维护）
PICKS = {
    "roms/超级马里奥兄弟 (简)": "fc_supermario",
    "roms/魂斗罗 (简)": "fc_contra",
    "roms/超级魂斗罗 (简)": "fc_supercontra",
    "roms/坦克大战 (简)": "fc_tank",
    "roms/双截龙 (简)": "fc_doubledragon",
    "roms/1942 (简)": "fc_1942",
    "roms/1944 (v1.0) (简)": "fc_1944",
    "roms/松鼠大作战 (简)": "fc_chipndale",
    "roms/恶魔城 (简)": "fc_castlevania",
    "roms/洛克人2 - Dr.Wily之谜 (简)": "fc_megaman2",
    "roms/炸弹人 (简)": "fc_bomberman",
    "roms/吞食天地2 - 诸葛孔明传 (简)": "fc_tenshigokoku2",
    "roms/三国志2 - 霸王的大陆 (简)": "fc_sanguozhi2",
    "roms/七宝奇谋 (修正版) (简)": "fc_goonies",
}


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "hongguoTV-games-sync/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def main():
    tree = json.loads(fetch(API))["tree"]
    sizes = {x["path"]: x.get("size", 0) for x in tree if x.get("type") == "blob"}
    os.makedirs(DEST, exist_ok=True)

    def one(item):
        src, gid = item
        target = os.path.join(DEST, gid + ".nes")
        expected = sizes.get(src, 0)
        if os.path.isfile(target) and (not expected or os.path.getsize(target) == expected):
            return gid, "cached", os.path.getsize(target)
        data = fetch(RAW + urllib.request.quote(src, safe="/()_-.'!"))
        if not data.startswith(b"NES\x1a"):
            return gid, "BAD_INES_HEADER", len(data)
        if expected and len(data) != expected:
            return gid, "SIZE_MISMATCH", len(data)
        with open(target, "wb") as f:
            f.write(data)
        return gid, "downloaded", len(data)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(one, PICKS))
    bad = [r for r in results if r[1] not in ("cached", "downloaded")]
    if bad:
        print("FAILED:", bad, file=sys.stderr)
        return 1
    for gid, status, size in results:
        print("%-20s %-10s %8d" % (gid, status, size))
    print("OK: %d FC ROMs" % len(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
