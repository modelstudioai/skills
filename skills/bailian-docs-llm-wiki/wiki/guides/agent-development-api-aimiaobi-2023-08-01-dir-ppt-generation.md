# agent development api aimiaobi 2023 08 01 dir ppt generation

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本下 PPT 生成相关的全部 API，覆盖大纲生成、模板查询、作品创建/编辑、导出与作品管理。典型链路为：`RunPptOutlineGeneration` 生成大纲 → `InitiatePptCreationV2` 初始化制作流程并获取前端 SDK 凭证 → 前端组件完成编辑 → `ExportPptArtifact` + `GetPptArtifactExportResult` 异步导出文件。所有接口均为 POST，公共参数为 `WorkspaceId`（百炼业务空间 ID）和可选的 `ExternalUserId`（第三方用户标识）。

## 接口总览

按功能分组（完整目录见 [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md)）：

| 分组 | 接口 | 说明 |
| --- | --- | --- |
| 大纲生成 | RunPptOutlineGeneration | 根据 Prompt 流式生成 PPT 大纲（SSE） |
| 模板 | GetPptTemplateSelector | 获取模板筛选器（场景/风格/颜色/职业） |
| 模板 | ListPptTemplates | 查询系统模板列表，支持筛选与分页 |
| 模板 | ListEnterprisePptTemplates | 查询企业专属模板列表 |
| 创建 | InitiatePptCreationV2 | 初始化 PPT 创建（推荐），按 ProcessType 返回不同产物 |
| 创建 | InitiatePptCreation | 旧版初始化接口，下发前端组件 code 并计费 |
| 配置 | GetPptConfig | 获取 PPT 前端组件配置（AppKey / Code） |
| 作品管理 | GetPptArtifact / ListPptArtifacts | 查询单个作品详情 / 作品列表 |
| 作品管理 | BindPptArtifact | 将已有作品绑定到任务 |
| 作品管理 | DeletePptArtifact | 删除作品 |
| 导出 | ExportPptArtifact | 提交导出任务，返回 ExportTaskId |
| 导出 | GetPptArtifactExportResult | 轮询导出任务，获取文件下载链接 |

## 核心流程与关键参数

### 1. 生成大纲：RunPptOutlineGeneration

[RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) 采用 **HTTP-SSE 协议**，请求路径为 `POST /pop/ppt/runPptOutlineGeneration`。

- 必填：`WorkspaceId`、`Prompt`（如"帮我生成一个消防安全主题的PPT"）。
- SSE 响应头 `Header.Event` 取值：`task-started` / `task-finished` / `task-failed`；`Header.TaskId` 即后续创建接口所需的任务 ID。
- 大纲文本在 `Payload.Output.Text` 中流式输出，格式为 Markdown 多级标题（`#` 主题、`##` 章节、`###` 小节、`-` 要点）。

> **注意**：OpenAPI Explorer 不兼容 SSE 协议，无法在线调试该接口，需使用 Java（异步 SDK）或 Python SDK 调用，参考官方"PPT 生成最佳实践"文档。

### 2. 初始化创建：InitiatePptCreationV2

[InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) 是集成前端 SDK 的核心入口，关键参数：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| TaskId | 是 | 大纲生成返回的任务 ID |
| ProcessType | 否 | `0`：仅返回签名（AppKey/Signature），由前端 SDK 走完整制作流程；`1`：额外返回 `PptProcessId`，用于自研模板选择页后初始化 SDK；`2`：直接返回 `PptArtifactId`，可进入作品编辑；`3`：返回 `ExportTaskId`，直接轮询导出结果 |
| PptTemplateType | 否 | `1` 系统模板（默认）/ `2` 企业模板 |
| PptTemplateId | 否 | 模板 ID，来自模板列表接口 |
| PptTitle / Outline | 否 | 标题与 Markdown 大纲 |
| IsMobile | 否 | 是否移动端场景 |

返回值中与 `ProcessType` 对应的字段：`AppKey`、`Signature`、`PptProcessId`、`PptArtifactId`、`PptArtifactCover`、`ExportTaskId`。另有 `Alert` 字段提示配额状态（如"本月配送额度已用尽，超额走按量后付费"），建议在业务侧透出。

