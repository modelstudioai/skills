# agent development api aimiaobi 2023 08 01 dir other

本页汇总 AiMiaoBi（妙笔/全妙）`2023-08-01` 版本 OpenAPI 中「其他」目录下的 13 个接口，覆盖视频脚本生成、智能一键成片、内容审核、文档排版、PPT 查询、选题视角生成，以及 OSS 存储配置与数据集权限管理。这些接口不属于写作主流程，多为异步任务型或配置型能力，调用方式与鉴权约定基本一致，但在业务空间标识、任务状态枚举上存在差异，接入时需逐一核对。

## 接口清单

| 分组 | 接口 | 作用 | RAM Action |
| --- | --- | --- | --- |
| 视频 | RunVideoScriptGenerate | AI 生成视频剪辑脚本（流式） | `aimiaobi:RunVideoScriptGenerate` |
| 视频 | SubmitSmartClipTask | 提交智能一键成片任务 | `aimiaobi:SubmitSmartClipTask` |
| 视频 | GetSmartClipTask | 查询一键成片任务结果 | `aimiaobi:GetSmartClipTask` |
| 审核 | SubmitAuditTask | 提交内容审核任务 | `aimiaobi:SubmitAuditTask` |
| 审核 | QueryAuditTask | 查询审核结果 | `aimiaobi:QueryAuditTask` |
| 审核 | CancelAuditTask | 取消审核任务 | `aimiaobi:CancelAuditTask` |
| 文档 | FetchParseDocumentLayoutTask | 获取排版任务结构化结果 | 未透出 |
| 文档 | GetPptInfo | 查询 PPT 任务信息与导出链接 | `aimiaobi:GetPptInfo` |
| 写作辅助 | GenerateViewPoint | 生成选题视角 | `aimiaobi:GenerateViewPoint` |
| 配置 | SaveOrUpdateOssConfig | 保存/更新 OSS 存储配置 | 未透出 |
| 权限 | CreateDataPermissions | 批量授予数据集权限 | 未透出 |
| 权限 | DeleteDataPermissions | 批量删除数据集权限 | 未透出 |
| 权限 | ListDataPermissions | 分页查询数据集权限 | 未透出 |

完整目录见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md)。

## 通用约定

- **业务空间标识**：绝大多数接口以 `WorkspaceId`（形如 `llm-xxx`）作为必填参数；仅 `GenerateViewPoint` 使用 `AgentKey`。
- **响应结构**：非流式接口统一返回 `RequestId` / `Success` / `Code` / `Message` / `HttpStatusCode` + `Data`。流式接口（RunVideoScriptGenerate、审核结果内嵌的 `Response`）返回 `Header`（`Event`、`SessionId`、`TaskId`、`ErrorCode`）+ `Payload`（`Output.Text`、`Usage`）。
- **异步模式**：`Submit*` 返回 `TaskId`，再通过 `Get*` / `Query*` / `Fetch*` 轮询状态与结果。
- **调试**：所有接口均可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<Action>`）直接运行并生成 SDK 示例。
- **错误码**：统一参见 AiMiaoBi 错误中心；`RunVideoScriptGenerate` 明确列出 `403 / NoPermission`，提示检查 `WorkspaceId` 取值。

> **注意**：多篇文档的「正常返回示例」中同时出现 `Success: true` 与 `Code: "DataNotExists"`、`HttpStatusCode: 400`，这些是字段占位值而非真实成功响应。判断成败请以 `Success` 与实际 HTTP 状态码为准，不要照抄示例中的 `Code`。

## 视频脚本与智能剪辑

### RunVideoScriptGenerate

`POST /miaobi/runVideoScriptGenerate`，流式返回脚本文本。关键参数（详见 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| Prompt | string | 是 | 脚本提示词，如「写一篇关于黄山旅游的脚本」 |
| UseSearch | boolean | 否 | 开启后先做意图理解再联网检索参考素材 |
| ScriptLength | string | 否 | 字数区间：`20~75`（10–15s）、`75~150`（15–30s）、`150~300`（约 30–60s）、`>=300`（≥60s） |
| Language | string | 否 | `zh-CN`（默认）/ `en-US` |
| ScriptNumber | integer | 否 | 默认 1，**最多 3 篇**；多篇并行流式返回，客户端按 `SessionId` 区分 |

返回 `Payload.Output.Text` 为脚本文本，`Payload.Usage` 给出 `InputTokens` / `OutputTokens` / `TotalTokens`。超出篇数上限时 `Header.ErrorCode` 为 `ScriptNumberExceed`。

### SubmitSmartClipTask

提交一键成片任务，返回 `Data.TaskId`。请求体分三块（详见 [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md)）：

**InputConfig（必填）**
- `VideoIds[]`：素材列表，每项 `{Type, Id}`。`Type` 取 `materialId`（妙笔素材库引用 ID）、`fileKey`（妙笔 FileKey，如 `oss://default/bucket/path/video.mp4`）、`url`（公网可访问 URL）。
- `Titles[]`、`SpeechTexts[]`：标题与口播脚本文本列表。
- `BackgroundMusics[]`、`Stickers[]`：背景音乐与贴纸；贴纸需给出 `X/Y/Width/Height` 及 `StickerId`。

