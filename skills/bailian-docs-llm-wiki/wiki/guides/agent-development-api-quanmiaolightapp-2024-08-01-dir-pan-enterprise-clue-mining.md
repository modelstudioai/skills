# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

本文档介绍百炼平台“全妙轻应用”系列中**泛企业线索挖掘**场景的 API 接口规范。该功能主要包含两个核心步骤：首先通过 `GenerateOutputFormat` 获取标准化的 JSON 输出格式示例，随后调用 `RunTagMiningAnalysis` 执行具体的标签挖掘与分析任务，适用于从非结构化文本中提取企业关键信息。

## 核心功能与接口

泛企业线索挖掘模块由以下两个 API 组成，开发者需按顺序或独立调用以实现完整流程：

1.  **GenerateOutputFormat - 获取输出格式示例**
    用于根据定义的标签体系生成标准的输出格式提示词（Prompt），确保后续分析结果的结构化一致性。详见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)。

2.  **RunTagMiningAnalysis - 标签挖掘分析**
    基于指定的模型和标签体系，对输入文本进行深度分析并返回结构化结果。详见 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)。

## 关键参数说明

### GenerateOutputFormat 请求参数

| 名称 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| workspaceId | string | 是 | 业务空间唯一标识 |
| tags | array<object> | 是 | 标签体系列表，包含 `tagName` (标签名) 和 `tagDefinePrompt` (定义提示词) |
| businessType | string | 否 | 业务类型，如 `clueMining` |
| taskDescription | string | 否 | 任务描述，指导模型如何打标 |
| content | string | 否 | 待分析的样本文本 |

### RunTagMiningAnalysis 请求参数

| 名称 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| workspaceId | string | 是 | 业务空间 ID |
| content | string | 是 | 待分析的实际业务文本 |
| modelId | string | 否 | 指定使用的模型 ID，如 `qwen-max` |
| tags | array<object> | 否 | 标签体系列表，结构同上 |
| outputFormat | string | 否 | 期望的输出格式字符串，通常来自 `GenerateOutputFormat` 的返回值 |
| apiKey | string | 否 | 集成接入的 API 密钥 |

## 使用方式

1.  **定义标签体系**：在代码中构建 `tags` 数组，明确需要提取的企业线索字段（如“是否近期买房”、“客户预算”等）及其定义提示词。
2.  **获取格式模板**：调用 `GenerateOutputFormat` 接口，传入标签体系，获取推荐的 JSON 输出格式字符串。
3.  **执行分析**：调用 `RunTagMiningAnalysis` 接口，传入待分析文本 `content`、标签体系 `tags` 以及上一步获取的 `outputFormat`。
4.  **解析结果**：从响应体的 `payload.output.text` 字段中提取大模型生成的结构化数据。

## 限制与注意事项

*   **权限配置**：调用这两个接口均需要在 RAM 策略中授予相应的 Action 权限（`quanmiaolightapp:GenerateOutputFormat` 和 `quanmiaolightapp:RunTagMiningAnalysis`）。若遇到 `403 NoPermission` 错误，请检查 `workspaceId` 赋值及 RAM 用户权限分配。
*   **Token 消耗监控**：`RunTagMiningAnalysis` 的响应中包含 `usage` 对象，记录了 `inputTokens`、`outputTokens` 和 `totalTokens`，建议在生产环境中监控此指标以控制成本。
*   **调试支持**：两个接口均支持在阿里云 OpenAPI Explorer 中直接调试，可自动生成 SDK 代码示例，降低签名计算复杂度。

> **注意**：在 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) 文档中，`tags` 参数标记为“非必填”，而在 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) 中标记为“必填”。实际开发中，为了获得准确的标签挖掘结果，建议在调用分析接口时也显式提供 `tags` 参数，除非你完全依赖 `outputFormat` 中的预定义逻辑。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)


