# 红果 TV · 私有 ROM 测试库

**私有仓库，仅供本地 / 局域网测试，不对外公开分发。**

收录 59 款街机 ROM（CPS1 / CPS2 / NeoGeo，含拳皇 '94–'98）与 14 款中文 FC/NES ROM，共 73 款，目录与 ROM 同仓存放，配套 `tools/` 下的同步、校验与局域网服务脚本。ROM 版权归各自权利人所有，使用者需自行确认合法持有；仓库不提供任何公开分发渠道。

## 目录结构

```
games.json            红果 TV 目录清单（含 size / sha256 / romUrl / cover）
covers/                73 张游戏封面（320×180 JPEG，标题画面为主）
roms/cps1/            23 个 CPS1 ZIP
roms/cps2/             7 个 CPS2 ZIP
roms/neogeo/          29 个 NeoGeo ZIP（含拳皇 '94–'98）
roms/fc/              14 个中文 FC/NES ROM
tools/game_titles.py   中文游戏名映射（英文原名保留在 desc 供搜索）
tools/sync_fc.py       下载中文 FC ROM 并校验 iNES 头
tools/sync_kof.py      下载拳皇系列 ROM 与配套 neogeo.zip BIOS 并校验 ZIP
tools/build_catalog.py 从源清单同步 ROM 并生成 games.json
tools/build_covers.py  按游戏名生成封面并写入 games.json
tools/verify.py        校验 games.json 与 roms/ 的大小、SHA256
tools/serve.py         局域网静态服务，供电视端加载目录与 ROM
```

## 电视端测试

仓库为私有，公共 CDN 无法访问，测试走局域网：

```bash
python tools/serve.py 18080
```

在电视「游戏中心 → 设置目录」填入 `http://<本机局域网IP>:18080/games.json`，保存后自动刷新列表；也可手机扫码提交该地址。

**注意**：电视游戏模块支持街机（CPS1 / CPS2 / NeoGeo）与 FC/NES 两类核心；NeoGeo 游戏需同目录存在 `neogeo.zip` BIOS，且应使用 `sync_kof.py` 同步的配套版本（与拳皇 ROM 同源，避免加密游戏花屏）；本仓库仅供私有测试。

## 清单格式

```json
{
  "version": 1,
  "games": [
    {
      "id": "cps1_1941",
      "title": "1941：反击战",
      "platform": "arcade",
      "players": 2,
      "size": 1620686,
      "sha256": "1a1727cfa6ff651a99e9cc8cf2450d45a2945830b10482b520286cbb163cbb9e",
      "romUrl": "roms/cps1/1941.zip",
      "mirrors": [],
      "cover": "covers/cps1_1941.jpg",
      "desc": "CPS1 街机 · 1941: Counter Attack"
    }
  ]
}
```

- `id`：`[A-Za-z0-9_-]{1,64}`，同 id 时后加载覆盖先加载；
- `platform`：`arcade`（街机）或 `fc`（小霸王 / 红白机）；
- `romUrl` / `mirrors` / `cover`：支持绝对 URL 或相对目录地址的路径；
- `sha256`：可选，填写后 ROM 下载完成会校验完整性。

## 维护与校验

```bash
# 从本地 roms/ 重建 games.json（含街机与 FC）
python tools/build_catalog.py --local

# 仅刷新中文标题与描述
python tools/build_catalog.py --titles-only

# 从源清单同步街机 ROM 并重新生成 games.json（校验大小）
python tools/build_catalog.py

# 生成/更新 covers/ 封面并写入 games.json 的 cover 字段
python tools/build_covers.py

# 校验 games.json 与 roms/ 中每个文件的大小、SHA256 是否一致
python tools/verify.py
```
