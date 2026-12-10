# agent development api aimiaobi 2023 08 01 dir other

本页汇总 AiMiaoBi（全妙/妙笔）`2023-08-01` 版本 API 中「其他」目录下的接口，覆盖视频脚本生成、智能一键成片、内容审核、文档排版解析、PPT 任务查询、选题视角生成，以及 OSS 存储配置与数据集权限管理等辅助能力。这些接口不属于写作主链路，但在构建端到端内容生产流水线时经常需要配合调用。完整清单见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md)。

## 接口总览

| 分类 | 接口 | 用途 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 视频 | RunVideoScriptGenerate | AI 生成视频剪辑口播脚本（流式） | `aimiaobi:RunVideoScriptGenerate` / create |
| 视频 | SubmitSmartClipTask | 提交智能一键成片任务 | `aimiaobi:SubmitSmartClipTask` / create |
| 视频 | GetSmartClipTask | 轮询成片任务结果 | `aimiaobi:GetSmartClipTask` / create |
| 审核 | SubmitAuditTask | 提交内容审核任务 | `aimiaobi:SubmitAuditTask` / create |
| 审核 | QueryAuditTask | 查询审核结果 | `aimiaobi:QueryAuditTask` / get |
| 审核 | CancelAuditTask | 取消审核任务 | `aimiaobi:CancelAuditTask` / update |
| 文档 | FetchParseDocumentLayoutTask | 获取排版/结构化解析结果 | 未透出 |
| 文档 | GetPptInfo | 查询 PPT 任务与导出链接 | `aimiaobi:GetPptInfo` / create |
| 写作辅助 | GenerateViewPoint | 基于文章片段生成选题视角 | `aimiaobi:GenerateViewPoint` / list |
| 配置 | SaveOrUpdateOssConfig | 保存/更新业务空间 OSS 配置 | 未透出 |
| 权限 | CreateDataPermissions / ListDataPermissions / DeleteDataPermissions | 数据集权限批量增删查 | 未透出 |

所有已透出授权信息的接口均为「全部资源」级授权，不支持资源级鉴权，无条件关键字与关联操作。

## 通用约定

- **WorkspaceId**：绝大多数接口的必填参数，取值为百炼业务空间 ID（形如 `llm-xxx`）。缺失或错误会返回 `403 NoPermission`。
- **异步任务模式**：`Submit*` 返回 `TaskId`，随后用 `Get*` / `Query*` / `Fetch*` 轮询状态，直到终态。
- **统一响应壳**：`RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode` + `Data`。注意示例中的 `Code: "NoData"` / `"DataNotExists"` 只是占位示例值，判断成功请以 `Success` 为准。
- **调试**：可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<Action>`）直接运行并生成 SDK 代码，免去手工签名。

> **注意**：[GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) 使用的是旧版 `AgentKey`（形如 `c160c841..._p_efm`）而非 `WorkspaceId`，与本目录其余接口不一致。新接入建议统一使用 WorkspaceId 体系接口，涉及 AgentKey 的调用需单独获取凭证。

## 视频脚本与智能成片

### RunVideoScriptGenerate

请求语法：`POST /miaobi/runVideoScriptGenerate`。详见 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md)。

关键参数：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | 是 | 业务空间 ID |
| `Prompt` | 是 | 脚本提示词，如「写一篇关于黄山旅游的脚本」 |
| `UseSearch` | 否 | 是否意图理解后联网检索参考素材 |
| `ScriptLength` | 否 | 篇幅区间字符串：`20~75`（10–15s）、`75~150`（15–30s）、`150~300`（30–60s）、`>=300`（≥60s） |
| `Language` | 否 | `zh-CN`（默认）/ `en-US` |
| `ScriptNumber` | 否 | 生成篇数，默认 1，**最多 3**；多篇并行流式返回，客户端按 `SessionId` 区分 |

返回为 SSE 风格结构：`Header`（`Event`、`SessionId`、`TaskId`、`TraceId`、`StatusCode`、`ErrorCode`/`ErrorMessage`）+ `Payload.Output.Text` + `Payload.Usage`（Input/Output/TotalTokens）。当 `Content-Type` 为 JSON 时，额外返回外层 `RequestId`/`Code`/`Success` 等字段。超限错误码示例：`ScriptNumberExceed`。

### SubmitSmartClipTask → GetSmartClipTask

一键成片为典型的提交—轮询组合，参数最复杂的接口之一，见 [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md)。

**InputConfig（必填）**

- `VideoIds[]`：素材列表，每项 `{Type, Id}`。`Type` 三选一：`materialId`（妙笔素材库引用 ID）、`fileKey`（妙笔 FileKey，如 `oss://default/bucket-name/filepath/video.mp4`）、`url`（可公开访问 URL）。
- `Titles[]`、`BackgroundMusics[]`、`Stickers[]`、`SpeechTexts[]` 均可选。贴纸需给出 `X/Y/Width/Height` 与 `StickerId`。

