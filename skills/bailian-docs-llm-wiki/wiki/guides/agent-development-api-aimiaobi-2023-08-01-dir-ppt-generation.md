# agent development api aimiaobi 2023 08 01 dir ppt generation

全妙（AiMiaoBi）PPT 生成 API 提供了一套完整的接口，支持从大纲生成、模板选择、作品创建到导出管理的全流程自动化。开发者可以通过这些接口集成 PPT 智能生成能力，实现基于文本内容自动生成结构化演示文稿，并支持企业专属模板与系统模板的灵活切换。

## 核心功能模块

该 API 集合主要包含以下四个功能模块：

1.  **大纲生成**：通过自然语言指令生成 PPT 大纲结构。
2.  **模板管理**：查询系统模板、企业专属模板及筛选条件。
3.  **作品生命周期管理**：包括初始化创建、绑定任务、查询详情、列表检索及删除操作。
4.  **导出服务**：发起导出任务并轮询获取最终文件链接。

## 关键接口与参数说明

### 1. 生成 PPT 大纲 (RunPptOutlineGeneration)

此接口用于根据用户 Prompt 生成 Markdown 格式的 PPT 大纲，是后续生成 PPT 的基础。

*   **协议**：HTTP-SSE（Server-Sent Events），需使用异步 SDK 调用。
*   **必填参数**：
    *   `WorkspaceId`：业务空间 ID。
    *   `Prompt`：用户输入的自然语言需求（如“帮我生成一个消防安全主题的PPT”）。
*   **返回数据**：流式返回生成的文本内容，包含 `TaskId` 和 `SessionId` 用于追踪状态。

> **注意**：由于 OpenAPI 门户对 SSE 协议兼容性限制，建议在调试时参考 [PPT 生成最佳实践文档](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) 中的 Java/Python 异步 SDK 示例代码。

### 2. 初始化 PPT 创建 (InitiatePptCreationV2)

这是创建 PPT 作品的核心接口，支持多种处理模式以适配不同的前端集成场景。

*   **关键参数 `ProcessType`**：
    *   `0`：仅生成签名，用于初始化前端 SDK 完成全流程。
    *   `1`：生成签名和处理流程 ID，适用于自行开发模板前端页面。
    *   `2`：直接生成作品 ID (`PptArtifactId`)，可直接进入编辑状态。
    *   `3`：生成导出任务 ID，用于直接轮询导出结果。
*   **其他重要参数**：
    *   `TaskId`：关联的大纲生成任务 ID。
    *   `Outline`：Markdown 格式的大纲内容。
    *   `PptTemplateId`：指定的模板 ID。
    *   `IsMobile`：标识是否为移动端场景。

> **注意**：旧版接口 [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) 涉及扣费且功能较单一，建议优先使用 V2 版本以获得更灵活的流程控制。

### 3. 模板查询与筛选

为了帮助用户选择合适的视觉风格，提供了多个模板查询接口：

*   **[ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md)**：查询系统公共模板。支持按 `SceneId`（场景）、`StyleId`（风格）、`ColourId`（颜色）和 `CareerId`（职业）进行过滤。默认每页返回 10 条数据。
*   **[ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md)**：查询企业专属上传的模板。目前分页参数（`NextToken`, `MaxResults`）暂未生效，需注意接口行为可能随版本更新变化。
*   **[GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md)**：获取所有可用的筛选器选项（颜色、风格、场景、职业），用于构建前端筛选 UI。

### 4. 作品管理与导出

*   **查询作品**：
    *   `[ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md)`：分页查询历史作品，支持关键词搜索。
    *   `[GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md)`：获取单个作品的详细信息，包括临时访问 URL（有效期 1 小时）。
*   **导出作品**：
    *   `[ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md)`：发起导出请求，指定格式（如 `ppt`）和是否可编辑。返回 `ExportTaskId`。
    *   `[GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md)`：轮询导出任务状态，成功后返回文件下载链接数组。
*   **其他操作**：
    *   `[BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md)`：将已生成的作品 ID 绑定到特定任务 ID。
    *   `[DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md)`：删除指定作品。同样采用 HTTP-SSE 协议。

## 使用方式与最佳实践

1.  **标准工作流**：
    *   调用 `RunPptOutlineGeneration` 获取大纲文本。
    *   （可选）调用 `GetPptTemplateSelector` 和 `ListPptTemplates` 让用户选择模板。
    *   调用 `InitiatePptCreationV2`，传入大纲和模板 ID，设置 `ProcessType=2` 直接获取作品 ID。
    *   调用 `ExportPptArtifact` 发起导出。
    *   轮询 `GetPptArtifactExportResult` 直到获取文件链接。

2.  **前端集成**：
    *   若需嵌入阿里云百炼提供的 PPT 编辑器组件，请使用 `ProcessType=0` 或 `1` 获取 `AppKey` 和 `Signature`，然后按照 iframe 嵌入方案初始化前端 SDK。

3.  **权限配置**：
    *   部分接口（如 `GetPptArtifactExportResult`, `ExportPptArtifact`）需要 RAM 授权。请确保子账号拥有对应的 `aimiaobi:*` 权限点。

## 限制与注意事项

*   **SSE 协议兼容性**：`RunPptOutlineGeneration`、`GetPptArtifact` 和 `DeletePptArtifact` 等接口使用 HTTP-SSE 协议。OpenAPI Explorer 可能无法直接调试，必须使用支持异步流的 SDK（Java/Python）。
*   **临时链接过期**：`GetPptArtifact` 返回的 `TmpUrl` 有效期仅为 1 小时，请勿缓存该链接用于长期展示。
*   **分页参数差异**：在 `ListEnterprisePptTemplates` 中，`NextToken` 和 `MaxResults` 标注为“暂未生效”，而在 `ListPptTemplates` 中 `MaxResults` 固定为 10。开发时需针对不同接口类型做兼容处理。
*   **费用提示**：调用 `InitiatePptCreation`（旧版）会触发计费逻辑。新版 `InitiatePptCreationV2` 返回的 `Alert` 字段可能包含额度用尽提示，需在业务层处理超额后的按量付费逻辑。

## 来源文档

- [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-ppt-generation)
- [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listenterpriseppttemplates)
- [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listppttemplates)
- [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreationv2)
- [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getppttemplateselector)
- [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifactexportresult)
- [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifact)
- [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportpptartifact)
- [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listpptartifacts)
- [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runpptoutlinegeneration)
- [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreation)
- [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-bindpptartifact)
- [GetPptConfig](../../raw/_short/api-aimiaobi-2023-08-01-getpptconfig-f664f98d565e54f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptconfig)
- [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletepptartifact)


