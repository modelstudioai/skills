# agent development api aimiaobi 2023 08 01 dir ppt generation

AiMiaoBi（全妙）`2023-08-01` 版本的 PPT 生成 API 目录，覆盖从大纲生成、模板选择、作品创建到导出与管理的完整链路。所有接口均为 `POST` 请求，归属于百炼平台全妙产品线；其中大纲生成等部分接口采用 HTTP-SSE 流式协议，需通过 SDK 调用。典型集成路径为：先调用 [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) 生成大纲，再通过 [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) 初始化前端组件或直接获取作品 ID，最后按需导出。

## 接口总览

按功能分为四组：

| 分组 | 接口 | 说明 |
|------|------|------|
| **大纲生成** | `RunPptOutlineGeneration` | SSE 流式生成 PPT 大纲内容 |
| **模板查询** | `ListPptTemplates` | 查询系统 PPT 模板列表（支持场景/风格/颜色/职业筛选） |
| | `ListEnterprisePptTemplates` | 查询企业专属 PPT 模板列表 |
| | `GetPptTemplateSelector` | 获取模板筛选器选项（颜色、风格、场景、职业） |
| **作品创建与配置** | `InitiatePptCreationV2` | 初始化 PPT 创建（V2），支持多种处理模式 |
| | `InitiatePptCreation` | 初始化 PPT 创建（V1），下发前端组件 code 并计费 |
| | `GetPptConfig` | 获取 PPT 前端组件配置（AppKey + Code） |
| | `BindPptArtifact` | 将已有作品绑定到指定任务 |
| **作品管理与导出** | `GetPptArtifact` | 查询单个 PPT 作品详情（SSE 协议） |
| | `ListPptArtifacts` | 分页查询 PPT 作品列表 |
| | `ExportPptArtifact` | 发起 PPT 导出任务 |
| | `GetPptArtifactExportResult` | 轮询导出任务结果，获取文件下载链接 |
| | `DeletePptArtifact` | 删除 PPT 作品（SSE 协议） |

## 关键参数说明

### InitiatePptCreationV2 — ProcessType

`ProcessType` 决定返回内容和后续流程，是集成时最核心的参数：

| 值 | 行为 | 返回关键字段 |
|----|------|-------------|
| `0` | 仅生成签名，用于初始化前端 SDK 完成整个制作流程 | `AppKey`, `Signature` |
| `1` | 生成签名 + 处理流程 ID，适用于自行开发模板选择页面后初始化 SDK | `AppKey`, `Signature`, `PptProcessId` |
| `2` | 直接生成作品 ID，可跳过前端编辑流程 | `PptArtifactId`, `PptArtifactCover` |
| `3` | 生成导出任务 ID，可轮询获取导出结果 | `ExportTaskId` |

其他重要参数：
- **`TaskId`**（必填）：来自 `RunPptOutlineGeneration` 返回的 `Header.TaskId`。
- **`PptTemplateType`**：`1` = 系统模板（默认），`2` = 企业模板。
- **`PptTemplateId`**：从 `ListPptTemplates` 或 `ListEnterprisePptTemplates` 获取。
- **`Outline`**：Markdown 格式的 PPT 大纲文本，可由 `RunPptOutlineGeneration` 生成，也可自行传入。
- **`IsMobile`**：布尔值，标识是否为移动端场景。

### RunPptOutlineGeneration

- **`WorkspaceId`**（必填）、**`Prompt`**（必填）：用户自然语言描述，如"帮我生成一个消防安全主题的PPT"。
- 返回 SSE 事件流，`Header.Event` 取值：`task-started` / `task-finished` / `task-failed`。
- `Payload.Output.Text` 为逐步输出的大纲文本。

### ExportPptArtifact

- **`PptArtifactId`**（必填）：作品 ID。
- **`ExportFileType`**：导出格式，如 `ppt`。
- **`Edit`**：导出文件是否可编辑。
- **`Zip`**：导出图片时是否压缩为 zip。
- 返回 `ExportTaskId`，需配合 `GetPptArtifactExportResult` 轮询获取 `ExportFileLink` 数组。

