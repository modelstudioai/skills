# agent development api aimiaobi 2023 08 01 dir other

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 API 中「其他」目录下的 13 个接口，覆盖视频脚本生成与智能一键成片、内容审核、文档排版解析、PPT 任务查询、选题视角生成，以及 OSS 存储配置和数据集权限管理。这些接口多为异步任务型（提交 → 轮询结果），统一以 `WorkspaceId` 标识百炼业务空间，可通过 OpenAPI Explorer 在线调试并生成 SDK 示例。完整清单见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md)。

## 接口总览

| 分组 | 接口 | 用途 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 视频生产 | RunVideoScriptGenerate | AI 生成视频剪辑脚本（流式） | `aimiaobi:RunVideoScriptGenerate` / create |
| 视频生产 | SubmitSmartClipTask | 提交智能一键成片任务 | `aimiaobi:SubmitSmartClipTask` / create |
| 视频生产 | GetSmartClipTask | 查询成片任务及子任务结果 | `aimiaobi:GetSmartClipTask` / create |
| 内容审核 | SubmitAuditTask | 提交审核任务 | `aimiaobi:SubmitAuditTask` / create |
| 内容审核 | QueryAuditTask | 查询审核结果 | `aimiaobi:QueryAuditTask` / get |
| 内容审核 | CancelAuditTask | 取消审核任务 | `aimiaobi:CancelAuditTask` / update |
| 文档处理 | FetchParseDocumentLayoutTask | 获取文档排版解析结果 | 未透出 |
| 文档处理 | GetPptInfo | 查询 PPT 任务信息与导出链接 | `aimiaobi:GetPptInfo` / create |
| 内容辅助 | GenerateViewPoint | 基于文章片段生成选题视角 | `aimiaobi:GenerateViewPoint` / list |
| 配置 | SaveOrUpdateOssConfig | 保存/更新 OSS 云存储配置 | 未透出 |
| 权限 | CreateDataPermissions | 批量添加数据集权限 | 未透出 |
| 权限 | ListDataPermissions | 分页列出数据集权限 | 未透出 |
| 权限 | DeleteDataPermissions | 按 ID 批量删除权限 | 未透出 |

所有已透出的授权项资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：`GetSmartClipTask`、`GetPptInfo` 属于查询类接口，但原文标注的访问级别为 `create`；`GenerateViewPoint` 为生成类接口却标注 `list`。编写 RAM 策略时请以 Action 名称为准，不要依赖访问级别推断读写语义。

## 通用约定

- **业务空间标识**：绝大多数接口必填 `WorkspaceId`（形如 `llm-xxx`）。例外是 `GenerateViewPoint`，它使用 `AgentKey`（形如 `c160c841..._p_efm`），两者不可混用。
- **响应结构**：普通接口返回 `RequestId` / `Success` / `Code` / `Message` / `HttpStatusCode` + `Data`；流式接口（RunVideoScriptGenerate、审核结果的 `Response` 字段）采用 `Header`（Event、SessionId、TaskId、TraceId、ErrorCode）+ `Payload`（Output.Text、Usage）结构。
- **Token 用量**：生成类接口在 `Usage` 中返回 `InputTokens` / `OutputTokens` / `TotalTokens`，可用于成本核算。
- **错误码**：统一查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。常见如 `NoPermission`（403，检查 WorkspaceId）、`DataNotExists`、`NoData`。

> **注意**：多篇原文的「正常返回示例」中同时出现 `Success: true` 与 `Code: "DataNotExists"` / `HttpStatusCode: 400`，这是文档示例值填充问题，并非真实成功响应。判断调用结果请以 `Success` 和 HTTP 状态码为准。

## 视频脚本与智能成片

### RunVideoScriptGenerate

请求语法：`POST /miaobi/runVideoScriptGenerate`。关键参数见 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md)：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | 是 | 业务空间 ID |
| `Prompt` | 是 | 脚本提示词，如「写一篇关于黄山旅游的脚本」 |
| `UseSearch` | 否 | 是否意图理解后联网检索参考素材 |
| `ScriptLength` | 否 | 字数区间字符串：`20~75`（10–15s）、`75~150`（15–30s）、`150~300`（约 30–60s）、`>=300`（≥60s） |
| `Language` | 否 | `zh-CN`（默认）/ `en-US` |
| `ScriptNumber` | 否 | 生成篇数，默认 1，最多 3；多篇并行流式返回，客户端按 `SessionId` 区分 |

