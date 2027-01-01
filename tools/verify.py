#!/usr/bin/env python3
"""校验 games.json 与 roms/ 中每个 ROM 的大小与 SHA256 是否一致。"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
catalog = json.load(open(os.path.join(ROOT, "games.json"), encoding="utf-8"))
errors = []
for game in catalog["games"]:
    path = os.path.join(ROOT, game["romUrl"])
    if not os.path.isfile(path):
        errors.append("%s: 缺少文件 %s" % (game["id"], path))
        continue
    data = open(path, "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    if game.get("size") and len(data) != game["size"]:
        errors.append("%s: 大小 %d != %s" % (game["id"], len(data), game["size"]))
    if game.get("sha256") and digest != game["sha256"].lower():
        errors.append("%s: SHA256 不一致" % game["id"])
if errors:
    print("\n".join(errors))
    sys.exit(1)
print("OK: %d 个 ROM 校验通过" % len(catalog["games"]))
