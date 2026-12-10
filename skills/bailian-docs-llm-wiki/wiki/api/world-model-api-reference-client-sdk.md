# world model api reference client sdk

HappyOyster 客户端 SDK 用于在 Android、iOS 和 Web 端接入 AI 世界模型的实时互动视频体验，覆盖「进入世界 → 实时播放 → 互动 → 过程控制 → 结束」的完整会话链路。SDK 只负责客户端侧的 Travel 会话管理与视频流接入，世界的创建与管理由业务服务端通过 OpenAPI 完成。本文汇总三端 SDK 的模型取值、鉴权模型、关键参数与模式差异，供集成方快速定位对应平台的详细文档。

## 平台与文档入口

[客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) 下按平台分为三个子目录，每个平台均提供「接入指南 + API 参考」两份文档：

| 平台 | 包 / 入口 | 语言与并发模型 | 最低环境 |
| --- | --- | --- | --- |
| Android | `cn.happyoyster:opensdk`（Maven Central），单例 `HappyOyster` | Kotlin，业务方法为 `suspend` | minSdk 24（Android 7.0）、compileSdk 36、JDK 11 字节码目标 |
| iOS | `pod 'HappyOysterSDK'`（CocoaPods Trunk），单例 `HappyOysterEngine.shared` | Swift `async/await`，公开接口 `@MainActor` | iOS 15.0+ |
| Web | `@happy-oyster/js-sdk`，`new HappyOysterEngine(config)` | TypeScript / Promise | 现代浏览器，需 `<video>` 元素 |

- Android：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md)、[HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md)
- iOS：[HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md)、[HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md)
- Web：[HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)、[HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md)

另有 [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md)，提供国内版 APK（手机号验证码登录、积分制），可在不写代码的情况下走完浏览、创建世界、实时体验的完整路径，适合先对齐产品形态再动手集成。

## 支持的模型与体验模式

### 模型标识

模型按体验模式拆分为三条独立的网关应用路由，初始化时通过必填、无默认值的 `model` 指定：

- `happyoyster-1.0-adventure`（世界探索）
- `happyoyster-1.0-directing`（实时导演）
- `happyoyster-1.0-acting`（角色演绎）

一次初始化只服务一种 mode 的世界；`ticket` 由服务端在「该世界 mode 对应的模型」路由下签发，客户端 `start()` 会把它发往当前 `model` 那条路由，两者不一致时启动失败。SDK **不会**根据 ticket 或返回的 `mode` 自动推断/切换模型。切换到另一种 mode 前，需在空闲状态用对应模型重新初始化（Android/iOS 无需重新 `updateToken`，Web 则使用目标配置的另一个 Engine 实例）。

> **注意**：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) 的「快速开始」代码示例中仍写作 `model = "happyoyster-1.0"`，与同文正文及 API 参考中「按模式拆分后的模型名」描述不一致，属于过时示例。请以拆分后的三个模型名为准。

### 模式能力矩阵

以 `start()` 返回的 `mode` 决定交互 UI：

| 能力 | adventure（世界探索） | directing（实时导演） | acting（角色演绎） |
| --- | --- | --- | --- |
| `sendCommand`（方向/视角/动作） | 支持（仅 running） | 不支持 | 不支持 |
| `sendInstruct`（文本指令） | 不支持 | 支持 | 支持（`ScriptList` 除外） |
| `pause` / `resume` | 不支持 | 支持 | 支持 |
| `rewind`（回溯） | 不支持 | 支持（仅 paused） | **不支持，请隐藏入口** |
| `maxExperienceTimeSec` | 生效 | 忽略 | 忽略 |
| `aspectRatio` | `null` | `null` | `"9:16"`（默认）/ `"16:9"` |
| `end` | 支持 | 支持 | 支持 |

`creationModel` 表示世界的剧本管理方式：`Simple`（默认，instruct 驱动，世界探索类世界归一化为此值）与 `ScriptList`（结构化剧本）。`ScriptList` 下调用 `sendInstruct` 会被本地拒绝（Android `103002`）。

## 鉴权模型：两类凭证不可混用

三端一致采用双凭证模型，SDK **不获取、不刷新、不持久化**任何凭证：

| 凭证 | 来源 | 用途 | 注入方式 |
| --- | --- | --- | --- |
| HTTP 鉴权 token（百炼临时 API Key） | 业务服务端签发短效 Key | SDK 请求网关的通用 Bearer 鉴权 | Android `updateToken(token)` / iOS `updateToken(_:)` / Web `updateToken(token)` 或构造参数 |
| 一次性 ticket | 服务端调 `get-travel-credential` 换取后下发 | 仅用于一次体验，用完即失效 | Android `startTravel(ticket)` / iOS `createTravel(ticket:)` / Web `createTravel({ ticket })` |

要点：