**OutputConfig**
- `FileName`：**必须包含 `{index}`**，如 `test_{index}.mp4`。
- `Width` / `Height` / `Count` / `MaxDuration`（秒）/ `SaveToGeneratedContent`。

**EditingConfig**
- `TitleConfig`、`AsrConfig`（字幕）：坐标 `X/Y` 支持两种量纲——`[0, 0.9999]` 为相对占比，`>=2` 的整数为绝对像素；`Alignment` 取 `TopLeft`…`BottomRight` 九宫格值；字幕另支持 `Font`（默认 `SimSun`）、`FontColor`（`#ffffff`）、`FontSize`（默认 0，最大 5000）、`Spacing`。
- `SpeechConfig`：`Volume` `[0, 10.0]`（默认 1）、`Voice`（多音色英文逗号分隔，随机取一）、`Style`（`Gentle`/`Serious`/`Entertainment`）、`SpeechRate` `-500~500`（映射 0.5–2.0 倍速）。同时指定 `Voice` 与 `Style` 时 **`Voice` 优先**。
- `BackgroundMusicConfig`：`Volume` `[0, 10.0]`；`Style` 取 `bgm-beauty`、`bgm-chinese-style`、`bgm-cuisine`、`bgm-dynamic`、`bgm-quirky`、`bgm-relaxing`、`bgm-romantic`、`bgm-upbeat`。**若 InputConfig 已指定背景音乐，该 Style 不生效**。
- `MediaConfig.Volume`：素材原声音量，0 为静音。
- `ExtendParam`：字符串形式的扩展参数，会与上述三个 Config 合并。

### GetSmartClipTask

入参 `WorkspaceId` + `TaskId`。返回 `Data.Status` 与 `Data.SubJobs[]`，每个子任务含 `SubJobId`、`Status`、`ErrorMessage`、`FileKey` 及 `FileAttr`（`FileName`、`FileLength`、`Duration`、`Width`、`Height`、`TmpUrl`）。

> **注意**：`FileAttr.TmpUrl` 为临时访问地址，**1 小时过期**，需要长期保存请自行转存。另外 `FileLength` 在参数表中标为 string，示例中却是数字，解析时建议做兼容。

## 内容审核

三个接口配合使用：

1. [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md)：可传 `ArticleId`（已有文章）或直接传 `Content` / `HtmlContent` / `Title`，返回 `Data.TaskId`。该文档同时说明全妙产品支持 iframe 嵌入定制。
2. [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md)：`ContentAuditTaskId` 与 `ArticleId` **二选一**。返回 `Data` 含 `Content`、`HtmlContent`、`Title`、`AuditTime`，以及 `Response.Header` / `Response.Payload.Output.Text`（JSON 数组结构的审核结论）与 Token 用量。
3. [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md)：同样按任务 ID 或文章 ID 二选一，`Data` 为 boolean 表示是否取消成功。

> **注意**：`QueryAuditTask` 同时返回数字型 `TaskStatus`（0 待执行 / 1 执行中 / 2 成功 / 3 暂停 / 4 失败 / 6 取消，**无 5**）与字符串型 `Status`（`PENDING`/`RUNNING`/`SUCCESSED`/`SUSPENDED`/`FAILED`/`CANCELLED`）。两者语义重复，建议以字符串 `Status` 为准并做兜底映射。

## 文档排版与 PPT

- **FetchParseDocumentLayoutTask**：入参 `WorkspaceId` + `TaskId`（均必填）。返回 `Data.TaskStats` 与 `Data.LayoutResult.Elements[]`，每个元素含 `Index`、`Type`、`Content`、`FormatContent`（标题去掉序号后的纯文本）。`Type` 枚举：`HEADING`、`H1`–`H6`、`PARAGRAPH`、`SIGNATURE`、`FOOTNOTE`、`TABLE`、`CODE_BLOCK`、`ATTACHMENT`、`BLOCKQUOTE`。适合把公文/报告还原为结构化大纲。
- **GetPptInfo**：入参 `WorkspaceId`、`ExternalUserId`、`TaskId`（文档中均标为非必填）。返回 `Data` 含 `Query`（原始输入）、`PptProcessId`、`PptArtifactId`、`PptArtifactCover`（封面图）、`ExportTaskId` 与 `ExportFileLink[]`（`.pptx` 下载链接）。

