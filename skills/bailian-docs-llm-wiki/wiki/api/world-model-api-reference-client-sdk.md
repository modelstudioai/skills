# world model api reference client sdk

HappyOyster 客户端 SDK 为 Android、iOS 和 Web 平台提供统一的接入能力，支持开发者构建基于 AI 实时生成世界的互动视频体验。SDK 核心功能涵盖世界探索（Adventure）、实时导演（Directing）和角色演绎（Acting）三种模式，通过双凭证鉴权机制实现安全的会话管理与实时音视频流交互。

## 支持的模型与模式

SDK 根据业务场景将模型拆分为三个独立入口，初始化时必须指定与目标世界模式匹配的模型名称 [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md)：

| 模式 | 模型标识示例 | 主要交互方式 | 关键特性 |
| :--- | :--- | :--- | :--- |
| **世界探索 (Adventure)** | `happyoyster-1.0-adventure` | `sendCommand` (方向/视角/动作) | 仅支持此模式的 `maxExperienceTimeSec`；不支持暂停/回溯 |
| **实时导演 (Directing)** | `happyoyster-1.0-directing` | `sendInstruct` (文本指令) | 支持暂停、恢复及回溯 (`rewind`) |
| **角色演绎 (Acting)** | `happyoyster-1.0-acting` | `sendInstruct` (文本指令) | 支持暂停/恢复；**不支持**回溯；画幅由服务端固定 |

> **注意**：不同平台的 SDK 对“回溯”功能的支持存在差异。Android 文档指出角色演绎模式“不要回溯”，而 iOS API 参考明确标注 `acting` 模式调用 `rewind` 会被本地拒绝 [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md)。Web SDK 同样规定角色演绎不支持 `rewind()` [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)。开发者在 UI 层应严格依据 `startTravel` 返回的 `mode` 字段动态隐藏不支持的操作入口。

## 关键参数与配置

### 初始化配置 (SDKConfig)

所有平台均要求传入必填参数 `apiHost` 和 `model`，且无默认值 [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md)：

*   **apiHost**: 百炼网关地址。
    *   Android/iOS: 形如 `llm-xxxx.cn-beijing.maas.aliyuncs.com` 或 `[workspace-id].[region].maas.aliyuncs.com`。
    *   Web: 裸 Host，例如 `open-platform.example.com`，**严禁**包含 `https://` 或路径。
*   **model**: 完整模型名称（含版本），必须与服务端创建世界时使用的模型一致。
*   **其他可选参数**: `logLevel` (日志等级), `callbackTimeoutMs` / `streamReadyTimeout` (超时设置)。

### 双凭证鉴权模型

SDK 采用轻量级设计，不自动获取或刷新 Token，需宿主应用管理生命周期 [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md)：

1.  **Bearer Token (HTTP 鉴权)**:
    *   **来源**: 百炼临时 API Key，由服务端签发并下发给客户端。
    *   **注入方式**: `updateToken(token)`。
    *   **用途**: 用于 SDK 内部发起的所有 HTTP 请求（包括 `startTravel`）。
    *   **安全建议**: 生产环境务必使用短期 Token，避免将长期 API Key 打包进 App。
2.  **Ticket (一次性体验凭证)**:
    *   **来源**: 服务端调用开放平台接口换取。
    *   **注入方式**: 作为 `startTravel(ticket)` 或 `createTravel({ ticket })` 的参数。
    *   **特性**: 单次有效，体验结束或过期后失效，不可复用。

## 使用方式

### Android 接入流程

1.  **依赖配置**: 需在 `settings.gradle.kts` 中同时添加 Maven Central 和阿里云 Maven 仓库，以解析底层 ARTC 引擎依赖 [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md)。
2.  **权限声明**:
    *   必须声明 `INTERNET`。
    *   TargetSdk >= 33 时需声明 `POST_NOTIFICATIONS`。
    *   若使用 Adventure 模式，建议声明 `RECORD_AUDIO`（虽非硬前置，但有助于通道稳定性）。
3.  **核心代码**:
    ```kotlin
    HappyOyster.initialize(context, SDKConfig(apiHost = "...", model = "happyoyster-1.0-adventure"))
    HappyOyster.updateToken(bailianApiKey)
    val travel = HappyOyster.startTravel(ticket) // 返回 StartTravelData
    val videoView = HappyOyster.attachVideo()    // 挂载到布局
    ```

### iOS 接入流程

1.  **依赖引入**: 通过 CocoaPods 引入 `HappyOysterSDK` 及必需的 `AliVCSDK_ARTC`。缺失 RTC 二进制会导致黑屏但不报错 [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md)。
2.  **注册流引擎**: 启动时需调用 `OysterStream.register()`。
3.  **线程约束**: 公开接口标记为 `@MainActor`，必须在主线程调用。
4.  **麦克风权限**: `Info.plist` 必须配置 `NSMicrophoneUsageDescription`，否则启动实时采集时会崩溃。

### Web 接入流程

1.  **实例化 Engine**: 创建 `HappyOysterEngine` 实例，同一 `APIHost + model` 建议复用实例。
2.  **创建 Travel**: 调用 `engine.createTravel({ ticket, videoElement })`，其中 `videoElement` 为 DOM 中的 `<video>` 标签引用。
3.  **事件订阅**: 建议在 `travel.start()` 前注册 `statusChanged` 和 `onError` 监听器，以便及时感知状态变化 [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)。
4.  **启动会话**: `await travel.start()` 成功后进入 `running` 状态，方可发送指令。

## 限制和注意事项

*   **并发限制**: 同一 App 同一时刻只允许一个活跃的 Travel 会话。尝试开始第二个会话会抛出错误码 `103004` [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md)。
*   **模型匹配校验**: SDK 不会自动推断模型。如果 `initialize` 时的 `model` 与 `ticket` 对应的世界模式不一致，`startTravel` 将失败。切换模式需重新初始化 SDK [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md)。
*   **ScriptList 模式限制**: 若 `StartTravelData.creationModel` 为 `ScriptList`，则不支持 `sendInstruct`，调用会抛出 `103002` 错误 [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md)。
*   **地域合规**: 若目标用户包含美国地区，必须在初始化时配置对应地区的 API Host，以满足数据合规要求 [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md)。
*   **资源释放**: 无论体验正常结束还是异常中断，都必须显式调用 `endTravel()` (Android/Web) 或 `travel.end()` (iOS) 以释放 RTC 连接和会话资源。

## 来源文档

- [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/client-sdk)
- [Android SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/android-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk)
- [HappyOyster Android SDK 接入指南](../../raw/_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-integration-guide)
- [HappyOyster Android SDK API参考](../../raw/_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-sdk-api-reference)
- [Happy Oyster Android Playground 体验指南](../../raw/_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-android-playground-guide)
- [iOS SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-2)
- [Web SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/web-sdk)
- [HappyOyster Web SDK 接入指南](../../raw/_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-integration-guide)
- [HappyOyster Web SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-web-sdk-api-reference)
- [HappyOyster iOS SDK API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-api-reference)
- [HappyOyster iOS SDK 接入指南](../../raw/_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide)


