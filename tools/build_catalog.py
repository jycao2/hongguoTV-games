#!/usr/bin/env python3
"""从源仓库清单同步街机 ROM 到 roms/，校验 SHA256 与大小并生成 games.json。

用法：python tools/build_catalog.py [源清单 JSONL]
默认从 SiMaLaoShi/WinKawaks 的 git tree 读取 roms/ 下的文件列表，
下载到本仓库对应目录，再按红果 TV 目录规范生成 games.json。

本仓库为私有测试用途，不对外公开分发；ROM 版权归各自权利人所有。
"""
import concurrent.futures
import hashlib
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_titles import FC_META, lookup, title_of

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROMS = os.path.join(ROOT, "roms")
OUTPUT = os.path.join(ROOT, "games.json")
TREE_API = "https://api.github.com/repos/SiMaLaoShi/WinKawaks/git/trees/main?recursive=1"
RAW_BASE = "https://raw.githubusercontent.com/SiMaLaoShi/WinKawaks/main/"
CATEGORY_DESC = {
    "cps1": "CPS1 街机",
    "cps2": "CPS2 街机",
    "neogeo": "NeoGeo 街机",
    "fc": "小霸王/FC",
}


def slug(text):
    return re.sub(r"[^A-Za-z0-9_-]", "_", text).strip("_")[:64]


def get_source_entries(source_path):
    if source_path:
        with open(source_path, encoding="utf-8") as f:
            text = f.read().strip()
        if text.startswith("["):
            return json.loads(text)
        return [json.loads(l) for l in text.splitlines() if l.strip()]
    req = urllib.request.Request(TREE_API, headers={"User-Agent": "hongguoTV-games-builder/1.0"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        tree = json.load(resp)["tree"]
    return [
        {"path": item["path"], "size": item.get("size", 0)}
        for item in tree
        if item.get("type") == "blob" and item["path"].startswith("roms/")
        and item["path"].lower().endswith(".zip")
    ]


def fetch_one(item):
    rel = item["path"]
    target = os.path.join(ROOT, *rel.split("/"))
    size = item.get("size", 0)
    if os.path.isfile(target) and (not size or os.path.getsize(target) == size):
        return rel, "cached", os.path.getsize(target)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    url = RAW_BASE + rel
    req = urllib.request.Request(url, headers={"User-Agent": "hongguoTV-games-builder/1.0"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = resp.read()
    if size and len(data) != size:
        return rel, "SIZE_MISMATCH", len(data)
    with open(target, "wb") as f:
        f.write(data)
    return rel, "downloaded", len(data)


def entry_for(rel):
    """按本地 ROM 相对路径生成目录条目（同时支持街机 ZIP 与 FC NES）。"""
    parts = rel.replace(os.sep, "/").split("/")
    category = parts[1] if len(parts) > 2 else "arcade"
    stem = os.path.splitext(parts[-1])[0]
    gid = stem if category == "fc" else slug("%s_%s" % (category, stem))
    target = os.path.join(ROOT, *parts)
    with open(target, "rb") as f:
        data = f.read()
    if category == "fc":
        zh, en = FC_META.get(gid, (title_of(stem), ""))
        platform, players = "fc", 1
    else:
        zh, en = lookup(stem)
        platform, players = "arcade", 2 if category in ("cps1", "cps2", "neogeo") else 1
    base_desc = CATEGORY_DESC.get(category, "街机")
    return {
        "id": gid,
        "title": zh,
        "platform": platform,
        "players": players,
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "romUrl": rel.replace(os.sep, "/"),
        # 下载源：客户端镜像优先，romUrl（仓库 raw 直链）兜底；jsDelivr 对 >20MB 文件不可用，会自动回退 ghproxy
        "mirrors": [
            "https://fastly.jsdelivr.net/gh/jycao2/hongguoTV-games@main/" + rel.replace(os.sep, "/"),
            "https://ghproxy.net/https://raw.githubusercontent.com/jycao2/hongguoTV-games/main/" + rel.replace(os.sep, "/"),
        ],
        "cover": "covers/%s.jpg" % gid if os.path.isfile(os.path.join(ROOT, "covers", gid + ".jpg")) else "",
        "desc": "%s · %s" % (base_desc, en) if en else base_desc,
    }


def local_entries():
    out = []
    for folder, _dirs, files in os.walk(ROMS):
        for fn in files:
            if fn.lower().endswith((".zip", ".nes")):
                rel = os.path.relpath(os.path.join(folder, fn), ROOT)
                out.append(entry_for(rel))
    return out


def write_catalog(out):
    out.sort(key=lambda g: g["id"])
    catalog = {
        "version": 1,
        "note": "私有测试用 ROM 目录清单，仅供本地/局域网测试，不对外公开分发；ROM 版权归各自权利人所有。",
        "games": out,
    }
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
        f.write("\n")
    counts = {}
    for g in out:
        c = g["romUrl"].split("/")[1] if "/" in g["romUrl"] else "arcade"
        d = CATEGORY_DESC.get(c, "街机")
        counts[d] = counts.get(d, 0) + 1
    print("OK: %d games, %d bytes catalog, %s" % (len(out), os.path.getsize(OUTPUT), counts))


def main():
    args = sys.argv[1:]
    if "--titles-only" in args or "--local" in args:
        write_catalog(local_entries())
        return 0

    source = args[0] if args else None
    entries = get_source_entries(source)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(fetch_one, entries))
    failed = [(rel, status) for rel, status, _ in results if status not in ("cached", "downloaded")]
    if failed:
        print("FAILED:", failed)
        return 1

    out = [entry_for(item["path"]) for item in entries]
    # 合并本地 FC 条目，避免从源同步街机时覆盖掉小霸王 ROM
    by_id = {g["id"]: g for g in out}
    for g in local_entries():
        if g["platform"] == "fc":
            by_id[g["id"]] = g
    write_catalog(list(by_id.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
