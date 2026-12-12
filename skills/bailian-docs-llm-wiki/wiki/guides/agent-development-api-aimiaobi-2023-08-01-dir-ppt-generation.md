# agent development api aimiaobi 2023 08 01 dir ppt generation

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本下 **PPT 生成** 目录的全部 OpenAPI 接口，覆盖大纲生成、模板查询、PPT 作品创建/绑定/查询/删除、以及导出任务的下发与结果轮询。整体链路为「生成大纲 → 初始化创建（下发前端组件凭证并计费）→ 前端 SDK 完成制作 → 导出作品」，服务端接口与前端组件配合使用，而非单纯的一次性文本生成接口。接口清单见 [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md)。

## 接口总览

所有接口均为 `POST`，产品码 `AiMiaoBi`，版本 `2023-08-01`。

| 接口 | 用途 | 关键入参 | 关键出参 |
| --- | --- | --- | --- |
| [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) | 根据 Prompt 流式生成 PPT 大纲 | `WorkspaceId`（必填）、`Prompt`（必填） | `Header.TaskId`、`Payload.Output.Text` |
| [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) | 获取模板筛选维度（颜色/风格/场景/职业） | `WorkspaceId` | `Colour`、`SuitStyle`、`SuitScene`、`Career` |
| [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) | 查询系统模板列表 | `SceneId`/`StyleId`/`ColourId`/`CareerId`、`NextToken` | `Data[].Id`、`CoverImg`、`NextToken` |
| [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) | 查询企业专属模板列表 | `WorkspaceId` | `Data[].Id`、`CoverImg` |
| [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) | 初始化创建（推荐） | `TaskId`（必填）、`ProcessType`、`Outline`、`PptTemplateId` | `AppKey`、`Signature`、`PptProcessId`、`PptArtifactId`、`ExportTaskId` |
| [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) | 初始化创建 V1（下发 code + 计费） | `TaskId`（必填）、`Outline` | `AppKey`、`Code` |
| [GetPptConfig](../../raw/_short/api-aimiaobi-2023-08-01-getpptconfig-f664f98d565e54f9.md) | 获取 PPT 前端组件配置 | `WorkspaceId`、`ExternalUserId` | `AppKey`、`Code` |
| [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md) | 将作品绑定到任务 | `TaskId`、`ArtifactId`（均必填） | `Data.TaskId` |
| [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) | 查询单个作品详情 | `PptArtifactId` | `Title`、`FileKey`、`FileAttr.TmpUrl` |
| [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) | 分页/关键词查询作品列表 | `Query`、`NextToken` | `Data[]`、`Total`、`NextToken` |
| [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md) | 删除作品 | `PptArtifactId` | `Data.PptArtifactId` |
| [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) | 下发导出任务 | `PptArtifactId`（必填）、`ExportFileType`、`Edit`、`Zip` | `Data.ExportTaskId` |
| [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md) | 轮询导出结果 | `ExportTaskId` | `Data.ExportFileLink[]` |

## 典型调用流程

1. **生成大纲**：调用 `RunPptOutlineGeneration`，传入 `WorkspaceId` 与 `Prompt`（如「帮我生成一个消防安全主题的PPT」）。该接口为 HTTP-SSE，响应头中的 `Event` 取值 `task-started` / `task-finished` / `task-failed`，`Payload.Output.Text` 为增量大纲文本，`Header.TaskId` 为后续步骤所需的任务 ID。
2. **选模板（可选）**：先 `GetPptTemplateSelector` 拿到颜色/风格/场景/职业的 ID 字典，再用这些 ID 过滤 `ListPptTemplates`；企业定制模板走 `ListEnterprisePptTemplates`。
3. **初始化创建**：用上一步的 `TaskId` 调用 `InitiatePptCreationV2`，可携带 `Outline`（Markdown 层级大纲）、`PptTitle`、`PptTemplateType` + `PptTemplateId`。返回值用于初始化前端 SDK。
4. **前端制作**：用 `AppKey` + `Signature`（或 V1 的 `AppKey` + `Code`）初始化前端组件；若自研模板选择页，则用 `PptProcessId` 进入创建流程。制作完成后通过 `BindPptArtifact` 把 `ArtifactId` 绑定回 `TaskId`。
5. **导出**：`ExportPptArtifact` 拿到 `ExportTaskId`，再轮询 `GetPptArtifactExportResult` 获取 `ExportFileLink` 文件链接数组。若初始化时 `ProcessType=3`，可直接拿到 `ExportTaskId` 跳过第 5 步的下发。

## 关键参数

### ProcessType（InitiatePptCreationV2）

决定返回哪一组凭证，是接入形态的核心开关：

| 取值 | 语义 | 主要返回字段 |
| --- | --- | --- |
| 0 | 只生成签名，用于初始化前端 SDK，由组件完成整个制作流程 | `AppKey`、`Signature` |
| 1 | 生成签名 + 处理流程 ID，用于自研「模板」前端页面后再初始化 SDK | `AppKey`、`Signature`、`PptProcessId` |
| 2 | 生成作品 ID，可直接进入作品编辑 | `PptArtifactId`、`PptArtifactCover` |
| 3 | 生成导出任务 ID，轮询即可拿到导出结果 | `ExportTaskId` |

