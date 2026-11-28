# decision model

决策模型（decision model）是百炼平台专为结构化判断任务设计的推理服务，不生成自由文本，而是对输入 `state` 一次性返回多类问题的判定结果、概率分布与置信度。适用于工单分流、内容审核、智能体路由、结果校验等低延迟、高确定性要求的场景。其核心能力基于 TypeSafe System One 协议实现，详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 支持的模型与功能

- **正式版模型**：`decision-model`，支持文本+图像（单图/多图）联合决策，上下文上限为 268,288 [Token](../concepts/token.md)。
- **预览版模型**：`decision-model-preview`，仅支持纯文本输入，上下文上限为 65,536 [Token](../concepts/token.md)，适合快速验证逻辑。
- **问题类型**：
  - `choice`：多选一分类（如“派单团队”），返回最可能选项及各选项概率；
  - `noul`：是非判断（yes/no），返回 `P(yes)` 概率值；
  - `score`：有序量表评分（如严重度 1–4 级），返回加权等级索引及各级概率。
- 所有类型均返回概率分布；`choice` 与 `score` 额外提供置信度（confidence score）。详细能力说明见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | `String` | 是 | 取值为 `"decision-model"` 或 `"decision-model-preview"` |
| `state` | `String / Object / Array` | 是 | 待决策的业务状态（工单、对话、JSON 对象等），对象将被序列化后送入模型 |
| `image` / `images` | `Object` / `Array<Object>` | 否（仅 `decision-model` 支持） | 单图或最多 16 张图（每请求），支持 URL 或 `data:image/...;base64,...` 格式；注意 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 明确指出 DashScope Python SDK 2.0.1 尚未支持 `images` 参数 |
| `questions` | `Object` | 是 | 键为自定义 question ID，值为问题对象，含 `type`、`instructions` 和 `criteria` 字段 |

> **注意**：`criteria` 结构因 `type` 而异：  
> - `choice`：`{ "key": "description", ... }`（建议包含 `"other"` 兜底项）；  
> - `noul`：可选 `{ "true": "...", "false": "..." }` 描述；  
> - `score`：`["低", "中低", "中高", "高"]`（2–255 级，推荐 3–7 级）。

## 使用方式

- **HTTP 调用**：向 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1/systemone` 发起 `POST` 请求，需设置 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `Content-Type: application/json`。
- **SDK 调用**：
  - Python：使用 DashScope SDK ≥2.0.1 的 `client.decision.create()`（注意图像输入暂不支持 `images` 参数，详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)）；
  - Java：使用 DashScope SDK ≥2.23.3 的 `DecisionModel.call()`；
  - TypeSafe：直接调用 `client.system_one()`。
- **在线调试**：推荐先通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 体验预设场景（如客服对话判断、Agent 完成度核验），快速验证问题设计与输出效果。

## 限制和注意事项

- **数量限制**：单次请求最多 16 个问题；`choice` 选项 ≤ 255；`score` 等级 2–255（建议 3–7 级）；图像总数 ≤ 16 张（每问题 ≤ 4 张）。
- **上下文长度**：`decision-model` 支持最大 268,288 [Token](../concepts/token.md)，`decision-model-preview` 仅支持 65,536 Token；超长 `state` 将被拒绝。
- **图像支持差异**：`decision-model-preview` **不支持图像输入**；仅 `decision-model` 支持，且必须通过 HTTP 直接调用（SDK 尚未覆盖 `images` 字段）。
- **延迟特性**：响应延迟随问题数近线性增长，与输出长度无关（因无文本生成）。
- > **注意**：文档中提及的 `decision-model` 在德国（法兰克福）、日本（东京）、中国香港等地域的 Endpoint 明确标注了 `<br>decision-model`，而美国（弗吉尼亚）和新加坡未标注，但实际均支持该模型名——此为文档排版歧义，非功能限制，以实际 API 调用为准。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)


