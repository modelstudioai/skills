# world model api reference client sdk

HappyOyster 客户端 SDK 是百炼世界模型（World Model）的端侧接入层，负责「进入 Travel → 实时视频播放 → 互动 → 结束」这一段链路，提供 Android、iOS、Web 三端实现。SDK 不负责世界的创建与管理，也不暴露底层实时通信细节：World 创建、就绪轮询、ticket 换取与临时凭证签发均由你的业务服务端完成。本文汇总三端的模型/模式支持、关键参数、调用方式与限制，便于快速选型和集成。

## 支持的模型与体验模式

模型按模式拆分，`model` 为必填且无默认值，需与所用 Open API 入口一致：

| 模型标识 | 模式 | 交互方式 |
| --- | --- | --- |
| `happyoyster-1.0-adventure` | 世界探索（adventure） | 方向 / 视角 / 动作控制指令 |
| `happyoyster-1.0-directing` | 实时导演（directing） | 文本指令驱动剧情 |
| `happyoyster-1.0-acting` | 角色演绎（acting） | 文本指令驱动人物演绎，画幅由服务端固定 |

各模式能力矩阵（以 [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) 为准，Android/Web 语义一致）：

| 能力 | adventure | directing | acting |
| --- | --- | --- | --- |
| `sendCommand`（方向/视角/动作） | 支持 | 不支持 | 不支持 |
| `sendInstruct`（文本指令） | 不支持 | 支持 | 支持（`ScriptList` 除外） |
| `pause()` / `resume()` | 不支持 | 支持 | 支持 |
| `rewind(toSec)` | 不支持 | 支持（仅 paused） | **不支持，请隐藏入口** |
| `end()` | 支持 | 支持 | 支持 |
| `maxExperienceTimeSec` | 生效 | 忽略 | 忽略 |

> **注意**：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) 的「快速开始」示例中写了 `model = "happyoyster-1.0"`，与同文鉴权章节及 API Reference 要求的「拆分后模型名」（`happyoyster-1.0-directing` / `-acting` / `-adventure`）不一致。请以带模式后缀的完整模型名为准，示例代码中的裸版本号视为过时写法。

一次 `initialize` 只服务一种 mode 的世界：ticket 由服务端在「该世界 mode 对应的模型」路由下签发，`start()` 会把它发往当前 `model` 那条路由，两者不一致时启动失败。切换模式需在空闲态用新 `model` 重新初始化（iOS 无需 `cleanup()`，已注入 token 保留）。

## 鉴权：双凭证模型

SDK **不获取、不刷新**任何凭证，全部由宿主注入，两类凭证不可混用：

| 凭证 | 来源 | 注入方式 | 用途与生命周期 |
| --- | --- | --- | --- |
| 百炼临时 API Key（Bearer token） | 业务服务端调用百炼接口换取后下发 | `updateToken(token)` | SDK 请求网关的通用鉴权；只保存最新一个，不持久化、不刷新，过期后重新注入 |
| 一次性体验凭证 `ticket` | 业务服务端调 `get-travel-credential` 换取 | `startTravel(ticket)` / `createTravel(ticket:)` | 前缀 `tk_`，有效期 30 分钟，仅用于一次体验，结束或异常后即失效 |

要点：

- **主 API Key / AK / 签名密钥只驻留业务服务端**，客户端永不接触。验证/Demo 阶段可直接用主 API Key 跑通流程，生产环境必须改用服务端签发的短期 token。
- token 过期表现为 `SDKError(101002)`（Android/iOS），此时应重新获取并 `updateToken`，**而不是**重新换取 ticket。
- ticket 级错误由六位服务端 code 原样透传，如 `401010`（无效/过期）、`401011`（已使用）。
- 临时 token 申请建议 `expire_in_seconds=1800`，过短会导致体验中断或频繁刷新。
- **地域合规**：若目标用户包含美国用户，必须在初始化时为该部分服务配置美国地区 API Host。

## 关键参数

### 初始化配置

| 平台 | 类型 | 必填字段 | 可选字段 |
| --- | --- | --- | --- |
| Android | `SDKConfig` | `apiHost`、`model` | `logLevel`、`logcatEnabled`、`logHandler`、`callbackTimeoutMs` |
| iOS | `OysterConfig` | `apiHost`、`model` | `logLevel`、`callbackTimeoutMs` |
| Web | `SDKConfig` | `APIHost`、`model` | `token`、`logLevel`（默认 `none`）、`streamReadyTimeout`（默认 `15000` ms） |