其他参数：`PptTemplateType` 默认 `1`（系统模板），`2` 为企业模板；`IsMobile` 标识移动端场景；`ExternalUserId` 用于第三方系统的用户隔离，建议在整条链路（创建、查询、导出、删除）中保持一致传值。

### 大纲格式

`Outline` 使用 Markdown 标题层级（`#` 标题 / `##` 章 / `###` 节 / `####` 小节）加 `-` 要点描述，可直接把 `RunPptOutlineGeneration` 的输出回填。

### 导出参数（ExportPptArtifact）

- `ExportFileType`：导出格式，示例值 `ppt`。
- `Edit`：导出文件是否可编辑（`true` 保留可编辑元素）。
- `Zip`：导出图片时是否打包为 zip。

### 分页参数

- `ListPptTemplates`：`NextToken` 翻页有效，`MaxResults` **固定为 10，不支持修改**。
- `ListPptArtifacts`：`NextToken` 翻页有效，`MaxResults` 已标注**废弃**；`Query` 按作品名称模糊搜索。
- `ListEnterprisePptTemplates`：`NextToken`、`MaxResults`、`Skip` 均标注**暂未生效**。

## 使用方式

- **调试**：非 SSE 接口可在 OpenAPI Explorer 直接运行并自动生成 SDK 示例。
- **SSE 接口**：`RunPptOutlineGeneration`、`GetPptArtifact`、`DeletePptArtifact` 在文档中声明为 HTTP-SSE 协议，OpenAPI 门户不兼容、无法直接调试，需使用 Java / Python SDK（Java 建议使用异步 SDK 最新版本），示例参见「PPT 生成最佳实践文档」。
- **前端集成**：全妙产品支持 iframe 嵌入，详见「客户对接_全妙公有云 iframe 定制方案」；组件初始化凭证由 `InitiatePptCreationV2` / `InitiatePptCreation` / `GetPptConfig` 下发。
- **RAM 授权**：多数接口已透出权限点（如 `aimiaobi:RunPptOutlineGeneration`、`aimiaobi:ExportPptArtifact`、`aimiaobi:ListPptArtifacts`），资源类型为「全部资源」，不支持资源级授权。

## 限制与注意事项

> **注意**：`InitiatePptCreation`（V1）明确说明「涉及扣费」，其两个动作为下发前端组件 code + 计费；V2 的返回体中带有 `Alert` 字段提示「本月版本内的配送额度已经用尽，超额使用将走按量后付费」。请勿在重试逻辑或轮询中重复调用初始化接口，避免重复计费。

> **注意**：V1 与 V2 返回结构不同——V1 只返回 `AppKey` + `Code`，V2 返回 `AppKey` + `Signature` 及 `PptProcessId` / `PptArtifactId` / `ExportTaskId`。新接入应优先使用 [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md)，V1 仅用于兼容存量前端组件。

> **注意**：`PptArtifactId` 类型在各文档中不一致——`GetPptArtifact`、`ExportPptArtifact` 请求参数为 `integer`，而 `DeletePptArtifact` 请求参数标为 `string`、返回参数又是 `integer`；`InitiatePptCreationV2` 返回的 `PptArtifactId` 也是 `string`。建议统一按数值 ID 处理并在序列化时做兼容。

> **注意**：分页响应字段命名不统一：`ListEnterprisePptTemplates` 用 `TotalCount`，`ListPptTemplates` / `ListPptArtifacts` 用 `Total`；同时 `ListEnterprisePptTemplates` 的分页入参「暂未生效」，`ListPptTemplates` 的 `MaxResults` 固定 10。不要按同一套分页封装复用这三个接口。

> **注意**：`FileKey` 字段语义在两份文档中冲突——[GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) 描述为 OSS 存储路径（示例为 `.docx`），[ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) 描述为「作品文件预览图」（示例为 `.jpg`）。实际取值需以联调结果为准，不要直接当作可下载 URL 使用。

其他要点：

- `FileAttr.TmpUrl` 为临时访问 URL，**1 小时过期**，不可持久化缓存；需要长期保存请走导出接口落库。
- `WorkspaceId` 在多数接口中标为「否」，但 `RunPptOutlineGeneration` 为必填；缺失或赋值错误会返回 `403 NoPermission`（`You are not authorized to perform this action.`），`GetPptTemplateSelector`、`BindPptArtifact` 同样透出该错误码。
- `ListEnterprisePptTemplates`、`ListPptTemplates`、`GetPptTemplateSelector`、`InitiatePptCreationV2` 文档标注「当前 API 暂无授权信息透出」，RAM 子账号调用前需确认业务空间授权配置。
- 业务成功判断请同时检查 `Success` 与 `Code`：文档示例中出现 `Success: true` 但 `Code: "NoData"` / `"DataNotExists"`、`HttpStatusCode: 400` 的占位值，这些是示例填充而非真实语义，不要据此写判断逻辑。
- 导出为异步任务，`GetPptArtifactExportResult` 需轮询；`ExportFileLink` 为数组（图片导出可能多文件，配合 `Zip=true` 打包）。
- 完整错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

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


