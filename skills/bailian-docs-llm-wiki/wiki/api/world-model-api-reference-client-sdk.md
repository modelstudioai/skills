# world model api reference client sdk

HappyOyster 客户端 SDK 用于在 Android、iOS 和 Web 端接入 AI 实时生成的"世界"，完成"进入体验 → 实时视频播放 → 互动 → 结束"的完整闭环。SDK 只负责客户端侧的 Travel 会话管理与视频流接入，世界的创建与管理由业务服务端通过 Open API 完成。本文汇总三端 SDK 的支持能力、关键参数、接入方式与限制，详细签名与错误码以各端 API Reference 为准（入口索引见 [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md)）。

## 支持的模型与模式

模型按交互模式拆分为三个独立子模型，初始化时通过 `model` 参数指定（必填、无默认值）：

| 模型名 | 模式 | 交互方式 |
| --- | --- | --- |
| `happyoyster-1.0-adventure` | 世界探索（adventure） | 方向 / 视角 / 动作控制指令（`sendCommand`） |
| `happyoyster-1.0-directing` | 实时导演（directing） | 文本指令驱动剧情（`sendInstruct`） |
| `happyoyster-1.0-acting` | 角色演绎（acting） | 文本指令驱动人物演绎（`sendInstruct`） |

各模式可用能力对照（三端一致）：

| 能力 | adventure | directing | acting |
| --- | --- | --- | --- |
| `sendCommand`（操控指令） | ✅ | ❌ | ❌ |
| `sendInstruct`（文本指令） | ❌ | ✅ | ✅（ScriptList 世界除外） |
| 暂停 / 恢复 | ❌ | ✅ | ✅ |
| 回溯（rewind） | ❌ | ✅（仅 paused 状态） | ❌，请隐藏入口 |
| 结束（end） | ✅ | ✅ | ✅ |
| `maxExperienceTimeSec` | 生效（Web 端取值 60 / 90 / 120） | 忽略 | 忽略 |

补充说明：

- **ScriptList 世界**：`creationModel == ScriptList` 时不支持 `sendInstruct`，调用会被拒绝（Android 抛 `SDKError(103002)`）。
- **画幅**：仅 acting 模式的启动返回值携带 `aspectRatio`（`"9:16"` / `"16:9"`），应在挂载播放视图前据此确定播放器方向；其他模式为 `null`。
- **模型与世界必须匹配**：一次初始化只服务一种 mode 的世界，ticket 须由服务端在对应模型路由下签发，不一致时启动失败。切换模式需先结束当前体验，再用新 `model` 重新初始化（已注入的 token 保留）。

> **注意**：[HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) 的"快速开始"代码示例中使用了 `model = "happyoyster-1.0"`，与同文档鉴权章节及 API Reference 要求的拆分后模型名（`happyoyster-1.0-directing` / `-acting` / `-adventure`）不一致。请以带模式后缀的完整模型名为准，示例代码疑为旧版本遗留。

## 关键参数与鉴权模型

### 双凭证模型（三端通用）

SDK **不获取、不刷新、不持久化**任何凭证，全部由集成方注入：

| 凭证 | 来源 | 用途 | 注入方式 |
| --- | --- | --- | --- |
| **百炼临时 API Key（token）** | 业务服务端换取后下发 | SDK 请求网关的 HTTP Bearer 鉴权，长期有效需续期 | `updateToken(token)`，只保存最新一个 |
| **一次性体验凭证（ticket）** | 业务服务端调用 `get-travel-credential` 换取 | 仅用于一次体验，用完即失效 | 作为创建 / 启动 Travel 的入参 |

- ticket 前缀 `tk_`，有效期 **30 分钟**，一次性；体验结束（正常或异常）后即失效，不可复用。
- token 过期时重新向服务端申请并再次 `updateToken`，**不要**重新换取 ticket。
- 两者不可混用；主 API Key / AK 只驻留业务服务端，切勿打包进客户端。验证阶段可直接用主 API Key 跑通流程，生产环境务必改用短期 token。

### 初始化配置

| 配置项 | Android（`SDKConfig`） | iOS（`OysterConfig`） | Web（`SDKConfig`） |
| --- | --- | --- | --- |
| API Host | `apiHost`（必填） | `apiHost`（必填） | `APIHost`（必填，裸 host，不含协议头或路径） |
| 模型 | `model`（必填，无默认值） | `model`（必填，无默认值） | `model`（必填，无默认值） |
| 日志 | `logLevel` / `logcatEnabled` / `logHandler` | `logLevel` | `logLevel`（默认 `none`） |
| 超时 | `callbackTimeoutMs` | `callbackTimeoutMs` | `streamReadyTimeout`（默认 15000ms） |

Android / iOS 的 `apiHost` 为账号的百炼 API Host（形如 `llm-xxxx.cn-beijing.maas.aliyuncs.com`，在百炼控制台 API Key 页复制），SDK 自动补全请求地址为 `https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}`。**API Host、model 与 token 必须匹配同一账号、区域和模型授权**，否则网关返回 AccessDenied（Android 运行期为 `SDKError(106003)`）。

> **注意**：Web SDK 文档中 `APIHost` 示例为开放平台裸 host（如 `open-platform.example.com`），与 Android / iOS 使用的百炼 API Host 格式不同，且明确要求不带 `https://` 或路径。接入时请按各端文档要求填写，勿跨端照搬。

**地域合规**：若目标用户包括美国用户，必须在初始化时为面向该等用户的服务配置美国地区 API Host，开发者依法承担配置责任。

## 使用方式

### 环境要求与安装

