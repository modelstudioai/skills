# world model api reference client sdk

HappyOyster 客户端 SDK 用于在 Android、iOS 和 Web 端接入 AI 实时生成的"世界"，完成"开始体验（Travel）→ 实时视频播放 → 实时互动 → 结束"的完整闭环。SDK 只负责客户端侧的会话管理与视频流接入，世界的创建与管理、凭证签发均由你的业务服务端完成。本文汇总三端 SDK 的支持能力、关键参数、接入方式与限制事项，具体签名与错误码以各端 API Reference 为准。

## 支持的模型与功能

### 三种体验模式

| 模式 | 交互方式 | sendCommand | sendInstruct | pause/resume | rewind | maxExperienceTimeSec |
| --- | --- | --- | --- | --- | --- | --- |
| `adventure`（世界探索） | 方向/视角/动作控制指令 | ✅（仅 running） | ❌ | ❌ | ❌ | ✅ 生效 |
| `directing`（实时导演） | 文本指令驱动剧情 | ❌ | ✅ | ✅ | ✅（仅 paused） | 忽略 |
| `acting`（角色演绎） | 文本指令驱动人物演绎 | ❌ | ✅（非 ScriptList） | ✅ | ❌ 请隐藏入口 | 忽略 |

- 模型按模式拆分为独立子模型：`happyoyster-1.0-adventure` / `happyoyster-1.0-directing` / `happyoyster-1.0-acting`，初始化时必填且无默认值，须与 ticket 签发所用的模型路由一致。
- `creationModel == ScriptList`（结构化剧本世界）不支持 `sendInstruct`，调用会被拒绝（Android 抛 `SDKError(103002)`）。
- `aspectRatio`（`9:16` / `16:9`）仅 acting 模式非空，应在挂载视频视图前据此确定播放器方向；未知取值应等同 `null` 回退到宿主默认方向。

> **注意**：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) 的快速开始示例中使用了 `model = "happyoyster-1.0"`，但同文档鉴权章节及 [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) 均明确要求传入拆分后的模型名（含模式后缀）。请以带模式后缀的模型名为准，示例代码可能未同步更新。

### 各端入口与环境要求

| 平台 | 入口 | 分发方式 | 最低环境 |
| --- | --- | --- | --- |
| Android | 单例 `HappyOyster`（Kotlin 协程 `suspend`） | Maven Central `cn.happyoyster:opensdk` + 阿里云 Maven（ARTC 引擎） | minSdk 24，compileSdk 36，JDK 11，arm64-v8a / armeabi-v7a |
| iOS | `HappyOysterEngine.shared` + `OysterTravel` 句柄（Swift `async throws`，`@MainActor`） | CocoaPods `HappyOysterSDK`（含 `/UI`、`/StreamAliRTC` subspec）+ `AliVCSDK_ARTC` | iOS 15.0+，主线程调用 |
| Web | `new HappyOysterEngine(config)` + `Travel` 对象 | npm `@happy-oyster/js-sdk` | 浏览器 `<video>` 元素，公网访问 |

三端总览见 [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md)。

## 关键参数

### 双凭证鉴权模型

SDK 不获取、不刷新任何凭证，全部由集成方注入：

| 凭证 | 来源 | 注入方式 | 说明 |
| --- | --- | --- | --- |
| **token**（百炼临时 API Key） | 业务服务端换取后下发 | Android `updateToken(token)` / iOS `updateToken(_:)` / Web `updateToken(token)` | HTTP Bearer 鉴权，SDK 只保存最新一个，不持久化；过期后重新换取并再次注入 |
| **ticket**（一次性体验凭证） | 服务端调用 `get-travel-credential` 换取 | `startTravel(ticket)` / `createTravel(ticket:)` / `createTravel({ ticket })` | 前缀 `tk_`，有效期 30 分钟，仅用于一次体验，用完即失效 |

两者不可混用。生产环境务必使用服务端签发的短期 token，切勿将长期 API Key 打包进客户端。

### 初始化配置

| 字段 | Android (`SDKConfig`) | iOS (`OysterConfig`) | Web (`SDKConfig`) |
| --- | --- | --- | --- |
| API Host | `apiHost`（必填，如 `llm-xxxx.cn-beijing.maas.aliyuncs.com`） | `apiHost`（必填） | `APIHost`（必填，**裸 host**，不含 `https://` 或路径） |
| 模型 | `model`（必填，无默认值） | `model`（必填，无默认值） | `model`（必填，无默认值） |
| 日志 | `logLevel` / `logcatEnabled` / `logHandler` | `logLevel`（另有 `OysterLog` 接管） | `logLevel`（默认 `none`） |
| 超时 | `callbackTimeoutMs` | `callbackTimeoutMs` | `streamReadyTimeout`（默认 15000ms） |

Android SDK 请求地址拼接规则：`https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}`。API Host、model 与 token 必须匹配同一账号、区域和模型授权，否则网关返回 AccessDenied（Android 运行期 `SDKError(106003)`）。

### 其他要点

- `maxExperienceTimeSec`：仅 adventure 模式生效，Web 端可选值为 60 / 90 / 120。
- `rewind(toSec:)` / `rewindTravel(rewindToSec)`：仅 directing 且状态为 paused，秒数取 4 的整数倍。
- Web `AdventureCommand` 含 `translation` / `rotation` / `interaction` 三字段（如 `Front` / `Mouse_Left` / `Jump`）。

## 使用方式

### 通用生命周期

