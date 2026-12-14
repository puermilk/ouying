# 玩偶影视 · 飞牛原生应用（x86 / ARM）设计与实施规划

> 版本 v1.0.10 · 2026-12-07 · 状态：**已完成并交付**（M0–M4）
> 工作目录：项目根目录（包名/显示名：`ouying` / 偶影）

---

## 0. 一句话

把 wogg.net 的「分类浏览 → 筛选 → 搜索 → 详情 → 网盘转存」做成一个飞牛 fnOS 原生应用：
**纯 Python 标准库后端 + 一套 Apple 风格的 Web UI**，打成 `x86` / `arm` 两个 FPK，不依赖 Docker。

---

## 1. 现场结论（实际看到的东西）

### 1.1 站点结构

- 苹果 CMS（MacCMS）10 + `DYXS2` 模板；`/api.php/provide/vod/` 返回 `closed`，**没有开放 API，只能解析 HTML**。
- 主站有 Cloudflare 质询，服务器直连可能 403；镜像 `woggpan.888484.xyz` 可直连（现有 `wogg-quark` 已验证）。
- **首页**：8 张 banner + 9 个模块（最新影片 + 电影 / 剧集 / 臻彩视界 / 短漫剧 / 动漫 / 综艺 / 纪录片 / 音乐），模块内 tab 切换。
- **片库页**（本次样本「短漫剧」）：
  - 8 个片库入口；
  - 4 组筛选：剧情 16 项 / 年份 2021–2026 / 字母 A–Z + 0–9 / 排序（时间、人气、评分）；
  - 单页 255 张卡片，分页共 308 页。
- **详情页**：海报、导演 / 主演 / 年代 / 备注 / 剧情、**云盘列表**（样本为夸克 `pan.quark.cn/s/...`）、相关影片、域名列表；**没有播放地址**。
- **搜索**：表单提交到 `/vodsearch/...`。
- 结论：这是「网盘资源导航站」。应用的核心动作不是播放，而是 **找到资源 → 转存到自己的网盘**。

### 1.2 现有代码可复用的部分

| 路径 | 内容 | 复用方式 |
|---|---|---|
| `wogg-quark`（前代项目） | Docker Compose 版；纯 Python 标准库；`app/wogg.py` 解析、`app/quark.py` 调转存、`app/static/*` 前端 | 直接抽成 FPK 的 `app/` |
| `xieyin-fpk`（同类应用） | 已验证的双架构 FPK 范式：一次产出 `-x86.fpk` 与 `-arm.fpk`，两份 `app.tgz` 完全相同，只改 manifest 的 `platform` 行 | 打包脚本照搬 |
| `apple-design` skill | WWDC 流体界面 / 材质 / 字体 / 无障碍 | 设计系统直接落地 |
| `ub-mode` skill | 先能用、再做好、留日志 | 里程碑与验收 |

> 关键事实：fnOS manifest 的 `platform` 只认 `x86` / `arm` / `all`；ARM 版 fnOS 已公测。
> 纯 Python 载荷可以做到「一份载荷、两份 manifest」，这正是撷引已经在用的做法。

---

## 2. 产品定义

### 2.1 定位

- 名字（暂定）：**偶影 / ouying**（备选：玩偶影视、偶看）
- 一句话：**在 NAS 上浏览玩偶的影视库，一键把夸克资源转存到自己的网盘目录。**
- 用户：已有夸克账号、在 fnOS 上想要「搜片 → 转存」一条龙的人。
- 平台：fnOS x86_64 + ARM64；桌面 Web、手机 Web；**TV 本期不做**。

### 2.2 做 / 不做

**做**
- 首页发现、分类浏览、多维筛选、搜索
- 详情（元信息 + 云盘链接 + 相关）
- 夸克一键转存、目标目录、任务队列、结果校验、历史
- 本地缓存、镜像切换、断网可看已缓存
- Apple 风格的动效 / 材质 / 手势 / 键盘 / 无障碍