- Android/iOS 的 `apiHost` 形如 `llm-xxxx.cn-beijing.maas.aliyuncs.com`（百炼控制台 API Key 页复制），SDK 自动补全为 `https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}`。
- Web 的 `APIHost` **必须是裸 host**，不含 `https://`、协议头或路径；传入完整 URL、空串或带路径均同步抛 `ErrorCode.INVALID_ARGUMENT`（`10010001`）。详见 [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md)。
- `model` 空白/缺失：Android 编译期报错或 `SDKError(100002)`；Web 抛 `10010001`。API Host、model 与 token 必须同账号、同区域、同模型授权，否则网关返回 AccessDenied（Android 运行期为 `SDKError(106003)`）。

### 会话返回元数据（`StartTravelData` / `start()` 结果）

| 字段 | 说明 |
| --- | --- |
| `mode` | `adventure` / `directing` / `acting`，据此决定交互 UI |
| `creationModel` | `Simple`（默认，instruct 驱动）/ `ScriptList`（结构化剧本，`sendInstruct` 被拒绝，Android 报 `103002`） |
| `aspectRatio` | **仅 acting 非空**，`"9:16"`（默认竖屏）或 `"16:9"`；其他模式为 `null` |
| `maxExperienceTimeSec` | 本次体验最大时长，仅 adventure 生效（Web 取值 60 / 90 / 120） |
| `encryptedTravelId` / `encryptedWorldId` | 排查与服务端对账用标识 |
| `firstFrame` | 首帧图（Web 另有 `firstFrameGenerated` 事件） |

`aspectRatio` 须在 `start()` 返回后、挂载视频视图**之前**用于确定播放容器方向；未知取值等同 `null` 处理并回退到宿主默认方向。

### 状态机

- Android：`Init → Pending → Running ⇄ Paused → Completed / Failed`
- iOS：`idle → prepare → running → pausing → paused`（paused 经重连回 `prepare → running`），终态 `ended` / `failed`
- Web：`idle → prepare → running ⇄ paused → idle`

只有 `running` 才允许互动（`sendCommand` 严格限 `running`；`sendInstruct` 在 `running` 或 `paused` 可用）。`pause()` 是异步的，真正暂停以状态回调 `Paused` 为准。Web 建议先用 `travel.can(action)` 做能力门控。

## 使用方式

### 端到端链路

服务端：创建世界（`POST /openapi/v1/worlds`）→ 轮询 `build-status` 至 `ready` → 换取 `ticket`（`get-travel-credential`）→ 申请临时 API Key（`POST /api/v1/tokens`）→ 下发给客户端。**世界未 ready 不要签发凭证**。完整链路与图示见 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)。

客户端统一生命周期：**初始化 → 注入 token → 创建会话 → 挂载视频 + 订阅事件 → start → 互动 → end**。

### Android

依赖发布在 Maven Central（`cn.happyoyster:opensdk`），底层 ARTC 引擎在阿里云 Maven，两个仓库都必须声明，否则 `com.aliyun.aio:AliVCSDK_ARTC` 解析失败。

```kotlin
HappyOyster.initialize(applicationContext, SDKConfig(
    apiHost = "llm-xxxx.cn-beijing.maas.aliyuncs.com",
    model = "happyoyster-1.0-directing",
))
HappyOyster.updateToken(bailianApiKey)
HappyOyster.addListener(object : HappyOysterListener { /* onStatusChanged / onError */ })

lifecycleScope.launch {
    val travel = HappyOyster.startTravel(ticket)   // suspend，自动建连
    layout.addView(HappyOyster.attachVideo())      // 主线程，返回 SurfaceView
    HappyOyster.sendInstruct("镜头转向城堡")
    HappyOyster.endTravel()
}
```

除 `initialize`、`updateToken`、`attachVideo`、`sendCommand` 外均为 `suspend`；协程取消会传播 `CancellationException`（不转 `SDKError`），但不回滚服务端已受理的请求。方法签名与错误码见 [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md)。

### iOS

CocoaPods 分发，`HappyOysterSDK/StreamAliRTC` 与厂商二进制 `AliVCSDK_ARTC`（如 `7.11.0`）**必须同时引入**——缺失时 SDK 静默回落 Loopback，状态能走到 `running` 但黑屏不报错。

