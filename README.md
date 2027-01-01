# 红果 TV · 远程游戏库

红果 TV 游戏中心使用的默认远程目录与配套 ROM 仓库。目录与 ROM 同仓自持分发，电视端只需配置一条目录地址即可加载全部游戏，点「下载」后按需把 `.nes` 保存到应用私有目录。

## 目录地址

| 用途 | 地址 |
| --- | --- |
| 默认目录（推荐，CDN） | `https://cdn.jsdelivr.net/gh/jycao2/hongguoTV-games@main/games.json` |
| 备用目录（源站） | `https://raw.githubusercontent.com/jycao2/hongguoTV-games/main/games.json` |

在电视「游戏中心 → 设置目录」填入上述地址即可；也可用遥控器直接填手机扫码后在手机端提交。ROM 的 `romUrl` 写相对路径 `roms/<id>.nes`，会随目录地址自动补全，换镜像时无需改清单。

## 收录内容

共 29 款开源 / 自制 NES 游戏（240p Test Suite、Nova the Squirrel、Thwaite、RHDE、Lj65、2048、openNES-Snake、NES Runner 等），合计约 1.8 MB。原始上游地址与许可信息见 [`tools/upstream-catalog.json`](tools/upstream-catalog.json)。

**版权声明**：本仓库仅收录上游明确以开源 / 自制 / 允许再分发方式发布的 ROM，不含任何商业游戏 ROM。各 ROM 的版权与许可归各自原作者所有；如需移除请联系仓库维护者。自行导入的 ROM 由使用者自行确认有权使用。

## 清单格式

```json
{
  "version": 1,
  "games": [
    {
      "id": "my_game_01",
      "title": "我的游戏",
      "platform": "fc",
      "players": 1,
      "size": 24576,
      "sha256": "可选，填写后下载会校验",
      "romUrl": "roms/my_game_01.nes",
      "mirrors": ["https://.../backup.nes"],
      "cover": "",
      "desc": "小霸王"
    }
  ]
}
```

- `id`：`[A-Za-z0-9_-]{1,64}`，同 id 时后加载的条目覆盖先加载的；
- `platform`：`fc`（小霸王 / 红白机）或 `arcade`（街机），也兼容中文；
- `romUrl` / `mirrors` / `cover`：支持绝对 URL 或相对目录地址的路径；
- `sha256`：可选，填了会在 ROM 下载完成后校验完整性。

## 自定义 ROM

不改动本仓库也能玩自己的 ROM，两种方式：

1. **手机扫码上传**：电视「游戏中心 → 自定义 ROM 导入」展示二维码，手机扫码选择 `.nes` 文件发送到电视，电视保存并直接加入「自定义」分类，支持删除。
2. **本机扫描**：电视「导入 ROM」扫描 `/sdcard/HongguoGames` 与 `/sdcard/Download/HongguoGames` 下的 `.nes` 文件。
3. **自建远端目录**：Fork 本仓库，把 `.nes` 放进 `roms/` 并在 `games.json` 追加条目，电视「设置目录」指向你自己的 `games.json`。

## 维护与校验

```bash
# 重新拉取上游 ROM 并生成 games.json（校验 SHA256）
python tools/build_catalog.py

# 校验 games.json 与 roms/ 中每个文件的大小、SHA256 是否一致
python tools/verify.py
```