**OutputConfig**

- `FileName` **必须包含 `{index}` 占位符**（如 `test_{index}.mp4`），否则多路输出会冲突。
- `Width`/`Height`（如 1920×1080）、`Count`（输出条数）、`MaxDuration`（秒）、`SaveToGeneratedContent`（是否入内容管理）。

**EditingConfig**

- `TitleConfig` / `AsrConfig`：坐标 `X`/`Y` 支持两种量纲——`[0, 0.9999]` 表示相对宽/高占比，`>=2` 的整数表示绝对像素；`Alignment` 取九宫格枚举（`TopLeft` … `BottomRight`）。字幕另支持 `Font`（默认 SimSun）、`FontColor`（`#ffffff`）、`FontSize`（最大 5000）、`Spacing`。
- `SpeechConfig`：`Volume` ∈ [0, 10.0]（默认 1）；`Voice` 可逗号分隔多个音色随机选取；`Style` 取 `Gentle`/`Serious`/`Entertainment`，**同时指定 Voice 与 Style 时以 Voice 优先**；`SpeechRate` ∈ [-500, 500]，映射 0.5×–2.0× 倍速（小于 1 倍速用系数 0.002，大于 1 倍速用 0.001）。
- `BackgroundMusicConfig`：`Volume` ∈ [0, 10.0]；`Style` 提供 `bgm-beauty`/`bgm-chinese-style`/`bgm-cuisine`/`bgm-dynamic`/`bgm-quirky`/`bgm-relaxing`/`bgm-romantic`/`bgm-upbeat`。**若 InputConfig 已显式传入背景音乐，该 Style 不生效。**
- `MediaConfig.Volume`：原视频素材音量，0 为静音。
- `ExtendParam`：字符串形式的扩展参数，会与 inputConfig/outputConfig/editingConfig 合并。

**结果查询**：[GetSmartClipTask](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) 传 `WorkspaceId` + `TaskId`，返回 `Data.Status` 与 `SubJobs[]`。每个子任务含 `SubJobId`、`Status`、`FileKey` 及 `FileAttr`（`FileName`、`FileLength`、`Duration`、`Width`、`Height`、`TmpUrl`）。

> **注意**：`FileAttr.TmpUrl` 为临时访问链接，**1 小时后过期**，需要长期保存请及时转存或走 OSS FileKey。另外任务状态枚举拼写为 `SUCCESSED`（非 `SUCCEEDED`），客户端做字符串匹配时不要写错。

## 内容审核

三个接口构成完整生命周期：

1. **SubmitAuditTask**：可传 `ArticleId`（已有文章）或直接传 `Content` / `HtmlContent` / `Title`，返回 `Data.TaskId`。该接口文档同时说明全妙产品支持 iframe 嵌入定制方案。
2. **QueryAuditTask**：`ContentAuditTaskId` 与 `ArticleId` **二选一**。返回 `Data` 中包含 `TaskStatus`（整型）、`Status`（字符串）、`Content`、`HtmlContent`、`Title`、`AuditTime`，以及 `Response.Header` / `Response.Payload.Output.Text`（JSON 数组结构的审核结论）与 Token 用量。
3. **CancelAuditTask**：同样 `ContentAuditTaskId` / `ArticleId` 二选一，`Data` 为布尔值表示是否取消成功。

> **注意**：[QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) 同时返回两套状态字段：`TaskStatus`（0 待执行 / 1 执行中 / 2 成功 / 3 暂停 / 4 失败 / 6 取消）与 `Status`（PENDING / RUNNING / SUCCESSED / SUSPENDED / FAILED / CANCELLED）。二者语义重叠且整型枚举缺少 5，建议统一以字符串 `Status` 为准，避免双份判断逻辑不一致。

