# agent development api aimiaobi 2023 08 01 dir ppt generation

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本下 **PPT 生成** 目录的 13 个 OpenAPI 接口，覆盖大纲生成、模板查询、作品创建/绑定/查询/删除、以及导出与导出结果轮询。典型集成路径是：`RunPptOutlineGeneration` 生成大纲 → `InitiatePptCreationV2` 拿到前端 SDK 初始化凭证或作品 ID → 前端组件完成制作 → `ExportPptArtifact` + `GetPptArtifactExportResult` 拿到文件下载链接。完整接口清单见 [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md)。

## 接口清单

| 接口 | 用途 | 关键必填参数 | RAM Action |
| --- | --- | --- | --- |
| RunPptOutlineGeneration | SSE 流式生成 PPT 大纲 | `WorkspaceId`、`Prompt` | `aimiaobi:RunPptOutlineGeneration` |
| GetPptTemplateSelector | 获取模板筛选维度（场景/风格/颜色/职业） | 无 | 未透出 |
| ListPptTemplates | 按筛选条件查询系统模板 | 无 | 未透出 |
| ListEnterprisePptTemplates | 查询企业专属模板 | 无 | 未透出 |
| InitiatePptCreationV2 | 初始化创建流程（推荐） | `TaskId` | 未透出 |
| InitiatePptCreation | 初始化创建流程（旧版，含计费） | `TaskId` | `aimiaobi:InitiatePptCreation` |
| GetPptConfig | 获取 PPT 前端组件配置（AppKey/Code） | 无 | `aimiaobi:GetPptConfig` |
| BindPptArtifact | 将作品 ID 绑定到任务 | `TaskId`、`ArtifactId` | `aimiaobi:BindPptArtifact` |
| GetPptArtifact | 查询单个作品详情 | 无（建议传 `PptArtifactId`） | `aimiaobi:GetPptArtifact` |
| ListPptArtifacts | 分页/关键词查询作品列表 | 无 | `aimiaobi:ListPptArtifacts` |
| DeletePptArtifact | 删除作品 | 无（建议传 `PptArtifactId`） | `aimiaobi:DeletePptArtifact` |
| ExportPptArtifact | 提交导出任务 | `PptArtifactId` | `aimiaobi:ExportPptArtifact` |
| GetPptArtifactExportResult | 轮询导出结果，返回文件链接 | 无（建议传 `ExportTaskId`） | `aimiaobi:GetPptArtifactExportResult` |

所有接口均为 `POST`；除 `RunPptOutlineGeneration` 明确给出路径 `POST /pop/ppt/runPptOutlineGeneration` 外，其余文档未列出具体 path，请以 SDK / OpenAPI Explorer 生成的请求为准。

## 关键参数

### 公共参数

- `WorkspaceId`：百炼业务空间 ID（如 `llm-xxxx`）。除 `RunPptOutlineGeneration` 标注为必填外，其余接口标注为可选，但缺失或错误会返回 `403 NoPermission`（提示“请检查 workspaceId 的赋值”），实际集成中建议始终传入。
- `ExternalUserId`：第三方系统的用户标识，用于作品归属与隔离，除大纲/模板类接口外普遍支持。

### 大纲生成（SSE）

`RunPptOutlineGeneration` 入参为 `Prompt`（自然语言需求，如“帮我生成一个消防安全主题的PPT”）。响应为 SSE 事件流，结构分 `Header` 与 `Payload`：

- `Header.Event`：`task-started` / `task-finished` / `task-failed`
- `Header.TaskId`：后续 `InitiatePptCreationV2`、`BindPptArtifact` 所需的任务 ID
- `Header.SessionId`、`Header.TraceId`：会话与全链路追踪
- `Payload.Output.Text`：增量大纲文本（Markdown 层级结构）

详见 [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md)。

### 创建初始化：ProcessType 决定返回物

`InitiatePptCreationV2` 的核心是 `ProcessType`，不同取值对应不同的前端接入深度：