**不做（本期）**
- 不做在线播放、不做转码、不碰 DRM
- 不内置任何片源 / 账号 / Cookie
- 不做本地媒体库刮削（那是撷引的活）
- 不做多用户体系（先单管理员，预留字段）

### 2.3 核心流程

```
发现 ─┐
搜索 ─┼─▶ 详情 ─▶ 选夸克链接 ─▶ 选目录 ─▶ 转存 ─▶ 校验 ─▶ 历史
片库 ─┘
（TV 本期不做）
```

---

## 3. 信息架构

| 路由 | 页面 | 关键内容 | 主操作 |
|---|---|---|---|
| `/` | 发现 | hero 轮播、最近转存、8 条横向 rail | 打开详情 |
| `/browse/:cat` | 片库 | 分类 tab、筛选条、海报网格、分页 | 打开详情 |
| `/search?q=` | 搜索 | 即时结果、最近搜索、筛选 | 打开详情 |
| `/title/:id` | 详情 | hero 背景、海报、元信息、云盘列表、相关 | 转存 / 复制 / 打开原页 |
| `/tasks` | 任务 | 进行中 / 成功 / 失败、日志、重试 | 重试 / 打开夸克 |
| `/settings` | 设置 | 源站（只读、完整分类地址）、夸克登录、保存目录、外观、缓存、关于 | 保存 / 登录 |
| 全局 | 命令面板 | `⌘K` 搜索、跳转、最近 | 搜索 |

### 3.1 响应式导航模型

- **桌面**：左侧 240px 半透明 sidebar + 主内容 + 可选右侧 inspector（详情/任务）。
- **平板**：sidebar 折叠为 overlay。
- **手机**：底部 tab（发现 / 片库 / 搜索 / 任务 / 设置）+ 详情 sheet。
- **TV（本期不做）**：只预留 10-foot 字号与焦点模型，M0/M1 不实现。

### 3.2 线框（低 fidelity）

```
桌面
┌──────────┬──────────────────────────────────────────────┐
│ 偶影      │  ⌘K 搜索                    转存中 2  ⚙  │
│          ├──────────────────────────────────────────────┤
│ 发现      │  ┌──── hero ────────────────────────────────┐ │
│ 片库      │  │  背景剧照 + 标题 + 一句话 + [查看]        │ │
│ 搜索      │  └──────────────────────────────────────────┘ │
│ 任务      │  最近转存   [卡][卡][卡][卡]                  │
│ 设置      │  玩偶电影   [卡][卡][卡][卡][卡][卡] →        │
│          │  玩偶剧集   [卡][卡][卡][卡][卡][卡] →        │
└──────────┴──────────────────────────────────────────────┘

手机
┌────────────────────┐
│ 偶影        ⌘K  ⚙  │
│ [hero]             │
│ 最近转存           │
│ [卡][卡]           │
│ 玩偶电影  →        │
│ [卡][卡][卡]       │
│                    │
│ 发现 片库 搜索 任务 │
└────────────────────┘
```

---

## 4. Apple Design 设计系统

### 4.1 基础 tokens

