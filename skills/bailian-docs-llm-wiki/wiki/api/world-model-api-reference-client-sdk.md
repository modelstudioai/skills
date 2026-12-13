# world model api reference client sdk

HappyOyster 世界模型客户端 SDK 提供 Android、iOS、Web 三端实现，负责客户端侧的 Travel（一次实时体验）会话管理、实时视频拉流渲染与互动指令发送。世界的创建、就绪轮询、体验凭证（ticket）与临时 API Key 的签发均由业务服务端通过 Open API 完成，SDK 不涉及。三端共享同一套「双凭证 + 单会话 + 按模式分能力」的模型，但语言范式、状态命名与错误码位数存在差异。

## 文档入口

| 平台 | 接入指南 | API 参考 |
| --- | --- | --- |
| Android | [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) | [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) |
| iOS | [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) | [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) |
| Web | [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) | [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) |

Android 侧另有面向体验者的 [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md)（APK 安装、手机号验证码登录、积分消耗与建议体验路径），不属于集成文档。

## 支持的模型与模式

模型按体验模式拆分为独立的网关应用路由，`model` 为**必填、无默认值**参数：

- `happyoyster-1.0-adventure`（世界探索）
- `happyoyster-1.0-directing`（实时导演）
- `happyoyster-1.0-acting`（角色演绎）

一次初始化只服务一种 mode 的世界；ticket 必须在该世界 mode 对应的模型路由下签发，否则 start 阶段失败。SDK 不会根据 ticket 推断模型，`mode` 只能在 start 返回值中获知。

各模式能力矩阵（以 [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) 为准，三端一致）：

| 能力 | adventure | directing | acting |
| --- | --- | --- | --- |
| `sendCommand`（方向/视角/动作） | 支持（仅 running） | 不支持 | 不支持 |
| `sendInstruct`（文本指令） | 不支持 | 支持 | 支持 |
| `pause` / `resume` | 不支持 | 支持 | 支持 |
| `rewind` | 不支持 | 支持（仅 paused） | **不支持，需隐藏入口** |
| `end` | 支持 | 支持 | 支持 |
| `maxExperienceTimeSec` | 生效 | 忽略 | 忽略 |

补充约束：

- `creationModel == ScriptList`（结构化剧本世界）时 `sendInstruct` 被拒绝；`Simple` 为默认值，adventure 世界归一化为该值。
- `aspectRatio` 仅 acting 非空（`"9:16"` 默认 / `"16:9"`），用于确定播放容器方向；未知取值须按 `null` 回退到宿主默认方向。
- `rewind` 的秒数取 **4 的整数倍**，回溯成功后服务端自动恢复播放。

> **注意**：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) 的「快速开始」代码示例仍写作 `model = "happyoyster-1.0"`，与同文鉴权章节及 API 参考要求的拆分模型名（`-directing` / `-acting` / `-adventure`）不一致。以拆分后的模型名为准，示例代码属过时写法。

## 关键参数

### 双凭证

| 凭证 | 来源 | 注入方式 | 生命周期 |
| --- | --- | --- | --- |
| 百炼临时 API Key（Bearer token） | 业务服务端调用 `POST /api/v1/tokens?expire_in_seconds=1800` 换取后下发 | `updateToken(token)` | SDK 只存最新一个，不持久化、不刷新；过期后重新换取并再次注入 |
| Travel ticket | 业务服务端调用 `POST /openapi/v1/worlds/get-travel-credential` | `startTravel(ticket)` / `createTravel(ticket:)` / `createTravel({ticket})` | 前缀 `tk_`，有效期 30 分钟，**一次性**，体验结束或过期即失效 |

两者不可混用：token 过期应重新 `updateToken`，而不是重新换 ticket；ticket 失效错误由六位服务端 code 透传（`401010` 无效/过期、`401011` 已使用）。主 API Key 与 AK/签名密钥只驻留服务端，禁止打包进客户端。

### 初始化配置

| 平台 | 类型 | 必填 | 可选 |
| --- | --- | --- | --- |
| Android | `SDKConfig` | `apiHost`、`model` | `logLevel`、`logcatEnabled`、`logHandler`、`callbackTimeoutMs` |
| iOS | `OysterConfig` | `apiHost`、`model` | `logLevel`、`callbackTimeoutMs` |
| Web | `SDKConfig` | `APIHost`、`model` | `token`、`logLevel`（默认 `none`）、`streamReadyTimeout`（默认 `15000` ms） |

- Android/iOS 的 `apiHost` 形如 `llm-xxxx.cn-beijing.maas.aliyuncs.com`（百炼控制台 API Key 页复制），SDK 自动补全为 `https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}`。
- Web 的 `APIHost` 必须是**裸 host**，不含协议头与路径；传入完整 URL、空串或带路径均同步抛 `ErrorCode.INVALID_ARGUMENT`（`10010001`）。
- `model` 为空白：Android 同步抛 `SDKError(100002)`（`raw = "SDKConfig.model must not be blank"`），不创建 runtime、不发网络请求；Web 抛 `10010001`。