| 端 | 最低系统 | 语言 / 并发 | 分发渠道 |
| --- | --- | --- | --- |
| Android | minSdk 24（Android 7.0），compileSdk 36 | Kotlin 协程（`suspend`） | Maven Central（`cn.happyoyster:opensdk`）+ 阿里云 Maven（ARTC 引擎，**必须声明**） |
| iOS | iOS 15.0+ | Swift `async/await`，公开接口 `@MainActor` | CocoaPods 公开 Trunk（`HappyOysterSDK` + `StreamAliRTC` + `AliVCSDK_ARTC 7.11.0`） |
| Web | 现代浏览器 | TypeScript | npm（`@happy-oyster/js-sdk`） |

iOS 端 `AliVCSDK_ARTC` 为必需依赖：缺失时 SDK 会静默回落 Loopback——能连上、状态走到 `running`，但**黑屏不报错**。详见 [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md)。

### 生命周期（三端一致的编排顺序）

```
初始化 → updateToken → 创建 Travel（传 ticket）→ 挂载视频 + 订阅事件 → start → 互动 → end
```

- **Android**：单例 `HappyOyster`，`initialize(context, config)` → `updateToken` → `startTravel(ticket)`（一步创建并建连）→ `attachVideo()` 取 `SurfaceView` 挂入布局 → `endTravel()`。事件经 `HappyOysterListener.onStatusChanged / onError` 回调。
- **iOS**：先 `OysterStream.register()` 注册流引擎；单例 `HappyOysterEngine.shared`，`initialize(config:)` → `updateToken` → `createTravel(ticket:)` 得到 `OysterTravel` 句柄 → 挂载 `videoView`（SwiftUI 用 `OysterVideoView(travel:)`）→ `await travel.start()` → `await travel.end()`。事件经 `travel.events` 异步流透出。退出 SDK 时调 `engine.cleanup()`。
- **Web**：`new HappyOysterEngine(config)` → `updateToken` → `createTravel({ ticket, videoElement })`（`videoElement` 必须此时传入）→ 先注册 `statusChanged` / `onError` 再 `await travel.start()` → `await travel.end()`。同一 `APIHost + model` 建议复用 Engine 实例。

Web 端最小示例与端到端链路（服务端创建世界 → 轮询 ready → 换取 ticket → 下发临时 token）见 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)。

### 状态机

- Android：`Init → Pending → Running ⇄ Paused → Completed / Failed`
- iOS：`idle → prepare → running ⇄ pausing / paused → ended / failed`
- Web：`idle → prepare → running ⇄ paused → idle`（end 后）

要点：**只有 `running` 才允许互动**（`sendCommand` 仅 running 有效；`sendInstruct` 在 running 或 paused 均可）；暂停是异步的，以状态回调到 `paused` 为准；终态后 SDK 已自行释放资源，宿主应清理本次体验状态。

### 互动指令

- **adventure**：`sendCommand` 发送 `translation`（移动）/ `rotation`（视角）/ `interaction`（动作）三字段。SDK 内部按 42ms（24FPS）做 latest-wins 节流：单次动作（跳跃、攻击等）只调一次；移动 / 视角在按住期间持续调用，松开直接停止调用即可，无需发送 `none` 或 flush。
- **directing / acting**：`sendInstruct(content)` 发送自然语言指令。
- **回溯**：仅 directing、且状态为 paused 时可用；Android 端秒数须取 **4 的整数倍**，回溯成功后服务端自动恢复播放。

## 限制和注意事项

1. **单并发限制**：同一 App / Engine 同一时刻只允许一个 active Travel（底层 RTC 限制，换 ticket 也无法并发）。重复启动 Android 抛 `SDKError(103004)`；Web 需先 `end()` 当前会话。
2. **重新初始化时机**：有进行中的体验时，Android 重新 `initialize` 被 `103004` 拒绝，iOS 则被忽略并告警——均须先结束体验再切换模型 / 网关。
3. **权限**：
   - Android：`targetSdk ≥ 33` 须声明 `POST_NOTIFICATIONS`；使用 `sendCommand` 建议声明并运行时申请 `RECORD_AUDIO`（SDK 仅推静音流建立上行通道，**不录制真实音频**；未授予并非必然失败）。
   - iOS：`Info.plist` 必须配置 `NSMicrophoneUsageDescription`，否则启动实时采集时崩溃；需独占麦克风时用 `pauseLocalAudioCapture()` / `resumeLocalAudioCapture()` 让出与恢复。
4. **错误处理**：
   - token 过期 / 无效：Android `101002`，重新 `updateToken` 即可，勿重换 ticket。
   - ticket 错误由六位服务端 code 透传：`401010` = 无效 / 过期，`401011` = 已使用。
   - `105004` 表示实时通道未就绪 / 发送失败，**并非缺少录音权限的必然结果**。
   - 模式不匹配的调用被本地拒绝（`103003` / `103002`）。
   - Web 端用 `isSdkError(error)` 判别，参数非法为 `ErrorCode.INVALID_ARGUMENT`（`10010001`）。
5. **Feature Gate（远程开关）**：服务端可远程关停 SDK 或强制最低版本，受控调用会拒绝并透出 `108001`，进行中的体验会被主动终止；版本过低时引导用户升级。Web 端拉取失败时 fail-open，不阻塞体验。
6. **收口到 end**：`end()` 幂等，任意退出路径（含异常）都必须调用，同时使本次 ticket 失效。
7. **世界未 ready 不要签发凭证**，否则进入体验可能失败或不完整。
8. **Playground 仅供体验**：[Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) 面向产品体验（手机号登录、积分制），要求 Android 8.0+ 真机，与 SDK 集成的 minSdk 24 环境要求属不同场景，勿混淆。

完整的方法签名、数据模型与错误码表，请分别查阅 [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md)、[HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) 与 [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md)。

## 来源文档

- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)


