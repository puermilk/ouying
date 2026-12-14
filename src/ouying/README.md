# 偶影 FPK 源码树

`src/ouying/` 是可直接打包成 fnOS `.fpk` 的源码树；`src/ouying/app/` 下是 `app.tgz` 的内容。

> 布局说明：`app/` 顶层是供本地开发 / 测试直接运行的副本，`app/ouying/` 是打包进 `app.tgz` 的载荷目录，两者业务代码保持一致；`cmd/`、`config/` 是应用中心生命周期入口与配置。

```
src/ouying/
├── manifest                 fnOS 应用清单（version / platform 由打包脚本改写）
├── config/
│   ├── privilege            run-as root
│   └── resource             {}
├── cmd/                     应用中心生命周期入口
│   ├── _common              解析载荷目录
│   ├── main                 start / stop / status
│   ├── install_init         安装前检查 python3
│   ├── install_callback     落盘后启动
│   ├── upgrade_*            幂等升级
│   ├── uninstall_*          停服务、保留 data/
│   └── config_*             配置变更
├── ICON.PNG / ICON_256.PNG
└── app/
    ├── config/              app.tgz 内的 config
    ├── ui/
    │   ├── config           桌面图标 → http://127.0.0.1:22669/
    │   └── images/
    └── ouying/
        ├── server.py        HTTP + API + 静态 + 图片代理 + CSRF
        ├── source.py        wogg 解析与抓取
        ├── store.py         SQLite 缓存
        ├── quark.py         夸克客户端（账号/分享/目录/转存/回读）
        ├── tasks.py         任务队列 + 后台 worker
        ├── static/          UI
        ├── pkg_install.sh   铺到 /usr/local/ouying
        ├── pkg_uninstall.sh
        ├── setup_units.sh
        └── teardown_units.sh
```

## 运行路径

| 项 | 路径 |
|---|---|
| 运行目录 | `/usr/local/ouying` |
| 数据 | `/usr/local/ouying/data` |
| 设置 | `data/settings.json`（0600，含 Quark Cookie） |
| 缓存 | `data/cache.db` |
| 任务 | `data/tasks.db` |
| 图片 | `data/img/` |
| 服务 | `ouying.service` |
| 端口 | `22669` |

## 源站

源站地址内置在 `server.py` 的 `SOURCE_MIRRORS`，不提供设置项。分类定义在 `source.py`，每项都带完整地址：

```python
{"id": "movie", "name": "玩偶电影", "wogg": "1",
 "url": "https://www.wogg.net/vodtype/1.html"}
```

首页只请求 `/api/home`；片库、搜索、详情各自按页请求，不做启动预加载。

## 打包

```bash
python3 tools/build_fpk.py 1.0.10            # x86 + arm
python3 tools/build_fpk.py 1.0.10 --platform x86
```

- 纯 Python 标准库 + shell，无原生二进制 → 两个包共用同一份 `app.tgz`。
- 只改 manifest 的 `version` / `platform` / `checksum`（checksum = `app.tgz` md5）。
- 硬门禁：`.so` / `.node` / `__pycache__` / Cookie / `data/` / `screenshots` 直接拒绝。

## 安装 / 升级

```bash
appcenter-cli install-fpk dist/ouying-1.0.10-x86.fpk -v 1
appcenter-cli status ouying
```

> 同版本 FPK 在部分 fnOS 版本只会提示「已安装」、不执行 upgrade 回调；升级请把版本号 +1，或在应用中心「手动安装」界面升级。卸载再装会保留 `data/`。

## API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 健康检查 + 任务统计 |
| GET | `/api/home` | banner / 分类片单 / featured / 分类地址 / 夸克状态 |
| GET | `/api/browse?cat=short&page=1&genre=&year=&letter=&sort=` | 片库 |
| GET | `/api/search?q=` | 搜索 |
| GET | `/api/title/<id>` | 详情 + 云盘列表 + 相关 |
| GET | `/api/img?u=<url>` | 图片代理（白名单 + 磁盘缓存） |
| GET | `/api/quark` | 夸克登录状态 |
| GET | `/api/quark/dirs?fid=0` | 夸克目录列表 |
| POST | `/api/quark/login` | `{cookie}` 保存并验证 |
| POST | `/api/quark/qr/start` | 获取扫码 token + 二维码内容 |
| POST | `/api/quark/qr/poll` | `{token}` 轮询；确认后自动换 Cookie |
| POST | `/api/quark/check` | 检测 Cookie |
| POST | `/api/quark/logout` | 退出 |
| GET | `/api/tasks` | 任务列表 |
| POST | `/api/tasks` | `{share_url, save_path, title, poster}` 入队 |
| POST | `/api/tasks/<id>/retry` | 失败重试 |
| POST | `/api/tasks/<id>/cancel` | 取消排队 |
| POST | `/api/tasks/<id>/delete` | 删除一条已结束记录 |
| POST | `/api/tasks/clear` | 清空已完成/失败/已取消记录 |
| GET/POST | `/api/settings` | 读设置 / 改保存目录 |
| POST | `/api/cache/clear` | 清缓存 |

所有 POST 需要 `X-CSRF-Token`（页面加载时由服务端下发 `ouying_csrf` cookie）。

## 安全边界

- Quark Cookie 只写本机 `data/settings.json`（0600），API 永不回显。
- 图片代理限制域名白名单，防 SSRF。
- 写操作 CSRF 双提交校验。
- 默认面向局域网；公网访问前请加反向代理鉴权。