> **注意**：Web 文档中的 `APIHost` 示例为 `open-platform.example.com`（开放平台裸 host），Android/iOS 则要求百炼 API Host（`llm-xxxx.<region>.maas.aliyuncs.com`）。接入时以对应平台文档为准，并确保业务服务端与 SDK 指向同一环境、同账号、同区域，否则网关返回 AccessDenied（Android 运行期表现为 `SDKError(106003)`）。

### 会话级参数

- `maxExperienceTimeSec`：仅 adventure 生效；Web 文档给出取值 `60 / 90 / 120`。
- `videoElement`：Web 必须在 `createTravel` 时传入；Android 用 `attachVideo()` 返回 `SurfaceView`，iOS 用 `travel.videoView` / `OysterVideoView(travel:)`。
- start 返回元数据：`mode`、`creationModel`、`aspectRatio`、`maxExperienceTimeSec`、`encryptedTravelId` / `encryptedWorldId`、`firstFrame`（Web）。

## 使用方式

统一生命周期：**初始化 → 注入 token → 创建/开始会话 → 挂载视频并订阅事件 → 互动 → end**。事件订阅必须在 start 之前完成，避免漏掉早期状态。

### Android（Kotlin 协程）

入口为单例 `HappyOyster`；除 `initialize`、`updateToken`、`attachVideo`、`sendCommand` 外均为 `suspend`，失败抛 `SDKError`。

```kotlin
HappyOyster.initialize(applicationContext, SDKConfig(
    apiHost = "llm-xxxx.cn-beijing.maas.aliyuncs.com",
    model = "happyoyster-1.0-directing",
))
HappyOyster.updateToken(temporaryApiKey)
HappyOyster.addListener(object : HappyOysterListener {
    override fun onStatusChanged(status: TravelStatusValue) { /* 门控互动能力 */ }
    override fun onError(error: SDKError) { /* 统一错误处理 */ }
})
lifecycleScope.launch {
    val travel = HappyOyster.startTravel(ticket)   // 自动建连
    // 依据 travel.mode / creationModel / aspectRatio 决定 UI 与播放方向
    HappyOyster.sendInstruct("镜头转向城堡")
    HappyOyster.endTravel()
}
```

依赖：`cn.happyoyster:opensdk:<version>`（Maven Central）**加**阿里云 Maven `https://maven.aliyun.com/repository/public`（ARTC 传递依赖）。SDK 为瘦 AAR，缺少阿里云仓库会导致 `com.aliyun.aio:AliVCSDK_ARTC` 解析失败。环境：minSdk 24、compileSdk 36、JDK 11 字节码、`arm64-v8a` / `armeabi-v7a`。

### iOS（Swift async/await）

入口 `HappyOysterEngine.shared` + 会话句柄 `OysterTravel`，公开接口 `@MainActor`，iOS 15.0+。

```swift
OysterStream.register()                       // 出画面唯一入口，App 启动时调用
let engine = HappyOysterEngine.shared
engine.initialize(config: OysterConfig(apiHost: "…", model: "happyoyster-1.0-adventure"))
engine.updateToken(token)
let travel = try engine.createTravel(ticket: ticket)   // 尚未建连
containerView.addSubview(travel.videoView)
let eventTask = Task { for await e in travel.events { /* statusChanged / error */ } }
let data = try await travel.start()
travel.sendCommand(OysterAdventureCommand(translation: .front, interaction: .jump))
_ = try? await travel.end(); eventTask.cancel()
```

CocoaPods：`HappyOysterSDK`（Core + World 聚合）、可选 `HappyOysterSDK/UI`、`HappyOysterSDK/StreamAliRTC`，并**必须**自行引入 `AliVCSDK_ARTC`（文档示例锁定 `7.11.0`，SDK 版本示例 `1.0.3`）。缺失 ARTC 时 SDK 静默回落 Loopback：状态能走到 `running` 但**黑屏不报错**。

`sendCommand` 为 fire-and-forget，内部按 42 ms（24 FPS）做 latest-wins 节流：单次动作调用一次，移动/视角在按住期间持续调用、松开即停止调用，无需发送 `none` 或 `flushCommands()`。

### Web（TypeScript）

```typescript
const engine = new HappyOysterEngine({ APIHost: "…", model: "happyoyster-1.0-adventure", logLevel: "warn" });
engine.updateToken(token);
const travel = engine.createTravel({ ticket, videoElement, maxExperienceTimeSec: 90 });
const offStatus = travel.on("statusChanged", render);
const offError = travel.onError(handle);
try { await travel.start(); /* travel.can(action) 门控后 sendCommand / sendInstruct */ }
finally { offStatus(); offError(); await travel.end(); }
```

