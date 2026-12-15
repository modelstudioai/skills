# world model api reference happyoyster acting openapi reference

HappyOyster Acting API 提供了一套完整的角色演绎 World 生命周期管理接口，涵盖从 World 创建、状态轮询、体验凭证获取到 Travel 会话控制及产物查询的全流程。开发者可通过该 API 实现基于自然语言 Prompt 和首帧图的实时视频生成与交互控制。本文档汇总了核心接口的调用规范、鉴权要求及关键参数说明。

## 1. 核心工作流与接口概览

Acting 模式的核心流程遵循“创建 World -> 轮询构建状态 -> 换取 Ticket -> 客户端进房 -> 发送指令/控制状态 -> 结束并获取产物”的逻辑。所有接口均支持新加坡（`ap-southeast-1`）和美国弗吉尼亚（`us-east-1`）区域，需替换 `{WorkspaceId}`。

主要接口包括：
*   **World 管理**：[创建World](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)、查询构建状态、查询详情、列表查询、删除。
*   **Travel 会话**：获取体验凭证、客户端进入房间、查询状态、暂停/恢复/结束 Travel、发送文本指令。
*   **产物处理**：查询 Travel 录制原片及合成变体。

> **注意**：不同接口对 API Key 的权限要求不同。**创建 World**、**获取体验凭证**、**查询 World 详情/列表**、**删除 World**、**查询 Travel 列表/产物** 仅支持**主 API Key**（`sk-` 开头），使用临时 API Key（`st-` 开头）将返回 `403003` 错误。而**查询构建状态**、**进入房间**、**暂停/恢复/结束**、**发送指令**等运行时接口则不强制主 API Key，主或临时 API Key 均可调用。

## 2. 关键参数与模型特性

### 2.1 World 创建参数
在 [创建World](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) 中，以下参数具有固定值或特定约束：
*   **mode**: 恒为 `3`（Acting 模式）。
*   **creationModel**: 恒为 `simple`。
*   **uploadMode**: 固定为 `first_frame`，必须提供首帧图（URL 或 Base64）。
*   **prompt**: 必填，最长 2000 字符，描述角色、场景及演绎目标。
*   **resolution**: 可选 `480p`（默认）或 `720p`。
*   **aspectRatio**: 可选 `9:16`（默认竖屏）或 `16:9`（横屏）。建议首帧图方向与此保持一致。
*   **async**: 默认为 `true`。若设为 `false`，服务端内部轮询最长 120 秒，超时后降级为异步。

### 2.2 Travel 会话控制
*   **Ticket 机制**：通过 [获取体验凭证](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) 获取一次性 `ticket`，有效期 1800 秒（30 分钟）。该 ticket 仅用于 [客户端进入房间](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md)，不直接创建 Travel，进房成功时才创建。
*   **RTC 配置**：进房响应中包含 `rtcConfig`（channelId, appId, token, userId），客户端需据此建立 RTC 连接。
*   **版本标识**：Acting 进房响应中的 `version` 固定为 `actingV2`。
*   **画幅确定**：播放器方向以进房响应中的 `aspectRatio` 为准，而非构建状态接口返回值。

### 2.3 文本过程指令
在 Travel 运行期间，可调用 [发送文本过程指令](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) 驱动角色表演：
*   **content**: 必填，非空，最长 2000 字符。
*   **clientRequestId**: 可选，用于计费幂等去重。同一条逻辑指令重试时应复用此 ID。
*   **状态限制**：仅在 `running` 或 `paused` 状态下可发送。若在 `paused` 状态发送，指令会被接受但**不会自动恢复** Travel，需另行调用恢复接口。

## 3. 状态管理与轮询策略

### 3.1 World 构建状态
调用 [查询World构建状态](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) 时：
*   **轮询间隔**：建议每 3–5 秒轮询一次。
*   **终态判断**：直到 `status` 变为 `ready`（可进房）或 `failed`（构建失败）。
*   **首帧 URL**：`ready` 状态下会返回 `firstFrame` URL，可用于预览。

### 3.2 Travel 运行状态
调用 [查询Travel状态](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) 时：
*   **轮询间隔**：建议每 2–5 秒轮询一次。
*   **心跳上报**：可通过 Query 参数 `clientStreamStatus` 和 `clientStreamStatusTimeMs` 上报客户端拉流/播放状态（如 `PLAYING`, `BUFFERING` 等），辅助服务端监控。
*   **暂停屏障**：执行暂停操作后，存在约 3 秒的状态屏障，需继续轮询直至状态确认为 `paused` 后再执行依赖暂停态的操作。

## 4. 限制与注意事项

*   **无推流超时**：进房后若超过 `noStreamAutoEndTimeoutSec`（通常为 30 秒）仍未收到推流，Travel 可能自动结束并标记为 `failed`，此时不生成回放产物。
*   **产物交付**：查询 [Travel 产物](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) 时，对外交付推荐使用 `withInstructionAndWatermark` 变体，包含用户指令叠加和水印。
*   **资源隔离**：查询 World 列表时，接口自动按模型隔离，不会返回 Directing 或 Adventure 类型的 World。
*   **错误处理**：所有接口失败时返回非零 `code`，具体错误码请参见 HappyOyster 通用错误码文档。常见错误包括 `403003`（权限不足）、`400000`（参数非法）、`401011`（Ticket 已使用或过期）。

## 来源文档

- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)


