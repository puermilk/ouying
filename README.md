# 偶影 · ouying

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![version](https://img.shields.io/badge/version-1.0.10-blue.svg)](dist/SHA256SUMS.txt)

飞牛 fnOS 原生应用：内置玩偶（wogg.net）的片库，在 NAS 上浏览、筛选、搜索，把夸克分享**真实转存**到自己的网盘目录。

- **形态**：原生 FPK，不依赖 Docker
- **架构**：x86 / arm 双包，同一份纯 Python 标准库载荷
- **范围**：发现 + 转存（不做本地媒体库、不做播放、不做 TV）
- **名字 / 端口**：偶影 / ouying · `22669`
- **版本**：`1.0.10`

## 安装与运行

从 [Releases](../../releases) 下载对应架构的 `.fpk`，在 fnOS 应用中心手动安装，或在应用中心导入。

| 项 | 值 |
|---|---|
| 本机访问 | http://127.0.0.1:22669/ |
| 局域网访问 | `http://<NAS 的 IP>:22669/` |
| 手机飞牛 App | 首页 →「全部应用」→「偶影」，直接在 App 内打开 |
| 运行目录 | `/usr/local/ouying` |
| 数据目录 | `/usr/local/ouying/data`（settings 权限 600） |
| 服务 | `systemctl status ouying` |
| 日志 | `journalctl -u ouying -f` |

```bash
appcenter-cli status ouying
appcenter-cli stop ouying
appcenter-cli uninstall ouying   # 保留 /usr/local/ouying/data
```

> `appcenter-cli start` 在部分 fnOS 版本会报 10500，但服务通常已经起来；以 `status` 为准。

## 手机飞牛 App 里打开（局域网 / 外网都可以）

1. 手机安装 **飞牛 App**，登录同一台 NAS（外网需要 NAS 已开启 FN Connect）。
2. 打开飞牛 App → 首页 →「全部应用」→ 找到 **偶影**。
3. 点击后直接在 App 内置的 WebUI 容器里打开，不会跳到外部浏览器。
4. 想放到首页常用位置：在「全部应用」里长按 / 编辑首页，把「偶影」添加到首页图标。

偶影注册了飞牛**统一网关**：入口是 `type=iframe` + `gatewayPrefix=/app/ouying`，App 实际打开的是系统域名下的 `https://<你的 fnID>.fnos.net:5667/app/ouying/`，由飞牛网关转发到应用自己的 Unix Socket（`/var/apps/ouying/target/app.sock`）。所以：

- **外网 / 手机流量**：走 FN Connect 的 443 / 5667，不用给 22669 做端口映射。
- **局域网**：同一入口也能用；另外仍可直接访问 `http://<NAS IP>:22669/`。
- 顶部使用飞牛默认导航栏（显示「偶影」和返回），不会挡住应用自己的按钮。

## 第一次用：登录夸克（推荐扫码）

1. 打开应用 → 侧边栏「夸克未登录」或 设置 →「登录夸克」。
2. 默认是「扫码登录」：用**夸克 App** 扫描弹窗里的二维码。
3. 手机确认后自动换取 Cookie，侧边栏变成「夸克 · 昵称」。

如果扫码不可用，再切到「Cookie 登录」：

1. 浏览器打开 https://pan.quark.cn/ 并登录。
2. F12 → Network（网络）→ 刷新 → 点任意请求 → 复制 Request Headers 里的 **完整 Cookie**。
3. 至少包含 `__uid`、`__pus`、`__puus` 三项，粘贴 →「保存并验证」。

> 只复制 `__puus` 或 Cookie 过期时，夸克会返回 `cipherText is invalid!`；应用会直接提示「Cookie 不完整或 __puus 已失效」。
> 1.0.10 起接入飞牛统一网关，手机在外网/流量下也能直接打开；1.0.8 起手机 App 内改用默认导航栏，避免浮层菜单遮住应用按钮；1.0.7 起应用入口使用飞牛 App 内置 WebUI 容器，`全部应用` 里点偶影可直接在 App 内打开；1.0.6 修复手机端任务页排版，`删除记录` 与每行 `删除` 在 390px 宽度下完整可见；1.0.5 起静态 JS/CSS 使用 `no-store`，避免浏览器缓存旧版界面。
> 1.0.3 修复了一个关键兼容问题：夸克成功响应是 `{"success":true,"code":"OK"}`，旧代码只认 `code=0`，所以有效 Cookie 也会被误判成「夸克请求失败」。
> Cookie 只写本机 `data/settings.json`（0600），**不会返回给前端**，也不会进安装包。

## 现在能做什么

- **发现**：真站 banner、本周精选、9 条首页片单。
- **片库**：真站分类、剧情 / 年份 / 字母 / 排序、`308` 页分页、每页 70 部。
- **搜索**：`⌘K` / `Ctrl+K` / `/`，真站搜索，键盘选择。
- **详情**：简介、分类、地区、备注、真实云盘列表（夸克优先）、相关影片。
- **转存**：一键提交，后台队列；自动建目录、同名去重、等待夸克任务、回读校验。
- **任务**：排队 / 转存中 / 成功 / 失败 / 取消；失败原因、重试、打开夸克；每条已结束记录可单独删除，右上角「删除记录」一键清空已完成/失败/已取消记录；手机端筛选条横向滚动、操作按钮完整可见；SQLite 持久化，重启恢复。
- **源站**：内置地址，分类完整到 `https://www.wogg.net/vodtype/{id}.html`；**应用里没有单独的网站地址设置**。
- **加载**：按页请求，不做启动预加载；首页只取 `/api/home`，片库/搜索/详情各取所需。
- **UI**：桌面三栏、手机底部 tab、详情 sheet、共享元素、深浅主题、减弱动效。
- **安全**：写操作 CSRF 校验；Quark Cookie 不回显；图片代理白名单。

> 转存真实写入你的夸克账号，取决于分享是否有效、账号空间与夸克风控。应用只做协议调用，不做绕过。

## 关于 wogg 网页白屏

wogg 的网页在白天会把 `body` 设为 `visibility:hidden`，等广告遮罩脚本执行后才显示；这个脚本在部分浏览器里不执行，所以直接打开是灰白页。偶影的后端直接解析 HTML，**不依赖这个前端脚本**，所以应用内不受影响。

## 产物

| 文件 | 说明 |
|---|---|
| [`dist/ouying-1.0.8-x86.fpk`](dist/ouying-1.0.8-x86.fpk) | x86_64 安装包 |
| [`dist/ouying-1.0.8-arm.fpk`](dist/ouying-1.0.8-arm.fpk) | ARM64 安装包 |
| [`dist/SHA256SUMS.txt`](dist/SHA256SUMS.txt) | 校验和 |

两个包共用同一份 `app.tgz`，只有 manifest 的 `platform` 行不同。

## 本地开发

```bash
cd src/ouying/app
python3 server.py --host 127.0.0.1 --port 22669 --data ./data
```

## 测试

```bash
python3 -m unittest discover -s tests -v
```

51 个测试：首页 / 片库 / 搜索 / 详情解析、分页与筛选、URL 与网盘识别、SQLite 缓存、Quark 客户端（mock 服务）、任务队列 / worker、App 代理 / 设置 / CSRF 相关、打包脚本。

## 重新打包

```bash
python3 tools/build_fpk.py 1.0.8
```

## 文件

| 路径 | 说明 |
|---|---|
| [`LICENSE`](LICENSE) | MIT 许可证 |
| [`PLAN.md`](PLAN.md) | 完整设计与实施规划 |
| [`ACKNOWLEDGMENTS.md`](ACKNOWLEDGMENTS.md) | 开源项目致谢（一个一个说清楚） |
| [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) | 第三方组件与许可证信息 |
| [`prototype/`](prototype/) | 可点击原型 / 同一套前端 |
| [`src/ouying/`](src/ouying/) | FPK 源码树 |
| [`tools/build_fpk.py`](tools/build_fpk.py) | 双架构打包脚本 |
| [`tests/`](tests/) | 解析 / Quark / 任务 / 缓存 / 打包测试 |

## 许可证与致谢

- 许可证：[MIT](LICENSE)
- 本项目依赖与参考了多位开源作者的成果，逐一致谢见 [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)：

- [davidshimjs/qrcodejs](https://github.com/davidshimjs/qrcodejs) — 本地生成扫码登录二维码（MIT）
- [Cp0204/quark-auto-save](https://github.com/Cp0204/quark-auto-save) — 夸克 PC 端转存接口链路参考
- [xuexcy/quark_auto_download](https://github.com/xuexcy/quark_auto_download) — 扫码登录 token / 轮询 / 换 Cookie 链路参考

第三方组件与许可证明细见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 说明

- 真实夸克转存链路按 `quark-auto-save` 的 PC 接口实现，并用本地 mock 服务跑通了「登录 → 建目录 → 去重 → 提交 → 等待 → 回读 → 重试」。扫码登录的取 token / 轮询已对真实夸克接口验证；扫码确认后的 `service_ticket → Cookie` 5 步也已按公开文档实现，需要你扫码完成最后一步验证。
- ARM 包已构建，未在 ARM 真机安装验证。
- 不含任何影视内容、片源或账号；请只访问你有权访问的内容。