```css
:root {
  /* 字体：优先系统字体，自带光学尺寸与字距表 */
  --font-ui: -apple-system, BlinkMacSystemFont, "SF Pro SC", "PingFang SC",
             "Helvetica Neue", "Microsoft YaHei", system-ui, sans-serif;

  /* 字号 / 字重 / 字距 / 行高 —— 字距随字号变化，不写死一个值 */
  --text-display: 34px;  --tracking-display: -0.02em; --leading-display: 1.08;
  --text-title:   28px;  --tracking-title:   -0.015em;--leading-title:   1.15;
  --text-headline:22px;  --tracking-headline:-0.01em; --leading-headline:1.25;
  --text-body:    17px;  --tracking-body:     0;      --leading-body:    1.5;
  --text-callout: 15px;  --tracking-callout:  0.005em;--leading-callout: 1.45;
  --text-caption: 13px;  --tracking-caption:  0.01em; --leading-caption: 1.4;
  --text-micro:   11px;  --tracking-micro:    0.02em; --leading-micro:   1.35;

  /* 间距：4pt 基准 */
  --s1: 4px; --s2: 8px; --s3: 12px; --s4: 16px;
  --s5: 24px; --s6: 32px; --s7: 48px;

  /* 圆角 */
  --r-poster: 10px; --r-card: 14px; --r-control: 10px;
  --r-sheet: 20px;  --r-hero: 28px;

  /* 颜色：中性石墨 + 单一强调色「琥珀」 */
  --accent: #e8a33d;
  --accent-press: #d8922c;
  --success: #30a46c;
  --warning: #e5a50a;
  --danger:  #e5484d;
  --info:    #3b82f6;

  --bg: #0e0e10;          /* 暗色默认 */
  --bg-elev: #17171a;
  --text: rgba(255,255,255,.92);
  --text-2: rgba(255,255,255,.62);
  --text-3: rgba(255,255,255,.38);
  --hairline: rgba(255,255,255,.10);

  /* 材质 */
  --material-chrome: rgba(22,22,24,.72);
  --material-sheet:  rgba(28,28,31,.86);
  --blur-chrome: blur(24px) saturate(180%);

  /* 弹簧：Apple 的 damping / response，不是 duration */
  --spring-default: damping 1.0, response .35s;  /* 无过冲 */
  --spring-sheet:   damping .8,  response .30s;  /* 仅手势带速度时 */
}
```

- 亮色主题用同一组语义 token 反向映射；不在组件里写死颜色。
- 对比度正文 ≥ 4.5:1；大字号 ≥ 3:1。
- 阴影分三层：卡片 hover、浮层、sheet；带环境色，不用纯黑。

### 4.2 材质与层级

- sidebar / toolbar 用半透明材质：`backdrop-filter: var(--blur-chrome)` + 1px 顶部高光内边。
- 内容从材质下滚过；滚动边缘用渐隐 mask，**不用 1px 分割线**。
- 不在浅色材质上再叠浅色材质；大面板 blur 更强、阴影更深。
- `prefers-reduced-transparency: reduce` → 实色 + 去 blur。
- 浮层「materialize」：blur 半径与 scale 一起入场，不是单纯 opacity 淡入。

### 4.3 动效（照 apple-design 的硬指标）

| 场景 | 做法 |
|---|---|
| 默认 UI 弹簧 | damping 1.0 / response 0.3–0.4，无过冲 |
| sheet | damping 0.8 / response 0.3；只有手势带速度时才允许轻微回弹 |
| 按下反馈 | `pointerdown` 立刻 `scale(.97)`，100ms ease-out；不等 click |
| 拖拽 | Pointer Events + `setPointerCapture`，尊重抓取偏移，1:1 跟手 |
| 松手 | 速度交接 + 动量投影 `current + (v/1000)·d/(1−d)`，`d≈0.998`，再吸附最近点 |
| 中断 | 从当前屏幕值重新起弹，不锁输入，不回跳 |
| 2D 运动 | X / Y 独立弹簧 |
| 边界 | rubber-band 渐进阻尼，不硬停 |
| 页面转场 | 海报 → 详情 hero 共享元素（FLIP），进出同一路径 |
| 详情 sheet | 下拖关闭 / 上拖全屏；ESC、返回键同一路径 |
| 减弱动效 | `prefers-reduced-motion` → 200ms 交叉淡入，去掉位移与回弹 |

### 4.4 关键组件