> **注意**：旧版 [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) 明确标注**调用即扣费**（下发前端组件 code + 计费两个动作），且不支持模板选择与 ProcessType 分支。新接入建议直接使用 V2；两者返回结构不同（旧版返回 `Data.Code`，V2 返回 `Data.Signature`），不可混用。

### 3. 模板查询

- [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md)：返回四个维度的筛选项——`SuitScene`（场景）、`SuitStyle`（风格）、`Colour`（颜色，含色值 Code）、`Career`（职业，含 IsHot 热度标记）。
- [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md)：以 `SceneId` / `StyleId` / `ColourId` / `CareerId` 过滤，通过 `NextToken` 翻页，返回模板 `Id` 与 `CoverImg`。`MaxResults` **固定为 10，暂不支持修改**。
- [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md)：查询企业专属模板。其 `NextToken`、`MaxResults`、`Skip` 参数均标注**暂未生效**，当前无法真正分页；总数字段为 `TotalCount`（系统模板接口为 `Total`），解析时注意区分。企业模板配合 iframe 嵌入方案使用（参见全妙公有云 iframe 定制方案文档）。

### 4. 导出作品

导出为两步异步流程：

1. [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md)：必填 `PptArtifactId`（integer）；可选 `ExportFileType`（如 `ppt`）、`Edit`（导出文件是否可编辑）、`Zip`（图片是否打包 zip）。返回 `Data.ExportTaskId`。
2. [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md)：传入 `ExportTaskId` 轮询，完成后 `Data.ExportFileLink` 返回文件链接数组。

若使用 `InitiatePptCreationV2` 的 `ProcessType=3`，可跳过第 1 步，直接用返回的 `ExportTaskId` 轮询。

### 5. 作品管理

- [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md)：返回作品标题、创建/更新时间、`FileKey` 及 `FileAttr`（文件名、宽高、`TmpUrl`）。**`TmpUrl` 为临时链接，1 小时过期**，不要持久化存储。
- [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md)：支持 `Query` 按作品名称搜索，`NextToken` 翻页，每页默认 10 条；请求参数 `MaxResults` 已废弃。
- [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md)：必填 `TaskId` + `ArtifactId`，将已有作品绑定到任务后继续编辑/导出。
- [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md)：按 `PptArtifactId` 删除作品。

> **注意**：`PptArtifactId` 的类型在各接口间不一致——`ExportPptArtifact` / `GetPptArtifact` 中为 integer，`DeletePptArtifact` 请求参数中为 string（返回值又是 integer）。序列化时建议统一按数值处理并做兼容。另外 `GetPptArtifact` 与 `DeletePptArtifact` 的接口说明均声称使用 HTTP-SSE 协议，但返回示例为普通 JSON，实际协议以 SDK 调用为准。

## 使用方式与鉴权

- **调试**：非 SSE 接口可在 OpenAPI Explorer 直接运行并生成 SDK 示例；SSE 接口（RunPptOutlineGeneration 等）必须走 SDK。
- **RAM 授权**：多数接口已透出 Action（如 `aimiaobi:ExportPptArtifact`、`aimiaobi:ListPptArtifacts`），资源类型均为"全部资源"，不支持资源级授权。模板类接口（ListPptTemplates、GetPptTemplateSelector 等）暂无授权信息透出。
- **常见错误码**：`403 NoPermission`（提示检查 WorkspaceId 赋值）、`DataNotExists`。完整列表见 AiMiaoBi 2023-08-01 错误中心。
- **通用响应结构**：`RequestId` / `Success` / `Code` / `Message` / `HttpStatusCode` / `Data`；判断成功应以 `Success` 字段为准，而非 HTTP 状态码示例值。

## 限制与注意事项汇总

1. **计费**：初始化创建接口涉及扣费；月度配送额度用尽后自动转按量后付费，关注 V2 返回的 `Alert` 提示。
2. **分页**：系统模板列表每页固定 10 条；企业模板列表分页参数暂未生效；作品列表请求侧 `MaxResults` 已废弃，统一使用 `NextToken`。
3. **临时链接**：作品 `TmpUrl` 1 小时过期；导出结果链接请及时下载转存。
4. **版本选择**：优先使用 `InitiatePptCreationV2`，旧版 `InitiatePptCreation` 功能受限且返回结构不同。
5. **前端集成**：`ProcessType=0/1` 需配合前端 SDK（AppKey + Signature 初始化）；纯服务端无人值守场景使用 `ProcessType=2/3`。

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


