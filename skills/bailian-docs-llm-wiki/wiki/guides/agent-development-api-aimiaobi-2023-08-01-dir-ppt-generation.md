# agent development api aimiaobi 2023 08 01 dir ppt generation

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本下 PPT 生成相关的全部 OpenAPI，覆盖大纲生成、模板查询、作品创建/绑定/查询/删除以及导出任务。典型链路为：`RunPptOutlineGeneration` 生成大纲 → `InitiatePptCreationV2` 初始化制作流程并拿到前端 SDK 凭证 → 前端组件完成编辑 → `ExportPptArtifact` + `GetPptArtifactExportResult` 获取成品文件。接口清单见 [PPT生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-ppt-generation-18c4c777ec0a34e6.md)。

## 接口总览

| 分类 | 接口 | 说明 |
| --- | --- | --- |
| 大纲 | RunPptOutlineGeneration | SSE 流式生成 PPT 大纲，返回 TaskId |
| 模板 | GetPptTemplateSelector | 获取颜色/风格/场景/职业筛选维度 |
| 模板 | ListPptTemplates | 按筛选条件分页查询系统模板 |
| 模板 | ListEnterprisePptTemplates | 查询企业专属模板 |
| 创建 | InitiatePptCreationV2 | 初始化创建流程（推荐），支持多种 ProcessType |
| 创建 | InitiatePptCreation | 旧版初始化接口，**涉及扣费** |
| 配置 | GetPptConfig | 获取前端组件 AppKey / Code |
| 作品 | BindPptArtifact | 将 TaskId 与已有作品 ID 绑定 |
| 作品 | GetPptArtifact / ListPptArtifacts | 查询单个作品详情 / 作品列表 |
| 作品 | DeletePptArtifact | 删除作品 |
| 导出 | ExportPptArtifact | 提交导出任务，返回 ExportTaskId |
| 导出 | GetPptArtifactExportResult | 轮询导出结果，返回文件链接数组 |

所有接口均为 `POST`，公共请求参数为 `WorkspaceId`（百炼业务空间 ID，形如 `llm-xxxx`）和 `ExternalUserId`（第三方系统的用户标识，用于多租户隔离）。

> **注意**：`WorkspaceId` 在多数接口的参数表中标注为"否"，但 `RunPptOutlineGeneration` 标注为必填，且多个接口对错误的 workspaceId 会返回 `403 NoPermission`。实际接入时应始终传入正确的 WorkspaceId。

## 一、生成大纲（SSE）

[RunPptOutlineGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runpptoutlinegeneration-7bb578387e9124a4.md) 使用 HTTP-SSE 协议，路径为 `POST /pop/ppt/runPptOutlineGeneration`。

关键参数：

- `WorkspaceId`（string，必填）
- `Prompt`（string，必填）：自然语言需求，例如"帮我生成一个消防安全主题的PPT"

响应结构分为 `Header` 与 `Payload`：

- `Header.Event`：`task-started` / `task-finished` / `task-failed`
- `Header.TaskId`：**后续创建接口的必需入参**，需在流结束时保存
- `Header.SessionId`、`Header.TraceId`：排障用
- `Payload.Output.Text`：增量输出的大纲文本（Markdown 层级结构）

由于 OpenAPI 门户不兼容 SSE，无法在线调试，需使用 Java 异步 SDK 或 Python SDK 调用。

## 二、模板选择

先调用 `GetPptTemplateSelector` 获取四个维度的可选值：`Colour`（含十六进制色值）、`SuitStyle`、`SuitScene`、`Career`（含 `IsHot` 热度标记）。再将得到的 ID 传给 [ListPptTemplates](../../raw/_short/api-aimiaobi-2023-08-01-listppttemplates-88c8fe161f29a68f.md) 的 `SceneId` / `StyleId` / `ColourId` / `CareerId` 进行过滤，返回 `Data[].Id` 与 `CoverImg`。

分页使用 `NextToken` 游标；`MaxResults` 固定为 10，不支持修改。

企业自定义模板走 `ListEnterprisePptTemplates`，仅返回 `Id` 与 `CoverImg`。该接口的 `NextToken`、`MaxResults`、`Skip` 三个分页参数**均标注为"暂未生效"**，目前只能一次性拉取。全妙产品支持 iframe 嵌入方式对接企业模板页面。

## 三、初始化创建流程

推荐使用 [InitiatePptCreationV2](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreationv2-89f1190e9dc82ba3.md)，通过 `ProcessType` 决定返回哪一类凭证，从而适配不同的集成深度：

