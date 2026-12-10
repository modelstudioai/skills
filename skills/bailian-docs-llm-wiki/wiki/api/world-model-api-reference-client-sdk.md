# world model api reference client sdk

HappyOyster 客户端 SDK 用于在 Android / iOS / Web 端进入由世界模型实时生成的「世界」，完成「开始体验（Travel）→ 实时视频播放 → 实时互动 → 结束」的闭环。SDK 只负责会话编排与实时视频接入，世界的创建、就绪轮询与凭证签发全部由业务服务端通过 Open API 完成。本页汇总三端 SDK 的模型选择、鉴权模型、关键参数、调用顺序与限制，细节以各端 API 参考为准（入口见 [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md)）。

## 支持的模型与模式

模型按体验模式拆分，`model` 为**必填、无默认值**，且必须与服务端创建世界 / 签发 ticket 所用的 Open API 入口一致：

| 模型名 | 模式 | 交互方式 |
| --- | --- | --- |
| `happyoyster-1.0-adventure` | 世界探索 adventure | 方向 / 视角 / 动作指令 `sendCommand` |
| `happyoyster-1.0-directing` | 实时导演 directing | 文本指令 `sendInstruct` |
| `happyoyster-1.0-acting` | 角色演绎 acting | 文本指令 `sendInstruct`，画幅由服务端固定 |

各模式能力矩阵（三端一致，见 [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md)）：

| 能力 | adventure | directing | acting |
| --- | --- | --- | --- |
| `sendCommand` | 支持（仅 running） | 不支持 | 不支持 |
| `sendInstruct` | 不支持 | 支持（running / paused） | 支持（`ScriptList` 世界除外） |
| `pause` / `resume` | 不支持 | 支持 | 支持 |
| `rewind` | 不支持 | 支持（仅 paused） | **不支持，应隐藏入口** |
| `maxExperienceTimeSec` | 生效 | 忽略 | 忽略 |
| `end` | 支持 | 支持 | 支持 |

补充约束：
- `creationModel == ScriptList`（结构化剧本）时 `sendInstruct` 被拒绝；`Simple` 为默认值，adventure 世界归一化为 `Simple`。
- `aspectRatio` **仅 acting 非空**（`"9:16"` / `"16:9"`），用于确定播放器方向；未知取值应等同 `null` 回退到宿主默认方向。Android 需在 `startTravel()` 返回后、`attachVideo()` 挂载视图前定方向。
- SDK 不会根据 ticket 推断 mode / model，mode 只能在 start 的返回值中拿到；模式与 model 不匹配时 start 失败。

> **注意**：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) 的「快速开始」代码示例中写的是 `model = "happyoyster-1.0"`，与同文正文及 API 参考要求的拆分模型名（`happyoyster-1.0-directing` / `-acting` / `-adventure`）不一致。请以**拆分后的模型名**为准，示例代码属过时写法。

## 鉴权模型（双凭证）

三端统一为「长期 HTTP 鉴权 token + 一次性 ticket」，SDK **不获取、不刷新、不持久化**任何凭证：

| 凭证 | 来源 | 注入方式 | 说明 |
| --- | --- | --- | --- |
| 百炼（临时）API Key | 业务服务端签发短期 token 后下发 | `updateToken(...)` / Web 构造参数 `token` | 作为 HTTP Bearer 用于所有网关请求（含 start）；只保留最新一个，过期后重新注入 |
| Travel ticket | 服务端调用 `get-travel-credential` 换取 | `startTravel(ticket)` / `createTravel(ticket:)` / `createTravel({ticket})` | 一次性；iOS 文档标注前缀 `tk_`、有效期 30 分钟；体验结束或异常后即失效 |

要点：
- 两者**不可混用**。Bearer 过期 → 重新 `updateToken`，而不是重新换 ticket；ticket 无效 / 已用由六位服务端 code 透传（`401010` / `401011`）。
- 主 API Key、AK / 签名密钥只驻留服务端，禁止打包进 App 或前端代码。Demo 阶段可直接用主 API Key 跑通，生产必须换成短期 token。
- 世界未 ready 不要签发 ticket，否则进房可能失败或体验不完整。

## 关键参数

### 公共配置

