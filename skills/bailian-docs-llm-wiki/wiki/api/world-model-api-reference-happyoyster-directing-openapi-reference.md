# world model api reference happyoyster directing openapi reference

HappyOyster Directing API 提供了一套完整的实时导演世界（World）与体验会话（Travel）管理接口，支持通过自然语言 Prompt 或结构化剧本创建交互式视频场景。开发者可通过该 API 实现从 World 构建、凭证获取、客户端进房到实时指令控制及产物查询的全生命周期管理。本文档汇总了核心接口的调用规范、参数约束及最佳实践。

## 1. 核心功能与模型支持

Directing 模式固定使用 `mode=2`，进房版本固定为 `storyV2`。根据创建方式不同，分为两种子模式：

*   **普通模式 (`creationModel=simple`)**：默认模式。用户通过自然语言 `prompt` 描述场景，服务端异步构建 World。在 Travel 运行期间，可通过发送文本指令动态改变画面内容。
*   **剧本模式 (`creationModel=scriptlist`)**：用户提交包含 45 个 turn 的结构化剧本列表。在 Travel 运行期间，不支持单条指令插入，而是通过“剧本全量更新”接口替换整个剧本序列。

> **注意**：本系列接口仅用于创建和管理 Directing World。若传入非 `2` 的 mode 值，或在普通模式下尝试使用剧本更新接口，将返回错误码 `400000`。具体接口列表可参考 [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。

## 2. 关键鉴权与调用限制

不同阶段的接口对 API Key 类型有严格区分，请特别注意以下权限隔离：

| 操作阶段 | 典型接口 | 鉴权要求 | 说明 |
| :--- | :--- | :--- | :--- |
| **World 管理** | 创建、删除、查询详情/列表 | **仅主 API Key** (`sk-`) | 临时 API Key (`st-`) 调用返回 `403003`。 |
| **凭证获取** | 获取体验凭证 (Ticket) | **仅主 API Key** (`sk-`) | Ticket 有效期 30 分钟，一次性使用。 |
| **Travel 交互** | 进入房间、暂停、恢复、回溯、结束、发送指令、查询状态 | **主/临时 API Key 均可** | 客户端进房需携带有效的 `ticket`。 |

*   **异步构建机制**：创建 World 时推荐设置 `async=true`。接口立即返回 `encryptedWorldId`，客户端需轮询[HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md)直至状态变为 `ready`。同步模式最长等待 120 秒，超时后自动降级为异步。
*   **地域 Endpoint**：所有请求需替换 `{WorkspaceId}`，并根据部署区域选择新加坡 (`ap-southeast-1`) 或美国弗吉尼亚 (`us-east-1`) 域名。

## 3. 主要接口使用指南

### 3.1 创建 World
调用 `POST /worlds` 创建场景。
*   **普通模式**：需提供 `prompt`，可选 `inputImages`（参考图）。
*   **剧本模式**：需提供 `scriptList`，其中 `acts` 数组必须包含恰好 45 个元素，`turn` 字段需连续覆盖 1-45。
*   **固定参数**：`aspectRatio` 和 `maxExperienceTimeSec` 在此模式下固定为 `null`，无需传入。

### 3.2 获取凭证与进房
1.  **获取 Ticket**：服务端调用 `POST /worlds/get-travel-credential`，传入 `encryptedWorldId`。确保 World 状态为 `ready`。
2.  **客户端进房**：客户端调用 `POST /travels/enter-travel`，传入 `ticket`。成功后返回 `encryptedTravelId` 和 RTC 配置信息。
    *   *注意*：Directing 模式不消费 `maxExperienceTimeSec`，请勿在进房请求中传入该字段，否则可能报错。

### 3.3 Travel 实时控制
根据 `creationModel` 的不同，控制方式有所区别：

*   **普通模式 (`simple`)**：
    *   调用 `POST /travels/instruct` 发送文本指令。
    *   建议每 2-5 秒轮询 `GET /travels/status` 以获取最新章节信息和指令执行状态。
*   **剧本模式 (`scriptlist`)**：
    *   调用 `POST /travels/update-script` 进行全量更新。
    *   **约束**：必须提交完整的 45 个 act，不支持增量更新。详见 [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)。

### 3.4 播放控制 (Pause/Resume/Rewind)
*   **暂停**：调用 `POST /travels/pause`。状态确认为异步过程，建议轮询状态直到显示 `paused`。
*   **回溯**：必须在 `paused` 状态下调用 `POST /travels/rewind`。传入 `rewindToSec`，服务端会将其四舍五入到最近的 4 秒边界。
*   **恢复**：调用 `POST /travels/resume`，使 Travel 重新进入 `running` 状态。

## 4. 产物查询与清理

*   **查询产物**：Travel 结束后（状态为 `completed`），调用 `GET /travels/artifacts` 获取录制原片及合成变体（带水印、带指令叠加等）。原片可用是返回响应的前提。
*   **删除 World**：调用 `POST /worlds/delete` 释放资源。若 World 已不存在，接口幂等返回 `deleted=false`，不会报错。

## 5. 常见错误码速查

*   `403003`: 鉴权失败，使用了临时 API Key 调用仅限主 API Key 的接口。
*   `400000`: 参数错误，如 Mode 不为 2，或剧本模式提交了非 45 条 acts。
*   `401011`: Ticket 无效，通常因重复使用或过期导致。
*   `403007`: 未购买对应规格或容量不足。

## 来源文档

- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)
- [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference)
- [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-build-status-api-reference)
- [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-enter-travel-api-reference)
- [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-get-travel-credential-api-reference)
- [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-status-api-reference)
- [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-pause-travel-api-reference)
- [HappyOyster-Directing-恢复Travel API参考](../../raw/_short/happyoyster-directing-resume-travel-api-referenc-594ac8725680fe8b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-resume-travel-api-reference)
- [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-rewind-travel-api-reference)
- [HappyOyster-Directing-结束Travel API参考](../../raw/_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-end-travel-api-reference)
- [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-update-script-api-reference)
- [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-instruct-travel-api-reference)
- [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-detail-api-reference)
- [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-list-api-reference)
- [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-list-api-reference)
- [HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-delete-world-api-reference)
- [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-artifacts-api-reference)


