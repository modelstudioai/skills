# world model api reference happyoyster quick start

HappyOyster 提供基于世界模型（World Model）的实时互动体验，支持世界探索、实时导演和角色演绎三种模式。开发者需采用服务端与客户端分离的架构：服务端通过 Open API 管理世界生命周期及鉴权凭证，客户端 SDK 负责 RTC 建连与实时交互。本文档旨在指导开发者完成从鉴权配置到端到端接入的快速启动流程。

## 支持的模型与功能

HappyOyster 目前主要支持以下三种体验模式，不同模式在交互方式和过程控制上存在差异：

*   **Adventure（世界探索）**：用户通过方向、视角和动作指令进行自由探索。不支持暂停或回溯。
*   **Directing（实时导演）**：用户通过文本指令驱动剧情发展。支持 `pause`（暂停）、`rewind`（回溯）和 `resume`（恢复）。
*   **Acting（角色演绎）**：用户通过文本指令与角色互动。支持 `pause` 和 `resume`，但不支持 `rewind`。

> **注意**：World 与 Travel 严格属于其创建时的模型类型，跨模型访问将导致错误（如返回 `403001` 或 `404000`）。SDK 仅负责客户端实时体验，不负责世界的创建与管理。

## 关键参数与鉴权机制

所有接口均通过阿里云百炼平台网关鉴权，涉及三种核心凭证。请严格遵循 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) 中的安全规范。

| 凭证 | 使用方 | 用途 | 有效期/特性 |
| :--- | :--- | :--- | :--- |
| **主 API Key** | 仅服务端 | 调用所有 Open API（创建世界、换取 ticket、生成临时 Key 等） | 长期有效。**严禁下发至客户端**。 |
| **临时 API Key**<br>(SDK 中称 `token`) | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟。过期后重新获取并注入即可，无需重新换取 ticket。 |
| **ticket** | 客户端 SDK | 单次进入房间凭证 | 30 分钟，一次性使用。每次开始新的 Travel 需重新换取。 |

**API Host 配置**：
服务端与客户端均需配置相同的 API Host，该值需在百炼控制台业务空间管理中获取。若 API Host 与 API Key 不属于同一业务空间，请求将返回 `AccessDenied`。

## 使用方式

接入流程分为三个阶段，具体步骤请参考 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

### 1. 准备世界（服务端 Open API）
1.  **创建世界**：根据选择的模式（Adventure/Directing/Acting）调用对应的创建接口。
2.  **轮询状态**：以 3–5 秒间隔轮询构建状态，直至状态变为 `ready`。
3.  **换取凭证**：使用主 API Key 调用“获取体验凭证”接口，获得一次性 `ticket`。
4.  **下发凭证**：将 `ticket` 和生成的临时 API Key（作为 `token`）一并下发给客户端。

### 2. 实时体验（客户端 SDK）
1.  **初始化**：调用 `initialize` 并配合 `updateToken` 注入 API Host 和临时 API Key。
2.  **开始体验**：调用 `startTravel(ticket)`，SDK 自动完成进房与 RTC 建连。
3.  **挂载视频**：使用 `attachVideo()` 返回的视图加入布局。对于 Acting 模式，需依据回包的 `aspectRatio` 设置容器方向。
4.  **发送指令**：
    *   Adventure：调用 `sendCommand` 发送方向/视角/动作。
    *   Directing/Acting：调用 `sendInstruct` 发送文本指令。
5.  **结束体验**：调用 `endTravel` 释放资源。

### 3. 获取产物（服务端 Open API）
Travel 结束后，服务端使用主 API Key 轮询查询 Travel 产物接口，直至 `composeStatus = ready`。建议对外交付 `video.withInstructionAndWatermark`（含指令和水印的合成版视频）。

## SDK 下载与 Demo

HappyOyster 提供了 Android、iOS 和 Web 端的客户端 SDK，以及 Node.js 和 Python 的服务端参考实现。详细包名及文档链接请参见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

*   **Android**: Maven `cn.happyoyster:opensdk`
*   **iOS**: CocoaPods `HappyOysterSDK` (版本 1.0.3+)
*   **Web**: npm `@happy-oyster/js-sdk`

> **注意**：官方提供的服务端 Demo 仅用于演示逻辑（如 Token 签发、Ticket 换取），生产环境请务必在自有后端服务中实现相应逻辑，不要直接依赖 Demo 代码。

## 来源文档

- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