- **海报卡**：2:3；hover 抬 2px + 阴影；press `scale(.97)`；骨架屏；懒加载 + 主色占位；失败占位图。
- **筛选条**：横向滚动 chip，选中态强调色实底；边缘渐隐；键盘左右可切换。
- **搜索**：`⌘K` 或 `/` 聚焦；按下立即反馈，输入 150ms 防抖；↑↓ 选择，Enter 打开，Esc 关闭；空态给最近搜索与热门分类。
- **详情**：hero 背景 30% 暗角 + 海报浮层；主按钮「转存到夸克」；次按钮「复制链接」「打开原页」。
- **云盘列表**：按网盘分组，夸克置顶；每条显示文件名 / 链接 / 状态；转存按钮带进度与结果。
- **任务**：行内进度、日志折叠、失败重试、成功「在夸克打开」。
- **Toast**：2.5s，删除类可撤销；错误给出下一步，不只报错。
- **空态 / 错误态**：一句说明 + 一个明确动作，不卖萌。

### 4.5 无障碍（TV 延后）

- `focus-visible` 2px 强调色环 + 2px offset；所有交互可键盘完成。
- `aria-live` 播报转存状态；图标按钮必须有 `aria-label`。
- 200% 缩放不破版；`prefers-contrast: more` 加实色边框。
- TV 本期不做；布局与焦点模型预留，后续补 10-foot 字号与遥控器空间导航。

### 4.6 性能预算

- 首屏（局域网）< 1s；JS（gzip）< 60KB；CSS < 30KB；**不用框架**。
- 海报 lazy + `content-visibility: auto`；列表 > 120 张时虚拟化。
- 动画只动 `transform` / `opacity`；blur 只给固定 chrome，不给每张卡加。
- 详情 hover 120ms 预取；图片按屏宽取合适尺寸。

### 4.7 Apple 八原则 → 本应用落点

| 原则 | 落点 |
|---|---|
| Purpose | 只做「发现 + 转存」，砍掉播放 / 刮削 / 多用户 |
| Agency | 转存前可改目录；删除可撤销；失败可重试；不强制单一路径 |
| Responsibility | 不存内容 / 账号；Cookie 只在本机 0600；免责声明三处 |
| Familiarity | 侧边栏、搜索、海报网格符合影视站直觉；关闭永远在同一位置 |
| Flexibility | 桌面 / 手机 / 键盘 / reduced-* 全覆盖；TV 延后 |
| Simplicity | 一屏一个主动作；高级项收进设置二级 |
| Craft | 8pt、字距、弹簧、帧级检查；不出现随机间距 |
| Delight | 转存成功轻反馈 + 进度，不撒花 |

---

## 5. 技术架构

### 5.1 选型

| 项 | 选择 | 理由 |
|---|---|---|
| 后端 | Python 3 标准库（`http.server` + `ThreadingHTTPServer` + `sqlite3` + `html.parser` + `urllib`） | 无第三方依赖；x86/ARM 同一份载荷；现有 `wogg-quark` 已是纯 stdlib |
| 前端 | 原生 HTML / CSS / JS（ES modules），无框架 | 体积小、启动快、可控动效 |
| 数据 | SQLite（WAL）+ JSON 配置 | 标准库自带；缓存 / 任务 / 历史 |
| 打包 | FPK，两份 manifest（x86 / arm），`app.tgz` 相同 | 沿用撷引已验证的双架构范式 |
| 不选 | Go / Node / Electron | 会引入双架构二进制或重运行时，违背「一份载荷、两架构」 |

> 备选：若将来索引量或并发上来，再把热点换 Go 单二进制，按架构出两份包；接口不变。

### 5.2 进程与目录

```
/usr/local/ouying/            运行目录
  app/
    server.py                 HTTP + 路由
    source/                   抓取 / 解析 / 镜像
    quark/                    登录 / 转存 / 校验
    store/                    SQLite / 缓存
    jobs/                     任务状态机
    static/                   tokens.css / app.js / 组件
  data/
    config.json               0600
    cache.db                  SQLite WAL
    cookies.json              0600，仅本机
    logs/                     按天轮转，保留 7 天
```

