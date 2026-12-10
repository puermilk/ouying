# 致谢 · Acknowledgments

偶影是一个纯 Python 标准库重写的实现，但它站在这些开源项目的肩膀上。在此一一感谢：

---

## davidshimjs / qrcodejs

- 项目：https://github.com/davidshimjs/qrcodejs
- 许可证：MIT
- 使用位置：`prototype/js/qrcode.min.js`、`src/ouying/app/ouying/static/js/qrcode.min.js`

**感谢理由**：夸克登录默认走扫码。是 qrcodejs 让应用可以完全在浏览器本地把登录 URL 渲染成二维码——不需要任何外部二维码服务，不上传任何数据。这个约 20 KB 的小库解决了登录体验里最关键的一环。

---

## Cp0204 / quark-auto-save

- 项目：https://github.com/Cp0204/quark-auto-save
- 许可证：GPL-3.0（本项目未复制其源码，仅作接口参考）

**感谢理由**：偶影的核心能力「真实转存」——分享详情、目标目录、转存提交、任务等待、回读校验这一整条 PC 端夸克接口链路，字段与调用顺序都参考了 quark-auto-save 的成熟实践。没有它公开的接口知识，这条链路很难在短时间内跑通。偶影的实现是纯 Python 标准库独立重写，不包含该项目任何源码。

---

## xuexcy / quark_auto_download

- 项目：https://github.com/xuexcy/quark_auto_download

**感谢理由**：扫码登录的完整 5 步链路——取 token、轮询二维码状态、`service_ticket` 换取 Cookie——参考了该项目对夸克扫码流程的说明。这让偶影可以告别手工复制 Cookie，用手机扫一下就能登录。

---

## 其他

- **玩偶（wogg.net）**：偶影所浏览的片库来源。偶影只做页面的解析与展示，不存储、不分发任何内容。
- **飞牛 fnOS**：运行平台，以及应用中心 FPK 打包规范。

如果这些项目帮到了你，也请给它们一个 Star。
