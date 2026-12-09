# agent development api aimiaobi 2023 08 01 dir ppt generation

AiMiaoBi（全妙）`2023-08-01` 版本下的 PPT 生成 API 目录，覆盖从大纲生成、模板选择、作品创建到导出与管理的完整链路。共 13 个接口，多数为普通 POST JSON 调用，其中 `RunPptOutlineGeneration`、`GetPptArtifact`、`DeletePptArtifact` 使用 HTTP-SSE 协议，需通过 Java/Python SDK 接入。本页汇总各接口的职责、关键参数与典型调用顺序，便于开发者快速集成。

## 接口总览

按功能分为四组：

| 分组 | 接口 | 说明 |
| --- | --- | --- |
| 大纲生成 | `RunPptOutlineGeneration` | SSE 流式生成 PPT 大纲，返回 `TaskId` |
| 模板 | `ListPptTemplates` / `ListEnterprisePptTemplates` / `GetPptTemplateSelector` | 系统模板列表 / 企业专属模板列表 / 模板筛选维度 |
| 创建与配置 | `InitiatePptCreationV2` / `InitiatePptCreation` / `GetPptConfig` / `BindPptArtifact` | 初始化前端组件、获取配置、绑定作品 |
| 作品管理与导出 | `GetPptArtifact` / `ListPptArtifacts` / `DeletePptArtifact` / `ExportPptArtifact` / `GetPptArtifactExportResult` | 查询、删除、导出及轮询导出结果 |

完整接口清单见 [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md)。

## 典型调用流程

```text
RunPptOutlineGeneration (SSE) ──► TaskId + Outline
        │
        ▼
GetPptTemplateSelector ──► ListPptTemplates / ListEnterprisePptTemplates ──► PptTemplateId
        │
        ▼
InitiatePptCreationV2(TaskId, ProcessType, ...) ──► AppKey / Signature / PptProcessId / PptArtifactId / ExportTaskId
        │
        ├─► 前端 SDK 编辑（AppKey + Signature）
        ├─► BindPptArtifact(TaskId, ArtifactId) 关联作品
        ├─► GetPptArtifact / ListPptArtifacts 查询
        └─► ExportPptArtifact ──► ExportTaskId ──► GetPptArtifactExportResult 轮询下载链接
```

### 1. 生成大纲

[RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) 是唯一显式给出请求路径的接口：`POST /pop/ppt/runPptOutlineGeneration`。

- 必填：`WorkspaceId`、`Prompt`（如"帮我生成一个消防安全主题的PPT"）。
- 返回结构为 `Header` + `Payload`：`Header.Event` 取值 `task-started` / `task-finished` / `task-failed`；`Header.TaskId` 用于后续创建接口；`Payload.Output.Text` 为流式输出的大纲文本（Markdown 层级格式）。
- SSE 协议无法在 OpenAPI Explorer 直接调试，需使用异步 SDK。

### 2. 选择模板

- [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) 返回四个筛选维度：`Colour`（颜色）、`SuitStyle`（风格）、`SuitScene`（场景）、`Career`（职业），每项含 `Id` 与名称。
- [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) 支持按 `SceneId` / `StyleId` / `ColourId` / `CareerId` 过滤，使用 `NextToken` 翻页，`MaxResults` 固定为 10 不可修改。返回 `Data[].Id`（模板 ID）与 `CoverImg`（封面图）。
- `ListEnterprisePptTemplates` 查询企业专属模板，其 `NextToken`、`MaxResults`、`Skip` 均标注"暂未生效"，实际不支持分页控制。

> **注意**：`ListPptTemplates` 返回的总数字段为 `Total`，而 `ListEnterprisePptTemplates` 为 `TotalCount`，两者命名不一致，解析时需区分。

### 3. 初始化创建（核心接口）

推荐使用 [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md)，通过 `ProcessType` 控制返回内容，适配不同集成深度：

| ProcessType | 返回关键字段 | 适用场景 |
| --- | --- | --- |
| 0 | `AppKey` + `Signature` | 仅初始化前端 SDK，由 SDK 完成全流程 |
| 1 | 上述 + `PptProcessId` | 自研模板选择页，再初始化 SDK |
| 2 | `PptArtifactId` | 直接进入作品编辑 |
| 3 | `ExportTaskId` | 跳过编辑，直接轮询导出结果 |

其他关键参数：

