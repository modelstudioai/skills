# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

泛企业 VOC（Voice of Customer）挖掘是百炼平台全妙轻应用系列提供的一项 API 能力，用于从用户评论、反馈等非结构化文本中提取购买动机、未满足需求、使用场景、正负面观点等维度的结构化信息。该能力通过 `RunEnterpriseVocAnalysis` 接口对外暴露，支持自定义标签体系与过滤规则，适用于产品洞察、舆情分析等业务场景。本文档汇总了 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 目录下的核心接口说明。

## 支持的模型与功能

根据 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 接口定义：

- **模型选择**：通过 `modelId` 参数指定底层大模型，示例值为 `qwen-max`。
- **核心能力**：
  - 多维度关键词/短语抽取（购买动机、未满足需求点、使用场景、正负面观点）。
  - 业务标签体系打标（`tags`）。
  - 过滤标签命中判断（`filterTags`），返回是否命中及命中值。
  - 可选溯源（`sourceTrace`），返回推理模型的推理内容 `reasonContent`。
  - Token 用量统计（输入/输出/总量）。

## 关键参数

### 请求语法

```http
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

### 路径参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 百炼业务空间唯一标识，如 `llm-xx` |

### 主要请求参数

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| taskDescription | string | 任务描述 Prompt，定义抽取维度与角色 |
| modelId | string | 模型 ID，例如 `qwen-max` |
| content | string | 待分析的文本内容（可为评论 JSON 数组） |
| outputFormat | string | 期望的输出格式模板，如 `{"text1":"xxxx","text2":"xxxx"}` |
| extraInfo | string | 业务补充信息 |
| tags | array\<object\> | 业务标签体系，元素含 `tagName`、`tagDefinePrompt` |
| filterTags | array\<object\> | 过滤标签，结构同 `tags` |
| sourceTrace | boolean | 是否启用溯源 |
| positiveFilter | boolean | 正向过滤开关 |
| apiKey | string | 百炼 API Key，如 `sk-xxxx` |

### 返回结构要点

- `header`：包含 `event`（如 `task-finished`）、`sessionId`、`taskId`、`traceId`、`errorCode`、`errorMessage`。
- `payload.output.text`：抽取结果摘要文本。
- `payload.output.filterResult.filterResults[]`：每项含 `tagName`、`tagValue`（"是"/"否"）、`hit`。
- `payload.output.reasonContent`：启用溯源时的推理过程。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`。
- `requestId`：请求唯一标识。

## 使用方式

1. **获取 workspaceId**：在百炼控制台获取业务空间 ID，作为 URL 路径参数传入。
2. **鉴权**：可通过 RAM 授权 `quanmiaolightapp:RunEnterpriseVocAnalysis` 操作（访问级别为全部资源），或在请求体中携带 `apiKey`。
3. **调试**：推荐先在 OpenAPI Explorer 中直接运行接口，自动生成 SDK 代码示例，免去签名计算。
4. **构造请求**：将待分析评论放入 `content`，在 `taskDescription` 中明确抽取维度；如需分类打标，配置 `tags`；如需筛选特定人群/场景，配置 `filterTags`。
5. **解析响应**：以 `header.event == "task-finished"` 判断任务完成，读取 `payload.output.text` 获取结构化结果，结合 `filterResults` 做下游过滤。

完整字段定义参见 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)。

## 限制与注意事项

> **注意**：启用 `sourceTrace=true` 时**不支持自定义 `outputFormat`**，两者互斥，需二选一。

> **注意**：接口文档中所有请求参数（包括 `content`、`modelId`）均标注为"否"（非必填），但实际调用时 `content` 与 `workspaceId` 缺失会导致无意义结果或鉴权失败，建议视为业务必填项处理。

- **权限错误**：HTTP 403 `NoPermission` 通常由 `workspaceId` 赋值错误或 RAM 未授权导致，请优先检查该字段。
- **输出格式**：`outputFormat` 为字符串模板而非强 Schema，模型可能偏离格式，下游需做容错解析。
- **Token 成本**：长评论列表会显著放大 `inputTokens`，建议分批提交并监控 `usage`。
- **标签定义**：`tagDefinePrompt` 的质量直接决定打标与过滤准确率，应给出明确的判定边界与示例。
- **变更跟踪**：接口字段可能随版本演进，集成前请核对官方变更历史。

## 来源文档

- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)
- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)


