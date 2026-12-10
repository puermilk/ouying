# 偶影 · M0 可点击原型

> 玩偶影视库的飞牛 fnOS 原生应用原型。范围按已确认的四点收口：
> **只做发现 + 转存**、Python 标准库单载荷双包、名字 `偶影 / ouying`、端口 `22669`、**不做 TV**。

这是 **M0 设计原型**。单独用 `python3 -m http.server` 打开时，会使用本地 54 条演示数据；
由偶影后端（`src/ouying`）提供服务时，会自动请求 `/api/home` 切到真站数据；片库、搜索、详情各自按页请求，不做启动预加载。登录夸克后，转存是真实写入。

---

## 运行

```bash
cd prototype
python3 -m http.server 8901
# 打开 http://127.0.0.1:8901
```

必须用 HTTP 打开（ES modules 不能走 `file://`）。

---

## 截图

| 桌面 · 发现 | 桌面 · 详情 |
|---|---|
| ![桌面发现](screenshots/desktop-home.png) | ![桌面详情](screenshots/desktop-detail.png) |

| 桌面 · 片库 | 桌面 · 任务 |
|---|---|
| ![桌面片库](screenshots/desktop-browse.png) | ![桌面任务](screenshots/desktop-tasks.png) |

| 手机 · 发现 | 手机 · 详情 |
|---|---|
| ![手机发现](screenshots/mobile-home.png) | ![手机详情](screenshots/mobile-detail.png) |

| 平板 · 发现 | 浅色主题 |
|---|---|
| ![平板发现](screenshots/tablet-home.png) | ![浅色主题](screenshots/desktop-home-light.png) |

---

## 可以试的 12 件事

1. **卡片按压**：按住任意海报，卡片立刻缩到 `0.97`，松手回弹。
2. **共享元素**：点海报，海报会从卡片位置「飞」到详情页（View Transition，不支持时自动降级）。
3. **详情 sheet**：手机端点开详情，拖顶部把手上下拖；拖过 28% 或快速下甩会关闭，小拖会弹回。
4. **搜索**：`⌘K` / `Ctrl+K` / `/` 打开；↑↓ 选择，Enter 打开，Esc 关闭。
5. **筛选**：片库页切分类、剧情、年份、字母、排序；手机上筛选条横向滚动。
6. **登录 / 转存**：设置页「登录夸克」默认扫码（也可切 Cookie）；详情页点「转存」后真实入队，任务页看进度、失败原因、重试。
7. **任务**：任务页可切「全部 / 进行中 / 成功 / 失败」，失败可重试，成功后「打开」。
8. **主题**：设置页或左下角按钮切深色 / 浅色；会记在 localStorage。
9. **减弱动效**：设置页打开；动画改为交叉淡入，刷新后仍生效。
10. **键盘**：Tab 走遍所有控件；详情页有 focus trap；Esc 关闭浮层。
11. **图片失败**：断网或图片 404 时海报显示首字占位，不塌布局。
12. **响应式**：1440 / 820 / 390 / 320 宽都没有横向滚动。

---

## 设计落点

- **字体**：系统字体优先；大字号负字距（`-0.025em`），正文 0，小字正字距。
- **材质**：sidebar / topbar / tabbar / palette 用 `backdrop-filter: blur(24–30px) saturate(180%)`，内容从下面滚过，边缘用渐隐而不是硬分割线。
- **动效**：默认弹簧 damping `1.0` / response `~0.35s`；sheet 用 `0.8 / 0.3`；按下在 `pointerdown` 立即反馈；拖拽 1:1 跟手，松手做速度交接 + 动量投影（`v/1000·d/(1−d)`），可中断。
- **边界**：sheet 上沿橡皮筋阻尼，不硬停。
- **无障碍**：`prefers-reduced-motion` / `prefers-reduced-transparency` / `prefers-contrast` 都有对应处理；focus-visible 2px 琥珀环；`aria-live` Toast。
- **性能**：无框架；海报 `loading="lazy"` + `content-visibility` 思路；blur 只给固定 chrome；动画只动 `transform / opacity / scale / translate`。

---

## 文件

```
prototype/
├── index.html            壳：sidebar / topbar / tabbar
├── css/
│   ├── tokens.css        颜色、字号、字距、圆角、动效 token
│   └── app.css           布局、组件、响应式、无障碍
├── js/
│   ├── data.js           54 部影片 + 分类 / 筛选 / 本地演示任务
│   └── app.js            渲染、搜索、详情、sheet 拖拽、转存 API
├── img/                  从公开页面下载的 54 张海报（仅原型演示）
└── screenshots/          桌面 / 手机 / 平板 / 浅色
```

---

## 数据说明

- 本地回退数据是 54 部影片，来自 wogg.net 首页与片库公开页面，海报已本地化；由后端服务时用真站数据。
- 真实的夸克链接只有「笼中雀先下手为强」一条（`pan.quark.cn/s/6b8a66692937`）；其余夸克 / 阿里 / 百度链接是按 id 生成的演示链接，界面上标了「演示」。
- 评分、集数、更新时间是按 id 生成的演示字段；标题、年份、分类、地区、海报来自原站。
- 本原型不含任何影视内容，也不内置任何片源与账号。

---

## 实现状态（1.0.0）

- FPK 骨架：manifest / cmd / config / app.tgz，x86 / arm 两份。
- 纯 Python 标准库后端：`ThreadingHTTPServer` + `sqlite3` + `html.parser` + `urllib`。
- 真站解析：首页 / 片库 / 搜索 / 详情，镜像回退，SQLite 缓存。
- 转存闭环：夸克 Cookie 0600、去重、任务队列、失败重试、回读校验。
- 45 个单测 + mock 夸克全链路。

设计规划全文见 [`../PLAN.md`](../PLAN.md)。
