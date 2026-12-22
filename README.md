# Aloha 插件源

Aloha 的插件源仓库，一个源装齐全部插件。Aloha 与 Coda 都可添加。

## 添加插件源

Aloha：

```
https://raw.githubusercontent.com/TheSkyAloha/Aloha-plugins/main/index.json
```

Coda：

```
https://raw.githubusercontent.com/TheSkyAloha/Aloha-plugins/main/coda-index.json
```

两个索引内容相同，只是包扩展名不同（`.alohaPlugin` / `.codaplugin`，逐字节同包）。
插件包统一放在 `plugins/` 文件夹，索引在仓库根目录，下载地址指向 `plugins/`。

## 插件列表

| 插件 | 版本 | 作者 |
| --- | --- | --- |
| Aloha音源 | 2.3.7 | Aloha |
| YouTube | 1.3.30 | Aloha |
| Apple Music | 5.1.5 | 锅小洋 |
| Apple Music 国区 | 1.9.2 | 锅小洋 |
| ASMR 基佬中心 | 1.0.0 | coda-plugins |
| Bilibili | 1.2.6 | FeoEarth |
| 波点音乐 | 1.0.2 | coda-plugins |
| Emby | 1.0.6 | FeoEarth |
| 酷狗音乐 | 1.1.0 | coda-plugins |
| 酷我音乐 | 1.20.6 | coda-plugins |
| 咪咕音乐 | 0.9.7 | coda-plugins |
| 网易云音乐 | 1.1.0 | coda-plugins |
| 汽水音乐 | 1.1.1 | coda-plugins |
| QQ 音乐 | 1.1.0 | coda-plugins |
| Spotify | 1.0.0 | coda-plugins |
| YouTube Music | 1.2.9 | FeoEarth |

## 自动跟进更新

除 Aloha 自有的 Aloha音源与 YouTube 外，其余插件由 GitHub Actions 每天自动从上游
[meizijiu-18/coda-plugins](https://github.com/meizijiu-18/coda-plugins)
拉取更新（`scripts/sync-upstream.py`）：比对版本与 sha256，有新版才下载，
校验 sha256 与大小通过后双扩展名、双索引一起更新并提交；上游没变不产生提交。
也可以在 Actions 页手动运行 “Sync upstream plugins” 立即同步。

镜像插件的 id、作者与许可说明原样保留（部分带 AGPL-3.0 出处，见各插件说明），
已装用户的登录态与数据不受影响。

## 说明

- 下载地址带 `?v=<版本号>` 防缓存旧包。
- Aloha音源只做播放解析，内容目录在 Aloha 宿主本身；安装后在
  「来源与账号」音乐类的推荐音源里对应。
- 各平台账号登录、会员权限由插件与平台本身决定，本仓库只做分发与同步。