- systemd 单元 `ouying.service`；`cmd/main` 提供 start / stop / status + health 探测。
- 端口默认 **22669**（避开撷引的 22668）；manifest 写 `service_port` + `checkport = true`。
- 单进程多线程；转存后台线程池默认 2 并发；SIGTERM 优雅退出。
- 日志敏感字段脱敏；错误页不吐堆栈。

### 5.3 模块边界

| 模块 | 职责 | 纯函数 / 边界 |
|---|---|---|
| `http/` | 路由、静态、JSON、CSRF、限流、错误页 | 入口校验 |
| `source/` | 镜像健康、抓取、CF 识别、HTML 解析、字段归一 | 解析器纯函数，输入 HTML 输出 dataclass |
| `store/` | schema、TTL 缓存、FTS5 可选 | 只认已校验数据 |
| `quark/` | Cookie、分享解析、转存、目录校验、错误映射 | 外部数据只在入口 parse 一次 |
| `jobs/` | 状态机 queued → running → success / failed / canceled | 幂等键 `share_id + savepath` |
| `ui/` | tokens、组件、页面 | 无业务逻辑 |

### 5.4 源适配（最大风险点）

- 解析器只依赖稳定语义锚点（`module-item`、`video-info-item`、`download-list`），不绑模板全名。
- 每个字段一个 fallback；解析失败返回**部分结果 + 明确错误**，不整页 500。
- 镜像竞速：并发探测，首个成功即用；失败域名冷却，定期复活。
- Cloudflare：识别 403 / `cf-` 挑战页 → 换镜像；可选调用用户自建的 Byparr / FlareSolverr（不内置、不默认）。
- 缓存 TTL：首页 5min、片库 10min、详情 30min、搜索 2min；支持 ETag / If-Modified-Since。
- 抓取串行化到源站 + 单 IP 限流，避免被封。
- **测试**：把今天抓到的首页 / 片库 / 详情存成 fixture，解析器单测必须离线全绿。

### 5.5 夸克转存（无 Docker 方案）

| 方案 | 说明 | 取舍 |
|---|---|---|
| A（推荐） | 把 `quark-auto-save` 的转存逻辑移植成纯 stdlib 客户端：分享 token → stoken → save → list 校验 | 自包含、体积小；需确认许可证并致谢 |
| B | 内置 `quark-auto-save` 源码 + 依赖，作为子进程 | 体积大、升级耦合 |
| C | 连接用户已有的 `quark-auto-save` 实例 | 保留兼容，不作为默认 |

- Cookie 本地 0600；不写进安装包；不共享。
- 幂等：同一 `share_id + savepath` 只成功一次；失败可重试。
- 转存后回读目标目录校验；失败给出可执行下一步。
- 错误码：链接失效 / 空间不足 / 未登录 / 风控 / 网络。
- 移植前确认许可证，写入 `THIRD_PARTY_NOTICES.md`。

### 5.6 API 草案

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/home` | 首页聚合 |
| GET | `/api/browse?cat=&genre=&year=&letter=&sort=&page=` | 片库 |
| GET | `/api/search?q=` | 搜索 |
| GET | `/api/title/:id` | 详情 |
| POST | `/api/save` | `{share_url, savepath}` → `task_id` |
| GET | `/api/tasks` | 任务列表 |
| GET | `/api/tasks/:id` | 详情 / 日志 |
| POST | `/api/tasks/:id/retry` | 重试 |
| GET / POST | `/api/settings` | 读写配置（CSRF） |
| GET | `/api/health` | 健康检查 |

### 5.7 安全

- 写操作默认仅局域网；CSRF token + `SameSite=Lax`。
- 源地址白名单（只允许配置里的镜像），防 SSRF。
- 不执行 shell；目录参数只允许 `/` 开头的夸克目录，拒绝 `..`。
- Cookie / 配置 0600；日志脱敏。
- 可选访问口令，供反代 / 公网场景。
- 免责声明：安装向导勾选 + 设置页常驻 + manifest `desc`。

### 5.8 fnOS 集成

- FPK 结构：`manifest` / `cmd` / `config` / `wizard` / `ICON*.PNG` / `app.tgz`。
- `install_init` 检查 `python3`、建数据目录、装 systemd 单元；`upgrade` 保留 `data/`；`uninstall` 默认保留数据。
- 桌面图标指向 `http://127.0.0.1:22669/`（`desktop_uidir = ui`）。
- `os_min_version` 取 ARM 公测的保守版本。
- 不依赖 `trim.media`，是独立应用。

