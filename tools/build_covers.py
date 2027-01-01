#!/usr/bin/env python3
"""按游戏全名拉取实机标题画面，生成游戏封面并写入 games.json。

用法：python tools/build_covers.py
产物：covers/<id>.jpg（320x180）+ games.json 的 cover 字段。
未匹配到缩略图的条目生成主题化文字封面兜底，确保所有条目都有图片。
"""
import concurrent.futures
import io
import json
import os
import re
import sys
import urllib.request

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_titles import FC_META

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "games.json")
COVERS = os.path.join(ROOT, "covers")
TREE_URL = "https://api.github.com/repos/libretro-thumbnails/FBNeo_-_Arcade_Games/git/trees/master?recursive=1"
NES_TREE_URL = "https://api.github.com/repos/libretro-thumbnails/Nintendo_-_Nintendo_Entertainment_System/git/trees/master?recursive=1"
GAMELIST_URL = "https://raw.githubusercontent.com/libretro/FBNeo/master/gamelist.txt"
RAW_BASE = "https://raw.githubusercontent.com/libretro-thumbnails/FBNeo_-_Arcade_Games/master/"
NES_RAW_BASE = "https://raw.githubusercontent.com/libretro-thumbnails/Nintendo_-_Nintendo_Entertainment_System/master/"
KOF_RAW_BASE = "https://raw.githubusercontent.com/PIBSAS/NeoGeo/master/neogeo/downloaded_images/"
# libretro-thumbnails 未收录正统拳皇封面，改用 ROM 源自带的实机+包装合成图
KOF_STEMS = {"kof94", "kof95", "kof96", "kof97", "kof98"}
CACHE = os.path.join(os.environ.get("TEMP", "/tmp"), "hgtv_games_meta")
SIZE = (320, 180)
# gamelist.txt 中缺失的短名别名
ALIASES = {
    "qtono2": "Quiz Tonosama no Yabou 2",
}
# 优先标题画面（4:3 横版，适配卡片 96dp 高裁切），其次实机截图，最后盒绘
FOLDERS = ("Named_Titles", "Named_Snaps", "Named_Boxarts")


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={"User-Agent": "hongguoTV-games-covers/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def cached(name, url):
    path = os.path.join(CACHE, name)
    if os.path.isfile(path) and os.path.getsize(path) > 1024:
        return open(path, "rb").read()
    os.makedirs(CACHE, exist_ok=True)
    data = fetch(url)
    with open(path, "wb") as f:
        f.write(data)
    return data


def norm(text):
    text = re.split(r"\s*\(", text)[0]
    return re.sub(r"[^a-z0-9]", "", text.lower())


def load_gamelist():
    text = cached("fbneo_gamelist.txt", GAMELIST_URL).decode("utf-8", "replace")
    out = {}
    for line in text.splitlines():
        if not line.startswith("| "):
            continue
        parts = line.split("|")
        if len(parts) < 4:
            continue
        name, full = parts[1].strip(), parts[3].strip()
        if name and full:
            out[name.lower()] = full
    return out


def load_thumbs(cache_name, tree_url):
    data = json.loads(cached(cache_name, tree_url))
    out = {}
    for item in data.get("tree", []):
        path = item.get("path", "")
        if "/" not in path:
            continue
        folder, fn = path.split("/", 1)
        if folder not in FOLDERS:
            continue
        key = (folder, norm(os.path.splitext(fn)[0]))
        out.setdefault(key, path)
    return out


def fallback_cover(title):
    im = Image.new("RGB", SIZE, (34, 32, 30))
    draw = ImageDraw.Draw(im)
    for i in range(0, SIZE[0], 16):
        draw.line([(i, 0), (i, SIZE[1])], fill=(42, 39, 36), width=1)
    for i in range(0, SIZE[1], 16):
        draw.line([(0, i), (SIZE[0], i)], fill=(42, 39, 36), width=1)
    draw.rectangle([0, 0, SIZE[0] - 1, SIZE[1] - 1], outline=(196, 118, 76), width=3)
    font = None
    for path in (
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if os.path.isfile(path):
            font = ImageFont.truetype(path, 26)
            break
    if font is None:
        font = ImageFont.load_default()
    text = title[:18]
    box = draw.textbbox((0, 0), text, font=font)
    draw.text(((SIZE[0] - (box[2] - box[0])) // 2, 62), text, fill=(238, 228, 214), font=font)
    return im


def main():
    catalog = json.load(open(CATALOG, encoding="utf-8"))
    gamelist = load_gamelist()
    thumbs = load_thumbs("fbneo_thumbs_tree.json", TREE_URL)
    nes_thumbs = load_thumbs("nes_thumbs_tree.json", NES_TREE_URL)
    os.makedirs(COVERS, exist_ok=True)
    tasks = []
    for game in catalog["games"]:
        stem = os.path.splitext(game["romUrl"])[0].split("/")[-1]
        if stem.lower() in KOF_STEMS:
            tasks.append((game, KOF_RAW_BASE + stem.lower() + "-image.png"))
            continue
        if game.get("platform") == "fc":
            en = FC_META.get(game["id"], ("", ""))[1]
            key = norm(en or game["title"])
            source = nes_thumbs
            base_url = NES_RAW_BASE
        else:
            full = ALIASES.get(stem.lower()) or gamelist.get(stem.lower(), game["title"])
            key = norm(full)
            source = thumbs
            base_url = RAW_BASE
        chosen = next((source[(folder, key)] for folder in FOLDERS if (folder, key) in source), None)
        tasks.append((game, base_url + urllib.request.quote(chosen, safe="/()_-.'!") if chosen else None))

    def download(item):
        game, url = item
        if not url:
            return game, None
        try:
            raw = fetch(url)
            return game, Image.open(io.BytesIO(raw)).convert("RGB")
        except Exception as e:
            print("  ! %s: %s" % (game["id"], e), file=sys.stderr)
            return game, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(download, tasks))

    ok = fallback = 0
    for game, im in results:
        out_path = os.path.join(COVERS, game["id"] + ".jpg")
        if im is None:
            im = fallback_cover(game["title"])
            fallback += 1
        else:
            ok += 1
        # 完整保留标题画面/盒绘，两侧用模糊暗色填充：
        # 卡片是 CENTER_CROP，直接裁切会切掉竖版街机标题屏的 LOGO。
        from PIL import ImageEnhance, ImageFilter
        w, h = im.size
        bg = im.resize(SIZE, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(14))
        bg = ImageEnhance.Brightness(bg).enhance(0.42)
        scale = min(SIZE[0] / w, SIZE[1] / h)
        fw, fh = max(1, int(w * scale)), max(1, int(h * scale))
        fg = im.resize((fw, fh), Image.Resampling.LANCZOS)
        bg.paste(fg, ((SIZE[0] - fw) // 2, (SIZE[1] - fh) // 2))
        im = bg
        im.save(out_path, "JPEG", quality=82, optimize=True)
        game["cover"] = "covers/%s.jpg" % game["id"]
    with open(CATALOG, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("OK: %d covers (%d thumbnails, %d fallback), catalog updated" % (len(catalog["games"]), ok, fallback))


if __name__ == "__main__":
    sys.exit(main())
