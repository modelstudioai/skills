# agent development api aimiaobi 2023 08 01 dir ppt generation

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本下 **PPT 生成** 目录的全部 OpenAPI 接口，覆盖大纲生成、模板查询、PPT 作品创建/绑定、作品管理、导出与结果轮询等环节。接口整体为 `POST` 调用，其中大纲生成等接口采用 HTTP-SSE 流式协议，需通过 SDK 而非 OpenAPI 门户调试。完整接口目录见 [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md)。

## 接口清单

| 分类 | 接口 | 作用 | 关键必填参数 |
| --- | --- | --- | --- |
| 大纲 | [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) | 由 Prompt 流式生成 PPT 大纲，返回 TaskId | `WorkspaceId`、`Prompt` |
| 模板 | [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) | 获取模板筛选维度（颜色/风格/场景/职业） | 无 |
| 模板 | [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) | 按筛选条件查询系统模板列表 | 无 |
| 模板 | [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) | 查询企业专属模板列表 | 无 |
| 创建 | [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) | 初始化创建流程，按 ProcessType 返回签名/流程 ID/作品 ID/导出任务 ID | `TaskId` |
| 创建 | [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) | 旧版：下发前端组件 Code 并计费 | `TaskId` |
| 组件 | [GetPptConfig](../../raw/_short/api-aimiaobi-2023-08-01-getpptconfig-f664f98d565e54f9.md) | 获取前端组件配置（AppKey、Code） | 无 |
| 作品 | [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md) | 将作品 ID 绑定到任务 ID | `TaskId`、`ArtifactId` |
| 作品 | [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) | 查询单个作品详情与文件属性 | 无（建议传 `PptArtifactId`） |
| 作品 | [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) | 分页/关键词查询作品列表 | 无 |
| 作品 | [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md) | 删除作品 | 无（建议传 `PptArtifactId`） |
| 导出 | [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) | 提交导出任务，返回 ExportTaskId | `PptArtifactId` |
| 导出 | [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md) | 轮询导出任务，返回文件链接数组 | 无（建议传 `ExportTaskId`） |

## 典型调用流程

1. **生成大纲**：调用 `RunPptOutlineGeneration`，传入 `WorkspaceId` + `Prompt`（如“帮我生成一个消防安全主题的PPT”）。通过 SSE 事件 `task-started` / `task-finished` / `task-failed` 判断状态，从 `Payload.Output.Text` 累积大纲文本，从 `Header.TaskId` 取任务 ID。
2. **选择模板**（可选）：先 `GetPptTemplateSelector` 拿到 `SuitScene` / `SuitStyle` / `Colour` / `Career` 的 ID，再用这些 ID 作为 `SceneId` / `StyleId` / `ColourId` / `CareerId` 调用 `ListPptTemplates`；企业模板走 `ListEnterprisePptTemplates`。
3. **初始化创建**：调用 `InitiatePptCreationV2`，传入上一步的 `TaskId`、`Outline`（Markdown 层级文本）、`PptTitle`、`PptTemplateType` + `PptTemplateId`，并按集成方式选择 `ProcessType`。
4. **前端渲染或后端直出**：
   - 前端集成：用返回的 `AppKey` + `Signature`（必要时加 `PptProcessId`）初始化前端 SDK；也可用 `GetPptConfig` 获取组件配置。
   - 纯后端：`ProcessType=2` 直接拿 `PptArtifactId`；`ProcessType=3` 直接拿 `ExportTaskId`。
5. **绑定与查询**：如需把作品挂回任务，调用 `BindPptArtifact`；随后用 `GetPptArtifact` / `ListPptArtifacts` 查询，`DeletePptArtifact` 清理。
6. **导出**：`ExportPptArtifact` 提交任务 → 轮询 `GetPptArtifactExportResult`，读取 `Data.ExportFileLink[]` 下载文件。

## 关键参数

### InitiatePptCreationV2

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `TaskId` | string | **必填**，来自大纲生成任务 |
| `ProcessType` | integer | `0` 仅生成签名（前端 SDK 走完整流程）；`1` 生成签名 + `PptProcessId`（自研模板页）；`2` 直接生成 `PptArtifactId`（可编辑作品）；`3` 生成 `ExportTaskId`（轮询导出） |
| `PptTemplateType` | integer | 默认 `1`（系统模板），`2` 为企业模板 |
| `PptTemplateId` | integer | 模板 ID，需与 `PptTemplateType` 匹配来源接口 |
| `Outline` | string | Markdown 标题层级（`#`/`##`/`###`/`####` + 列表）描述的大纲 |
| `PptTitle` | string | PPT 标题 |
| `IsMobile` | boolean | 是否移动端场景 |
| `ExternalUserId` | string | 第三方系统的用户标识，用于作品归属隔离 |

返回 `Data` 中除上述 ID 外还包含 `PptArtifactCover`（封面图）与 `Alert`（额度提示，例如本月套餐额度用尽后转按量后付费）。

### ExportPptArtifact

- `PptArtifactId`（integer，必填）
- `ExportFileType`：导出格式，示例值 `ppt`
- `Edit`：导出文件是否可编辑
- `Zip`：导出图片是否打包为 zip

### 通用参数