超过 3 篇会返回 `ScriptNumberExceed`（StatusCode 400）。生成的脚本文本可直接作为 `SubmitSmartClipTask` 的 `SpeechTexts` 输入，形成「脚本 → 成片」链路。

### SubmitSmartClipTask

参数分为四块，详见 [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md)：

- **InputConfig（必填）**：`VideoIds` 为素材列表，每项含 `Type` + `Id`。`Type` 三种取值：`materialId`（妙笔素材库引用 ID）、`fileKey`（妙笔 FileKey，如 `oss://default/bucket-name/filepath/video.mp4`）、`url`（可公开访问 URL）。可选 `Titles`、`BackgroundMusics`、`Stickers`（需给出 X/Y/Width/Height 及贴纸 ID）、`SpeechTexts`（口播文本）。
- **OutputConfig**：`FileName` **必须包含 `{index}` 占位符**（如 `test_{index}.mp4`）；`Width`/`Height`（如 1920×1080）、`Count`、`MaxDuration`（秒）、`SaveToGeneratedContent`。
- **EditingConfig**：
  - `TitleConfig` / `AsrConfig`：坐标支持百分比（`[0, 0.9999]`）或像素（≥2 的整数），并按素材与成片尺寸缩放；`Alignment` 取九宫格枚举（`TopLeft` … `BottomRight`）；字幕另支持 `Font`（默认 SimSun）、`FontColor`（`#ffffff`）、`FontSize`（最大 5000）、`Spacing`。
  - `SpeechConfig`：`Volume` `[0, 10.0]`（默认 1）、`Voice`（多个英文逗号分隔时随机选一个）、`Style`（Gentle/Serious/Entertainment）、`SpeechRate` `-500~500`，对应 0.5×–2.0× 倍速。
  - `MediaConfig.Volume`：原视频音量，0 为静音。
  - `BackgroundMusicConfig`：`Volume` `[0, 10.0]`；`Style` 可选 `bgm-beauty`、`bgm-chinese-style`、`bgm-cuisine`、`bgm-dynamic`、`bgm-quirky`、`bgm-relaxing`、`bgm-romantic`、`bgm-upbeat`。
- **ExtendParam**：字符串形式的扩展参数，会与上述三个 Config 合并。

优先级规则：同时指定 `Voice` 与 `Style` 时取 `Voice`；`InputConfig` 已配置背景音乐时 `BackgroundMusicConfig.Style` 不生效。

返回 `Data.TaskId`，用于后续查询。

### GetSmartClipTask

