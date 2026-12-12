# world model api reference client sdk

HappyOyster 客户端 SDK 用于在 App / 网页中进入由世界模型实时生成的「世界」，完成「开始体验（Travel）→ 实时视频播放 → 实时互动 → 结束」的闭环。SDK 只负责客户端会话编排与视频流接入，世界的创建、就绪轮询与凭证签发全部由业务服务端通过 Open API 完成。目前提供 Android、iOS、Web 三端实现，入口与命名略有差异，但鉴权模型、模式能力矩阵和生命周期语义一致。

## 支持的模型与体验模式

模型按体验模式拆分，`model` 为必填、无默认值，且必须与所用 Open API 入口、账号、区域一致：

| 模型名 | 模式 | 交互方式 |
| --- | --- | --- |
| `happyoyster-1.0-adventure` | 世界探索（adventure） | 方向 / 视角 / 动作控制指令 |
| `happyoyster-1.0-directing` | 实时导演（directing） | 文本指令驱动剧情 |
| `happyoyster-1.0-acting` | 角色演绎（acting） | 文本指令驱动人物演绎，画幅由服务端固定 |

各模式可用能力（详见 [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md)）：

| 能力 | adventure | directing | acting |
| --- | --- | --- | --- |
| `sendCommand`（方向/视角/动作） | 支持（仅 running） | 不支持 | 不支持 |
| `sendInstruct`（文本指令） | 不支持 | 支持（running / paused） | 支持（非 ScriptList） |
| `pause` / `resume` | 不支持 | 支持 | 支持 |
| `rewind`（回溯） | 不支持 | 支持（仅 paused） | **不支持，应隐藏入口** |
| `maxExperienceTimeSec` | 生效 | 忽略 | 忽略 |
| `end` | 支持 | 支持 | 支持 |

> **注意**：[Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) 只描述了「漫游 / 导演」两种模式，未覆盖 acting（角色演绎）。以三端 API 参考中的三模式能力矩阵为准。

## 三端入口与环境要求

| 平台 | 入口 | 语言 / 并发 | 最低环境 | 分发 |
| --- | --- | --- | --- | --- |
| Android | 单例 `HappyOyster` | Kotlin，业务方法为 `suspend` | minSdk 24 / compileSdk 36 / JDK 11 字节码；`arm64-v8a`、`armeabi-v7a` | Maven Central `cn.happyoyster:opensdk` + 阿里云 Maven（ARTC） |
| iOS | `HappyOysterEngine.shared` + `OysterTravel` | Swift `async/await`，`@MainActor` | iOS 15.0+ | CocoaPods `HappyOysterSDK`（`/UI`、`/StreamAliRTC`）+ `AliVCSDK_ARTC` |
| Web | `new HappyOysterEngine(config)` + `Travel` | TypeScript / Promise | 支持 RTC 的浏览器 | npm `@happy-oyster/js-sdk` |

三端索引见 [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md)。

关键依赖坑点：

- Android SDK 为瘦 AAR，不内嵌第三方依赖，**必须同时声明阿里云 Maven 仓库**，否则 `com.aliyun.aio:AliVCSDK_ARTC` 解析失败。
- iOS 引入 `HappyOysterSDK/StreamAliRTC` 时 `AliVCSDK_ARTC`（如 `7.11.0`）为必需；缺失会静默回落 Loopback——状态能走到 `running` 但**黑屏且不报错**。
- Web 的 `videoElement` 必须在 `createTravel()` 时传入，DOM 未就绪不要创建 Travel。

## 关键参数

### 初始化配置

| 字段 | Android `SDKConfig` | iOS `OysterConfig` | Web `SDKConfig` | 说明 |
| --- | --- | --- | --- | --- |
| API Host | `apiHost`（必填） | `apiHost`（必填） | `APIHost`（必填） | Android/iOS 形如 `llm-xxxx.cn-beijing.maas.aliyuncs.com`；Web **只传裸 host**，不得含协议头或路径 |
| 模型 | `model`（必填） | `model`（必填） | `model`（必填） | 含版本的完整模型名，无默认值 |
| 日志 | `logLevel` / `logcatEnabled` / `logHandler` | `logLevel`、`OysterLog` | `logLevel`（默认 `none`） | 生产建议 `warn` / `none` |
| 超时 | `callbackTimeoutMs` | `callbackTimeoutMs` | `streamReadyTimeout`（默认 15000ms） | 信令回调 / 视频可播放等待超时 |
| token | `updateToken(token)` | `updateToken(_:)` | 构造参数 `token` 或 `updateToken()` | 只保存最新一个，不持久化、不刷新 |

Android / iOS 的请求地址由 SDK 拼接，无需自行组装：

```text
https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}
```

### 会话返回元数据

`startTravel()` / `start()` 返回（Android `StartTravelData`、Web `StartTravelResult`）：

