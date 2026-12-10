# 第三方组件

## qrcodejs

- 文件：`prototype/js/qrcode.min.js`、`src/ouying/app/static/js/qrcode.min.js`
- 作者：davidshimjs
- 项目：https://github.com/davidshimjs/qrcodejs
- 许可证：MIT

用于把夸克扫码登录的 URL 渲染成二维码。仅在前端本地生成，不上传任何数据。

## 夸克协议参考

- `quark-auto-save`（https://github.com/Cp0204/quark-auto-save）：PC 端分享 / 转存 / 目录接口的字段与调用顺序参考。
- `quark_auto_download` 的扫码登录说明（https://github.com/xuexcy/quark_auto_download）：扫码 token、轮询、`service_ticket` 换 Cookie 的 5 步链路参考。

本项目的实现是纯 Python 标准库重写，不包含上述项目的源码；仅调用公开 Web 接口。
