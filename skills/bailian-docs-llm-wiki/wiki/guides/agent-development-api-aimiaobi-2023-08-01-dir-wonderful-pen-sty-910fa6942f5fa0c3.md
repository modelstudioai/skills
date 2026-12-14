# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本文档介绍阿里云百炼平台“妙笔”产品中**文体仿写**功能的 API 接口集合。该功能允许开发者通过上传参考文本或素材，让 AI 学习特定写作风格，并基于此生成新内容或管理自定义文体库。核心流程包括文体特征分析、结果保存、查询列表及删除操作。

## 核心功能与接口概览

文体仿写模块主要包含以下六个关键接口，覆盖了从分析到管理的完整生命周期：

| 接口名称 | 功能描述 | 访问级别 |
| :--- | :--- | :--- |
| **RunStyleFeatureAnalysis** | 对输入内容或素材进行文体特征分析（[流式输出](../concepts/streaming-output.md)） | get |
| **SaveStyleLearningResult** | 保存文体学习分析结果，创建自定义文体 | create |
| **ListStyleLearningResult** | 获取已保存的文体学习分析结果列表 | list |
| **GetStyleLearningResult** | 获取指定 ID 的文体学习分析详情 | get |
| **DeleteStyleLearningResult** | 删除指定的自定义文体 | delete |
| **ListWritingStyles** | 获取系统内置或自定义的写作文体列表 | list |

> **注意**：部分接口（如 `RunStyleFeatureAnalysis` 和 `ListStyleLearningResult`）在文档中提及支持 iframe 嵌入方案，具体集成方式请参考 [客户对接_全妙公有云 iframe 定制方案](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md)。

## 关键参数说明

### 1. 身份标识参数
不同接口使用的业务空间标识参数存在差异，调用时需严格区分：
*   **AgentKey**: 用于 `SaveStyleLearningResult`、`ListStyleLearningResult`、`GetStyleLearningResult` 和 `DeleteStyleLearningResult`。这是业务空间的唯一标识。
*   **WorkspaceId**: 用于 `RunStyleFeatureAnalysis` 和 `ListWritingStyles`。需确保传入正确的阿里云百炼业务空间 ID。

> **注意**：在 [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) 中，若返回 403 NoPermission 错误，通常是因为 `WorkspaceId` 赋值错误或权限不足，请重点检查此参数。

### 2. 内容输入参数
*   **Contents / MaterialIds**: 在 `RunStyleFeatureAnalysis` 中，可通过 `Contents`（字符串数组）直接传入待分析的文本，或通过 `MaterialIds`（整数数组）引用素材库中的文档。
*   **AigcResult / RewriteResult**: 在保存文体时，`AigcResult` 为 AI 生成的原始内容，`RewriteResult` 为用户修订后的最终内容，两者均可作为文体学习的样本。

### 3. 分页参数
*   **ListStyleLearningResult**: 使用 `Current`（页码）和 `Size`（每页条数，默认 10）进行传统分页。
*   **ListWritingStyles**: 使用 `MaxResults` 和 `NextToken` 进行游标分页，适用于大数据量场景。

## 使用方式与工作流

典型的文体仿写开发工作流如下：

1.  **分析阶段**：调用 `RunStyleFeatureAnalysis` 接口，传入参考文本或素材 ID。该接口采用 SSE（Server-Sent Events）流式返回，需监听 `Header.Event` 字段判断生成状态（如 `result-generated`），直到 `End` 字段为 `true`。
2.  **保存阶段**：分析完成后，若用户确认结果满意，调用 `SaveStyleLearningResult` 将分析结果持久化。此时需指定 `StyleName` 以便后续检索。
3.  **管理阶段**：
    *   通过 `ListStyleLearningResult` 查看历史保存的文体。
    *   通过 `GetStyleLearningResult` 获取特定文体的详细元数据（如关联的素材信息、创建时间等）。
    *   通过 `DeleteStyleLearningResult` 清理不再需要的自定义文体。
4.  **应用阶段**：在实际写作场景中，调用 `ListWritingStyles` 获取可用文体列表，选择对应的 `StyleKey` 进行内容生成。

## 限制与注意事项

*   **权限配置**：所有接口均需在 RAM 策略中授予对应的 Action 权限（如 `aimiaobi:SaveStyleLearningResult`）。若未授权，将直接返回 403 错误。
*   **数据一致性**：`TaskId` 是连接分析与保存步骤的关键纽带。在 `RunStyleFeatureAnalysis` 返回的 Header 中获取 `TaskId`，并在调用 `SaveStyleLearningResult` 时传入相同的 `TaskId`，以确保数据关联正确。
*   **素材类型支持**：`GetStyleLearningResult` 返回的 `MaterialInfoList` 显示，系统支持 PDF、Word、URL 和图片等多种文档类型。对于图片类型，`TextContent` 可能为空，但会提供 `ThumbnailInBase64` 缩略图。
*   **调试建议**：建议在正式集成前，使用 OpenAPI Explorer 对 [SaveStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) 等核心写入接口进行在线调试，以验证签名计算和参数格式是否正确。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)