## 文档解析与 PPT

**FetchParseDocumentLayoutTask**：传 `WorkspaceId` + `TaskId`，返回 `Data.TaskStats` 与 `LayoutResult.Elements[]`。每个元素含 `Index`、`Type`、`Content`、`FormatContent`（标题去掉序号后的纯文本）。支持的 `Type`：`HEADING`、`H1`–`H6`、`PARAGRAPH`、`SIGNATURE`、`FOOTNOTE`、`TABLE`、`CODE_BLOCK`、`ATTACHMENT`、`BLOCKQUOTE`。适合把公文/报告类长文转成结构化 JSON 后再做二次渲染。

> **注意**：该接口返回字段名为 `TaskStats`（疑似 `TaskStatus` 拼写遗留），且原始文档的示例值直接把枚举说明文本塞进了字段里，实际取值应为单个枚举字符串。解析时请按字段名 `TaskStats` 读取，不要臆改为 `TaskStatus`。

**GetPptInfo**：按 `TaskId`（可选 `WorkspaceId`、`ExternalUserId`）查询 PPT 任务，返回 `Query`（原始输入）、`PptProcessId`、`PptArtifactId`、`PptArtifactCover`（封面图）、`ExportTaskId` 与 `ExportFileLink[]`（`.pptx` 下载链接数组）。

## 存储配置与数据权限

**SaveOrUpdateOssConfig**：为业务空间绑定 OSS，参数 `WorkspaceId`（必填）、`BucketName`、`EndPoint`（如 `oss-cn-shanghai.aliyuncs.com`）。返回 `Data.Enable` 为字符串 `"1"`（可用）/ `"0"`（不可用）。这是使用 `fileKey` 类型素材（`oss://...`）的前置配置。

> **注意**：请求参数写作 `EndPoint`，返回体写作 `Endpoint`，大小写不一致；序列化时请分别按各自拼写处理。

**数据集权限三件套**（`DataType` 目前仅支持 `dataset`，`DataId` 示例 `SystemSearch.QuarkCommonNews`）：

- `CreateDataPermissions`：`WorkspaceId` + `DataType` + `DataId` + `PermissionUserInfos[]`。用户标识规则：RAM 子账号填账号 aliuid；角色用户填 `AssumedRoleUser${roleId}`。
- `ListDataPermissions`：支持 `DataType`/`DataId` 过滤与 `PageNumber`（默认 1）/`PageSize` 分页，返回 `Data[]`（含 `Id`、`UserId`、`Username`、`Permission`、`CreateTime`）与 `TotalCount`。当前 `Permission` 默认且仅有 `read`。
- `DeleteDataPermissions`：传 `WorkspaceId` + `Ids[]`（整型主键，来自 List 返回的 `Id`）批量删除。

典型用法：先 List 拿到主键 `Id`，再按需 Create/Delete，实现搜索数据集的子账号级授权管控。

## 限制与注意事项

- **脚本篇数上限 3**：`ScriptNumber > 3` 触发 `ScriptNumberExceed`；多篇场景必须按 `SessionId` 分流处理流式片段。
- **文件名占位符**：成片 `OutputConfig.FileName` 缺少 `{index}` 会导致多输出命名冲突。
- **临时链接时效**：成片 `TmpUrl` 1 小时过期；PPT `ExportFileLink` 亦为导出链接，建议落库前校验可用性。
- **权限粒度**：本目录接口全部为「全部资源」级授权，无法按 workspace 做资源级 RAM 限制，需在应用层用 `WorkspaceId` + 数据集权限接口自行约束。
- **参数必填性不一致**：`SubmitAuditTask` / `QueryAuditTask` / `CancelAuditTask` / `GetPptInfo` 的 `WorkspaceId` 标注为「否」，而视频与权限类接口标注为「是」。实践中建议**一律显式传入 WorkspaceId**，避免落到默认空间导致 `NoPermission` 或数据串空间。
- **错误排查**：`403 NoPermission` 的首要排查点是 `WorkspaceId` 赋值；其余错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)


