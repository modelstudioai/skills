# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 提供了一套基于自然语言 Prompt 和首帧图像生成沉浸式世界探索体验的 API。开发者可通过服务端创建 World、轮询构建状态，并下发一次性凭证供客户端进入 RTC 房间进行实时交互与录制。本文档汇总了从 World 生命周期管理到 Travel 体验控制的核心接口规范及关键约束。

## 核心功能与模型支持

Adventure 模式专注于“世界探索”场景，其底层模型配置具有高度固定性，旨在简化开发者的集成复杂度。根据 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)，该模式仅支持 `simple` 创建子模式，且图片上传方式固定为 `first_frame`（首帧图）。进房版本统一为 `wanderV2`，这意味着客户端必须使用对应版本的 SDK 发送控制指令。

在视角选择上，系统支持第一人称 (`first_person`) 和第三人称 (`third_person`) 两种模式，这是创建 World 时的必选参数。此外，Adventure 模式不支持通过 HTTP 接口直接发送文本指令（instruct），所有交互动作需通过 RTC 通道内的 SDK `sendCommand` 完成。

## 关键参数与鉴权机制

### 鉴权要求
不同接口的鉴权策略存在差异，开发者需注意区分：
*   **主 API Key (`sk-`)**：用于涉及资源创建、删除及敏感信息查询的操作。例如，[HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) 明确指出，换取 Ticket 必须使用主 API Key，临时 Key 将返回 `403003` 错误。同样，查询 World 详情、列表以及删除 World 也强制要求主 Key。
*   **主/临时 API Key**：用于状态查询和客户端进房操作。查询 World 构建状态、Travel 状态以及客户端进入房间时，允许使用以 `st-` 开头的临时 API Key，这有助于降低前端密钥泄露风险。

### 创建 World 关键参数
调用创建接口时，以下参数至关重要：
*   **`prompt`**：世界主题描述，支持中英文，最长 2000 字符。
*   **`firstFrameImage`**：必填项，包含 `url` 或 `base64` 数据。图片需满足横屏比例（宽/高 1.5–2.0）、格式（JPG/PNG/WebP）及大小（< 6 MB）限制。
*   **`async`**：默认为 `true`。异步模式下接口立即返回 `encryptedWorldId`，需配合轮询接口使用；同步模式下服务端内部轮询最长 120 秒，超时后自动降级为异步。

### 体验时长控制
在客户端进入房间时，可通过 `maxExperienceTimeSec` 参数设定单次体验的最大时长。根据 [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)，该参数仅接受整数 `60`、`90` 或 `120` 秒，非法值将导致请求失败。达到设定时长后，服务端会自动结束 Travel。

## 典型工作流

1.  **创建 World**：服务端调用创建接口，传入 Prompt 和首帧图，获取 `encryptedWorldId`。
2.  **轮询状态**：服务端或客户端每 3–5 秒调用一次查询构建状态接口，直到状态变为 `ready`。
3.  **获取凭证**：World 就绪后，服务端使用主 API Key 调用获取体验凭证接口，获得有效期 30 分钟的一次性 `ticket`。
4.  **进入房间**：客户端携带 `ticket` 调用进入房间接口，获取 RTC 配置（`channelId`, `token` 等）并开始推流播放。
5.  **实时交互**：客户端通过 SDK 发送动作指令，同时可定期上报拉流状态心跳。
6.  **结束与产物**：体验结束后，服务端调用结束 Travel 接口，随后查询产物接口获取视频回放链接。

## 限制与注意事项

> **注意**：关于 Travel 状态的“暂停”能力存在文档表述与实际逻辑的差异。虽然部分通用文档可能提及暂停概念，但 [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) 明确声明：**Adventure 产品能力没有 `paused` 状态**。客户端不应围绕暂停/恢复构建状态机，若用户离开频道，应视为连接断开而非暂停。

其他重要限制包括：
*   **Ticket 时效性**：`ticket` 有效期仅为 1800 秒（30 分钟），且只能成功使用一次。过期或重复使用需重新换取。
*   **无推流超时**：进入房间后，若在 `noStreamAutoEndTimeoutSec`（默认 30 秒）内未检测到推流，服务端可能自动结束 Travel 并标记为失败。客户端应在超时前主动调用结束接口并传入 `failCode=TRAVEL_NO_STREAM_AUTO_END`。
*   **产物合成延迟**：查询 Travel 产物时，初始状态可能为 `processing`。建议对外交付时使用 `withInstructionAndWatermark` 变体，该变体包含了探索交互贴图和水印，适合分享场景。
*   **地域域名替换**：所有 API 调用中的 `{WorkspaceId}` 必须替换为真实的 Workspace ID，并根据部署区域选择对应的域名（北京、新加坡或弗吉尼亚）。

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)