- `WorkspaceId`：百炼业务空间 ID（形如 `llm-xxxx`）。多数接口标注为“否”，但 `RunPptOutlineGeneration` 明确必填，且多个接口的 `403 NoPermission` 错误提示为“请检查 workspaceId 的赋值”，**建议所有调用都显式传入**。
- `ExternalUserId`：第三方用户 ID，作品列表/详情/导出接口均支持，需与创建时保持一致。
- 分页：`NextToken` 游标翻页，响应含 `Current`、`Size`（默认 10）、`Total` 或 `TotalCount`。

## 使用方式

- **协议**：全部为 `POST`；`RunPptOutlineGeneration` 的请求路径为 `POST /pop/ppt/runPptOutlineGeneration`，其余接口文档未透出具体路径，请以 SDK / OpenAPI Explorer 生成的代码为准。
- **SSE 接口**：`RunPptOutlineGeneration`、`GetPptArtifact`、`DeletePptArtifact` 的接口说明标注为 HTTP-SSE，OpenAPI 门户无法直接调试，需使用 Java / Python SDK（Java 建议用异步 SDK 最新版）。示例代码参见 PPT 生成最佳实践文档（`miaobi-and-miaoce-best-practices/ppt-generation-best-practices`）。
- **普通接口**：可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例，免去签名计算。
- **前端嵌入**：全妙产品支持 iframe 嵌入，`ListEnterprisePptTemplates` 的接口说明指向“客户对接_全妙公有云 iframe 定制方案”（`quanmiao-more/iframe-embedding-scheme`）。
- **RAM 授权**：已透出授权点的接口包括 `aimiaobi:RunPptOutlineGeneration`、`aimiaobi:InitiatePptCreation`、`aimiaobi:GetPptConfig`、`aimiaobi:BindPptArtifact`、`aimiaobi:GetPptArtifact`、`aimiaobi:ListPptArtifacts`、`aimiaobi:DeletePptArtifact`、`aimiaobi:ExportPptArtifact`、`aimiaobi:GetPptArtifactExportResult`，资源类型均为“全部资源”，无条件关键字。

## 限制和注意事项

- **计费**：`InitiatePptCreation` 文档明确“涉及扣费”，其操作包含下发前端组件 Code 与计费两步；`InitiatePptCreationV2` 返回的 `Alert` 字段也会提示额度耗尽后转按量后付费。请勿在重试逻辑中无节制调用创建类接口。
- **临时链接有效期**：`GetPptArtifact` 返回的 `FileAttr.TmpUrl` 为临时访问 URL，**1 小时过期**，不要持久化存储该链接。
- **分页能力受限**：
  - `ListEnterprisePptTemplates` 的 `NextToken`、`MaxResults`、`Skip` 均标注“暂未生效”。
  - `ListPptTemplates` 的 `MaxResults` 暂不支持修改，固定为 10。
  - `ListPptArtifacts` 的请求参数 `MaxResults` 已标注“废弃”，翻页请使用 `NextToken`。
- **错误码**：`403 NoPermission`（检查 WorkspaceId）在 `RunPptOutlineGeneration`、`GetPptTemplateSelector`、`BindPptArtifact` 中显式列出；其余错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。注意响应体中的 `Success`、`Code`、`HttpStatusCode` 与 HTTP 状态需一并判断，示例中出现的 `Code: NoData` / `DataNotExists` 属于示例占位，不代表成功语义。

> **注意**：`InitiatePptCreation`（旧版）仅返回 `AppKey` + `Code`，不支持模板选择与 `ProcessType`；`InitiatePptCreationV2` 返回 `Signature`、`PptProcessId`、`PptArtifactId`、`ExportTaskId` 等，能力覆盖旧版。新接入建议直接使用 V2，旧版接口保留用于兼容存量前端组件。

> **注意**：`GetPptArtifact` 与 `DeletePptArtifact` 的“接口说明”声明为 HTTP-SSE 协议，但其返回参数结构是普通 JSON（`RequestId` / `Data`），并不包含 `RunPptOutlineGeneration` 那样的 `Header` / `Payload` / `Event` 字段。两处描述存在不一致，实际协议请以 SDK 生成的调用代码验证为准，不要按流式解析器硬编码。

> **注意**：作品 ID 参数类型在各接口间不统一——`ExportPptArtifact` 为 `integer`（必填）、`GetPptArtifact` 为 `integer`（选填）、`DeletePptArtifact` 请求为 `string` 而响应 `Data.PptArtifactId` 为 `integer`，`BindPptArtifact` 中该字段名为 `ArtifactId`。跨接口传递时请做显式类型转换与字段名映射。

> **注意**：文件字段描述存在文档残留：`GetPptArtifact` 中 `FileKey` 示例为 `oss://.../1.docx`、`TmpUrl` 描述为“视频文件临时访问 URL”，而 `ListPptArtifacts` 中 `FileKey`/`TmpUrl` 被描述为“作品文件预览图”，`Width`/`Height` 描述为“视频宽度/高度”，`Data` 甚至被描述为“是否删除成功”。这些描述与 PPT 场景不符，建议以实际返回值为准。

> **注意**：总记录数字段名不一致：`ListPptTemplates`、`ListPptArtifacts` 返回 `Total`，`ListEnterprisePptTemplates` 返回 `TotalCount`。另外，模板类接口与 `InitiatePptCreationV2` 标注“当前 API 暂无授权信息透出”，与其他接口的 RAM 授权表不一致，配置最小权限策略时需实际验证。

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