| ProcessType | 返回字段 | 适用场景 |
| --- | --- | --- |
| 0 | `AppKey` + `Signature` | 只签名，完全交给前端 SDK 走完整制作流程 |
| 1 | 上述 + `PptProcessId` | 自研"模板选择"页面后再初始化 SDK |
| 2 | `PptArtifactId`、`PptArtifactCover` | 直接进入作品编辑 |
| 3 | `ExportTaskId` | 无人值守，直接轮询导出结果 |

其他参数：`TaskId`（必填，来自大纲接口）、`Outline`（Markdown 大纲文本）、`PptTitle`、`PptTemplateType`（1=系统模板，默认；2=企业模板）、`PptTemplateId`、`IsMobile`（移动端场景）。

响应中的 `Data.Alert` 用于提示额度状态，例如"本月版本内的配送额度已经用尽，超额使用将走按量后付费"，建议在业务侧透出该文案。

> **注意**：旧版 [InitiatePptCreation](../../raw/_short/api-aimiaobi-2023-08-01-initiatepptcreation-5737c5ef27fa268d.md) 明确说明"涉及扣费"，且只返回 `AppKey` + `Code`，不支持 ProcessType、模板指定等能力。新接入请统一使用 V2；两者返回结构不同（`Code` vs `Signature`/`PptProcessId`），不可混用前端初始化逻辑。

若只需拿组件配置而不触发创建，可调用 `GetPptConfig`，返回 `AppKey` 与 `Code`。

## 四、作品管理

- `BindPptArtifact`：必填 `TaskId` + `ArtifactId`（integer），把大纲任务与作品关联，返回新的 `TaskId`。
- `GetPptArtifact`：按 `PptArtifactId` 查询，返回 `Title`、`CreateTime`/`UpdateTime`、`FileKey`（OSS 路径）及 `FileAttr`（`FileName`、`Width`、`Height`、`TmpUrl`）。**`TmpUrl` 有效期 1 小时**，不要持久化缓存。
- `ListPptArtifacts`：支持 `Query` 按作品名称搜索，`NextToken` 游标分页，默认每页 10 条。请求侧 `MaxResults` 已废弃，响应侧 `MaxResults` 表示本次实际返回条数。
- `DeletePptArtifact`：按 `PptArtifactId` 删除，返回被删除的作品 ID。

> **注意**：`PptArtifactId` 的类型在各文档中不一致——`GetPptArtifact`、`ExportPptArtifact` 为 integer，而 `DeletePptArtifact` 的请求参数为 string（响应中又是 integer）。建议以字符串形式传参并做兼容处理。此外 `GetPptArtifact` 与 `DeletePptArtifact` 的接口说明标注为 HTTP-SSE 协议，但返回示例是普通 JSON，实际调用请以 SDK 行为准。

## 五、导出成品

两步异步流程：

1. [ExportPptArtifact](../../raw/_short/api-aimiaobi-2023-08-01-exportpptartifact-fdb00f37b4c36d44.md)：必填 `PptArtifactId`；可选 `ExportFileType`（如 `ppt`）、`Edit`（导出文件是否可编辑）、`Zip`（图片是否打包为 zip）。返回 `Data.ExportTaskId`。
2. `GetPptArtifactExportResult`：传入 `ExportTaskId` 轮询，成功后 `Data.ExportFileLink` 为文件链接数组。

若使用 `ProcessType=3`，可跳过第 1 步，直接用初始化返回的 `ExportTaskId` 轮询。

## 权限与错误处理

多数接口已在 RAM 中定义 Action，格式为 `aimiaobi:<接口名>`，资源类型为"全部资源"（不支持资源级授权）。例如 `aimiaobi:ExportPptArtifact`（create）、`aimiaobi:GetPptArtifact`（get）、`aimiaobi:ListPptArtifacts`（list）、`aimiaobi:DeletePptArtifact`（delete）。

> **注意**：`ListEnterprisePptTemplates`、`InitiatePptCreationV2`、`ListPptTemplates`、`GetPptTemplateSelector` 文档标注"当前API暂无授权信息透出"，与其他接口的 RAM 描述不一致，配置最小权限策略时需实测验证。

常见错误码：`403 NoPermission`（检查 WorkspaceId）、`DataNotExists`、`NoData`。响应中同时存在 `Success`、`Code`、`HttpStatusCode` 三层状态，判断成功应以 `Success == true` 为准，不要仅依赖 HTTP 200。完整列表见 AiMiaoBi 2023-08-01 错误中心。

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