| 参数 | Android `SDKConfig` | iOS `OysterConfig` | Web `SDKConfig` |
| --- | --- | --- | --- |
| 网关地址 | `apiHost`（必填） | `apiHost`（必填） | `APIHost`（必填，**裸 host**，不含协议 / 路径） |
| 模型 | `model`（必填，无默认值） | `model`（必填，无默认值） | `model`（必填，无默认值，Engine 创建后固定） |
| 日志 | `logLevel` / `logcatEnabled` / `logHandler` | `logLevel`（或 `OysterLog`） | `logLevel`（默认 `none`） |
| 超时 | `callbackTimeoutMs` | `callbackTimeoutMs` | `streamReadyTimeout`（默认 15000ms） |
| token | `updateToken()` | `updateToken(_:)` | 构造参数或 `updateToken()` |

Android / iOS 的 `apiHost` 取百炼控制台 API Key 页的「API Host」（形如 `llm-xxxx.cn-beijing.maas.aliyuncs.com`）。Android SDK 自动拼接请求地址：

```text
https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}
```

### 会话级参数

- `maxExperienceTimeSec`：仅 adventure 生效；Web 接入指南给出可选值 `60 / 90 / 120`。
- `rewindToSec` / `rewind(toSec:)`：仅 directing 且处于 paused；Android 要求秒数取 **4 的整数倍**。
- `AdventureCommand`：`translation` / `rotation` / `interaction` 三字段（Web 为字符串枚举，如 `Front` / `Mouse_Left` / `Jump`）。
- Web `createTravel` 必须传入 `videoElement`（DOM 就绪后再创建）。

## 使用方式

### 服务端前置链路

参见 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)：

1. `POST /openapi/v1/worlds` 创建世界 → `encryptedWorldId`
2. `GET /openapi/v1/worlds/build-status` 轮询至 `ready`
3. `POST /openapi/v1/worlds/get-travel-credential` → `ticket`
4. `POST /api/v1/tokens?expire_in_seconds=1800` → 临时 api-key token（有效期不宜过短）
5. 下发 `token` + `ticket` 给客户端

### Android（Kotlin 协程）

```kotlin
HappyOyster.initialize(applicationContext,
    SDKConfig(apiHost = "llm-xxxx.cn-beijing.maas.aliyuncs.com",
              model = "happyoyster-1.0-adventure"))
HappyOyster.updateToken(token)
HappyOyster.addListener(listener)              // onStatusChanged / onError
val travel = HappyOyster.startTravel(ticket)   // suspend，返回 StartTravelData
// 据 travel.mode / creationModel / aspectRatio 决定 UI 与方向，再 attachVideo()
```

入口为单例 `HappyOyster`；除 `initialize` / `updateToken` / `attachVideo` / `sendCommand` 外均为 `suspend`，失败抛 `SDKError`。协程取消会传播 `CancellationException`（不转成 `SDKError`），但不回滚服务端已受理的请求。方法清单见 [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md)。

### iOS（Swift async/await，`@MainActor`）

```swift
OysterStream.register()                        // 出画面唯一入口，App 启动时一次
let engine = HappyOysterEngine.shared
engine.initialize(config: OysterConfig(apiHost: "…", model: "happyoyster-1.0-adventure"))
engine.updateToken(token)
let travel = try engine.createTravel(ticket: ticket)   // 尚未建连
containerView.addSubview(travel.videoView)             // SwiftUI: OysterVideoView(travel:)
// 先订阅 travel.events，再 start()
let data = try await travel.start()
_ = try? await travel.end()                            // 任意退出路径都要收口
```

依赖（CocoaPods 公开源）：`HappyOysterSDK`、可选 `HappyOysterSDK/UI`、`HappyOysterSDK/StreamAliRTC`，并**必须**自行引入 `AliVCSDK_ARTC`（文档示例版本 `7.11.0`）。切换 mode 只需在空闲时用新 model 再 `initialize()` 一次，无需 `cleanup()` 或重新 `updateToken`。

### Web（TypeScript）

```typescript
const engine = new HappyOysterEngine({ APIHost: 'open-platform.example.com',
                                       model: 'happyoyster-1.0-adventure', logLevel: 'warn' })
engine.updateToken(token)
const travel = engine.createTravel({ ticket, videoElement, maxExperienceTimeSec: 90 })
const off = travel.on('statusChanged', s => render(s))
travel.onError(handleError)
try { await travel.start() } finally { off(); await travel.end() }
```

Web 额外提供 `travel.can(action)` 做能力门控、`getInfo()`、`travelInfoReady` / `firstFrameGenerated` 事件，以及 `isSdkError(error)` 与 `ErrorCode`。字段与错误定义见 [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md)。

### 高频操控节流（adventure）