> **注意**：`GetPptInfo` 与 `FetchParseDocumentLayoutTask` 的「请求语法」在原文中为空（`POST  HTTP/1.1`），未给出 URI 路径；`GetSmartClipTask`、`SubmitSmartClipTask`、审核三接口等也未列出请求语法。实际路径请以 OpenAPI Explorer 或官方 SDK 生成的代码为准，不要按 `RunVideoScriptGenerate` 的 `/miaobi/xxx` 规律自行推断。

## 选题视角生成

[GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) 用于基于文章片段生成可选的写作视角：

- `AgentKey`（string，必填）：形如 `c160c841c8e54295bf2f441432785944_p_efm`。
- `ReferenceData.MiniDoc[]`（string 数组，可选）：传入的文章片段。
- 返回 `Data[].Point` 为生成的视角文本。

> **注意**：本接口使用 `AgentKey` 而非其余接口的 `WorkspaceId`，两者获取路径不同，不能互相替代。此外其 RAM 访问级别标为 `list`，而 `GetSmartClipTask`、`GetPptInfo` 等查询类接口却标为 `create`，配置 RAM 策略时按文档给出的 Action 名称授权即可，不要依据访问级别推断读写语义。

## 存储配置与数据集权限

### SaveOrUpdateOssConfig

参数：`WorkspaceId`（必填）、`BucketName`、`EndPoint`（如 `oss-cn-shanghai.aliyuncs.com`）。返回 `Data` 含 `BucketName`、`Endpoint`、`Enable`（`"1"` 可用 / `"0"` 不可用，字符串类型）。

> **注意**：请求参数名为 `EndPoint`（大写 P），返回字段名为 `Endpoint`（小写 p），序列化时勿混用。

### 数据集权限三件套

- **CreateDataPermissions**：`WorkspaceId`、`DataType`（当前仅 `dataset`）、`DataId`（如 `SystemSearch.QuarkCommonNews`）、`PermissionUserInfos[]`。用户标识 `PermissionUserId` 规则：RAM 子账号填账号 **aliuid**；角色用户填 `AssumedRoleUser${roleId}`。
- **ListDataPermissions**：按 `DataType` / `DataId` 过滤，`PageNumber`（默认 1）+ `PageSize` 分页，返回 `Data[]`（`Id`、`UserId`、`Username`、`DataType`、`DataId`、`Permission`、`CreateUser`、`CreateTime`）与 `TotalCount`。`Permission` 默认只读 `read`。
- **DeleteDataPermissions**：`WorkspaceId` + `Ids[]`（integer 主键数组），主键来自 List 返回的 `Id`。

典型流程：List 查出 `Id` → Delete 批量回收；或 Create 批量授权 → List 校验。

## 限制与注意事项汇总

1. `RunVideoScriptGenerate` 单次最多生成 3 篇脚本，超限报 `ScriptNumberExceed`；多篇结果需按 `SessionId` 分流处理。
2. `SubmitSmartClipTask` 的 `OutputConfig.FileName` 必须含 `{index}` 占位符；素材 ID 的 `Type` 与实际 `Id` 形式必须匹配（`fileKey` 对应 `oss://...`）。
3. 智能剪辑产物 `TmpUrl` 有效期 1 小时。
4. 坐标类参数（标题、字幕、贴纸）注意百分比与像素两种量纲的分界：`[0, 0.9999]` 为占比，`>=2` 整数为像素。
5. 任务状态枚举跨接口不统一：`GetSmartClipTask` 使用 `CANCELED`（单 L），`FetchParseDocumentLayoutTask` 与 `QueryAuditTask.Status` 使用 `CANCELLED`（双 L），做统一状态机时需兼容。
6. `SaveOrUpdateOssConfig`、`FetchParseDocumentLayoutTask` 及三个 DataPermissions 接口「暂无授权信息透出」，无法通过 RAM 做细粒度 Action 授权，需依赖业务空间层面的权限控制。
7. `SubmitSmartClipTask` 原文的返回参数表在 `Data.TaskId` 处截断，其余返回字段（`Code`/`Success`/`RequestId` 等）参照同族 `PlainResult` 结构，接入前建议以 OpenAPI Explorer 实测为准。
8. 所有异步任务需自行实现轮询与超时控制，文档未给出轮询间隔与任务保留时长。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)


