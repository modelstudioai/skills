# decision model

decision model 是百炼平台提供的专用结构化决策模型，一次前向推理即可同步返回分类（choice）、是非判断（noul）和有序评分（score）三类结果及其概率分布与置信度，**不生成文本输出**。适用于工单分流、内容审核、智能体路由、任务完成度校验等低延迟、高确定性的决策场景。其设计目标是替代传统 [prompt](../guides/prompt.md)-based 分类方案，提供更稳定、可解释、可计量的决策能力。

## 支持的模型/功能

- **正式版模型**：`decision-model`，支持文本 + 单图/多图联合输入，上下文上限为 268,288 Token；图像输入需通过 HTTP 直接调用，[DashScope Python SDK 2.0.1 的 `client.decision.create`](../../raw/model-api-reference/decision-model/decision-model-api.md) 当前尚不支持 `images` 参数。
- **预览版模型**：`decision-model-preview`，仅支持文本输入，上下文上限为 65,536 Token，适合快速验证逻辑与问题定义。
- **三类问题类型**：
  - `choice`：多选一判定（如“派单团队”），返回最可能选项及全量概率分布；
  - `noul`：是非二元判断（如“是否需升级”），返回 `P(yes)` 概率值；
  - `score`：有序量表打分（如“严重度 1–4 级”），返回加权得分索引及各等级概率。

所有问题均支持自定义 `instructions`（评判标准）与 `criteria`（选项/等级描述），确保业务语义对齐。详细能力说明见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 关键参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | `String` | 是 | 固定为 `"decision-model"` 或 `"decision-model-preview"` |
| `state` | `String / Object / Array` | 是 | 待决策的业务上下文（如工单 JSON、对话文本），对象将被序列化后送入模型 |
| `image` 或 `images` | `Object` / `Array<Object>` | 否（仅 `decision-model`） | 单图或最多 16 张图（每请求），支持 URL 或 `data:image/...;base64,...` 格式；详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中图像输入示例 |
| `questions` | `Object` | 是 | 键为问题 ID，值为问题对象，含 `type`（`choice`/`noul`/`score`）、`instructions` 和 `criteria` |

> **注意**：`choice` 选项数上限 255（建议补 `other` 兜底）；`score` 等级数建议 3–7 级；单请求问题数上限 16，延迟随问题数近线性增长。

## 使用方式

- **协议与端点**：统一使用 TypeSafe System One 协议，HTTP POST 到 `/compatible-mode/v1/systemone`，Endpoint 需按地域拼接 workspace ID，例如华北2（北京）为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone`（参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中的 Endpoint 表格）。
- **认证**：Header 中传 `Authorization: Bearer $DASHSCOPE_API_KEY`，API Key 需提前配置为环境变量。
- **SDK 调用**：
  - Python：`dashscope.Client().decision.create(...)`（要求 SDK ≥ 2.0.1）；
  - Java：`DecisionModel.call(...)`（要求 SDK ≥ 2.23.3）；
  - TypeSafe：直接调用 `system_one(...)`。
- **调试建议**：首次集成前，务必通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 在线体验预设场景（如客服对话判断、Agent 完成度核验），快速验证问题定义与结果分布。

## 限制和注意事项

- **Token 限制严格**：`decision-model` 输入上限 268,288 Token，超长 `state` 将被拒绝；`decision-model-preview` 仅 65,536 Token，且不支持图像。
- **图像输入兼容性缺口**：当前 DashScope Python SDK 2.0.1 的 `client.decision.create` 方法**不支持 `images` 参数**，必须使用原生 HTTP 调用或等待 SDK 更新；该限制已在 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中明确标注。
- **无文本生成**：模型不返回任何自由文本，仅输出结构化答案（`.answers[question_id].choice` / `.noul` / `.score`）及 `.usage`（token 数、延迟等），不可用于摘要、改写等任务。
- **地域覆盖差异**：`decision-model` 在全部地域（含德国、日本、中国香港等）可用；而 `decision-model-preview` 仅在部分地域开放，具体以控制台实际可用模型列表为准。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)


