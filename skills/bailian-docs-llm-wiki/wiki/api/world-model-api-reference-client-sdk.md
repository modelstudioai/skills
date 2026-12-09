# world model api reference client sdk

HappyOyster 客户端 SDK 用于在 Android、iOS 和 Web 应用中接入 AI 世界模型（World Model）的实时互动视频体验。SDK 只负责「进入体验 → 播放 → 互动 → 结束」这一段，世界的创建与管理、凭证签发均由业务服务端通过 Open API 完成。本文汇总三端 SDK 的支持模式、关键参数、接入方式与限制，详细签名与错误码请查阅各端 API 参考。

## 支持的模型与功能

### 模型标识

`model` 为必填项且无默认值，按体验模式拆分为独立子模型，每个模型对应一条独立的网关应用路由：

| 模型名 | 对应模式 |
| --- | --- |
| `happyoyster-1.0-adventure` | 世界探索（adventure） |
| `happyoyster-1.0-directing` | 实时导演（directing） |
| `happyoyster-1.0-acting` | 角色演绎（acting） |

一次初始化只服务一种 mode 的世界；ticket 必须在该世界 mode 对应的模型路由下签发，两者不一致时启动失败。切换模式需在空闲状态用新 `model` 重新初始化。

> **注意**：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) 的「快速开始」示例中使用了 `model = "happyoyster-1.0"`，与同文鉴权章节及 [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) 要求的拆分后模型名（含 `-directing` / `-acting` / `-adventure` 后缀）不一致。请以带模式后缀的完整模型名为准。

### 各模式能力矩阵

| 能力 | adventure | directing | acting |
| --- | --- | --- | --- |
| `sendCommand`（方向/视角/动作） | ✅ 仅 running | ❌ | ❌ |
| `sendInstruct`（文本指令） | ❌ | ✅ running/paused | ✅（ScriptList 世界除外） |
| `pause` / `resume` | ❌ | ✅ | ✅ |
| `rewind`（回溯） | ❌ | ✅ 仅 paused，秒数取 4 的整数倍 | ❌ 需隐藏入口 |
| `end` | ✅ | ✅ | ✅ |
| `maxExperienceTimeSec` | ✅ 生效（Web 端可选 60/90/120） | 忽略 | 忽略 |

补充说明：

- `creationModel == ScriptList`（结构化剧本世界）时 `sendInstruct` 被拒绝（Android 抛 `SDKError(103002)`）。
- `aspectRatio`（`"9:16"` / `"16:9"`）**仅 acting 非空**，须在挂载视频视图前据此确定播放器方向；未知取值应等同 `null` 处理并回退到宿主默认方向。
- 不匹配模式的调用会被 SDK 本地拒绝（如 iOS `103003` / `103002`）。

## 关键参数与鉴权

### 双凭证模型

三端一致采用两层凭证，SDK **不获取、不刷新、不持久化**任何凭证：

| 凭证 | 来源 | 注入方式 | 说明 |
| --- | --- | --- | --- |
| HTTP 鉴权 token（百炼临时 API Key） | 业务服务端签发短效 Key | `updateToken(token)` | 作为 Bearer 用于所有网关请求；过期后重新换取并再次注入，**不要**重新换 ticket |
| 一次性 ticket | 服务端调 `get-travel-credential` 换取 | `startTravel(ticket)` / `createTravel(ticket:)` / `createTravel({ ticket })` | 前缀 `tk_`，有效期 30 分钟，单次使用，体验结束即失效 |

生产环境严禁将长期主 API Key 打包进客户端；AK / 签名密钥只存在于服务端。ticket 级错误由六位服务端 code 透传（`401010` = 无效/过期，`401011` = 已使用）。

### 初始化配置

| 字段 | Android (`SDKConfig`) | iOS (`OysterConfig`) | Web (`SDKConfig`) |
| --- | --- | --- | --- |
| API Host | `apiHost`（必填），形如 `llm-xxxx.cn-beijing.maas.aliyuncs.com` | `apiHost`（必填） | `APIHost`（必填），**裸 host**，不含协议头或路径 |
| 模型 | `model`（必填，空白抛 `100002`） | `model`（必填） | `model`（必填，非法抛 `10010001`） |
| 日志 | `logLevel` / `logcatEnabled` / `logHandler` | `logLevel`，另有 `OysterLog` 接管 | `logLevel`（默认 `none`） |
| 超时 | `callbackTimeoutMs` | `callbackTimeoutMs` | `streamReadyTimeout`（默认 15000ms） |

Android/iOS 请求地址由 SDK 拼接为 `https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}`，无需自行拼接。API Host、model 与 token 必须匹配同一账号、区域和模型授权，否则网关返回 AccessDenied（Android 运行期 `SDKError(106003)`）。