- ticket 前缀 `tk_`，有效期 **30 分钟**，一次性；体验结束（正常或异常）或过期后即失效。
- token 过期时**重新申请并 `updateToken`**，而不是重新换取 ticket。Android 抛 `SDKError(101002)`；ticket 级错误由六位服务端 code 原样透传（`401010` 无效/过期、`401011` 已使用）。
- AK、签名密钥、主 API Key 只驻留业务服务端，客户端永不接触。验证/Demo 阶段可临时用主 Key 跑通，生产必须换成短期 token。
- 临时 token 有效期建议不要过短（Web 接入指南示例为 `expire_in_seconds=1800`），否则可能无法完成整套体验或频繁刷新。

## 关键参数

### 初始化配置

| 字段 | Android `SDKConfig` | iOS `OysterConfig` | Web `SDKConfig` |
| --- | --- | --- | --- |
| 网关地址 | `apiHost`（必填） | `apiHost`（必填） | `APIHost`（必填，**裸 host**，不含协议头与路径） |
| 模型 | `model`（必填，无默认值） | `model`（必填，无默认值） | `model`（必填，无默认值） |
| 日志 | `logLevel` / `logcatEnabled` / `logHandler` | `logLevel`，或 `OysterLog.setMinimumLevel` / `setHandler` | `logLevel`（默认 `none`） |
| 超时 | `callbackTimeoutMs` | `callbackTimeoutMs` | `streamReadyTimeout`（默认 `15000` ms） |

Android/iOS 的 `apiHost` 形如 `llm-xxxx.cn-beijing.maas.aliyuncs.com` 或 `[workspace-id].[region].maas.aliyuncs.com`，从百炼控制台 API Key 页复制；SDK 自动补全为：

```text
https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}
```

`apiHost`、`model` 与注入的 API Key 必须匹配同一账号、区域与模型授权，否则网关返回 AccessDenied（Android 运行期 `SDKError(106003)`，原文见 `raw`）。

> **注意**：Web 的 `APIHost` 明确要求裸 host（如 `open-platform.example.com`），传入带 `https://` 或路径的字符串会同步抛 `ErrorCode.INVALID_ARGUMENT`（`10010001`）；而 Android/iOS 文档给出的示例是百炼 MaaS 域名。三端示例域名形态不同，请以各自平台文档与实际服务环境为准，不要跨端照抄。

### 会话与交互参数

- `maxExperienceTimeSec`：限制单次体验最大时长，**仅 adventure 生效**。Web 接入指南给出可选值 `60 / 90 / 120`。
- `rewind(toSec:)` / `rewindTravel(rewindToSec)`：仅 directing 且状态为 paused；Android 要求秒数取 **4 的整数倍**，回溯成功后服务端自动恢复。
- `AdventureCommand`：含 `translation` / `rotation` / `interaction` 三字段。iOS 内部按 42ms（24FPS）做 latest-wins 节流——移动/视角在按住期间持续调用，松开直接停止调用即可，**不需要**发送 `none` 或调用 `flushCommands()`，服务端在通道静默后自行结束动作；单次动作（跳跃、攻击等）只调一次。
- `aspectRatio`：仅 acting 非空。请在 `start()` 返回后、把视频视图挂进布局**之前**据此确定容器方向；SDK 原样保留未知取值，宿主须把不认识的值等同 `null` 处理并回退默认方向。

### 状态机

- Android `TravelStatusValue`：`Init / Pending / Running / Paused / Failed / Completed`，基本生命周期 `init → pending → running → completed`，`running ⇄ paused` 可多次循环。
- iOS `OysterTravelStatus`：`idle → prepare → running → pausing → paused`（paused 经重连回 `prepare → running`），终态 `ended` / `failed`。
- Web：`idle ──start()──► prepare ──video 可播放──► running ⇄ paused ──end()──► idle`。

> **注意**：三端状态枚举命名并不统一（Android `Completed`、iOS `ended`、Web 回到 `idle`），跨端封装统一状态机时需自行做映射，不要假设字面量一致。

暂停是**异步**的：受理成功不代表已暂停，须以 `onStatusChanged(Paused)` / `statusChanged` 为准。`resume` 在 Android 内部含 3× 重试退避。

## 使用方式

### 通用生命周期

```text
注册流引擎(iOS) → initialize → updateToken → createTravel/startTravel
→ 挂载视频 + 订阅事件 → start → 按 mode 互动 → end
```

事件订阅务必在 `start()` **之前**完成，避免漏掉早期状态。`end()` 幂等，**任意退出路径都要收口到它**：断开实时连接、停止轮询、释放会话资源，本次 ticket 同时失效。

### Android

依赖需同时声明 Maven Central 与阿里云 Maven（后者提供 ARTC，缺失会导致 `com.aliyun.aio:AliVCSDK_ARTC` 解析失败）：

```kotlin
// settings.gradle.kts
repositories {
    google(); mavenCentral()
    maven("https://maven.aliyun.com/repository/public")
}
// build.gradle.kts
implementation("cn.happyoyster:opensdk:<version>")
```

```kotlin
HappyOyster.initialize(applicationContext, SDKConfig(
    apiHost = "llm-xxxx.cn-beijing.maas.aliyuncs.com",
    model = "happyoyster-1.0-adventure"))
HappyOyster.updateToken(bailianApiKey)
HappyOyster.addListener(listener)              // onStatusChanged / onError
val travel = HappyOyster.startTravel(ticket)   // suspend，自动建连
// attachVideo() 返回 SurfaceView，主线程挂入布局
HappyOyster.endTravel()
```