同一 `APIHost + model` 复用 Engine，勿在 render/热路径重复 `new`。事件还包括 `travelInfoReady`（早于 RTC 播放拿到元信息）与 `firstFrameGenerated`（首帧占位图）。`getInfo()` 未返回时为 `null`，`can(action)` 用于判断当前是否允许某动作。

服务端链路：创建世界 `POST /openapi/v1/worlds` → 轮询 `GET /openapi/v1/worlds/build-status` 至 `ready` → 签发 ticket → 申请临时 token → 下发前端。世界未 ready 不要签发凭证。

## 状态与错误

| 平台 | 状态枚举 |
| --- | --- |
| Android | `Init / Pending / Running / Paused / Failed / Completed` |
| iOS | `idle / prepare / running / pausing / paused / ended / failed` |
| Web | `idle → prepare → running ⇄ paused → idle` |

常见错误码（Android/iOS 为六位，服务端 ticket 错误原样透传）：

| code | 含义与处理 |
| --- | --- |
| `100001` | SDK 未初始化 |
| `100002` | `model` 空白，初始化同步失败 |
| `101002` | Bearer token 过期/无效 → 重新获取并 `updateToken` |
| `103002` | 模式/创建模型不支持该调用（如 ScriptList 下 `sendInstruct`、acting 下 `rewind`） |
| `103003` | 当前模式不支持该接口（如 adventure 的 pause/resume/rewind） |
| `103004` | 已有进行中 Travel，拒绝并发 start / 重新 initialize；`raw` 仅含活跃 ticket 脱敏摘要 |
| `105004` | 实时通道未就绪/发送失败（DataChannel 中断等），**非缺少录音权限的必然结果** |
| `106003` | 网关 AccessDenied：核对 API Host、model、API Key 的账号/区域/模型授权 |
| `108001` | Feature Gate 远程关停或版本过低，`raw` 带禁用原因；进行中体验会被主动终止 |
| `401010` / `401011` | ticket 无效/过期 / 已使用 |
| `10010001` | Web `ErrorCode.INVALID_ARGUMENT`，入参非法同步抛出 |

> **注意**：Android/iOS 使用六位错误码（如 `103002`），Web 使用八位（如 `10010001`），跨端复用错误处理逻辑时需分别映射，不要直接比较数值。同样，终态命名 Android 为 `Completed`、iOS 为 `ended`、Web 回到 `idle`。

## 限制与注意事项

- **单并发会话**：同一 App / 同一 Engine 同时只允许一个 active Travel（底层 alirtc 限制，换 ticket 也无法并发）。切换模型或 host 前必须先 `end`；Android 仅 idle 时允许重新 `initialize`，iOS 有进行中体验时 `initialize` 被忽略并告警。
- **暂停是异步的**：`pauseTravel()` 受理不代表已暂停，须以 `onStatusChanged(Paused)` 为准；paused 下仍可 `sendInstruct`。`resumeTravel()` 内部含 3 次重试退避。
- **权限差异**：
  - Android：库自身仅声明 `INTERNET`，不含录音/摄像头权限；`targetSdk ≥ 33` 需宿主声明 `POST_NOTIFICATIONS`；使用 `sendCommand` 时**建议**声明并运行时申请 `RECORD_AUDIO`（上行通道走一路静音音频流，不录制真实音频，非硬前置）。
  - iOS：`Info.plist` **必须**配置 `NSMicrophoneUsageDescription`，否则启动实时采集时崩溃；需独占麦克风时用 `pauseLocalAudioCapture()` / `resumeLocalAudioCapture()`。

> **注意**：Android 文档明确「不向远端发送真实音频、`RECORD_AUDIO` 非硬前置」，而 iOS 文档要求双向音视频通道且缺少麦克风用途描述会崩溃。两端权限策略不可互相套用。

- **画幅方向时机**：acting 需在 start 返回后、把视频视图挂进布局**之前**确定容器方向（SDK 在宿主挂载后才绑定渲染远端流）。
- **取消语义**：Android 协程取消会取消仍在进行的 HTTP 请求并原样传播 `CancellationException`（不转 `SDKError`），但服务端已受理的请求不会回滚。
- **收口 end**：`end()` 幂等，任意退出路径（含异常、页面卸载）都必须调用，否则会话资源与 ticket 状态无法释放。
- **地域合规**：若目标用户包含美国用户，必须在初始化时为这些用户配置美国地区 API Host，配置责任由开发者承担。
- **Feature Gate**：设置 token 后 SDK 会拉取远程开关；Web 在请求失败时 fail-open 不阻塞体验，被禁用时受控调用返回 `108001`。

> **注意**：Playground 体验指南要求 Android 8.0 及以上真机，而 SDK 集成要求 minSdk 24（Android 7.0）。前者是体验 App 的运行门槛，不是 SDK 的最低支持版本。

## 来源文档

- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)


