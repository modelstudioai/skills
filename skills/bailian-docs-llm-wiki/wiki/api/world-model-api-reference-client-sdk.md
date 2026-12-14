# world model api reference client sdk

HappyOyster 客户端 SDK 为开发者提供进入 AI 实时生成世界的标准化接口，支持 Android、iOS 和 Web 三大平台。通过集成 SDK，应用可实现世界探索（Adventure）、实时导演（Directing）及角色演绎（Acting）三种模式的实时视频互动体验。SDK 负责处理底层实时通信与状态同步，开发者需配合服务端完成凭证签发与世界管理。

## 核心概念与鉴权模型

所有平台的 SDK 均遵循统一的“双凭证”鉴权机制，SDK 本身不获取或刷新凭证，完全依赖宿主应用注入：

1.  **Token (HTTP 鉴权)**：百炼网关 API Key（建议为服务端签发的短期 Token）。通过 `updateToken` 注入，用于 SDK 向网关发起请求时的 Bearer 认证。
2.  **Ticket (一次性体验凭证)**：由服务端调用开放平台换取并下发给客户端。仅用于一次 `startTravel` 或 `createTravel`，体验结束或过期后即失效，不可复用。

> **注意**：不同平台对 Ticket 的有效期描述略有差异。iOS 文档明确指出 Ticket 前缀为 `tk_`，有效期为 **30 分钟** [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md)；而 Android 文档未明确标注具体时长，但强调其为一次性凭证。开发者应以服务端实际下发的策略为准，并在客户端做好过期重试逻辑。

## 支持的模式与能力矩阵

SDK 根据 `start()` 返回的 `mode` 字段决定可用的交互接口。各模式的核心能力对比如下：

| 能力 | Adventure (世界探索) | Directing (实时导演) | Acting (角色演绎) |
| :--- | :---: | :---: | :---: |
| **主要交互** | `sendCommand` (方向/视角/动作) | `sendInstruct` (文本指令) | `sendInstruct` (文本指令) |
| **暂停/恢复** | ❌ 不支持 | ✅ 支持 | ✅ 支持 |
| **回溯 (Rewind)** | ❌ 不支持 | ✅ 支持 (仅 Paused 状态) | ❌ 不支持 |
| **最大时长限制** | ✅ 生效 (`maxExperienceTimeSec`) | ❌ 忽略 | ❌ 忽略 |
| **画幅控制** | 无特定要求 | 无特定要求 | 需根据 `aspectRatio` 适配 (9:16/16:9) |

*   **Adventure 模式**：适用于第一人称或第三人称视角的实时操控，类似游戏操作。
*   **Directing 模式**：用户通过自然语言指令驱动剧情发展，SDK 内部处理镜头切换与场景生成。
*   **Acting 模式**：侧重于人物角色的表演与互动，通常固定竖屏或横屏画幅，不支持回溯。

## 关键参数配置

在初始化 SDK 时，必须正确配置 `apiHost` 和 `model`。这两个参数决定了请求的路由地址，格式通常为 `https://{apiHost}/api/v2/apps/{model}/openapi/v1/{endpoint}`。

### 必填参数

*   **apiHost**: 百炼控制台生成的 API Host 域名（如 `llm-xxxx.cn-beijing.maas.aliyuncs.com`）。
    *   *Web SDK 特别提示*：`APIHost` 必须是裸 host，不能包含 `https://` 协议头或路径 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)。
*   **model**: 指定使用的模型名称，必须与服务端创建世界时使用的模型一致。常见值包括：
    *   `happyoyster-1.0-adventure`
    *   `happyoyster-1.0-directing`
    *   `happyoyster-1.0-acting`

### 可选参数

*   **logLevel**: 日志级别，开发环境建议设为 `debug`，生产环境设为 `warn` 或 `none`。
*   **streamReadyTimeout**: (Web/iOS) 等待视频流就绪的超时时间，默认通常为 15000ms。
*   **maxExperienceTimeSec**: (Adventure 模式专用) 限制单次体验的最大秒数，取值通常为 60/90/120。

## 使用方式概览

尽管各平台语法不同，但标准接入流程高度一致：

1.  **初始化 (Initialize)**: 传入 `apiHost` 和 `model`。建议在 App 启动早期（如 `Application.onCreate` 或 `AppDelegate`）执行。
2.  **注入 Token**: 调用 `updateToken(token)` 设置 HTTP 鉴权信息。
3.  **创建会话 (Create Travel)**: 使用服务端下发的 `ticket` 创建 Travel 对象。此时尚未建立连接。
4.  **挂载视图与订阅事件**:
    *   获取视频视图（Android `SurfaceView`, iOS `UIView`, Web `<video>` element）并添加到布局。
    *   注册状态监听器（`onStatusChanged` / `events`），以便感知 `Running`, `Paused`, `Failed` 等状态。
5.  **开始体验 (Start)**: 调用 `start()` 方法。成功后 SDK 自动建立 RTC 连接并开始轮询状态。
6.  **实时互动**: 根据 `mode` 调用 `sendCommand` 或 `sendInstruct`。
7.  **结束体验 (End)**: 无论正常退出还是异常中断，务必调用 `end()` 以释放资源并使 Ticket 失效。

> **注意**：Android SDK 中，若当前有正在进行的 Travel（状态为 starting, active, ending），再次调用 `initialize` 会被拒绝（错误码 `103004`）。切换模型或网关前，必须先确保上一个 Travel 已彻底结束 [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md)。

## 限制与注意事项

### 并发限制
同一 App 实例在同一时刻只允许存在一个活跃的 Travel 会话。尝试并发开启第二个 Travel 将导致失败。

### 地域合规
若目标用户包含美国地区，必须在初始化时配置对应地区的 `apiHost`，以满足数据合规要求。开发者需自行承担因配置错误导致的法律责任。

### 权限声明
*   **Android**: 需声明 `INTERNET`。若使用 Adventure 模式，建议声明 `RECORD_AUDIO`（即使不录音，RTC 引擎可能需要此权限建立上行通道身份）。TargetSdk >= 33 时需声明 `POST_NOTIFICATIONS`。
*   **iOS**: 必须在 `Info.plist` 中配置 `NSMicrophoneUsageDescription`，否则启动实时采集时会崩溃。
*   **Web**: 浏览器需允许自动播放策略，且页面需具备 HTTPS 安全上下文。

### 错误处理
SDK 抛出统一错误类型（如 `SDKError` 或 `OysterSDKError`）。常见错误码含义：
*   `101002`: Token 无效或过期，需重新获取并注入 Token。
*   `401010` / `401011`: Ticket 无效、过期或已被使用，需重新从服务端获取新 Ticket。
*   `103004`: 并发冲突，已有 Travel 进行中。
*   `108001`: Feature Gate 远程禁用，SDK 被强制关停或版本过低。

## 来源文档

- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)