---

## 6. x86 + ARM 交付方案

### 6.1 结论

- 载荷是纯 Python 标准库 + 静态资源 → **同一份 `app.tgz`**，只改 manifest 的 `platform`。
- 产出：`ouying-<ver>-x86.fpk`、`ouying-<ver>-arm.fpk`，各自 `.sha256`。
- **不用 `platform = all`**：应用中心会把「支持本机」展示给所有人；ARM 未真机验证时是全局风险。双包让 ARM 用户显式选择，出问题只影响主动选择的人。
- 若将来引入原生二进制（Go / ffmpeg）：按 arch 分目录 `bin/x86_64`、`bin/aarch64`，两份包内容不同；构建时硬门禁禁止错 arch。

### 6.2 构建流水线

- 复用 `xieyin/tools/build_fpk.py`：
  - `python3 tools/build_fpk.py <ver>` → 同时出 x86 + arm；
  - manifest 只改 `version` / `platform` / `checksum`（checksum = `app.tgz` 的 md5）。
- 硬门禁：
  - 包内不得出现 `.so` / `.node` / 可执行二进制；
  - 不得出现 Cookie / `*_state.json`；
  - 不得有 `__pycache__` / `*.pyc`。
- 校验：解包比对 `app.tgz` md5；`sha256sum` 上传 Release。
- CI：GitHub Actions 构建两份；QEMU aarch64 跑解析器与接口冒烟；Release 附 fpk + sha256 + 更新说明。

### 6.3 真机验证清单

- x86 fnOS：安装 / 升级 / 卸载、桌面图标、端口、重启自启、转存闭环。
- ARM fnOS：同上 + 图片解码、字体、内存占用、安装进度。
- 浏览器：Chrome / Safari / Edge、fnOS 内置、手机。
- 异常：断网、源站 403、镜像切换、Cookie 失效、空间不足。

---

## 7. 里程碑（ub-mode：先能用，再做好）

### M0 · 设计原型（1–2 天）✅

- 交付：可点击 HTML 原型（桌面 / 手机 / 平板三断点）、`tokens.css`、关键交互 demo（sheet 拖拽、卡片按压、搜索）。→ [`prototype/`](prototype/)
- 验收：真实数据 54 条；320 / 390 / 820 / 1440 宽无横向滚动；reduced-motion 可用；键盘全流程可走。
- 测试：Playwright 冒烟（按压反馈、搜索、详情、转存、任务重试、主题/减弱动效持久化、sheet 小拖回弹）全通过，控制台 0 报错。

### M1 · 能用（3–5 天）— First make it work ✅

- 交付：FPK 可装（应用中心「偶影」1.0.10）；首页 / 片库 / 搜索 / 详情接真站；片库 `308` 页分页与筛选；镜像回退；SQLite 缓存；图片代理；日志 / 健康。
- 验收：真站首页 128 条聚合；片库单页 70 部、`308` 页；搜索 25 条命中；详情取到真实夸克链接；27 个单测全绿；Playwright 冒烟无 JS 报错（仅 1 张源站失效图走首字占位）。
- 测试：解析器 fixture、App 代理/设置、SQLite 缓存、打包脚本。
- M1 遗留已在 M2 完成：真实夸克转存、任务队列、CSRF、设置写接口保护。

### M2 · 转存闭环（3–5 天）✅

