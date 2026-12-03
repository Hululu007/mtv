# Marco Movie Apple TV 0.2.0

2026 年 12 月 3 日，构建号 6。支持 tvOS 16.0 及以上版本。

## 本次更新

- 发现首页使用延伸到导航背后的全宽剧照和透明影片艺术字。用遥控器左右切换推荐，向下进入「继续观看」。没有可用艺术字时显示当前影片的片名。
- 选集播放后切换线路，会接着同一集和原进度播放；退出先回到原集，再回到首页原卡片。连续按确认只打开一次。
- 搜索覆盖全部已启用的可搜索站点。需要 Android 运行环境的片源可配对自己的 Android 蜘蛛网关，在电视上搜索、选集和播放。
- 同源登录海报可携带认证。图片请求首次访问外站或跳转到外站时会移除片源凭据。海报墙、首页和相邻影片预加载在接收过程中执行 40 MiB 上限；快速换片时丢弃迟到的旧图。

## 安装与验证

从本版附件下载 `MarcoMovie-0.2.0-tvos-appletv-unsigned.ipa` 和对应的 `.sha256` 核对下载内容。`MarcoMovie-0.2.0-appletv-unsigned.ipa` 是内容相同的兼容文件名。此包使用临时签名，支持自签后安装；覆盖安装时沿用现有应用的 Bundle ID 和签名身份。

冷启动、遥控器换片、选集、换线、播放定位和续播的验证范围为 Apple TV 模拟器。Android 原生样本在 x86_64 Android 模拟器执行 JNI，再由 tvOS 模拟器回放网关记录并解码第 5 集。实体 Siri Remote 拖动，以及同一局域网内由 ARM Android 宿主向实体 Apple TV 播放，仍待真机复验。

## 构建与校验

应用提交 `c6e3ba0387a68f7415be019d0f047766c283b2c6`。[源码树](https://github.com/Pilipala9919/MarcoMovie/tree/c6e3ba0387a68f7415be019d0f047766c283b2c6)

- [官方多平台 Apple TV 构建](https://github.com/Pilipala9919/MarcoMovie/actions/runs/47017492286)
- [Apple TV 专用构建与模拟器验证](https://github.com/Pilipala9919/MarcoMovie/actions/runs/47017469638)
- [Android JNI 与 Apple TV 回放验证](https://github.com/Pilipala9919/MarcoMovie/actions/runs/47017469787)

| 附件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `MarcoMovie-0.2.0-tvos-appletv-unsigned.ipa` | 4878421 | `82f8d74a90c95f803553644f432b026f50e606d1818a7d3d4868ceafe98433af` |
| `MarcoMovie-0.2.0-tvos-appletv-unsigned.ipa.sha256` | 109 | `21e86919bd6572098d1d066e46294e3fab638ba2b67890f8bbf582f39f6c8fbc` |
| `MarcoMovie-0.2.0-appletv-unsigned.ipa` | 4878421 | `82f8d74a90c95f803553644f432b026f50e606d1818a7d3d4868ceafe98433af` |
| `MarcoMovie-0.2.0-appletv-unsigned.ipa.sha256` | 104 | `470529dd40b8f7d36117f842ad05f10021b31a909ba22e884e857ad6011f9c94` |
| `MarcoMovie-appletv-v0.2.0-source.zip` | 41475613 | `a404327242481cbe5e72722a096497e02623b8cee86871ae2e36417ec4dca5f9` |
| `MarcoMovie-appletv-v0.2.0-source.zip.sha256` | 103 | `544d2a70f3638dd401289f74ad9c9aeeb5947a075ac3c3ca6a6397d0b249fca4` |

七个附件的字节数和 SHA-256 均列于 [GitHub Release 元数据](https://api.github.com/repos/Pilipala9919/MarcoMovie/releases/467157980)。
