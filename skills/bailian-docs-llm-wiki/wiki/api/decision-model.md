# decision model

百炼决策模型（`decision-model`）是一类专为结构化决策任务设计的推理模型，不生成自由文本，而是对输入 `state` 一次性返回多个预定义问题的判定结果（分类、是非、评分）及其概率分布与置信度。适用于工单分流、内容审核、智能体路由、结果校验等低延迟、高确定性要求的场景。其核心能力基于 [决策模型 API (raw/model-api-reference/decision-model/decision-model-api.md)](../../raw/model-api-reference/decision-model/decision-model-api.md) 定义。

## 支持的模型与功能

- **正式版**：`decision-model`，支持文本 + 单图/多图联合输入，上下文上限 268,288 [Token](../concepts/token.md)。
- **预览版**：`decision-model-preview`，仅支持纯文本输入，上下文上限 65,536 [Token](../concepts/token.md)，适合快速验证逻辑。
- **问题类型**：
  - `choice`：多选一（如工单归属团队），返回最可能选项及各选项概率；
  - `noul`（yes/no/unknown/likely）：是非判断（如“是否需升级”），返回 `P(yes)` 和 `P(no)`；
  - `score`：有序量表打分（如严重度 1–4 级），返回加权得分索引及各级概率分布。
- 图像输入仅在 `decision-model` 正式版中可用，且需通过 HTTP 直接调用；[决策模型 API (raw/model-api-reference/decision-model/decision-model-api.md)](../../raw/model-api-reference/decision-model/decision-model-api.md) 明确指出 DashScope Python SDK 2.0.1 的 `client.decision.create` **暂不支持 `images` 参数**。

## 关键参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | `String` | 是 | 固定为 `"decision-model"` 或 `"decision-model-preview"` |
| `state` | `String / Object / Array` | 是 | 待决策的业务状态（工单、对话、JSON 对象等），对象将被序列化后送入模型 |
| `image` 或 `images` | `Object` / `Array<Object>` | 否（仅 `decision-model`） | 单图或最多 16 张图（每请求），格式为 `url` 或 `data:image/...;base64,...` |
| `questions` | `Object` | 是 | 键为问题 ID，值为问题对象，含 `type`、`instructions`、`criteria`（结构依类型而异） |

> **注意**：`questions` 中每个问题的 `criteria` 字段语义严格依赖 `type` —— `choice` 要求 `Object` 映射，`score` 要求 `Array` 描述等级，`noul` 可选 `{"true": "...", "false": "..."}`。该约束在 [决策模型 API (raw/model-api-reference/decision-model/decision-model-api.md)](../../raw/model-api-reference/decision-model/decision-model-api.md) 的“问题对象属性”小节中有明确定义，不可混用。

## 使用方式

- **协议与端点**：统一使用 TypeSafe System One 协议，`POST /compatible-mode/v1/systemone`，Endpoint 需按地域拼接（如华北2：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone`）。
- **认证**：Header 中传 `Authorization: Bearer $DASHSCOPE_API_KEY`，API Key 需提前配置为环境变量 `DASHSCOPE_API_KEY`（参见 [配置 API Key 到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)）。
- **SDK 调用**：
  - Python：`dashscope.Client().decision.create(...)`（注意：图像输入需绕过 SDK，改用 `urllib`/`requests` 手动构造 HTTP 请求）；
  - Java：`DecisionModel.call(...)`（支持全部参数，含图像）；
  - TypeSafe：`client.system_one(...)`（需手动指定 `base_url`）。

## 限制和注意事项

- **数量限制**：单次请求最多 16 个问题；`choice` 选项 ≤ 255；`score` 等级数 2–255（推荐 3–7 级）；单请求最多 16 张图，每张图最多 4 张（指 `image`/`images` 中单个元素的图数？原文未明确定义，但 [决策模型 API (raw/model-api-reference/decision-model/decision-model-api.md)](../../raw/model-api-reference/decision-model/decision-model-api.md) 明确写“每个问题最多 4 张图”，此处以原文为准）。
- **上下文长度**：`decision-model` 为 268,288 [Token](../concepts/token.md)，`decision-model-preview` 为 65,536 Token；超长 `state` 将被直接拒绝，**无截断或自动压缩**。
- **延迟特性**：响应延迟随问题数量近线性增长，与输出长度无关（因无文本生成）。
- **图像兼容性**：Base64 图片必须带正确 MIME 类型（如 `data:image/png;base64,...`），URL 必须可公开访问；私有 OSS Bucket 需配置跨域或临时签名 URL。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)


