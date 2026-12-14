# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

本文档介绍了百炼平台“妙读”解决方案中的抽取类 API，主要包含基于指定文章抽取关键词（热词）的功能。该接口允许开发者通过传入文档内容或 ID，利用大模型精准提取具有行业代表性的专业术语、核心概念及关键事件。

## 功能概述

在 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 目录下，目前主要提供 `RunHotword` 接口用于执行关键词抽取任务。该功能旨在从文本中识别出能够概括核心内容、重要人物或技术名词的高价值词汇，适用于内容标签化、知识图谱构建等场景。

## 核心接口：RunHotword - 抽取关键词

根据 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 的定义，该接口通过 POST 请求调用，具体路径为 `/miaodu/stream/runHotword`。

### 关键参数说明

| 参数名称 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| **WorkspaceId** | string | 是 | 阿里云百炼业务空间唯一标识。需确保拥有该空间的访问权限。 |
| **ReferenceContent** | string | 否 | 要从中提取热词的文档内容。**注意**：若此字段不为空，系统将优先按该内容提取；若为空，则尝试按 `DocId` 提取。 |
| **DocId** | string | 否 | 已上传至平台的文档 ID。仅在 `ReferenceContent` 为空时生效。 |
| **ModelName** | string | 否 | 用户自定义模型名称，支持 `quanmiao-max`、`quanmiao-plus` 等。 |
| **Prompt** | string | 否 | 提示词，可用于引导模型更精准地抽取特定类型的关键词。 |
| **SessionId** | string | 否 | 会话 ID，用于关联上下文。 |

### 返回结果结构

接口返回 JSON 格式数据，主要关注以下字段：
*   **Payload.Output.Content**: 抽取出的热词列表，通常以逗号分隔（例如："全球影响,文化交流,孙悟空,动画改编"）。
*   **Usage**: 包含 `InputTokens`、`OutputTokens` 和 `TotalTokens`，用于计费参考。
*   **Header.Event**: 事件类型，正常完成时为 `finished`。

## 使用方式与调试

开发者可以通过 OpenAPI Explorer 直接运行该接口进行调试，无需手动计算签名。成功运行后，Explorer 可自动生成 SDK 代码示例。

> **注意**：调用前请确认 RAM 用户或角色已授予 `aimiaobi:RunHotword` 权限。如果收到 HTTP 403 `NoPermission` 错误，请重点检查 `WorkspaceId` 是否正确赋值以及当前账号是否具备该业务空间的操作权限。

## 限制与注意事项

1.  **内容优先级**：当同时提供 `ReferenceContent` 和 `DocId` 时，系统仅处理 `ReferenceContent` 中的文本，忽略 `DocId`。
2.  **模型选择**：不同模型（如 `quanmiao-max` 与 `quanmiao-plus`）可能在抽取精度和响应速度上存在差异，建议根据业务需求进行测试选择。
3.  **错误排查**：详细错误码定义请参考官方错误中心，常见错误包括权限不足或参数格式非法。

## 来源文档

- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)
- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)