```swift
OysterStream.register()
let engine = HappyOysterEngine.shared
engine.initialize(config: OysterConfig(apiHost: "…", model: "happyoyster-1.0-adventure"))
engine.updateToken(temporaryApiKey)
let travel = try engine.createTravel(ticket: ticket)
containerView.addSubview(travel.videoView)   // SwiftUI: OysterVideoView(travel:)
// 先订阅 travel.events，再 start
let data = try await travel.start()
travel.sendCommand(OysterAdventureCommand(translation: .front, interaction: .jump))
_ = try? await travel.end()
```

入口为 `@MainActor` 单例，业务方法 `async throws`。步骤拆解见 [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md)。

### Web

```typescript
const engine = new HappyOysterEngine({ APIHost: 'open-platform.example.com', model: 'happyoyster-1.0-adventure' })
engine.updateToken(token)
const travel = engine.createTravel({ ticket, videoElement, maxExperienceTimeSec: 90 })
const off = travel.on('statusChanged', render)
try { await travel.start() } finally { off(); await travel.end() }
```

`videoElement` 必须在 `createTravel` 时传入；同一 `APIHost + model` 复用 Engine 实例，不要在 render/热路径重复 `new`。

### 操控指令节流

`sendCommand` 为 fire-and-forget，内部按 42ms（24FPS）做 latest-wins 节流：移动/视角在按住期间持续调用，松开直接停止调用即可，**不需要**发送 `none` 或 `flushCommands()`，服务端在通道静默后自行结束动作；跳跃、攻击等单次动作只调一次。

## 限制与注意事项

- **并发**：同一 App / 同一 Engine 同一时刻只允许一个 active Travel。Android 受 alirtc 限制，换 ticket 也无法并发，重复调用抛 `SDKError(103004)`（`raw` 仅含活跃 ticket 脱敏摘要）。
- **重新初始化**：仅空闲态允许。Android 在 starting/active/ending 时以 `103004` 拒绝；iOS 有进行中体验时忽略并告警，需先 `end()`。
- **回溯**：仅 directing 且状态为 `paused`，秒数取 **4 的整数倍**；acting 调用会被本地拒绝（`103003` / `103002`）。
- **ScriptList 世界**：`creationModel == ScriptList` 时 `sendInstruct` 被拒绝，剧本内容不通过 SDK 访问。
- **权限**：
  - Android：库自身仅声明 `INTERNET`；`targetSdk ≥ 33` 需宿主声明 `POST_NOTIFICATIONS`；用到 `sendCommand` 建议声明并运行时申请 `RECORD_AUDIO`（承载上行的是**静音音频流**，不录制真实音频）。`105004` 表示实时通道未就绪/发送失败，**并非缺权限的必然结果**。
  - iOS：`Info.plist` 必须配 `NSMicrophoneUsageDescription`，否则启动实时采集时崩溃；需独占麦克风时用 `pauseLocalAudioCapture()` / `resumeLocalAudioCapture()`。
- **Feature Gate**：服务端可远程关停 SDK 或强制最低版本，受控调用透出 `108001` 并主动终止进行中的体验；Web 侧拉取开关失败时 fail-open，不阻塞体验。
- **收口**：任意退出路径都要调用一次 `end()` / `endTravel()`（幂等），释放实时连接与会话资源，ticket 同时失效；退出 SDK 或切换网关时 iOS 再调 `engine.cleanup()`。
- **环境要求**：Android minSdk 24 / compileSdk 36 / JDK 11 / Kotlin 协程 / `arm64-v8a`、`armeabi-v7a`；iOS 15.0+ / Swift `async-await` / 主线程；三端均需公网可达。

> **注意**：Playground 体验包的设备门槛（Android 8.0 及以上真机，见 [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md)）高于 SDK 自身的 minSdk 24（Android 7.0），两者不是同一约束，集成时以 SDK 环境要求为准。

> **注意**：Android 文档将 Bearer 描述为「百炼网关 API Key」（Demo 可直接用主 Key），iOS/Web 文档则明确要求「服务端签发的百炼临时 API Key」。二者本质相同，但生产环境应统一按临时短期 token 实施，切勿把长期 API Key 打包进客户端或写入代码仓库。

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


