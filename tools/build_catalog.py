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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROMS = os.path.join(ROOT, "roms")
OUTPUT = os.path.join(ROOT, "games.json")
TREE_API = "https://api.github.com/repos/SiMaLaoShi/WinKawaks/git/trees/main?recursive=1"
RAW_BASE = "https://raw.githubusercontent.com/SiMaLaoShi/WinKawaks/main/"
CATEGORY_DESC = {
    "cps1": "CPS1 街机",
    "cps2": "CPS2 街机",
    "neogeo": "NeoGeo 街机",
}


def slug(text):
    return re.sub(r"[^A-Za-z0-9_-]", "_", text).strip("_")[:64]


def title_of(stem):
    words = re.split(r"[_\-.]+", stem)
    return " ".join(w[:1].upper() + w[1:] for w in words if w)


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


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else None
    entries = get_source_entries(source)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(fetch_one, entries))
    failed = [(rel, status) for rel, status, _ in results if status not in ("cached", "downloaded")]
    if failed:
        print("FAILED:", failed)
        return 1

    out = []
    for item in entries:
        rel = item["path"]
        parts = rel.split("/")
        category = parts[1] if len(parts) > 2 else "arcade"
        stem = os.path.splitext(parts[-1])[0]
        gid = slug("%s_%s" % (category, stem))
        target = os.path.join(ROOT, *parts)
        with open(target, "rb") as f:
            data = f.read()
        out.append({
            "id": gid,
            "title": title_of(stem),
            "platform": "arcade",
            "players": 2 if category in ("cps1", "cps2", "neogeo") else 1,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "romUrl": rel.replace(os.sep, "/"),
            "mirrors": [],
            "cover": "",
            "desc": CATEGORY_DESC.get(category, "街机"),
        })
    out.sort(key=lambda g: g["id"])
    catalog = {
        "version": 1,
        "note": "私有测试用街机 ROM 目录清单，仅供本地/局域网测试，不对外公开分发；ROM 版权归各自权利人所有。",
        "games": out,
    }
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
        f.write("\n")
    counts = {}
    for g in out:
        counts[g["desc"]] = counts.get(g["desc"], 0) + 1
    print("OK: %d games, %d bytes catalog, %s" % (len(out), os.path.getsize(OUTPUT), counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