> **注意**：Web SDK 文档中的 `APIHost` 示例为 `open-platform.example.com`（开放平台裸 host），而 Android/iOS 使用百炼控制台 API Key 页的 API Host。接入时以各自平台文档为准，并确保业务服务端与 SDK 指向同一开放平台环境。

**地域合规**：若目标用户包括美国用户，必须在初始化时为面向该等用户的服务配置美国地区 API Host，开发者依法承担配置责任。

## 使用方式

### 通用生命周期

```text
注册流引擎(iOS) → initialize → updateToken → 创建会话 → 挂载视频 + 订阅事件 → start → 互动 → end
```

要点：

- 先订阅状态/错误事件再 `start()`，避免漏掉早期状态。
- 用状态回调驱动 UI 门控：仅 `running` 允许互动（`sendInstruct` 在 `paused` 也可用）；`paused` 是暂停真正生效的信号（异步）。
- 任意退出路径都收口到 `end()`（幂等），自动断开实时连接并释放资源。
- 同一 App / Engine 同一时刻只允许一个并发 Travel，重复开始抛 `103004`（Android）。

### Android

依赖发布在 Maven Central（`cn.happyoyster:opensdk`）+ 阿里云 Maven（ARTC 引擎，**两个仓库都必须声明**）。环境：minSdk 24、compileSdk 36、Kotlin 协程、`arm64-v8a` / `armeabi-v7a`。入口为单例 `HappyOyster`，业务方法均为 `suspend`，失败抛 `SDKError`；`attachVideo()` 返回 `SurfaceView`，`sendCommand` 须主线程调用。详见 [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md)。

### iOS

通过 CocoaPods 引入 `HappyOysterSDK`（聚合入口）、`HappyOysterSDK/StreamAliRTC`（适配器）及厂商二进制 `AliVCSDK_ARTC`（当前文档版本 `7.11.0`）。环境：iOS 15.0+、Swift `async/await`、公开接口 `@MainActor`。入口为 `HappyOysterEngine.shared`，会话句柄 `OysterTravel` 提供 `videoView`（UIKit）/ `OysterVideoView(travel:)`（SwiftUI）与 `events` 异步流。启动前须调用 `OysterStream.register()`。详见 [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md)。

> **注意**：缺失 `AliVCSDK_ARTC` 时 SDK 会静默回落 Loopback——能连上、状态走到 `running`，但**黑屏不报错**。排查黑屏问题时优先检查该依赖。

### Web

npm 包 `@happy-oyster/js-sdk`，入口 `new HappyOysterEngine(config)`；`createTravel({ ticket, videoElement })` 时必须传入 `<video>` 元素。同一 `APIHost + model` 复用 Engine 实例。事件：`statusChanged`、`firstFrameGenerated`、`travelInfoReady`、`onError`；互动前用 `travel.can(action)` 判断能力。完整链路见 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)。

### 实时操控节流（adventure）

`sendCommand` 内部按 42ms（约 24FPS）做 latest-wins 节流，可高频调用：单次动作（跳跃/攻击等）只调一次；移动/视角在按住期间持续调用，松开直接停止即可，无需发送 `none` 或 flush，服务端在通道静默后自行结束动作。

## 限制和注意事项

- **权限差异**：Android 世界探索模式建议声明并运行时申请 `RECORD_AUDIO`（承载静音上行流，不录制真实音频，非硬前置）；`targetSdk ≥ 33` 须声明 `POST_NOTIFICATIONS`。iOS 必须在 `Info.plist` 配置 `NSMicrophoneUsageDescription`，否则启动实时采集时崩溃；可用 `pauseLocalAudioCapture()` / `resumeLocalAudioCapture()` 临时让出麦克风。
- **错误码 `105004`**（Android）表示实时通道未就绪/发送失败，并非缺少录音权限的必然结果；`sendInstruct` 与视频播放不受影响。
- **Feature Gate**：服务端可远程关停 SDK 或强制最低版本，受控调用被拒并透出 `108001`（iOS），进行中体验会被主动终止；Web 端开关拉取失败时 fail-open。
- **token 过期处理**：收到鉴权错误（Android `101002`）后向服务端重新申请 token 并 `updateToken`，不要复用旧 ticket。
- **协程/任务取消**：Android 侧取消会传播 `CancellationException` 而非转为 `SDKError`，且不代表服务端已受理的请求被回滚。
- **重新初始化时机**：仅在 idle 时允许；有进行中体验时 Android 抛 `103004`，iOS 忽略并告警，须先 `end()`。
- **Playground 仅供体验**：[Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) 面向产品体验（手机号登录、积分制），不作为集成参考；其设备要求（Android 8.0+）与 SDK 集成要求（minSdk 24）口径不同，集成以 SDK 文档为准。

## 来源文档

- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)


