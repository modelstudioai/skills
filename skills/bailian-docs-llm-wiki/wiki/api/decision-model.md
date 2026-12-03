# decision model

决策模型（decision model）是百炼平台专为结构化判断任务设计的轻量级推理服务，一次前向计算即可同步返回多个问题的分类、是非判断或有序评分结果及其概率分布与置信度，**不生成文本输出**。适用于工单分流、内容审核、智能体路由、任务完成度校验等低延迟、高并发的决策场景。其设计目标是将复杂业务逻辑中的“判断”环节标准化、可量化、可审计。

## 支持的模型与功能

- 正式版模型：`decision-model`，上下文上限为 268,288 Token，支持图像输入（`image` / `images` / `assets`），推荐用于生产环境。详情见 [决策模型稳定版文档](../../model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md)。
- 预览版模型：`decision-model-preview`，已于 **2026 年 12 月 14 日下线**，不可再调用（参见 [产品公告](../../product-updates/service-announcements/product-announcements.md#announcement-118907)）。当前所有新接入应使用 `decision-model`。
- 支持三类问题类型：
  - `choice`：多选一（如工单分类、意图识别），返回最可能选项及各选项概率；
  - `noul`：是非判断（Yes/No/Unknown），返回布尔结果及 `true`/`false` 概率；
  - `score`：有序量表打分（如严重程度 1–4 级），返回最可能等级及各级概率，并对 `choice` 和 `score` 额外返回整体置信度（`confidence` 字段）。

> **注意**：原始文档中提及 `decision-model-preview` 仍作为可选值列出，但其实际已下线；该信息已过时，开发者应忽略该选项。请以 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中的下线声明为准。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | `String` | 是 | 固定为 `"decision-model"`（`decision-model-preview` 已停用） |
| `state` | `String` / `Object` / `Array` | 是 | 待决策的业务上下文，可为纯文本、JSON 对象或数组；对象/数组会被序列化后送入模型 |
| `image` / `images` / `assets` | `Object` / `Array<Object>` / `Object` | 否（互斥） | 图像输入方式：<br>• `image`: 单图，全局可见；<br>• `images`: 多图，全部问题共享；<br>• `assets`: 资产映射，支持按 ID 绑定到 `state` 或具体问题的 `instructions`/`criteria`，实现“每题看指定图”——这是唯一支持细粒度图像作用域的方式，详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) |
| `questions` | `Object` | 是 | 键为问题 ID，值为问题对象；每个问题必须指定 `type`（`choice`/`noul`/`score`），并根据类型提供 `criteria`（选项映射或等级数组）和可选 `instructions` |

- 问题数上限：16 个（延迟随问题数近似线性增长）  
- `choice` 选项数：1–255 项（建议覆盖全量并含 `other` 兜底）  
- `score` 等级数：2–255 级（生产推荐 3–7 级，确保语义可区分）  

## 使用方式

- **协议与端点**：HTTP POST 至 `/{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1/systemone`，需配置 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `Content-Type: application/json`。地域与域名详见 [地域与域名](../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。
- **SDK 支持**：
  - Python：DashScope SDK ≥ 2.0.1 支持基础调用（`client.decision.create`）；≥ 2.1.0 支持通过 `extra_body` 透传 `image`/`images`/`assets`（目前尚未成为具名参数）；
  - Java：DashScope SDK ≥ 2.23.3 支持 `DecisionModel.call`，但**暂不支持图像输入**，需改用 HTTP 原生调用；
- **在线调试**：开发前建议先通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 体验预设场景（客服判断、Agent 完成度核验等），快速验证 `state` 与 `questions` 设计效果，再集成到代码中。该能力在 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中有详细说明。

## 限制和注意事项

- **图像输入互斥性**：`image`、`images`、`assets` 三者最多出现一个；显式传 `null` 也视为“已出现”，将导致校验失败。
- **`assets` 特殊规则**：`assets.<asset_id>.type` 在 `assets` 中为必填（固定 `"image"`），而在 `image`/`images` 中可省略；遗漏将返回 `IMAGE_TYPE_INVALID`。
- **Base64 格式严格**：若使用 `data_base64` 字段，必须为**纯 Base64 字符串（无 `data:image/...;base64,` 前缀）**；带前缀将返回 `IMAGE_BASE64_INVALID`。
- **Token 限制**：`decision-model` 上下文上限为 268,288 Token；超长 `state` 将被直接拒绝，不触发截断或降级。
- **错误处理**：Python SDK 抛出 `DashScopeError`，Java SDK 抛出 `ApiException`；常见错误码（如 `IMAGE_SOURCE_INVALID`、`INVALID_FIELD`）含义详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)


