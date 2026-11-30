# decision model

decision model 是百炼平台提供的专用推理服务，遵循 System One 协议，支持单次前向调用同步返回结构化决策结果（包括分类标签、置信度评分、是非判断及完整概率分布）。该模型适用于风控审核、内容合规判定、策略路由等需明确可解释输出的场景。其设计目标是低延迟、高确定性，不支持流式响应或生成式文本续写。

## 支持的模型/功能

- 当前稳定可用的决策模型为 `decision-model-stable`，详见 [decision-model 模型信息](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md)  
- 核心能力：同步返回三类结构化输出：  
  - `label`（字符串分类结果，如 `"ALLOW"` / `"BLOCK"`）  
  - `score`（浮点数，0–1 区间归一化置信度）  
  - `binary_decision`（布尔值，`true`/`false` 的是非判断）  
  - 附带 `probabilities` 字段（各候选 label 的完整概率分布）  
- 不支持多轮对话、上下文记忆或非结构化文本生成；所有输入视为独立决策样本。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `input` | string | 是 | 待决策的原始文本，最大长度 8192 tokens（超出将被截断） |
| `candidate_labels` | array[string] | 否 | 显式指定候选分类集合（如 `["APPROVE", "REJECT", "PENDING"]`），未提供时使用模型内置默认集；**必须与 [decision-model 模型信息](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 中声明的 label space 一致** |
| `threshold` | number | 否 | 置信度阈值（0.0–1.0），低于此值时 `binary_decision` 强制为 `false`；默认 `0.5` |

> **注意**：原始文档 [决策模型 API 参考](../../raw/model-api-reference/decision-model/decision-model-api.md) 中曾提及 `enable_explanation: boolean` 参数，但该字段已在 v2.3+ 版本中移除，实际调用将忽略——请以 [decision-model 模型信息](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 的最新参数列表为准。

## 使用方式

通过 HTTP POST 调用 `/v1/models/decision-model-stable:predict`（需携带 `Authorization: Bearer <api_key>`）：

```json
{
  "input": "用户提交的待审核内容",
  "candidate_labels": ["SAFE", "RISKY", "ILLEGAL"],
  "threshold": 0.7
}
```

响应示例：
```json
{
  "label": "RISKY",
  "score": 0.82,
  "binary_decision": true,
  "probabilities": {"SAFE": 0.05, "RISKY": 0.82, "ILLEGAL": 0.13}
}
```

## 限制和注意事项

- 输入文本超长时自动截断至 8192 tokens，**不会报错但可能影响决策准确性**；建议预处理控制长度。  
- `candidate_labels` 若为空或与模型训练 label space 不匹配，将回退至默认集并返回警告头 `X-Warning: fallback_to_default_labels`。  
- 每个请求仅支持单条 `input`；批量处理需客户端自行并发调用。  
- 限流策略以 [decision-model 模型信息](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 公布的 QPS 和总调用量为准，超出将返回 `429 Too Many Requests`。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md)


