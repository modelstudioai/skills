# world model api reference happyoyster acting openapi reference

HappyOyster Acting Open API 提供了一套完整的接口，用于创建基于自然语言 Prompt 和首帧图的角色演绎 World，并管理其生命周期内的 Travel（体验会话）。开发者可通过这些接口实现 World 的异步构建、状态轮询、凭证获取、实时 RTC 进房、过程指令交互以及最终产物的查询与下载。

## 核心功能与模型支持

Acting 模式专注于角色演绎，其底层模型配置具有固定特性：
*   **World 类型**：仅支持 `mode=3` (Acting)，`creationModel` 恒为 `simple`，`uploadMode` 固定为 `first_frame`。
*   **版本标识**：进房时返回的版本号固定为 `actingV2`。
*   **鉴权要求**：部分关键操作（如创建 World、获取凭证、删除 World、查询详情/列表/产物）强制要求使用**主 API Key** (`sk-`)；而状态查询、进房、暂停/恢复/结束及发送指令等操作支持主 API Key 或临时 API Key (`st-`)。

> **注意**：在调用[HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)时，若传入非 `3` 的 `mode` 或使用临时 API Key，将分别返回错误码 `400000` 或 `403003`。

## 关键参数说明

### 1. 创建 World (Create World)
创建 World 是体验的起点，需提交描述性 Prompt 和首帧图像。
*   **prompt** (必选): 自然语言描述，最长 2000 字符。
*   **firstFrameImage** (必选): 支持 URL 或 Base64 格式。建议图片方向与 `aspectRatio` 保持一致。
*   **resolution**: 可选 `480p` (默认) 或 `720p`。
*   **aspectRatio**: 可选 `9:16` (竖屏，默认) 或 `16:9` (横屏)。
*   **async**: 默认为 `true`。异步模式下接口立即返回 `encryptedWorldId`，需后续轮询状态。

### 2. 进入房间 (Enter Travel)
客户端使用服务端换取的一次性 `ticket` 创建实际 Travel 并获取 RTC 配置。
*   **ticket** (必选): 由“获取体验凭证”接口返回，有效期 1800 秒，仅限使用一次。
*   **响应关键字段**:
    *   `encryptedTravelId`: 后续所有 Travel 操作的核心 ID。
    *   `rtcConfig`: 包含 `channelId`, `appId`, `token`, `userId`，用于建立实时连接。
    *   `version`: 必须确认为 `actingV2` 才能进行后续的暂停/恢复操作。

### 3. 发送文本指令 (Instruct Travel)
在 Travel 运行期间，通过文本指令驱动角色表演。
*   **content** (必选): 指令内容，最长 2000 字符。
*   **clientRequestId** (可选): 计费幂等键，重试同一条逻辑指令时应复用此值以避免重复计费。
*   **状态限制**: 仅在 Travel 状态为 `running` 或 `paused` 时可调用。若在 `paused` 状态下发送指令，系统仅接受指令但**不会自动恢复**播放，需另行调用恢复接口。

## 标准使用流程

典型的 Acting 体验开发流程如下：

1.  **创建 World**: 调用 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) 获取 `encryptedWorldId`。
2.  **轮询构建状态**: 调用“查询 World 构建状态”接口，每 3-5 秒轮询一次，直到 `status` 变为 `ready`。
3.  **获取凭证**: 服务端调用“获取体验凭证”接口，使用 `encryptedWorldId` 换取一次性 `ticket`。
4.  **客户端进房**: 客户端调用 [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md)，传入 `ticket` 获取 `encryptedTravelId` 和 `rtcConfig`。
5.  **实时互动**:
    *   建立 RTC 连接开始播放。
    *   调用“查询 Travel 状态”接口同步进度和章节信息。
    *   调用“发送文本过程指令”接口驱动剧情发展。
    *   如需中断，可调用“暂停 Travel”，后续再调用“恢复 Travel”。
6.  **结束与产物**: 调用“结束 Travel”接口。待状态变为 `completed` 后，调用“查询 Travel 产物”接口获取视频链接。推荐使用 `withInstructionAndWatermark` 变体作为对外交付素材。

## 限制与注意事项

*   **Ticket 时效性**: `ticket` 有效期仅为 30 分钟且只能成功使用一次。过期或已使用后必须重新从服务端获取，不可持久化存储。
*   **状态屏障**: 暂停 Travel 是一个异步过程，收到成功响应后建议继续轮询状态直至确认为 `paused`，通常存在约 3 秒的状态延迟。
*   **无推流超时**: 如果进房后超过 `noStreamAutoEndTimeoutSec` (默认 30s) 仍未收到推流，Travel 会自动结束并标记为 `failed`，此时不生成回放产物。
*   **画幅一致性**: `aspectRatio` 在创建 World 时确定，进房后播放器方向以此为准，暂停/恢复操作不会改变画幅。
*   **错误处理**: 所有接口失败均返回非零 `code`。常见错误包括 `403003` (鉴权失败)、`400000` (参数错误)、`401011` (Ticket 已使用) 等，具体请参照 HappyOyster 错误码文档。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)