| ProcessType | 语义 | 主要返回字段 |
| --- | --- | --- |
| 0 | 只生成签名，由前端 SDK 走完整制作流程 | `AppKey`、`Signature` |
| 1 | 生成签名 + 处理流程 ID，自研“模板”页面后再初始化 SDK | `AppKey`、`Signature`、`PptProcessId` |
| 2 | 直接生成作品 ID，可进入作品编辑 | `PptArtifactId`、`PptArtifactCover` |
| 3 | 生成导出任务 ID，轮询即可拿到导出结果 | `ExportTaskId` |

其他参数：

- `TaskId`（必填）：来自大纲生成任务。
- `PptTemplateType`：`1` 系统模板（默认）、`2` 企业模板；需与 `PptTemplateId` 来源一致（系统模板取自 `ListPptTemplates`，企业模板取自 `ListEnterprisePptTemplates`）。
- `PptTitle`、`Outline`：可直接指定标题与 Markdown 大纲，跳过前端大纲编辑环节。
- `IsMobile`：移动端场景标识。
- `Data.Alert`：额度提示文案（例如本月套餐额度用尽后转按量后付费），建议在业务侧透出。

参数与返回定义见 [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md)。

### 模板筛选与分页

1. 先调 `GetPptTemplateSelector` 拿到 `SuitScene`（场景）、`SuitStyle`（风格）、`Colour`（颜色，含 `Code` 色值）、`Career`（职业，含 `IsHot` 热度）四类维度。
2. 再把 `SceneId` / `StyleId` / `ColourId` / `CareerId` 传给 `ListPptTemplates`，返回 `Data[].Id` 与 `Data[].CoverImg`，用 `NextToken` 翻页。

> **注意**：分页能力在各接口间不一致。`ListPptTemplates` 的 `NextToken` 有效、`MaxResults` 固定为 10 不可修改；而 `ListEnterprisePptTemplates` 的 `NextToken`、`MaxResults`、`Skip` 均标注“暂未生效”，其返回总数字段为 `TotalCount`，而 `ListPptTemplates` / `ListPptArtifacts` 为 `Total`。`ListPptArtifacts` 的请求参数 `MaxResults` 已标注废弃，翻页请统一依赖 `NextToken`。

### 导出

`ExportPptArtifact` 参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `PptArtifactId` | integer（必填） | 作品 ID |
| `ExportFileType` | string | 导出格式，示例值 `ppt` |
| `Edit` | boolean | 导出文件是否可编辑 |
| `Zip` | boolean | 导出图片是否打包为 zip |

返回 `Data.ExportTaskId`，随后轮询 `GetPptArtifactExportResult`，成功后从 `Data.ExportFileLink`（字符串数组）取下载链接。导出为异步任务，需自行实现轮询与超时退出，参见 [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) 与 [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md)。

## 使用方式

### 推荐调用链

```text
1. RunPptOutlineGeneration(Prompt)          -> SSE: TaskId + Outline 文本
2. GetPptTemplateSelector / ListPptTemplates -> PptTemplateId
3. InitiatePptCreationV2(TaskId, ProcessType, PptTemplateId, Outline)
     ProcessType=0/1 -> AppKey + Signature (+ PptProcessId) -> 初始化前端 SDK
     ProcessType=2   -> PptArtifactId -> 直接进入编辑
     ProcessType=3   -> ExportTaskId  -> 跳到第 6 步
4. BindPptArtifact(TaskId, ArtifactId)      -> 将前端产出的作品绑定回任务
5. ExportPptArtifact(PptArtifactId, ExportFileType, Edit, Zip) -> ExportTaskId
6. GetPptArtifactExportResult(ExportTaskId) -> ExportFileLink[]
```

作品管理侧用 `ListPptArtifacts`（支持 `Query` 按作品名搜索）+ `GetPptArtifact` 查看详情，`DeletePptArtifact` 清理。若仅需前端组件配置而不创建作品，用 `GetPptConfig` 获取 `AppKey` / `Code`。

### 协议与调试

- `RunPptOutlineGeneration`、`GetPptArtifact`、`DeletePptArtifact` 的文档声明为 **HTTP-SSE 协议**，OpenAPI 门户无法直接调试，需使用 Java / Python SDK（Java 建议用异步 SDK `java-async-tea`），示例参考“PPT 生成最佳实践”文档。
- 其余接口可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。
- 全妙产品支持 iframe 嵌入，若不想自研前端，可参考“客户对接_全妙公有云 iframe 定制方案”，见 [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) 的接口说明。

