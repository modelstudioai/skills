# agent development api aimiaobi 2023 08 01 dir ppt generation

AiMiaoBi（全妙）PPT 生成 API 目录提供了从大纲生成、模板选择、作品创建到导出下载的完整接口集合，属于百炼平台 `AiMiaoBi/2023-08-01` 版本。开发者可通过这些接口实现 PPT 的自动化生成与管理，支持系统模板和企业专属模板两种模式，并提供前端 SDK 组件嵌入和纯后端 API 两种集成方式。

## 接口总览

本目录包含 13 个 API，按功能可分为以下几类：

| 类别 | 接口 | 说明 |
|------|------|------|
| **大纲生成** | [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) | 根据用户 Prompt 流式生成 PPT 大纲（SSE 协议） |
| **模板查询** | ListPptTemplates | 查询系统 PPT 模板列表，支持场景/风格/颜色/职业筛选 |
| | ListEnterprisePptTemplates | 查询企业专属 PPT 模板列表 |
| | GetPptTemplateSelector | 获取模板筛选器选项（颜色、风格、场景、职业） |
| **作品创建** | InitiatePptCreationV2 | V2 版初始化 PPT 创建，支持多种处理模式 |
| | InitiatePptCreation | V1 版初始化 PPT 创建（含计费） |
| | BindPptArtifact | 将已有作品绑定到任务 |
| **作品管理** | GetPptArtifact | 查询单个 PPT 作品详情（SSE 协议） |
| | ListPptArtifacts | 分页查询 PPT 作品列表 |
| | DeletePptArtifact | 删除 PPT 作品（SSE 协议） |
| **导出** | ExportPptArtifact | 发起 PPT 导出任务 |
| | GetPptArtifactExportResult | 轮询导出任务结果，获取下载链接 |
| **配置** | GetPptConfig | 获取前端 PPT 组件的 AppKey 和 Code |

## 核心流程与关键参数

### 典型调用流程

```
1. RunPptOutlineGeneration  →  获取大纲文本 + TaskId
2. (可选) GetPptTemplateSelector / ListPptTemplates  →  选择模板
3. InitiatePptCreationV2  →  传入 TaskId + Outline + 模板，获取签名/作品ID
4. 前端 SDK 编辑 或 直接导出
5. ExportPptArtifact  →  获取 ExportTaskId
6. GetPptArtifactExportResult  →  轮询获取文件下载链接
```

### InitiatePptCreationV2 的 ProcessType 参数

[InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) 通过 `ProcessType` 控制返回内容，适配不同集成深度：

| ProcessType | 返回值 | 适用场景 |
|-------------|--------|----------|
| `0` | AppKey + Signature | 仅初始化前端 SDK，由 SDK 完成全流程 |
| `1` | AppKey + Signature + PptProcessId | 自行开发模板选择页面，再初始化 SDK |
| `2` | PptArtifactId | 直接获取作品 ID，进入编辑 |
| `3` | ExportTaskId | 跳过编辑，直接发起导出 |

其他关键请求参数：
- **TaskId**（必填）：来自 `RunPptOutlineGeneration` 返回的任务 ID
- **PptTemplateType**：`1` = 系统模板（默认），`2` = 企业模板
- **PptTemplateId**：模板 ID，通过 ListPptTemplates 或 ListEnterprisePptTemplates 获取
- **Outline**：Markdown 格式的 PPT 大纲内容
- **IsMobile**：布尔值，标识是否为移动端场景

### 导出相关参数

[ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) 支持以下选项：

- **ExportFileType**：导出格式，如 `ppt`
- **Edit**：导出的作品是否可编辑（布尔值）
- **Zip**：导出图片时是否压缩为 zip（布尔值）

导出为异步操作，需通过 `GetPptArtifactExportResult` 传入 `ExportTaskId` 轮询获取 `ExportFileLink` 数组。

## SSE 协议接口

以下接口使用 HTTP-SSE（Server-Sent Events）协议，**无法在 OpenAPI Explorer 中直接调试**：

- `RunPptOutlineGeneration` — 流式返回大纲文本，事件类型包括 `task-started`、`task-finished`、`task-failed`
- `GetPptArtifact` — 查询作品信息
- `DeletePptArtifact` — 删除作品

调用这些接口需使用 Java 异步 SDK 或 Python SDK，具体示例参考 PPT 生成最佳实践文档。

> **注意**：`GetPptArtifact` 和 `DeletePptArtifact` 的文档标注为 SSE 协议，但从功能语义上看属于普通 CRUD 操作。实际接入时请以 SDK 调用方式为准，不要尝试用普通 HTTP POST 同步调用。

## 模板筛选体系

通过 `GetPptTemplateSelector` 可获取四个维度的筛选项：

| 维度 | 返回字段 | 示例 |
|------|----------|------|
| 颜色 (Colour) | Id, Name, Code | 橙色 `#FCC462` |
| 风格 (SuitStyle) | Id, Title | 扁平简约 |
| 场景 (SuitScene) | Id, Title | 教育培训 |
| 职业 (Career) | Id, Name, IsHot | 教育培训 |

将对应 ID 传入 `ListPptTemplates` 的 `SceneId`、`StyleId`、`ColourId`、`CareerId` 参数即可筛选模板。模板列表固定每页 10 条，通过 `NextToken` 翻页。

## V1 与 V2 接口差异

> **注意**：`InitiatePptCreation`（V1）与 `InitiatePptCreationV2` 存在显著差异。V1 仅返回 AppKey + Code，且明确涉及扣费；V2 支持 ProcessType 多模式、模板选择、大纲直传等扩展能力。**新接入建议使用 V2 接口**。V1 的 `Data.Code` 字段与 V2 的 `Data.Signature` 用途不同，不可混用。

## 通用约定

- **WorkspaceId**：大部分接口为可选，但 `RunPptOutlineGeneration` 中为**必填**。建议始终传入以避免权限问题。
- **ExternalUserId**：可选，用于标识第三方系统的终端用户，贯穿创建、查询、导出、删除全流程。
- **RAM 授权**：部分接口（如 ExportPptArtifact、ListPptArtifacts 等）已配置 RAM Action（如 `aimiaobi:ExportPptArtifact`），而模板查询类接口暂无授权信息透出。
- **错误码 403 NoPermission**：多个接口共用此错误码，通常原因是 WorkspaceId 赋值不正确。
- **分页**：ListPptTemplates 的 MaxResults 固定为 10 不可修改；ListEnterprisePptTemplates 的分页参数（NextToken、MaxResults、Skip）标注为"暂未生效"。

> **注意**：`ListEnterprisePptTemplates` 返回的总数字段名为 `TotalCount`，而 `ListPptTemplates` 和 `ListPptArtifacts` 使用 `Total`，解析响应时需注意区分。

## 来源文档

- [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-ppt-generation)
- [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreationv2)
- [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listppttemplates)
- [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listenterpriseppttemplates)
- [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifactexportresult)
- [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportpptartifact)
- [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getppttemplateselector)
- [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifact)
- [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listpptartifacts)
- [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreation)
- [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runpptoutlinegeneration)
- [GetPptConfig](../../raw/_short/api-aimiaobi-2023-08-01-getpptconfig-f664f98d565e54f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptconfig)
- [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletepptartifact)
- [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-bindpptartifact)


