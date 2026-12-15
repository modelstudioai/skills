# agent development api aimiaobi 2023 08 01 dir ppt generation

本文档汇总了百炼平台“全妙”解决方案中 PPT 生成相关的 API 接口，涵盖从大纲生成、模板选择、作品创建到导出管理的完整生命周期。开发者可通过这些接口实现自动化 PPT 制作流程，支持系统模板与企业自定义模板，并提供前端 SDK 集成与后端直接调用两种模式。

## 核心功能模块

PPT 生成能力主要划分为以下四个阶段：

1.  **内容准备**：通过自然语言指令生成结构化大纲。
2.  **模板管理**：查询可用模板（系统/企业）及筛选条件。
3.  **作品创建与编辑**：初始化 PPT 任务，绑定或创建作品 ID。
4.  **导出与管理**：触发导出任务，轮询结果，以及作品的增删查改。

## 关键 API 详解

### 1. 大纲生成 (RunPptOutlineGeneration)

该接口用于根据用户 Prompt 生成 Markdown 格式的 PPT 大纲。

*   **协议**：HTTP-SSE（Server-Sent Events）。
*   **注意**：由于 OpenAPI 门户对 SSE 协议兼容性限制，建议参考 [PPT 生成最佳实践文档](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) 获取 Java/Python SDK 调用示例。
*   **必填参数**：`WorkspaceId`, `Prompt`。
*   **返回数据**：包含 `TaskId` 和流式输出的 `Text` 内容。

### 2. 模板查询与筛选

在创建 PPT 前，需确定使用的模板样式。

*   **ListPptTemplates**：查询系统预置模板列表。支持按场景 (`SceneId`)、风格 (`StyleId`)、颜色 (`ColourId`) 等维度过滤。分页参数 `MaxResults` 固定为 10。
*   **ListEnterprisePptTemplates**：查询企业专属上传的模板列表。目前部分分页参数（如 `NextToken`, `Skip`）标注为“暂未生效”。
*   **GetPptTemplateSelector**：获取模板筛选器的元数据（如所有可用的颜色、风格、职业标签），用于构建前端筛选 UI。

> **注意**：[ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) 文档中提到全妙产品支持 iframe 嵌入方案，若需深度定制前端页面，请结合此接口与 iframe 对接文档使用。

### 3. PPT 创建与初始化

提供两个版本的初始化接口，推荐优先使用 V2 版本以获取更多控制权。

#### InitiatePptCreationV2 (推荐)

*   **功能**：初始化 PPT 创建操作，支持多种处理类型。
*   **关键参数 `ProcessType`**：
    *   `0`: 仅生成签名，用于初始化前端 SDK。
    *   `1`: 生成处理流程 ID，用于自行开发模版前端页面。
    *   `2`: 生成作品 ID，可直接进行编辑。
    *   `3`: 生成导出任务 ID，用于轮询导出结果。
*   **其他参数**：支持传入 `Outline`（Markdown 格式）、`PptTemplateId`、`IsMobile` 等。
*   **返回数据**：根据 `ProcessType` 不同，返回 `AppKey`/`Signature`（前端用）、`PptArtifactId`（编辑用）或 `ExportTaskId`（导出用）。

#### InitiatePptCreation (旧版)

*   **功能**：下发前端组件 Code 并进行计费。
*   **警告**：该接口涉及扣费逻辑，且功能较单一，仅返回 `AppKey` 和 `Code`。在新项目中建议使用 V2 版本。

### 4. 作品管理与导出

*   **BindPptArtifact**：将生成的 PPT 作品 ID 绑定到特定的 Task ID，便于后续追踪。
*   **ExportPptArtifact**：触发导出任务。
    *   **参数**：`PptArtifactId` (必填), `ExportFileType` (默认 ppt), `Edit` (是否可编辑), `Zip` (图片是否压缩)。
    *   **返回**：`ExportTaskId`。
*   **GetPptArtifactExportResult**：轮询导出状态。
    *   **输入**：`ExportTaskId`。
    *   **输出**：`ExportFileLink` 数组，包含下载链接。
*   **GetPptArtifact / ListPptArtifacts / DeletePptArtifact**：分别用于获取单个作品详情、列出历史作品、删除作品。

## 通用参数说明

所有接口均支持以下基础参数：

| 参数名 | 类型 | 描述 |
| :--- | :--- | :--- |
| `WorkspaceId` | string | 业务空间 ID，需在百炼控制台获取。部分接口标记为非必填，但实际调用时强烈建议传入以确保权限隔离。 |
| `ExternalUserId` | string | 第三方用户 ID，用于关联具体终端用户，便于审计和个性化配置。 |

## 限制与注意事项

1.  **SSE 协议兼容性**：
    `RunPptOutlineGeneration`、`GetPptArtifact`、`DeletePptArtifact` 等接口底层采用 HTTP-SSE 协议。OpenAPI Explorer 可能无法直接调试成功，请务必使用官方 SDK（Java/Python）进行集成。详见 [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) 中的接入说明。

2.  **分页参数差异**：
    *   `ListPptTemplates` 的 `MaxResults` 固定为 10，不可修改。
    *   `ListEnterprisePptTemplates` 的部分分页字段（`NextToken`, `Skip`）当前标注为“暂未生效”，开发时需留意接口实际行为是否与文档一致。

3.  **费用提示**：
    `InitiatePptCreation` 明确标注涉及扣费。`InitiatePptCreationV2` 的返回结构中也可能包含 `Alert` 字段提示额度耗尽情况，建议在业务层处理超额后的按量付费逻辑。

4.  **文件链接时效性**：
    `GetPptArtifact` 返回的 `TmpUrl` 通常有有效期（如 1 小时过期），请在获取后立即下载或转存至自有存储。

## 来源文档

- [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-ppt-generation)
- [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreationv2)
- [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listenterpriseppttemplates)
- [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listppttemplates)
- [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getppttemplateselector)
- [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportpptartifact)
- [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifactexportresult)
- [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listpptartifacts)
- [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifact)
- [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runpptoutlinegeneration)
- [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreation)
- [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-bindpptartifact)
- [GetPptConfig](../../raw/_short/api-aimiaobi-2023-08-01-getpptconfig-f664f98d565e54f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptconfig)
- [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletepptartifact)


