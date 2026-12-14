# world model api reference happyoyster directing openapi reference

HappyOyster Directing API 提供了一套完整的实时导演世界（World）与体验会话（Travel）管理接口，支持通过自然语言 Prompt 或结构化剧本创建沉浸式视频体验。开发者可通过该 API 实现从 World 构建、凭证获取、客户端进房到过程控制及产物查询的全生命周期管理。本文档汇总了核心接口的调用规范、参数约束及状态流转逻辑。

## 1. 核心功能与模型支持

Directing 模式主要包含两个核心实体：**World**（静态场景/剧本容器）和 **Travel**（动态体验会话）。

*   **World 创建模式**：
    *   **普通模式 (`simple`)**：基于自然语言 `prompt` 生成场景，支持文本+参考图输入。
    *   **剧本模式 (`scriptlist`)**：基于结构化的 `ScriptList`（包含角色、场景、45个 turn 的 act 列表）生成场景。
    *   详细参数定义请参见 [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)。
*   **Travel 控制能力**：
    *   支持暂停、恢复、回溯（Rewind）以及发送实时指令。
    *   **注意**：不同创建模式支持的运行时控制接口不同。`simple` 模式 Travel 使用“发送过程指令”接口；`scriptlist` 模式 Travel 使用“剧本全量更新”接口。

## 2. 关键鉴权与调用限制

API 对鉴权方式有严格区分，错误使用将导致 `403003` 错误。

| 操作类型 | 推荐调用方 | 鉴权要求 | 说明 |
| :--- | :--- | :--- | :--- |
| **World 管理** (创建/删除/详情/列表) | 服务端 | **仅主 API Key** (`sk-`) | 临时 Key (`st-`) 不可用。 |
| **凭证获取** (Get Ticket) | 服务端 | **仅主 API Key** (`sk-`) | 换取一次性 `ticket`，有效期 30 分钟。 |
| **Travel 运行控制** (进房/状态/暂停/恢复/回溯/指令) | 客户端或服务端 | **主 Key 或 临时 Key** | 进房需携带有效 `ticket`。 |
| **产物查询** (Artifacts) | 服务端 | **仅主 API Key** (`sk-`) | 需 Travel 状态为 `completed`。 |

> **注意**：[HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) 明确指出，`ticket` 是一次性凭证，过期或已使用后必须重新换取，且不应持久化为长期访问凭证。

## 3. 标准工作流

典型的 Directing 体验流程如下：

1.  **创建 World**：调用 `POST /worlds`，建议异步模式 (`async=true`)。
2.  **轮询构建状态**：调用 `GET /worlds/build-status`，直到 `status` 变为 `ready`。
3.  **获取凭证**：服务端调用 `POST /worlds/get-travel-credential` 获取 `ticket`。
4.  **进入房间**：客户端调用 `POST /travels/enter-travel`，传入 `ticket`，获取 RTC 配置和 `encryptedTravelId`。
5.  **运行与控制**：
    *   轮询 `GET /travels/status` 监控推流状态。
    *   根据模式调用 `instruct` (simple) 或 `update-script` (scriptlist) 进行内容干预。
    *   如需回溯，先调用 `pause`，确认状态为 `paused` 后调用 `rewind`。
6.  **结束与产物**：调用 `POST /travels/end` 结束会话，随后调用 `GET /travels/artifacts` 获取录制视频。

关于 Travel 状态流转及回溯的前置条件（如必须先暂停才能回溯），请参考 [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md)。

## 4. 关键参数与注意事项

### World 构建参数
*   **resolution**: 目前固定支持 `720p`。
*   **aspectRatio & maxExperienceTimeSec**: 在 Directing 模式下固定为 `null`，无需传入。
*   **mode**: 服务端强制写入 `2` (Directing)，传入其他值返回 `400000`。

### Travel 控制参数
*   **userAgent**: 建议在请求体中显式传入 SDK 版本标识，优先于 HTTP Header。
*   **clientRequestId**: 在发送指令时推荐使用，用于计费去重，但不保证指令只执行一次。
*   **failCode**: 结束 Travel 时，若因无推流超时自动结束，需传入 `TRAVEL_NO_STREAM_AUTO_END`，此情况不生成回放产物。

### 剧本模式特殊约束
*   **Acts 数量**: `scriptlist` 模式的 `acts` 数组必须恰好包含 **45** 条记录，turn 编号连续且不重复。
*   **全量替换**: `update-script` 接口是全量替换当前剧本，不支持增量更新。即使传入其他字段（如 synopsis），也会被忽略，仅 `acts` 生效。详见 [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)。

## 5. 常见错误码速查

*   `403003`: 鉴权失败，使用了临时 API Key 调用仅限主 Key 的接口。
*   `400000`: 参数错误，如 `creationModel` 不匹配、`acts` 数量不为 45、传入非法 `mode` 等。
*   `401011`: `ticket` 无效，可能已过期或已被使用。
*   `403007`: 未购买对应规格资源。
*   `403008`: 容量配置暂不可用。

## 来源文档

- [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference)
- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)
- [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-build-status-api-reference)
- [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-get-travel-credential-api-reference)
- [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-enter-travel-api-reference)
- [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-status-api-reference)
- [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-rewind-travel-api-reference)
- [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-pause-travel-api-reference)
- [HappyOyster-Directing-恢复Travel API参考](../../raw/_short/happyoyster-directing-resume-travel-api-referenc-594ac8725680fe8b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-resume-travel-api-reference)
- [HappyOyster-Directing-结束Travel API参考](../../raw/_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-end-travel-api-reference)
- [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-instruct-travel-api-reference)
- [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-update-script-api-reference)
- [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-detail-api-reference)
- [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-list-api-reference)
- [HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-delete-world-api-reference)
- [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-list-api-reference)
- [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-artifacts-api-reference)


