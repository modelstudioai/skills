# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

本文档介绍百炼平台“泛企业 VOC（Voice of Customer）挖掘”模块的核心 API `RunEnterpriseVocAnalysis`。该接口用于从用户评论或文本中提取购买动机、未满足需求、使用场景及正负面观点等结构化信息，支持自定义标签体系与溯源功能。开发者可通过此 API 实现对企业客户反馈的自动化分析与洞察提取。

## 核心功能与模型支持

`RunEnterpriseVocAnalysis` 是 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 目录下唯一提供的分析接口。它主要执行以下任务：
*   **多维度信息提取**：识别评论中的购买动机、未满足需求点、使用场景以及正负面观点。
*   **自定义标签分析**：支持传入业务标签体系（`tags`）和过滤标签（`filterTags`），对文本进行特定维度的命中判断。
*   **推理过程展示**：若启用相关配置，可返回模型的推理内容（`reasonContent`）。

默认情况下，该接口调用大语言模型进行分析，示例中提到的模型 ID 为 `qwen-max`，但具体支持的模型列表需参考百炼平台当前的模型服务状态。

## 关键参数说明

调用该 API 时，需重点关注请求路径参数与 Body 参数。详细定义请参见 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)。

### 路径参数
| 名称 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| workspaceId | string | 是 | 百炼业务空间唯一标识，格式如 `llm-xx`。 |

### 主要请求参数
| 名称 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| content | string | 否 | 需要分析的原始文本内容。 |
| taskDescription | string | 否 | 任务描述提示词，指导模型如何提取维度（如索引、购买动机等）。 |
| modelId | string | 否 | 指定使用的模型 ID，例如 `qwen-max`。 |
| tags | array<object> | 否 | 业务标签体系，包含 `tagName` 和 `tagDefinePrompt`。 |
| filterTags | array<object> | 否 | 过滤标签体系，用于判断是否命中特定标签。 |
| sourceTrace | boolean | 否 | 是否启用溯源。**注意**：启用溯源时不支持自定义 `outputFormat`。 |
| outputFormat | string | 否 | 期望的输出格式字符串。 |
| apiKey | string | 否 | 百炼 API Key。 |

## 使用方式

### 请求语法
```http
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

### 响应结构
成功调用后，返回 JSON 格式数据，主要包含 `header`（消息头）、`payload`（消息体）和 `requestId`。
*   **payload.output.text**: 输出的摘要文本或分析结果。
*   **payload.output.filterResult**: 当传入 `filterTags` 时，返回命中标签的结果列表，包含 `tagName`、`tagValue`（是/否）和 `hit`（布尔值）。
*   **payload.usage**: Token 消耗统计，包括 `inputTokens`、`outputTokens` 和 `totalTokens`。

### 调试建议
建议在 OpenAPI Explorer 中直接运行该接口以生成 SDK 代码示例，避免手动计算签名带来的错误。

## 限制与注意事项

1.  **权限要求**：调用者需要具备 RAM 权限策略中的 `quanmiaolightapp:RunEnterpriseVocAnalysis` 操作权限。如果返回 `403 NoPermission` 错误，请检查 `workspaceId` 赋值是否正确以及 RAM 用户是否已授权。
2.  **溯源冲突**：根据 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 文档说明，当 `sourceTrace` 设置为 `true` 时，系统将忽略或报错处理自定义的 `outputFormat` 参数，请务必注意此互斥关系。
3.  **参数可选性**：虽然大部分参数标记为非必填，但为了获得准确的分析结果，建议至少提供 `content` 和明确的 `taskDescription` 或 `tags` 定义。
4.  **目录结构一致性**：[泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 页面仅列出了 `RunEnterpriseVocAnalysis` 一个子项，表明当前版本下该模块功能较为单一，后续如有新增接口需关注官方更新。

## 来源文档

- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)
- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)


