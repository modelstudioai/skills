# agent development api aimiaobi 2023 08 01 dir other

本页汇总 AiMiaoBi（全妙/妙笔）`2023-08-01` 版本 API 中「其他」目录下的接口，覆盖视频脚本生成、智能一键成片、内容审核、文档排版、PPT 查询、数据权限管理和 OSS 配置等辅助能力。这些接口不属于写作主流程，但在构建端到端内容生产应用时经常需要配合使用。所有接口均可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码。

## 接口总览

按功能域分组如下（完整清单见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md)）：

| 功能域 | 接口 | 用途 |
| --- | --- | --- |
| 视频生产 | `RunVideoScriptGenerate` | AI 生成视频剪辑脚本（流式） |
| 视频生产 | `SubmitSmartClipTask` / `GetSmartClipTask` | 提交一键成片任务 / 轮询结果 |
| 内容审核 | `SubmitAuditTask` / `QueryAuditTask` / `CancelAuditTask` | 提交、查询、取消审核任务 |
| 文档处理 | `FetchParseDocumentLayoutTask` | 获取排版解析结果（结构化元素） |
| 文档处理 | `GetPptInfo` | 查询 PPT 任务与导出文件链接 |
| 选题辅助 | `GenerateViewPoint` | 基于文章片段生成选题视角 |
| 数据权限 | `CreateDataPermissions` / `DeleteDataPermissions` / `ListDataPermissions` | 数据集权限的增删查 |
| 存储配置 | `SaveOrUpdateOssConfig` | 配置业务空间的 OSS Bucket / Endpoint |

## 通用约定

### 身份标识参数

绝大多数接口以 `WorkspaceId`（百炼业务空间 ID，形如 `llm-xxx`）作为必填参数。

> **注意**：[GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) 使用的是旧版 `AgentKey`（形如 `c160c841..._p_efm`）而非 `WorkspaceId`，属于历史遗留标识体系。新接入建议优先使用带 `WorkspaceId` 的接口；调用该接口时需单独获取 AgentKey。

### RAM 授权

已透出授权信息的接口，Action 格式为 `aimiaobi:<接口名>`，资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。例如：

- `aimiaobi:RunVideoScriptGenerate`（create）
- `aimiaobi:SubmitSmartClipTask`（create）
- `aimiaobi:QueryAuditTask`（get）
- `aimiaobi:CancelAuditTask`（update）

`SaveOrUpdateOssConfig`、`CreateDataPermissions`、`DeleteDataPermissions`、`ListDataPermissions`、`FetchParseDocumentLayoutTask` 当前暂无授权信息透出。

### 响应结构

同步接口统一返回 `RequestId` / `Success` / `Code` / `Message` / `HttpStatusCode` + `Data`。异步任务类接口通过 `TaskId` 关联提交与查询。

> **注意**：多个接口的官方「正常返回示例」中同时出现 `Success: true` 与 `Code: "NoData"` / `"DataNotExists"`、`HttpStatusCode: 400`，这是文档示例拼装问题，不代表真实成功响应的字段组合。实际判断请以 `Success` 与 HTTP 状态码为准。

## 视频脚本与一键成片

### RunVideoScriptGenerate

请求语法：`POST /miaobi/runVideoScriptGenerate`。关键参数（详见 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md)）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | 是 | 业务空间 ID |
| `Prompt` | 是 | 脚本提示词，如「写一篇关于黄山旅游的脚本」 |
| `UseSearch` | 否 | 是否意图理解后联网检索参考素材 |
| `ScriptLength` | 否 | 篇幅字数区间：`20~75`（10–15s 口播）、`75~150`（15–30s）、`150~300`（30–60s）、`>=300`（≥60s） |
| `Language` | 否 | `zh-CN`（默认）/ `en-US` |
| `ScriptNumber` | 否 | 生成篇数，默认 1，最多 3；多篇时并行流式返回，客户端用不同 `SessionId` 区分 |

返回为 SSE 风格结构：`Header`（含 `Event`、`SessionId`、`TaskId`、`StatusCode`）+ `Payload.Output.Text` + `Payload.Usage`（Input/Output/TotalTokens）。当 Content-Type 为 JSON 时才返回外层的 `RequestId` / `Code` / `Success` 等字段。超过篇数上限报 `ScriptNumberExceed`；`403 NoPermission` 通常意味着 `WorkspaceId` 赋值错误。

### SubmitSmartClipTask → GetSmartClipTask

典型流程：先通过 [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) 配置好 OSS（`BucketName` + `EndPoint`，返回 `Enable=1` 表示可用），再提交成片任务并轮询结果。

[SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) 的参数分三块：

