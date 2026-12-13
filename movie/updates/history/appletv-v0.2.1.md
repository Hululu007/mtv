# Marco Movie Apple TV 0.2.1

2026 年 12 月 13 日 · 构建号 7 · 适用于 tvOS 16.0 及以上版本

## 本次更新

- 直播断流或线路失效时，在同一频道内有限重试或切换备用线路，不会跳到其他频道。自动重连期间可按播放/暂停键取消。
- 连续按上下键换台时，频道选择会立即更新，停止按键后只解析最后选中的频道。退出播放器时保留当前频道和分组；更换直播源后不再误播旧列表中的频道。
- 改进 M3U、TXT 直播列表兼容性。直接导入 HLS 时按一路直播处理，不再把不同码率或视频分片列成多个频道。

## 安装与更新

下载 `MarcoMovie-0.2.1-tvos-appletv-unsigned.ipa` 和对应的 `.sha256` 校验文件。兼容文件名 `MarcoMovie-0.2.1-appletv-unsigned.ipa` 与前者内容相同，任选一个即可。安装包使用临时签名，需自行签名安装。覆盖更新请沿用原有的 Bundle ID 和签名身份。应用不提供片源。

## 构建与验证

- [构建源码](https://github.com/Pilipala9919/MarcoMovie/tree/c08aae72cc372160883297b6d16a5730d9ab81fe) · [Xcode Release 与 IPA 校验](https://github.com/Pilipala9919/MarcoMovie/actions/runs/49050055793/job/150876728458) · [Apple TV 模拟器验证](https://github.com/Pilipala9919/MarcoMovie/actions/runs/49050055793/job/150876728095)
- 9 项工程检查、77 项 Swift 核心测试通过。模拟器报告 100 项通过、0 项失败，覆盖冷启动、直播换台后返回、换源、遥控器选集换线和续播。测试范围有重叠；未验证实体 Apple TV 的覆盖安装和实体遥控器操作。

| 文件 | 字节数 | SHA-256 |
|---|---:|---|
| `MarcoMovie-0.2.1-tvos-appletv-unsigned.ipa` | 4901180 | `941250f67018166e9e2232da29073a0538a3ab551fa292f2d4637ab792c4abeb` |
| `MarcoMovie-0.2.1-appletv-unsigned.ipa` | 4901180 | `941250f67018166e9e2232da29073a0538a3ab551fa292f2d4637ab792c4abeb` |
| `MarcoMovie-appletv-v0.2.1-source.zip` | 60796331 | `5c77a6072dcdbf8f2a1b2b07826807b82ff1aff5bf658de5476758d4a69a5e88` |