传入 `WorkspaceId` + `TaskId`，返回主任务 `Status` 与 `SubJobs` 列表。每个子任务含 `SubJobId`、`Status`、`ErrorMessage`、`FileKey` 及 `FileAttr`（FileName、FileLength、Duration、Width、Height、`TmpUrl`）。**`TmpUrl` 仅 1 小时有效**，需及时下载或转存。任务状态枚举：`PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `CANCELED`。字段细节见 [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md)。

> **注意**：状态枚举拼写在不同文档中不一致——成片任务用 `CANCELED`（单 L），而 [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) 与 QueryAuditTask 用 `CANCELLED`（双 L）且额外有 `SUSPENDED`。成功态统一为 `SUCCESSED`（非 `SUCCESS`）。建议做兼容匹配，勿硬编码单一拼写。

> **注意**：GetSmartClipTask 的 `TaskId` 描述写着「默认无需填写，系统将自动生成」，与其「必填」标记矛盾，疑为从提交类接口复制的文案。查询场景必须传入 SubmitSmartClipTask 返回的 TaskId。

## 内容审核

三个接口构成完整生命周期，均以 `ContentAuditTaskId` 或 `ArticleId` **二选一**定位任务（`WorkspaceId` 可选）：

1. **SubmitAuditTask**：可传 `ArticleId`，或直接传 `Content` / `HtmlContent` / `Title`。返回 `Data.TaskId`。该接口原文另说明全妙产品支持 iframe 嵌入对接。
2. **QueryAuditTask**：返回 `Data` 中的 `TaskStatus`（整型）、`Status`（字符串）、`Content`、`HtmlContent`、`Title`、`AuditTime`，以及 `Response`（Header + Payload.Output.Text，Text 为 JSON 数组结构的审核结论）与 Token 用量。参见 [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md)。
3. **CancelAuditTask**：返回 `Data`（boolean）表示是否取消成功，见 [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md)。

> **注意**：QueryAuditTask 同时返回整型 `TaskStatus`（0 待执行 / 1 执行中 / 2 成功 / 3 暂停 / 4 失败 / 6 取消，无 5）与字符串 `Status`，二者语义重叠。建议以字符串 `Status` 为主判据，整型值仅作兼容参考。

## 文档排版与 PPT

- **FetchParseDocumentLayoutTask**：必填 `WorkspaceId` + `TaskId`，返回 `Data.TaskStats` 与 `LayoutResult.Elements`。每个元素含 `Index`、`Type`、`Content`、`FormatContent`（标题去除数字标号后的纯文本）。`Type` 支持 `HEADING`、`H1`–`H6`、`PARAGRAPH`、`SIGNATURE`、`FOOTNOTE`、`TABLE`、`CODE_BLOCK`、`ATTACHMENT`、`BLOCKQUOTE`，适合把长文还原为结构化大纲后二次加工。
- **GetPptInfo**：按 `TaskId`（可选 `WorkspaceId`、`ExternalUserId`）查询，返回 `Query`（原始输入）、`PptProcessId`、`PptArtifactId`、`PptArtifactCover`、`ExportTaskId` 与 `ExportFileLink`（pptx 下载链接数组）。

> **注意**：这两篇原文的请求语法均写作 `POST  HTTP/1.1`（路径缺失），且 GetPptInfo 的全部请求参数标为「否」。实际调用请通过 OpenAPI Explorer 或 SDK 确认路径与必填项，不要照抄文档中的空路径。

## 选题视角生成

GenerateViewPoint 使用 `AgentKey`（必填）而非 WorkspaceId，可选 `ReferenceData.MiniDoc`（文章片段字符串数组），返回 `Data[].Point` 视角列表。适用于写作前的选题发散，可与后续写作/审核接口串联。参数见 [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md)。

## OSS 配置与数据集权限

**SaveOrUpdateOssConfig**：必填 `WorkspaceId`，可选 `BucketName`、`EndPoint`（如 `oss-cn-shanghai.aliyuncs.com`）。返回 `Data.Enable`（`"1"` 可用 / `"0"` 不可用）。使用 `fileKey` 类型素材前应先完成 OSS 配置。

> **注意**：该接口请求参数名为 `EndPoint`（大写 P），返回字段为 `Endpoint`（小写 p），序列化时容易踩坑。

**数据集权限三件套**（`DataType` 目前仅支持 `dataset`，`DataId` 如 `SystemSearch.QuarkCommonNews`）：

- `CreateDataPermissions`：必填 `WorkspaceId`、`DataType`、`DataId`、`PermissionUserInfos`。用户标识规则：RAM 子账号填账号 aliuid；角色用户填 `AssumedRoleUser${roleId}`。
- `ListDataPermissions`：支持 `DataType` / `DataId` 过滤与 `PageNumber`（默认 1）/ `PageSize` 分页，返回 `Id`、`UserId`、`Username`、`Permission`（默认只读 `read`）、`CreateUser`、`CreateTime` 及 `TotalCount`。
- `DeleteDataPermissions`：必填 `WorkspaceId` 与 `Ids`（整型权限主键数组，取自 List 返回的 `Id`）。

典型流程：List 拿到 `Id` → Delete 批量回收；新增授权走 Create。

## 使用限制与实践建议

1. **异步轮询**：成片、审核、排版均为异步任务，提交后保存 `TaskId` 并轮询状态，避免高频请求；终态为 `SUCCESSED` / `FAILED` / `CANCELED(CANCELLED)`。
2. **临时链接时效**：成片 `TmpUrl` 1 小时过期；PPT `ExportFileLink` 亦为导出链接，建议落库前先转存至自有 OSS。
3. **素材可达性**：`url` 类型必须公网可访问；`fileKey` 需符合 `oss://default/bucket-name/path` 格式并与 OSS 配置匹配。
4. **输出文件名**：`OutputConfig.FileName` 缺少 `{index}` 会导致多视频输出命名冲突或报错（子任务 `ErrorMessage` 可能为「文件名错误」）。
5. **流式解析**：脚本生成多篇时按 `SessionId` 分流拼接 `Output.Text`，并留意 `Header.Event`（如 `result-generated`）与 `ErrorCode`。
6. **权限最小化**：RAM 策略按 Action 精确授权；未透出授权信息的接口（OSS 配置、权限管理、排版查询）建议先以主账号验证再收敛策略。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)