- **InputConfig**（必填）：`VideoIds` 素材列表，每项由 `Type` + `Id` 组成，`Type` 支持 `materialId`（妙笔素材库）/ `fileKey`（如 `oss://default/bucket/path/video.mp4`）/ `url`（公开可访问 URL）。可选 `Titles`、`BackgroundMusics`、`Stickers`（含归一化坐标 X/Y/Width/Height）、`SpeechTexts`（口播文本）。
- **OutputConfig**：`FileName` 必须包含 `{index}` 占位符；`Width`/`Height`/`Count`/`MaxDuration`（秒）；`SaveToGeneratedContent` 控制是否存入内容管理。
- **EditingConfig**：
  - `TitleConfig` / `AsrConfig`（字幕）：坐标支持百分比（0～0.9999）或像素（≥2 的整数）两种形式，会随素材与成片尺寸缩放；`Alignment` 支持九宫格位置（`TopLeft` … `BottomRight`）；字幕默认字体 `SimSun`，颜色 `#ffffff` 格式。
  - `SpeechConfig`：`Volume` 取值 [0, 10.0]；`Voice` 可逗号分隔多音色随机选取；`Style`（Gentle/Serious/Entertainment）与 `Voice` 同时指定时 **Voice 优先**；`SpeechRate` 取值 -500～500，映射 0.5x～2.0x 倍速。
  - `BackgroundMusicConfig`：`Volume` [0, 10.0]；`Style` 支持 `bgm-beauty`、`bgm-chinese-style` 等 8 种风格，但若 InputConfig 已指定背景音乐则该字段不生效。
  - `ExtendParam`：字符串形式的扩展参数，会与三大 Config 合并。

查询侧 [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) 需传 `WorkspaceId` + `TaskId`，返回主任务 `Status` 及 `SubJobs` 子任务列表，每个子任务含 `FileKey` 和 `FileAttr`（文件名、大小、时长、宽高、`TmpUrl`）。

> **注意**：`TmpUrl` 为临时访问链接，**1 小时过期**，需及时转存；任务状态枚举为 `PENDING / RUNNING / SUCCESSED / FAILED / CANCELED`（注意 `SUCCESSED` 为平台拼写，非 `SUCCEEDED`）。另外该接口对 `TaskId` 的描述称"默认无需填写，系统自动生成"，但参数表标记为必填——查询场景下应传入提交任务时返回的 TaskId。

## 内容审核

三个接口构成完整生命周期，`ContentAuditTaskId` 与 `ArticleId` **二选一**定位任务：

1. [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md)：传 `ArticleId` 或 `Content` / `HtmlContent` / `Title`，返回 `Data.TaskId`。全妙产品支持 iframe 嵌入对接。
2. [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md)：返回原文、`AuditTime`、审核结果 `Response.Payload.Output.Text`（JSON 数组结构）及 token 用量。
3. [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md)：返回 `Data`（boolean）表示是否取消成功。

> **注意**：`QueryAuditTask` 同时返回整型 `TaskStatus`（0 待执行 / 1 执行中 / 2 成功 / 3 暂停 / 4 失败 / 6 取消）和字符串 `Status`（PENDING/RUNNING/SUCCESSED/…），两套枚举并存且整型缺少 5，建议以字符串 `Status` 为准做状态机判断。

## 文档排版与 PPT

- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md)：传 `WorkspaceId` + `TaskId`，返回 `TaskStats` 与 `LayoutResult.Elements` 结构化元素数组。元素 `Type` 支持 `HEADING`、`H1`–`H6`、`PARAGRAPH`、`SIGNATURE`（落款）、`FOOTNOTE`、`TABLE`、`CODE_BLOCK`、`ATTACHMENT`、`BLOCKQUOTE`；标题元素的 `FormatContent` 已去除数字编号（如「一、本月主要工作进展」→「本月主要工作进展」）。
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md)：按 `TaskId` 查询 PPT 任务，返回 `Query`（原始输入）、`PptProcessId` / `PptArtifactId`、封面图及 `ExportFileLink` 导出文件链接数组。该接口所有参数均标记为非必填，实际调用建议至少传 `WorkspaceId` + `TaskId`。

## 数据权限管理

用于控制数据集（如联网搜索源 `SystemSearch.QuarkCommonNews`）的用户级访问权限：

- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md)：批量添加。`DataType` 目前仅支持 `dataset`；`PermissionUserId` 对 RAM 子账号填 aliuid，对角色用户填 `AssumedRoleUser${roleId}`。
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md)：按权限主键 `Ids`（integer 数组）批量删除。
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md)：分页查询（`PageNumber` 默认 1），可按 `DataType` / `DataId` 过滤；权限值 `Permission` 默认只读 `read`。

## 限制与注意事项

- **流式与同步混用**：`RunVideoScriptGenerate` 为流式接口，多篇脚本通过 `SessionId` 区分；其余接口为同步请求-响应或提交+轮询模式，客户端需分别处理。
- **临时链接时效**：成片结果 `TmpUrl` 1 小时过期；PPT `ExportFileLink` 未标注有效期，建议同样尽快下载转存。
- **素材引用三种方式**：`materialId` / `fileKey` / `url` 在视频、音乐、贴纸中通用，使用 `fileKey` 前需确保 OSS 配置已启用。
- **错误排查**：`403 NoPermission` 优先检查 `WorkspaceId`；更多错误码见各接口文档末尾的错误中心链接（AiMiaoBi/2023-08-01/errorCode）。
- **文档质量提示**：部分接口（如 `GetPptInfo`、`FetchParseDocumentLayoutTask`）的请求语法在原文中为空（`POST  HTTP/1.1`），实际路径请以 OpenAPI Explorer 调试页或 SDK 生成的代码为准。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)