- `TaskId`（必填）：来自 `RunPptOutlineGeneration`。
- `PptTemplateType`：`1` 系统模板（默认）/ `2` 企业模板；配合 `PptTemplateId` 指定具体模板。
- `Outline`：可传入自定义大纲覆盖生成结果，格式为 Markdown 多级标题。
- `IsMobile`：移动端场景标记。
- `ExternalUserId`：第三方用户标识，贯穿多数接口，用于多租户隔离。

返回中的 `Alert` 字段可能提示额度用尽（超额走按量后付费），建议在业务侧透出。

> **注意**：旧版 [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) 明确标注"涉及扣费"，返回 `AppKey` + `Code`（而非 V2 的 `Signature`）。新接入应优先使用 V2；若沿用旧版，需注意其计费语义与前端初始化字段差异。`GetPptConfig` 同样返回 `AppKey` + `Code`，用于单独获取组件配置。

### 4. 作品管理

- `BindPptArtifact`：将 `TaskId` 与 `ArtifactId` 绑定，二者均为必填。
- [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md)：返回作品元信息（`Title`、`CreateTime`、`UpdateTime`、`FileKey`）及 `FileAttr`（`FileName`、`Width`、`Height`、`TmpUrl`）。`TmpUrl` 为临时访问链接，**1 小时过期**，不要持久化存储。
- `ListPptArtifacts`：支持 `Query` 按作品名搜索，`NextToken` 翻页；请求参数 `MaxResults` 已废弃。
- `DeletePptArtifact`：删除作品，返回被删除的 `PptArtifactId`。

> **注意**：`PptArtifactId` 的类型在各接口中不统一——`ExportPptArtifact`、`GetPptArtifact` 中为 `integer`，`DeletePptArtifact` 请求中为 `string`（响应中又为 `integer`）。序列化时建议按字符串兼容处理。此外 `GetPptArtifact` 与 `DeletePptArtifact` 文档声明为 SSE 协议，但返回示例为标准 JSON，实际行为以 SDK 为准。

### 5. 导出

两步异步模式：

1. [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md)：必填 `PptArtifactId`；可选 `ExportFileType`（如 `ppt`）、`Edit`（导出文件是否可编辑）、`Zip`（图片是否打包 zip）。返回 `ExportTaskId`。
2. [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md)：传入 `ExportTaskId` 轮询，成功后 `Data.ExportFileLink` 为文件链接数组。

若使用 `InitiatePptCreationV2` 的 `ProcessType=3`，可跳过第 1 步直接拿到 `ExportTaskId`。

## 通用约定与限制

- **请求方式**：全部为 `POST`；除 `RunPptOutlineGeneration` 外，文档未给出具体路径，请通过 OpenAPI Explorer 或 SDK 自动生成。
- **公共参数**：`WorkspaceId`（百炼业务空间 ID，形如 `llm-xxxx`）在多数接口中可选，但 `RunPptOutlineGeneration` 中必填；`ExternalUserId` 用于透传第三方用户身份。
- **响应结构**：普通接口统一包含 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`、`Data`；SSE 接口额外包含 `Header`/`Payload`。注意示例中 `Success=true` 与 `Code=DataNotExists`、`HttpStatusCode=400` 同时出现仅为字段占位示例，不代表真实组合。
- **权限**：已透出 RAM Action 的接口包括 `aimiaobi:GetPptArtifact`（get）、`aimiaobi:ListPptArtifacts`（list）、`aimiaobi:DeletePptArtifact`（delete），其余多为 create 级别，资源类型均为"全部资源"，不支持资源级授权。`ListPptTemplates`、`ListEnterprisePptTemplates`、`GetPptTemplateSelector`、`InitiatePptCreationV2` 暂无授权信息透出。
- **常见错误码**：`403 NoPermission` 通常由 `WorkspaceId` 赋值错误引起；更多错误码见 AiMiaoBi 错误中心。
- **前端嵌入**：全妙支持 iframe 定制嵌入，`ListEnterprisePptTemplates` 文档中给出了对接方案入口，适合需要完整 UI 而非纯 API 集成的场景。

## 来源文档

- [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-ppt-generation)
- [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listenterpriseppttemplates)
- [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreationv2)
- [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listppttemplates)
- [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifactexportresult)
- [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getppttemplateselector)
- [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportpptartifact)
- [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifact)
- [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listpptartifacts)
- [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runpptoutlinegeneration)
- [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreation)
- [GetPptConfig](../../raw/_short/api-aimiaobi-2023-08-01-getpptconfig-f664f98d565e54f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptconfig)
- [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-bindpptartifact)
- [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletepptartifact)