- `mode`：`adventure` / `directing` / `acting`，决定交互 UI。
- `creationModel`：`Simple`（默认，instruct 驱动）/ `ScriptList`（结构化剧本，**调用 `sendInstruct` 会被拒绝**）。
- `aspectRatio`：形如 `9:16` / `16:9`，**仅 acting 非空**，其他模式为 `null`；未知取值应等同 `null` 回退到宿主默认方向。必须在挂载视频视图**之前**据此确定播放容器方向。
- `maxExperienceTimeSec`：本次体验最大时长，仅 adventure 生效（Web 接入指南给出 60 / 90 / 120）。
- `encryptedTravelId` / `encryptedWorldId`：排查与服务端对账用标识。

### 操控指令

`AdventureCommand` / `OysterAdventureCommand` 含 `translation`、`rotation`、`interaction` 三字段。iOS 侧 `sendCommand` 内部按 42ms（24FPS）做 latest-wins 节流：单次动作（跳跃、攻击）只调一次；移动与视角在按住期间持续调用，松开直接停止调用，**不需要发送 `none` 或调用 `flushCommands()`**，服务端在通道不再收到消息后自行结束动作。

## 鉴权：双凭证模型

SDK 不获取、不刷新任何凭证，两类凭证不可混用（见 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)）：

| 凭证 | 来源 | 注入方式 | 用途 |
| --- | --- | --- | --- |
| 百炼临时 API Key（token） | 业务服务端代申请后下发 | `updateToken()` | 以 HTTP Bearer 携带，用于所有网关请求（含 start） |
| 一次性体验凭证 `ticket` | 服务端调用 `get-travel-credential` 换取 | `startTravel(ticket)` / `createTravel(ticket:)` / `createTravel({ticket})` | 单次入房，用完即失效 |

服务端侧典型链路：

1. `POST /openapi/v1/worlds` 创建世界 → 返回 `encryptedWorldId`、`status`、`firstFrame`
2. `GET /openapi/v1/worlds/build-status` 轮询至 `status === ready`
3. `POST /openapi/v1/worlds/get-travel-credential` 换取 `ticket`（iOS 文档：前缀 `tk_`，有效期 30 分钟，一次性）
4. `POST /api/v1/tokens?expire_in_seconds=1800` 申请临时 API Key
5. 下发 `token` + `ticket` 给客户端，进入 SDK 启动流程

要点：主 API Key / AK 只驻留服务端；世界未 ready 不要签发 ticket；token 过期时重新申请并 `updateToken`，**而不是重新换取 ticket**；ticket 失效由六位服务端 code 透传（`401010` 无效/过期、`401011` 已使用）。

> **注意**：[HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) 的凭证表把 HTTP token 描述为「长期、需续期」，而 API 参考明确要求它必须是**百炼侧签发的短时效临时 API Key**（自有业务服务 token 不可用）。以 API 参考与安全建议为准。

> **注意**：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) 的「快速开始」示例仍写 `model = "happyoyster-1.0"`，与同文及 API 参考要求的拆分模型名（`-directing` / `-acting` / `-adventure`）不一致。该示例应视为过时写法，实际必须传拆分后的模型名。

## 使用方式

### Android

```kotlin
// 1) 初始化（建议 Application.onCreate）
HappyOyster.initialize(applicationContext, SDKConfig(
    apiHost = "llm-xxxx.cn-beijing.maas.aliyuncs.com",
    model = "happyoyster-1.0-directing",
))
// 2) 注入 Bearer
HappyOyster.updateToken(tokenFromYourBackend)
// 3) 先注册监听，用 onStatusChanged 门控互动能力
HappyOyster.addListener(object : HappyOysterListener {
    override fun onStatusChanged(status: TravelStatusValue) { /* Running 才允许互动 */ }
    override fun onError(error: SDKError) { /* 统一错误处理 */ }
})
// 4) 开始体验 → 挂载视图 → 互动 → 结束
val travel = HappyOyster.startTravel(ticket)   // suspend
// 依据 travel.aspectRatio 定方向后再 attachVideo()（主线程）
HappyOyster.sendInstruct("镜头转向城堡")
HappyOyster.endTravel()
```

`initialize`、`updateToken`、`attachVideo`、`sendCommand` 为普通方法（后两者主线程调用），其余业务方法为 `suspend`，失败抛 `SDKError`；协程取消会原样传播 `CancellationException`，且不回滚服务端已受理的请求。

### iOS

```swift
OysterStream.register()                        // 出画面的唯一入口，App 启动时一次
let engine = HappyOysterEngine.shared
engine.initialize(config: OysterConfig(apiHost: "…", model: "happyoyster-1.0-adventure"))
engine.updateToken(token)
let travel = try engine.createTravel(ticket: ticket)   // 尚未建连
containerView.addSubview(travel.videoView)             // SwiftUI: OysterVideoView(travel:)
let task = Task { for await e in travel.events { /* statusChanged / error */ } }
let data = try await travel.start()
travel.sendCommand(OysterAdventureCommand(translation: .front, interaction: .jump))
_ = try? await travel.end(); task.cancel()
```

切换模式只需在空闲时用对应 `model` 再 `initialize()` 一次，无需 `cleanup()`，已注入 token 保留；有进行中体验时该调用被忽略并告警。退出 SDK / 切换网关时调用 `await engine.cleanup()`。

### Web

