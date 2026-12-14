# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

本文档介绍百炼平台“泛企业线索挖掘”轻应用系列中的核心 API，主要包含获取输出格式示例和标签挖掘分析两个接口。开发者可通过这些接口定义业务标签体系，并利用大模型对非结构化文本进行自动化打标与线索提取。

## 功能概述

该模块旨在帮助企业从海量文本数据中挖掘潜在商业线索。通过预定义的标签体系（如客户属性、需求偏好等），系统能够自动分析输入内容并生成结构化的 JSON 结果。核心流程通常包括先调用接口获取标准的输出格式模板，再执行具体的标签挖掘任务。

## 关键 API 详解

### 1. GenerateOutputFormat - 获取输出格式示例

此接口用于根据用户定义的标签体系，生成标准化的提示词或 JSON 输出格式模板，确保后续分析结果的一致性。

*   **请求路径**：`POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat`
*   **核心参数**：
    *   `workspaceId` (必填)：业务空间唯一标识。
    *   `tags` (必填)：标签体系列表，包含 `tagName`（标签名称）和 `tagDefinePrompt`（标签定义提示词）。
    *   `businessType`：业务类型，线索挖掘场景下通常为 `clueMining`。
*   **返回结果**：返回一个 `outputFormat` 字符串，指示模型应如何以 JSON 格式输出结果。

详细参数说明及调试方式请参考 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)。

### 2. RunTagMiningAnalysis - 标签挖掘分析

这是执行实际分析任务的核心接口，接收待分析文本和标签定义，返回模型生成的结构化线索信息。

*   **请求路径**：`POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis`
*   **核心参数**：
    *   `content` (必填)：待分析的原始文本数据。
    *   `modelId`：指定使用的模型 ID（如 `qwen-max`），若不填则使用默认配置。
    *   `tags`：标签体系列表，结构与 `GenerateOutputFormat` 一致。
    *   `outputFormat`：可选，若未提供，系统可能依据内部逻辑或前一步骤生成的格式进行处理。
    *   `apiKey`：集成接入所需的 API 密钥。
*   **返回结果**：包含 `payload.output.text`（模型输出的摘要或完整 JSON 文本）以及 `usage`（Token 消耗统计）。

具体实现细节及错误码处理请参见 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)。

## 权限与安全

调用上述 API 需要配置正确的 RAM 权限策略。

*   **GenerateOutputFormat**：访问级别为 `none`，资源类型为全部资源。
*   **RunTagMiningAnalysis**：访问级别为 `create`，资源类型为全部资源。

> **注意**：在 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) 的目录结构中，这两个接口被归类在同一目录下，但在实际开发中需注意 `RunTagMiningAnalysis` 涉及模型推理消耗，建议在生产环境中做好 Token 用量监控。

## 常见错误与排查

两个接口均可能返回 HTTP 403 错误，错误码为 `NoPermission`。

*   **原因**：通常是因为 `workspaceId` 赋值错误或当前 RAM 用户未被授予对应操作权限。
*   **解决**：检查 `workspaceId` 是否正确，并在阿里云控制台确认 RAM 策略中已添加 `quanmiaolightapp:GenerateOutputFormat` 或 `quanmiaolightapp:RunTagMiningAnalysis` 权限。

更多错误码详情可访问官方错误中心查询。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)