```text
初始化 → 注入 token → 创建会话（ticket）→ 挂载视频 + 订阅事件 → start 播放 → 按模式互动 → end
```

### Android

依赖声明需同时包含 Maven Central 与阿里云 Maven（缺失后者会导致 `com.aliyun.aio:AliVCSDK_ARTC` 解析失败）。核心流程：

```kotlin
HappyOyster.initialize(applicationContext, SDKConfig(apiHost = "...", model = "happyoyster-1.0-adventure"))
HappyOyster.updateToken(token)
HappyOyster.addListener(listener)              // onStatusChanged / onError
val travel = HappyOyster.startTravel(ticket)   // suspend，自动建立实时视频连接
// attachVideo() 返回 SurfaceView 挂入布局；按 travel.mode 选择 sendCommand / sendInstruct
HappyOyster.endTravel()
```

状态机：`init → pending → running → completed`（失败为 `failed`），directing/acting 支持 `running ⇄ paused`。互动能力应以 `onStatusChanged` 门控：`sendCommand` 仅 running 有效；`pauseTravel` 为异步，真正暂停以 `Paused` 回调为准。详见 [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md)。

### iOS

先注册流引擎，再走 engine → travel 两级编排：

```swift
OysterStream.register()
let engine = HappyOysterEngine.shared
engine.initialize(config: OysterConfig(apiHost: "...", model: "happyoyster-1.0-adventure"))
engine.updateToken(token)
let travel = try engine.createTravel(ticket: ticket)   // 尚未建连
containerView.addSubview(travel.videoView)             // SwiftUI 用 OysterVideoView(travel:)
// start() 前订阅 travel.events，避免漏掉早期状态
let data = try await travel.start()
// 按 data.mode 互动，任意退出路径收口到 travel.end()（幂等）
```

切换模式时用对应模型再 `initialize()` 一次即可（空闲时生效，已注入 token 保留），无需 `cleanup()`。`sendCommand` 内部按 42ms（24FPS）做 latest-wins 节流：移动/视角按住期间持续调用，松开直接停止调用即可，无需发送 `none`。完整步骤见 [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md)。

### Web

```typescript
const engine = new HappyOysterEngine({ APIHost: 'open-platform.example.com', model: 'happyoyster-1.0-adventure' })
engine.updateToken(token)
const travel = engine.createTravel({ ticket, videoElement, maxExperienceTimeSec: 90 })
travel.on('statusChanged', handler)   // start() 前注册
travel.onError(handler)
await travel.start()
// running 后用 travel.can(action) 判断能力再开放操控/输入
await travel.end()                    // finally 中收口
```

端到端链路（服务端创建世界 → 轮询 ready → 换取 ticket → 申请临时 token → 下发前端）见 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)。`travelInfoReady` 可尽早读取会话元信息，`firstFrameGenerated` 可用于首帧占位图。

## 限制和注意事项

**并发与实例约束**
- 三端均限制同一时刻只有一个活跃 Travel：Android 受 alirtc 限制，即使换 ticket 也无法并发（重复调用抛 `SDKError(103004)`）；Web 每个 Engine 只管理一个 active Travel。
- Android 仅在 idle 时允许重新 `initialize`；iOS 有进行中体验时重复 `initialize()` 被忽略并告警，需先 `end()`。
- Web `videoElement` 必须在 `createTravel` 时传入；iOS/Android 建议在拿到 `aspectRatio` 后、挂载视图前确定播放容器方向。

**依赖陷阱**
- iOS 引入 `HappyOysterSDK/StreamAliRTC` 时 `AliVCSDK_ARTC` 为必需：缺失时 SDK 静默回落 Loopback——状态走到 `running` 但**黑屏不报错**。
- Android 瘦 AAR 不内嵌第三方依赖，阿里云 Maven 仓库必不可少。

**权限差异**

> **注意**：麦克风权限要求三端不一致。iOS 必须在 `Info.plist` 配置 `NSMicrophoneUsageDescription`，否则启动实时采集时崩溃（可用 `pauseLocalAudioCapture()` / `resumeLocalAudioCapture()` 临时让出）；Android 的 `RECORD_AUDIO` 仅为 adventure 模式 `sendCommand` 的**建议项**而非硬前置，SDK 通过静音音频流建立上行通道，不录制真实音频。另外 Playground 体验包要求 Android 8.0+ 真机，而 SDK 本身 minSdk 为 24（Android 7.0），两者口径不同。

- Android `targetSdk >= 33` 时宿主须自行声明 `POST_NOTIFICATIONS`（实时通信引擎含前台服务）。
- 错误码 `105004` 表示实时通道未就绪/发送失败，并非缺少录音权限的必然结果。

**凭证与错误处理**
- token 过期（Android `SDKError(101002)`）时应重新获取并 `updateToken`，而非重新换取 ticket；ticket 级错误由六位服务端 code 透传（`401010` 无效/过期、`401011` 已使用）。
- Feature Gate：服务端可远程关停 SDK 或强制升级，受控调用被拒时透出 `108001`（iOS），进行中体验会被主动终止；Web 端拉取开关失败时 fail-open，不阻塞体验。
- 协程/Task 取消时 Android SDK 原样传播 `CancellationException`，不转换为 `SDKError`；取消不代表服务端已受理的请求会回滚。
- 世界未 ready 不要签发 ticket，否则进入体验可能失败或不完整。

**地域合规**
- 若目标用户包括美国用户，必须在 SDK 初始化时为面向该等用户的服务配置美国地区 API Host，开发者依法承担配置责任。

## 来源文档

- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)