`sendCommand` 内部按 42ms（24FPS）做 latest-wins 节流：单次动作（跳跃 / 攻击 / 蹲下 / 冲刺）调用一次；移动与视角在按住期间持续调用，松开直接停止调用即可，**无需发送 `none` 或调用 `flushCommands()`**，服务端在通道静默后自行结束动作。

## 限制与注意事项

**并发与生命周期**
- 同一 App / 同一 Engine 同时只允许一个 active Travel（Android 受 alirtc 限制，换 ticket 也不能并发）。
- Travel / ticket 单次使用，终态后需重新创建；`end()` 幂等，所有退出路径都要调用。
- 先订阅状态 / 错误事件，再 start，避免漏掉早期状态。

**环境要求**

| 端 | 要求 |
| --- | --- |
| Android | minSdk 24、compileSdk 36、JDK 11 字节码、Kotlin 协程、`arm64-v8a`/`armeabi-v7a`；仓库需同时声明 Maven Central 与 `https://maven.aliyun.com/repository/public`（否则 `com.aliyun.aio:AliVCSDK_ARTC` 解析失败） |
| iOS | iOS 15.0+、Swift、主线程调用、`import HappyOysterSDK` |
| Web | 浏览器 `<video>` 元素，`APIHost` 只传裸 host |

**权限**
- Android：库自身仅声明 `INTERNET`；`targetSdk ≥ 33` 时宿主需声明 `POST_NOTIFICATIONS`；使用 `sendCommand` 建议声明并运行时申请 `RECORD_AUDIO`（上行通道走一路静音音频流，不录制真实音频）。`105004` 表示实时通道未就绪 / 发送失败，**不是**缺权限的必然结果。
- iOS：`Info.plist` 必须配置 `NSMicrophoneUsageDescription`，否则启动实时采集会崩溃；需独占麦克风时用 `pauseLocalAudioCapture()` / `resumeLocalAudioCapture()`。

> **注意**：Android 文档明确 `RECORD_AUDIO` 非硬前置（未授予时上行通常仍可用），而 iOS 文档将麦克风权限描述为缺失即崩溃的强前置。跨端实现权限引导时不要照搬同一套逻辑。

**错误码（各端体系不同，不要跨端复用常量）**
- Android：`100001` 未初始化、`100002` model 空白、`101002` Bearer 无效 / 过期、`103002` 模式不支持该调用、`103003` 状态不支持、`103004` 并发 / 非 idle 重初始化、`105004` 实时通道异常、`106003` AccessDenied（apiHost / model / Key 账号区域授权不匹配）；服务端六位码如 `401010` / `401011` 原样透传。
- iOS：`OysterSDKError.code` / `.kind`；Feature Gate 禁用或版本过低时受控调用返回 `108001` 并主动终止体验。
- Web：参数非法为 `ErrorCode.INVALID_ARGUMENT`（`10010001`），用 `isSdkError` 判别。

**其他**
- 地域合规：目标用户包含美国用户时，必须在初始化时为其配置美国地区 API Host。
- Web / iOS 均支持 Feature Gate 远程关停与强制升级；Web 拉取失败时 fail-open，不阻塞体验。
- 生产环境日志建议 `warn` / `none`，开发用 `debug`；不要在 render / 热路径重复创建 Engine。

> **注意**：重复初始化的行为三端不一致——Android 在 Travel starting / active / ending 时以 `103004` 拒绝；iOS 在有进行中体验时**忽略并告警**（需先 `end()`）。另外状态枚举命名也不同（Android `Init/Pending/Running/Paused/Failed/Completed`，iOS `idle/prepare/running/pausing/paused/ended/failed`，Web `idle/prepare/running/paused`），跨端封装状态机时需做映射。

> **注意**：Web 文档示例中的 `APIHost: 'open-platform.example.com'` 为占位裸 host，而 Android / iOS 使用百炼控制台复制的 `llm-xxxx.<region>.maas.aliyuncs.com`。接入时以实际账号的 API Host 为准，并保证服务端与 SDK 指向同一环境；Web 侧切勿传入带 `https://` 或路径的完整 URL（会同步抛参数错误）。

> **注意**：[Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) 要求 Android 8.0 及以上真机，与 SDK 的 minSdk 24（Android 7.0）不同——前者是体验 App 的运行门槛，不代表 SDK 的最低支持版本；该 Playground 仅覆盖 adventure / directing 两种模式，未包含 acting。

## 来源文档

- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)