> **注意**：`GetPptArtifact` 与 `DeletePptArtifact` 虽标注 HTTP-SSE，但返回参数与示例均为普通一次性 JSON（无 `Header`/`Event`/`Payload` 结构），与 `RunPptOutlineGeneration` 的流式定义不一致。实现时建议按 SDK 实际行为处理，并对两种解析路径做兼容。

## 限制与注意事项

- **计费**：`InitiatePptCreation` 明确说明“涉及扣费”，其作用为下发前端组件 code + 计费；`InitiatePptCreationV2` 未复述该说明，但返回 `Alert` 中包含套餐额度与按量后付费提示，应同样视为计费入口，避免重复调用造成重复计费。

> **注意**：`InitiatePptCreation`（旧版）返回 `Data.AppKey` + `Data.Code`，`InitiatePptCreationV2` 返回 `Data.AppKey` + `Data.Signature` 及流程/作品/导出 ID。两者返回结构不兼容，新接入请使用 V2；旧版仅在维护存量集成时使用。

- **ID 类型不统一**：`ExportPptArtifact`、`GetPptArtifact` 的 `PptArtifactId` 为 integer，`DeletePptArtifact` 的请求 `PptArtifactId` 为 string 而响应为 integer，`InitiatePptCreationV2` 返回的 `PptArtifactId` / `PptProcessId` 均为 string。跨接口传递时建议统一以字符串保存、按目标接口签名转换。
- **临时链接有效期**：`GetPptArtifact` 的 `FileAttr.TmpUrl` 标注 1 小时过期，不要持久化该 URL；需要长期访问请重新查询或走导出链路。
- **字段语义存疑**：`GetPptArtifact` 中 `FileKey` 描述为 OSS 存储路径（示例 `oss://...docx`），而 `ListPptArtifacts` 中同名字段描述为“作品文件预览图”（示例 http 图片地址）；`Width`/`Height`/`TmpUrl` 多处沿用“视频文件”描述。这些应为文档复用遗留，实际含义以返回样例与联调结果为准。
- **权限**：已透出授权信息的接口资源类型均为“全部资源”，不支持资源级授权；`ListPptTemplates`、`ListEnterprisePptTemplates`、`GetPptTemplateSelector`、`InitiatePptCreationV2` 暂无授权信息透出，RAM 子账号调用失败时优先排查 `WorkspaceId` 与业务空间授权。
- **错误码**：常见 `403 NoPermission`（检查 `WorkspaceId`）、`DataNotExists`；响应中 `Success`、`Code`、`HttpStatusCode` 需一并判断，示例中出现的 `Code: NoData` / `HttpStatusCode: 400` 仅为字段占位示例，不代表成功响应。完整错误码见 AiMiaoBi 2023-08-01 错误中心。

## 来源文档

- [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-ppt-generation)
- [ListEnterprisePptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listenterpriseppttemplat-0f6af38d590d2725.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listenterpriseppttemplates)
- [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreationv2)
- [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listppttemplates)
- [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportpptartifact)
- [GetPptTemplateSelector](../../raw/_short/api-aimiaobi-2023-08-01-getppttemplateselector-5b8157ba87d36c80.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getppttemplateselector)
- [GetPptArtifactExportResult](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifactexportresu-16475c338abc9043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifactexportresult)
- [GetPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-getpptartifact-0f24541bb6f0fb00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifact)
- [RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runpptoutlinegeneration)
- [ListPptArtifacts](../../raw/_short/api-aimiaobi-2023-08-01-listpptartifacts-f05d5c55d265b07f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listpptartifacts)
- [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-initiatepptcreation)
- [GetPptConfig](../../raw/_short/api-aimiaobi-2023-08-01-getpptconfig-f664f98d565e54f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptconfig)
- [BindPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-bindpptartifact-9ab377fb301d3f3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-bindpptartifact)
- [DeletePptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-deletepptartifact-2c9c2c6cefcc45cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletepptartifact)


