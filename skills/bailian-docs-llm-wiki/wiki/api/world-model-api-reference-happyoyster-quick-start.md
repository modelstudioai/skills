# world model api reference happyoyster quick start

HappyOyster 采用服务端与客户端分离的架构，开发者需通过服务端 Open API 管理世界生命周期并获取鉴权凭证，再结合客户端 SDK 完成实时互动体验。本文档旨在指导开发者快速完成从鉴权配置、世界创建到实时体验及产物导出的端到端接入流程。

## 核心功能与支持模式

HappyOyster 支持三种主要体验模式，不同模式在服务端接口调用和客户端交互能力上存在差异：

*   **Adventure（世界探索）**：侧重自由视角移动与动作指令交互。
*   **Directing（实时导演）**：支持文本指令驱动剧情，具备暂停、回溯等过程控制能力。
*   **Acting（角色演绎）**：支持文本指令驱动角色行为，具备暂停/恢复能力但不支持回溯。

> **注意**：World 与 Travel 资源严格绑定其创建时的模型类型。跨模型访问将导致鉴权失败，返回 `403001`（world）或 `404000`（travel）错误码。

## 鉴权与凭证管理

接入前必须正确配置鉴权体系，确保主密钥安全且临时凭证有效流转。详细步骤请参考 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)。

### 关键凭证说明

| 凭证 | 使用方 | 用途 | 有效期/特性 |
| :--- | :--- | :--- | :--- |
| **主 API Key** | 仅服务端 | 调用所有 Open API（创建世界、换取 ticket、生成临时 Key、查询产物） | 长期有效，严禁下发至客户端 |
| **临时 API Key**<br>(SDK `token`) | 客户端 SDK | SDK HTTP 层鉴权 | 默认 1 分钟，最长 30 分钟；过期后需重新获取并注入，无需重新换取 ticket |
| **ticket** | 客户端 SDK | 单次进入房间的凭证 | 30 分钟有效，一次性使用；每次新 Travel 需重新换取 |

### 凭证流转逻辑
1.  服务端持有主 API Key，调用接口生成“临时 API Key”和“ticket”。
2.  服务端将这两个凭证下发给客户端。
3.  客户端初始化 SDK 时注入临时 API Key，开始体验时传入 ticket。
4.  若临时 API Key 过期，客户端向自有服务端请求新的临时 Key 并通过 `updateToken` 更新，**不需要**重新申请 ticket。

## 接入流程详解

完整的接入流程分为三个阶段：准备世界、实时体验、获取产物。具体操作指引见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

### 1. 准备世界（服务端 Open API）
*   **创建世界**：根据业务选择 Adventure/Directing/Acting 对应的创建接口。
*   **轮询状态**：以 3–5 秒间隔轮询构建状态，直至状态变为 `ready`。
*   **换取凭证**：使用主 API Key 调用对应模式的“获取体验凭证”接口，获得一次性 `ticket`。
*   **下发凭证**：将 `ticket` 和生成的临时 API Key 一并发送给客户端。

### 2. 实时体验（客户端 SDK）
SDK 封装了 RTC 建连、视频播放及交互指令发送，不负责世界的创建与管理。
*   **初始化**：调用 `initialize` 和 `updateToken`，注入 API Host 与临时 API Key。
*   **开始体验**：调用 `startTravel(ticket)`，SDK 自动进房建连。
*   **挂载视频**：使用 `attachVideo()` 返回的视图加入布局。对于 Acting 模式，需依据回包的 `aspectRatio` 设置容器方向。
*   **发送指令**：
    *   Adventure：调用 `sendCommand` 发送方向/视角/动作指令。
    *   Directing/Acting：调用 `sendInstruct` 发送文本指令。
*   **过程控制**：
    *   Adventure：不支持暂停、回溯。
    *   Directing：支持 `pause`、`rewind`、`resume`。
    *   Acting：支持 `pause`、`resume`，不支持 `rewind`。
*   **结束体验**：调用 `endTravel` 释放 RTC 连接与资源。

### 3. 获取产物（服务端 Open API）
Travel 结束后，服务端使用主 API Key 轮询“查询 Travel 产物”接口，直至 `composeStatus = ready`。建议对外交付 `video.withInstructionAndWatermark`（含指令与水印的合成版视频）。

## SDK 下载与参考实现

各平台 SDK 及 Demo 代码已开源，方便开发者快速集成。详情请查阅 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

### 客户端 SDK
| 平台 | 包名/来源 | 备注 |
| :--- | :--- | :--- |
| Android | Maven: `cn.happyoyster:opensdk` | 最新稳定版 |
| iOS | CocoaPods: `HappyOysterSDK` | 版本 1.0.3，公开 Trunk |
| Web | npm: `@happy-oyster/js-sdk` | 附带 Node 服务的开箱即用前端 Demo |

### 服务端 Demo
提供 Node.js 和 Python 两种语言的参考实现，演示了临时 API Key 签发、ticket 换取及产物查询逻辑。

> **注意**：生产环境请务必在自有后端实现相关逻辑，不要直接依赖 Demo 中的服务代码。

## 来源文档

- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)
- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)