- 交付：夸克**扫码登录**（CAS token → 轮询 → service_ticket → 5 步换 Cookie）+ Cookie 登录兜底；兼容 `code:"OK"` 成功响应；Cookie 0600 本机保存、前端不回显；真实转存；目标目录自动创建；同名去重；SQLite 任务队列；进度 / 失败原因 / 重试 / 回读校验；CSRF 写保护。
- 验收：mock 夸克全链路跑通（登录 → 建目录 → 去重 → 提交 → 等待 → 回读 → 成功）；失败「分享已失效」可见并可重试；同一链接重复提交不重复。
- 测试：Quark 客户端 7 个用例、任务队列/worker 6 个用例、缓存/设置/App 用例。

### M3 · Apple 化（3–4 天）✅

- 交付：材质 / 弹簧 / 手势 / 共享元素 / 键盘 / 无障碍 / 深浅色 / 手机 sheet / 减弱动效。
- 验收：桌面 / 手机 / 平板无横向滚动；Playwright 冒烟无 JS 报错；`prefers-reduced-*` 生效。

### M4 · 双架构发布（1–2 天）✅

- 交付：`ouying-1.0.10-x86.fpk`、`ouying-1.0.10-arm.fpk`、`SHA256SUMS.txt`、README、免责声明。
- 验收：两包共用同一份 `app.tgz`，只有 manifest `platform` 不同；x86 真机安装运行；sha256 校验；升级保留 data。
- 测试：51 个单测全绿；打包硬门禁无二进制 / Cookie / 缓存。

> 总计约 11–18 个工作日（不含真机等待与源站改版热修）。

---

## 8. 风险与对策

| 风险 | 影响 | 对策 |
|---|---|---|
| Cloudflare 403 / 域名更换 | 应用不可用 | 镜像池 + 健康缓存 + 可选外部 solver；解析器可热修 |
| 站点改版 | 解析失败 | 语义锚点 + fixture + 部分降级；保留 1 小时热修流程 |
| 夸克风控 / Cookie 过期 | 转存失败 | 明确状态 + 重登；不做自动绕过；失败不静默 |
| ARM 无真机 | 装完不可用 | 双包 + QEMU 冒烟 + 标注社区自测；不宣称 all |
| 低端设备 blur 卡顿 | 掉帧 | blur 只给 chrome；reduced-transparency；性能预算 |
| 法律与合规 | 下架 / 纠纷 | 不含内容 / 账号；用户自担；免责声明三处 |
| 数据丢失 | 配置 / 历史没了 | SQLite WAL + 每日备份 config；升级不动 data |

---

## 9. 已确认

1. **范围**：只做「发现 + 转存」，不做本地媒体库。
2. **技术**：Python 标准库单载荷，出 `x86` / `arm` 两个 FPK。
3. **名字 / 端口**：`偶影 / ouying`，`22669`。
4. **TV**：本期不做。
5. **源站**：内置地址，分类完整到 `/vodtype/{id}.html`；应用里不单独设置网站地址。
6. **加载**：按页请求，不做启动预加载；首页只取 `/api/home`，片库/搜索/详情各自按需取。

---

## 10. 动作记录（ub-mode）

| 动作 | 原因 |
|---|---|
| 抓取并解析 wogg 首页 / 片库 / 详情 | 确认真实布局、分页、筛选、云盘列表、无 API |
| 读取 `apple-design` skill | 落地流体动效 / 材质 / 字体 / 无障碍 |
| 读取 `ub-mode` skill | 按「先能用、再做好」排里程碑 |
| 检查 `wogg-quark`（前代项目） | 复用纯 stdlib 解析与转存逻辑 |
| 检查 `xieyin-fpk`（同类应用） | 复用已验证的 x86/arm 双包构建范式 |
| 查证 fnOS `platform` 取值与 ARM 现状 | 确认 x86 / arm / all 与 ARM 公测事实 |