`attachVideo()` 与 `sendCommand()` 须在主线程调用；其余业务方法为 `suspend`，失败抛 `SDKError`。协程取消时 SDK 会取消进行中的 HTTP 请求并原样传播 `CancellationException`（不转成 `SDKError`），但**取消不代表服务端已受理的请求会被回滚**。

### iOS

```ruby
pod 'HappyOysterSDK', '1.0.3'
pod 'HappyOysterSDK/UI', '1.0.3'            # 可选默认 UI
pod 'HappyOysterSDK/StreamAliRTC', '1.0.3'
pod 'AliVCSDK_ARTC', '7.11.0'               # 必需
```

```swift
OysterStream.register()                      // App 启动一次，重复调用安全
let engine = HappyOysterEngine.shared
engine.initialize(config: OysterConfig(apiHost: "…", model: "happyoyster-1.0-adventure"))
engine.updateToken(token)
let travel = try engine.createTravel(ticket: ticket)   // 尚未建连
containerView.addSubview(travel.videoView)             // SwiftUI: OysterVideoView(travel:)
let data = try await travel.start()
_ = try? await travel.end()
```

`start()` 返回 `encryptedTravelId` / `encryptedWorldId`（排查与服务端对账用）、`mode`、`aspectRatio`。退出 SDK 或切换网关时调 `await engine.cleanup()`。

### Web

```typescript
const engine = new HappyOysterEngine({
  APIHost: 'open-platform.example.com',
  model: 'happyoyster-1.0-adventure',
  logLevel: 'warn',
});
engine.updateToken(token);
const travel = engine.createTravel({ ticket, videoElement, maxExperienceTimeSec: 90 });
const offStatus = travel.on('statusChanged', render);
const offError = travel.onError(handle);
try { await travel.start(); } finally { offStatus(); offError(); await travel.end(); }
```

Web 额外提供 `travel.can(action)`（调用前判断能力是否可用）、`getInfo()`、以及 `travelInfoReady` / `firstFrameGenerated` 事件（可用于尽早读取会话元信息、展示首帧占位图）。同一 `APIHost + model` 复用同一个 Engine，不要在 render / 热路径中反复 `new`。

### 端到端服务端链路

参见 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) 的故事链路（三端通用）：

1. `POST /openapi/v1/worlds` 创建世界 → 返回 `encryptedWorldId`、`status`、`firstFrame`
2. `GET /openapi/v1/worlds/build-status` 轮询至 `status === ready`
3. `POST /openapi/v1/worlds/get-travel-credential` 换取一次性 `ticket`
4. `POST /api/v1/tokens?expire_in_seconds=1800` 申请临时 api-key `token`
5. 下发 `token` + `ticket` 给客户端，进入 SDK 启动流程

**世界未 ready 不要签发凭证**，否则进入体验可能失败或体验不完整。

## 限制与注意事项

**并发与实例**
- 同一 App / 同一 Engine 同一时刻只允许一个 active Travel（受 AliRTC 限制，换 ticket 也无法并发）。Android 已有体验进行中再次 `startTravel` 抛 `SDKError(103004)`，`raw` 仅含当前活跃 ticket 的脱敏摘要。
- 重新初始化仅在空闲时允许；Travel 处于 starting / active / ending 时 Android 以 `103004` 拒绝，iOS 则忽略并告警，均需先 `end()`。

**权限与依赖**
- iOS `Info.plist` 必须配置 `NSMicrophoneUsageDescription`，否则启动实时采集时崩溃——双向音视频通道需要占用麦克风，**并非录音**。需独占麦克风时用 `pauseLocalAudioCapture()` / `resumeLocalAudioCapture()`。
- iOS 引入 `StreamAliRTC` 时 `AliVCSDK_ARTC` 为必需：缺失会静默回落 Loopback，**能连上、状态走到 running，但黑屏不报错**。
- Android `targetSdk ≥ 33` 需宿主声明 `POST_NOTIFICATIONS`（RTC 含前台服务）。使用 `sendCommand` 时**建议**声明并运行时申请 `RECORD_AUDIO`：上行通道靠一路静音音频流建立推流者身份，SDK 不录制或上传真实音频；该权限并非 DataChannel 硬前置，`105004` 也不由未授权直接触发。

> **注意**：Android 接入指南称「SDK 不向远端发送真实音频」，而 iOS API 参考明确说明运行期间会占用本地麦克风并强制要求麦克风权限描述。两端实现细节不同，跨端隐私合规文案与权限申请策略需分别评估，不要直接复用同一份说明。

**Feature Gate（远程开关 / 强制升级）**
设置 token 后 SDK 会拉取功能开关。被禁用时受控调用（`start` / `pause` / `resume` / `rewind` / `sendInstruct` / `sendCommand`）拒绝并透出 `108001`，进行中的体验会被主动终止，`

## 来源文档

- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)


