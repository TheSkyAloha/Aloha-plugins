# Aloha 插件源

Aloha 的插件源仓库，一个源装齐全部插件。Aloha 与 Coda 都可添加。

## 添加插件源

Aloha 与 Coda 共用同一个插件源地址（包扩展名统一 `.codaplugin`）：

```
https://raw.githubusercontent.com/TheSkyAloha/Aloha-plugins/main/coda-index.json
```

插件包统一放在 `plugins/` 文件夹，索引在仓库根目录，下载地址指向 `plugins/`。
当前插件以 `coda-index.json` 为准（自有 Aloha音源、YouTube，其余为上游镜像）。

## 自动跟进更新（Telegram 自动拉取）

唯一上游是 [GJY1026/coda-plugins](https://github.com/GJY1026/coda-plugins)。
链路：Telegram 群里提交插件 → 机器人 @CodaXiaoZhuLiBot 的 webhook →
GJY1026 的 Cloudflare Worker → `repository_dispatch` → GJY1026 仓库的
`tg-ingest` GitHub Actions 下载校验并更新其 `index.json` → 本仓库
`sync-upstream` 工作流每 30 分钟运行 `scripts/sync-upstream.py` 拉取最新。

除 Aloha 自有的 Aloha音源与 YouTube 外，其余插件都从 GJY1026 同步：
比对版本与 sha256，有新版才下载，校验 sha256 与大小通过后更新
`.codaplugin` 包与 `coda-index.json` 并提交；上游没变不产生提交。
也可以在 Actions 页手动运行 “sync-upstream” 立即同步。
本仓库不需要 Telegram 密钥：机器人与 Worker 在 GJY1026 侧，
fork 带来的 `tg-ingest` 工作流已禁用，避免无密钥空跑。

镜像插件的 id、作者与许可说明原样保留（部分带 AGPL-3.0 出处，见各插件说明），
已装用户的登录态与数据不受影响。

## 说明

- 下载地址带 `?v=<版本号>` 防缓存旧包。
- Aloha音源只做播放解析，内容目录在 Aloha 宿主本身；安装后在
  「来源与账号」音乐类的推荐音源里对应。
- 各平台账号登录、会员权限由插件与平台本身决定，本仓库只做分发与同步。