```typescript
const engine = new HappyOysterEngine({
  APIHost: 'open-platform.example.com',
  model: 'happyoyster-1.0-adventure',
  logLevel: 'warn',
})
engine.updateToken(token)
const travel = engine.createTravel({ ticket, videoElement, maxExperienceTimeSec: 90 })
const offStatus = travel.on('statusChanged', s => {/* 驱动 UI */})
const offError = travel.onError(e => { if (isSdkError(e)) console.error(e.code, e.message) })
try {
  await travel.start()
  // running 后用 travel.can(action) 判断再开放操控 / 文本输入
} finally { offStatus(); offError(); await travel.end() }
```

Web 额外提供 `on('travelInfoReady')`（RTC 播放前即可拿到会话元信息）、`on('firstFrameGenerated')`（首帧占位图）、`getInfo()`、`can(action)`，以及 `ErrorCode` / `isSdkError` 导出。

### 状态机

| 平台 | 状态序列 |
| --- | --- |
| Android | `Init → Pending → Running ⇄ Paused → Completed`，失败为 `Failed` |
| iOS | `idle → prepare → running → pausing → paused`（paused 经重连回 `prepare → running`），终态 `ended` / `failed` |
| Web | `idle → prepare → running ⇄ paused → idle`（`end()` 后） |

`pause` 为异步受理，**真正暂停以状态回调 `Paused` 为准**；`resume` 内部含重试退避；`rewind` 仅在 paused 下可用（Android 要求秒数取 4 的整数倍，回溯成功后服务端自动恢复）。

> **注意**：三端状态枚举命名不统一（Android `Completed`、iOS `ended`、Web 回到 `idle`），跨端封装状态机时不要直接字符串对齐，应各自映射到宿主统一状态。

## 错误码

| code | 平台 | 含义与处理 |
| --- | --- | --- |
| `100001` | Android | SDK 未初始化 |
| `100002` | Android | `SDKConfig.model` 为空白，同步失败，不创建 runtime、不发网络请求 |
| `101002` | Android | Bearer Key 过期/无效 → 重新获取并 `updateToken`，不要重换 ticket |
| `103002` | Android / iOS | 模式不支持该调用（如 acting 回溯、ScriptList 下 `sendInstruct`） |
| `103003` | iOS | 当前状态不允许该调用（如非 paused 回溯） |
| `103004` | Android | 已有 Travel 在 starting/active/ending，拒绝并发 start 或重新初始化；`raw` 仅含脱敏 ticket 摘要 |
| `105004` | Android | 实时通道未就绪 / 发送失败（DataChannel 中断等），**不等于缺少权限** |
| `106003` | Android | 网关 AccessDenied：核对 API Host、model、API Key 的账号 / 区域 / 模型授权 |
| `108001` | iOS | Feature Gate 远程关停或版本过低，受控调用被拒、进行中体验被终止，`raw` 含原因 |
| `401010` / `401011` | 服务端透传 | ticket 无效/过期、ticket 已使用 |
| `10010001` | Web | `ErrorCode.INVALID_ARGUMENT`：`APIHost` 带协议/路径、`model` 空白、类型非法等同步抛出 |

> **注意**：Android/iOS 使用 6 位 SDK 错误码，Web 使用 8 位（如 `10010001`），两套编码不可互相套用；跨端统一日志时需按平台区分。

## 限制与注意事项

- **单并发**：同一 App / 同一 Engine 同一时刻只允许一个 active Travel（Android 受 alirtc 限制，换 ticket 也无法并发）。开始新体验前先 `end()`。
- **model 与 world mode 必须匹配**：SDK 不会提前校验，也无法从 ticket 推断模型；不一致会在 `start()` 阶段失败。切换模式需重新初始化（Android 要求 idle；iOS/Web 要求先结束当前体验）。
- **权限差异**：
  - Android：库自身仅声明 `INTERNET`；`targetSdk ≥ 33` 宿主需声明 `POST_NOTIFICATIONS`；使用 `sendCommand` 时**建议**声明并运行时申请 `RECORD_AUDIO`（上行通过静音音频流承载，不录制真实音频，非硬前置）。
  - iOS：`Info.plist` **必须**配置 `NSMicrophoneUsageDescription`，否则启动实时采集会崩溃；需独占麦克风时用 `pauseLocalAudioCapture()` / `resumeLocalAudioCapture()`。
- **地域合规**：若目标用户包含美国用户，必须为这些用户配置美国地区 API Host，配置正确性由开发者负责。
- **资源收口**：`end()` 幂等，任意退出路径（含异常、页面卸载）都必须收口到它；Web 需同时取消事件订阅，iOS 需取消 `events` 迭代 Task。
- **Feature Gate**：设置 token 后 SDK 会拉取远程开关，可远程关停或强制升级；Web 在请求失败时 fail-open，不阻塞体验。
- **不暴露的能力**：World 的创建与管理、底层 RTC 连接细节均由服务端或 SDK 内部处理，客户端无 World 管理接口。
- **Playground 仅用于体验验证**：国内版 APK 需 Android 8.0+ 真机、手机号验证码登录，创建与体验消耗积分且不支持自行充值，不能作为集成方案参考。

## 来源文档

- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)
- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)