### 通用参数

几乎所有接口都接受以下可选参数：
- **`WorkspaceId`**：百炼业务空间 ID（`llm-xxx` 格式）。部分接口如 `RunPptOutlineGeneration` 中为必填。
- **`ExternalUserId`**：第三方系统的用户标识，用于多租户隔离。

## 使用方式

### 典型集成流程

```
1. RunPptOutlineGeneration(Prompt) → 获取 TaskId + Outline (SSE)
2. GetPptTemplateSelector → 获取筛选维度
3. ListPptTemplates(SceneId, StyleId, ...) → 选择模板 Id
4. InitiatePptCreationV2(TaskId, ProcessType, PptTemplateId, Outline)
   ├─ ProcessType=0/1 → 拿到 AppKey+Signature，初始化前端 SDK
   ├─ ProcessType=2   → 拿到 PptArtifactId，直接管理作品
   └─ ProcessType=3   → 拿到 ExportTaskId，轮询导出
5. ExportPptArtifact(PptArtifactId) → ExportTaskId
6. GetPptArtifactExportResult(ExportTaskId) → ExportFileLink[]
```

### SSE 接口调用注意

[GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md)、`RunPptOutlineGeneration`、`DeletePptArtifact` 三个接口使用 HTTP-SSE 协议，OpenAPI Explorer 无法直接调试。需使用 Java 异步 SDK 或 Python SDK 调用，具体示例参考 PPT 生成最佳实践文档。

### 前端嵌入

全妙产品支持 iframe 嵌入方案，`ListEnterprisePptTemplates` 文档中提及了客户对接的 iframe 定制方案，适用于需要在自有页面中嵌入 PPT 编辑器的场景。

## 限制和注意事项

> **注意**：`InitiatePptCreation`（V1）明确标注涉及扣费，调用即计费。V2 版本（`InitiatePptCreationV2`）返回中包含 `Alert` 字段提示额度用尽情况——超额使用将走按量后付费。集成时务必关注额度消耗。

> **注意**：`ListEnterprisePptTemplates` 的分页参数 `NextToken`、`MaxResults`、`Skip` 均标注"暂未生效"，而 `ListPptTemplates` 的 `MaxResults` 固定为 10 且暂不支持修改。两个模板列表接口的分页能力存在差异，不要假设它们行为一致。

> **注意**：`DeletePptArtifact` 的请求参数中 `PptArtifactId` 类型为 `string`，但 `GetPptArtifact` 和 `ExportPptArtifact` 中同名字段类型为 `integer`。调用时注意类型匹配，避免序列化错误。

- **权限**：多数接口需要 RAM 授权（Action 格式为 `aimiaobi:<接口名>`）。`WorkspaceId` 赋值错误会返回 `403 NoPermission`。模板查询类接口（`ListPptTemplates`、`ListEnterprisePptTemplates`、`GetPptTemplateSelector`）暂无授权信息透出。
- **临时链接有效期**：`GetPptArtifact` 返回的 `FileAttr.TmpUrl` 有效期为 1 小时，过期后需重新获取。
- **作品列表分页**：`ListPptArtifacts` 使用 `NextToken` 翻页，`MaxResults` 请求参数已废弃，每页默认返回 10 条。

## 来源文档

- [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-ppt-generation)
- [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listenterpriseppttemplates)
- [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreationv2)
- [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listppttemplates)
- [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getppttemplateselector)
- [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifactexportresult)
- [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportpptartifact)
- [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifact)
- [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listpptartifacts)
- [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runpptoutlinegeneration)
- [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreation)
- [GetPptConfig](../../raw/_short/api-aimiaobi-2023-08-01-getpptconfig-f664f98d565e54f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptconfig)
- [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-bindpptartifact)
- [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletepptartifact)


