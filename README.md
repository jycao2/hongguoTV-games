# 红果 TV · 私有 ROM 测试库

**私有仓库，仅供本地 / 局域网测试，不对外公开分发。**

收录 54 款街机 ROM（CPS1 / CPS2 / NeoGeo），目录与 ROM 同仓存放，配套 `tools/` 下的同步、校验与局域网服务脚本。ROM 版权归各自权利人所有，使用者需自行确认合法持有；仓库不提供任何公开分发渠道。

## 目录结构

```
games.json            红果 TV 目录清单（含 size / sha256 / romUrl）
roms/cps1/            23 个 CPS1 ZIP
roms/cps2/             7 个 CPS2 ZIP
roms/neogeo/          24 个 NeoGeo ZIP
tools/build_catalog.py 从源清单同步 ROM 并生成 games.json
tools/verify.py        校验 games.json 与 roms/ 的大小、SHA256
tools/serve.py         局域网静态服务，供电视端加载目录与 ROM
```

## 电视端测试

仓库为私有，公共 CDN 无法访问，测试走局域网：

```bash
python tools/serve.py 18080
```

在电视「游戏中心 → 设置目录」填入 `http://<本机局域网IP>:18080/games.json`，保存后自动刷新列表；也可手机扫码提交该地址。

**注意**：电视游戏模块当前内核为 jsnes（仅运行 `.nes`），街机 ZIP 尚未接入对应模拟核心；本仓库用于 ROM 存储、目录与下载链路测试，实际游玩街机需先在电视端接入街机核心。

## 清单格式

```json
{
  "version": 1,
  "games": [
    {
      "id": "cps1_1941",
      "title": "1941",
      "platform": "arcade",
      "players": 2,
      "size": 1620686,
      "sha256": "1a1727cfa6ff651a99e9cc8cf2450d45a2945830b10482b520286cbb163cbb9e",
      "romUrl": "roms/cps1/1941.zip",
      "mirrors": [],
      "cover": "",
      "desc": "CPS1 街机"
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
# 从源仓库同步 ROM 并重新生成 games.json（校验大小）
python tools/build_catalog.py

# 校验 games.json 与 roms/ 中每个文件的大小、SHA256 是否一致
python tools/verify.py
```
