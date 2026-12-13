# agent development api aimiaobi 2023 08 01 dir other

本页汇总 AiMiaoBi（AI 妙笔 / 全妙解决方案）`2023-08-01` 版本 OpenAPI 中「其他」目录下的 13 个接口，覆盖视频脚本生成与一键成片、内容审核、数据集权限管理、OSS 存储配置、文档排版与 PPT 任务查询等能力。这些接口不属于主写作链路，多为异步任务型或配置型接口，需配合 `WorkspaceId`（业务空间 ID）与 RAM 授权调用。完整目录见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md)。

## 接口清单

| 分组 | 接口 | 用途 | 调用模式 |
| --- | --- | --- | --- |
| 视频生产 | `RunVideoScriptGenerate` | AI 生成视频剪辑脚本 | 流式（SSE）/ JSON |
| 视频生产 | `SubmitSmartClipTask` | 提交智能一键成片任务 | 异步，返回 `TaskId` |
| 视频生产 | `GetSmartClipTask` | 查询成片任务及子任务结果 | 轮询 |
| 内容审核 | `SubmitAuditTask` | 提交审核任务 | 异步，返回 `TaskId` |
| 内容审核 | `QueryAuditTask` | 查询审核结果 | 轮询 |
| 内容审核 | `CancelAuditTask` | 取消审核任务 | 同步，返回 boolean |
| 权限管理 | `CreateDataPermissions` | 批量添加数据集权限 | 同步 |
| 权限管理 | `DeleteDataPermissions` | 批量删除数据集权限 | 同步 |
| 权限管理 | `ListDataPermissions` | 分页列出数据集权限 | 同步 |
| 配置 | `SaveOrUpdateOssConfig` | 保存/更新 OSS 存储配置 | 同步 |
| 文档处理 | `FetchParseDocumentLayoutTask` | 获取文档排版（结构化解析）结果 | 轮询 |
| 文档处理 | `GetPptInfo` | 查询 PPT 任务信息与导出链接 | 同步 |
| 写作辅助 | `GenerateViewPoint` | 生成选题视角 | 同步 |

## 关键参数与通用约定

### 身份标识：WorkspaceId 与 AgentKey

绝大多数接口以 `WorkspaceId`（形如 `llm-xxxx`）作为业务空间标识，且为必填。

> **注意**：[GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) 使用的是 `AgentKey`（形如 `c160c841..._p_efm`）而非 `WorkspaceId`，属于早期参数风格；同目录其他接口已统一为 `WorkspaceId`。集成时不要混用两者。

### 素材引用类型

`SubmitSmartClipTask` 中的视频、背景音乐、贴纸均通过 `{Type, Id}` 对象引用，`Type` 三种取值：

- `materialId`：妙笔素材库引用 ID
- `fileKey`：妙笔 FileKey，如 `oss://default/bucket-name/filepath/video.mp4`
- `url`：可公开访问的 URL

### 返回结构

存在两类响应外壳：

1. **PlainResult 型**（多数接口）：`RequestId` / `Success` / `Code` / `Message` / `HttpStatusCode` / `Data`。
2. **流式 Header + Payload 型**（`RunVideoScriptGenerate`，以及 `QueryAuditTask` 的 `Data.Response`）：`Header` 含 `Event`、`SessionId`、`TaskId`、`TraceId`、`ErrorCode`；`Payload` 含 `Output.Text` 与 `Usage`（`InputTokens` / `OutputTokens` / `TotalTokens`）。仅当 `Content-Type` 为 JSON 时才额外返回 `RequestId`、`Code`、`Success` 等外层字段。

### 任务状态枚举

- 字符串型：`PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `SUSPENDED` / `CANCELED`（或 `CANCELLED`）。
- 数字型（`QueryAuditTask.Data.TaskStatus`）：`0` 待执行、`1` 执行中、`2` 成功、`3` 暂停、`4` 失败、`6` 取消。

> **注意**：取消态拼写在不同文档中不一致——[GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) 写作 `CANCELED`，而 [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) 与 `QueryAuditTask` 写作 `CANCELLED`。成功态统一为 `SUCCESSED`（非 `SUCCEEDED`）。建议客户端对两种拼写与数字/字符串双形态都做兼容。

## 使用方式

### 1. 视频脚本生成 → 一键成片

典型链路：`RunVideoScriptGenerate` 生成口播脚本 → 将文本填入 `SubmitSmartClipTask.InputConfig.SpeechTexts` → 轮询 `GetSmartClipTask` 获取成片。

**RunVideoScriptGenerate**（`POST /miaobi/runVideoScriptGenerate`）关键参数见 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md)：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | 是 | 业务空间 ID |
| `Prompt` | 是 | 脚本提示词 |
| `UseSearch` | 否 | 是否意图理解后联网检索参考素材 |
| `ScriptLength` | 否 | 字数区间字符串：`20~75`（10~15s）、`75~150`（15~30s）、`150~300`（≈30~60s）、`>=300`（≥60s） |
| `Language` | 否 | `zh-CN`（默认）/ `en-US` |
| `ScriptNumber` | 否 | 默认 1，最多 3；多篇时并行流式返回，客户端按 `SessionId` 区分 |

**SubmitSmartClipTask** 三大配置块（详见 [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md)）：

- `InputConfig`（必填）：`VideoIds`（必填）、`Titles`、`BackgroundMusics`、`Stickers`（含 `X/Y/Width/Height` 归一化坐标）、`SpeechTexts`。
- `OutputConfig`：`FileName`（**必须包含 `{index}`**，如 `test_{index}.mp4`）、`Width`/`Height`、`Count`、`MaxDuration`（秒）、`SaveToGeneratedContent`。
- `EditingConfig`：
  - `TitleConfig` / `AsrConfig`：`X`、`Y`、`Alignment`（九宫格，如 `TopLeft`、`CenterCenter`、`BottomRight`）、`TimelineIn`/`TimelineOut`；字幕另支持 `Font`（默认 `SimSun`）、`FontColor`（`#ffffff`）、`FontSize`（默认 0，最大 5000）、`Spacing`。
  - `MediaConfig.Volume`：素材原声音量，`0` 为静音。
  - `SpeechConfig`：`Volume` ∈ [0, 10.0]（默认 1）、`Voice`（多音色英文逗号分隔，随机取一）、`Style`（`Gentle`/`Serious`/`Entertainment`）、`SpeechRate` ∈ [-500, 500]。
  - `BackgroundMusicConfig`：`Volume` ∈ [0, 10.0]、`Style`（`bgm-beauty`、`bgm-chinese-style`、`bgm-cuisine`、`bgm-dynamic`、`bgm-quirky`、`bgm-relaxing`、`bgm-romantic`、`bgm-upbeat`）。
- `ExtendParam`：字符串形式的扩展参数，会与上述三个配置块合并。

坐标规则：取值在 `[0, 0.9999]` 表示相对输出视频宽/高的占比；取值 `>=2` 的整数表示绝对像素；坐标与字号会按素材尺寸与成片尺寸缩放。

`SpeechRate` 换算：小于 1 倍速用系数 0.002，大于 1 倍速用 0.001。例如 0.8 倍速 ≈ `(1-1/0.8)/0.002 = -125`，1.2 倍速 ≈ `(1-1/1.2)/0.001 = 166`。

轮询结果时，`GetSmartClipTask` 返回 `Data.Status` 与 `Data.SubJobs[]`，每个子任务含 `SubJobId`、`Status`、`FileKey` 及 `FileAttr`（`FileName`、`FileLength`、`TmpUrl`、`Duration`、`Width`、`Height`）。

### 2. 内容审核

`SubmitAuditTask` 支持两种输入：传 `ArticleId` 引用已有文章，或直接传 `Content` / `HtmlContent` / `Title`；返回 `Data.TaskId`。随后用 [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) 按 `ContentAuditTaskId` 或 `ArticleId`（二选一）查询，结果在 `Data.Response.Payload.Output.Text`（JSON 数组结构字符串），并附 `Usage` token 用量、`AuditTime`、`HtmlContent`。需要中止时调用 [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md)，`Data` 为 boolean 表示是否取消成功。

### 3. 数据集权限管理

三个接口配套使用（`CreateDataPermissions` / `DeleteDataPermissions` / `ListDataPermissions`）：

- 新增：`DataType=dataset`、`DataId`（如 `SystemSearch.QuarkCommonNews`）、`PermissionUserInfos[]`。`PermissionUserId` 对 RAM 子账号填账号 aliuid，对角色用户填 `AssumedRoleUser${roleId}`。
- 删除：传 `Ids`（integer 数组，即权限记录主键）。
- 查询：可按 `DataType`、`DataId` 过滤，`PageNumber` 默认 1，返回 `TotalCount`、`PageSize` 及记录列表；`Permission` 默认只读 `read`。

主键 `Id` 需先通过 `ListDataPermissions` 获取，再传给 `DeleteDataPermissions`。

### 4. OSS 配置与文档处理

- `SaveOrUpdateOssConfig`：入参 `WorkspaceId`（必填）、`BucketName`、`EndPoint`；返回 `Data.Enable`（`1` 可用 / `0` 不可用）。这是使用 `fileKey` 类素材前的存储前置配置。
- `FetchParseDocumentLayoutTask`：入参 `WorkspaceId` + `TaskId`，返回 `Data.TaskStats` 与 `Data.LayoutResult.Elements[]`，元素含 `Index`、`Type`、`Content`、`FormatContent`（标题去掉序号后的文本）。`Type` 支持 `HEADING`、`H1`~`H6`、`PARAGRAPH`、`SIGNATURE`、`FOOTNOTE`、`TABLE`、`CODE_BLOCK`、`ATTACHMENT`、`BLOCKQUOTE`。
- `GetPptInfo`：按 `TaskId`（可选 `ExternalUserId`）查询，返回 `Query`、`PptProcessId`、`PptArtifactId`、`PptArtifactCover`、`ExportTaskId`、`ExportFileLink[]`（`.pptx` 下载链接）。

## 限制与注意事项

- **脚本篇数上限 3**：`ScriptNumber > 3` 会返回 `ScriptNumberExceed`（「脚本篇数超限」）。
- **临时 URL 有效期 1 小时**：`GetSmartClipTask` 的 `FileAttr.TmpUrl` 过期后需重新查询或改用 `FileKey` 自行签名下载。
- **输出文件名必须含 `{index}`**：多视频输出（`Count > 1`）依赖该占位符区分文件。
- **配置优先级**：同时指定 `SpeechConfig.Voice` 与 `Style` 时以 `Voice` 为准；`InputConfig.BackgroundMusics` 已配置时 `BackgroundMusicConfig.Style` 不生效。
- **权限与错误码**：`RunVideoScriptGenerate` 明确列出 `403 / NoPermission`（提示检查 `WorkspaceId` 赋值）。其余接口需查阅[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **RAM 授权覆盖不全**：`SaveOrUpdateOssConfig`、`CreateDataPermissions`、`DeleteDataPermissions`、`ListDataPermissions`、`FetchParseDocumentLayoutTask` 标注「当前 API 暂无授权信息透出」，无法按 Action 精细授权，需按全部资源 `*` 处理。
- **调试入口**：多数接口可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<Action>`）直接运行并生成 SDK 示例。

> **注意**：部分文档存在字段描述与示例不一致，集成时以实际返回为准：
> - `GetSmartClipTask.TaskId` 标注为必填，但描述沿用了提交类接口的「默认无需填写，系统将自动生成」，查询场景必须传入真实 `TaskId`。
> - `FetchParseDocumentLayoutTask.TaskId` 的描述写作「待排版内容」，实际语义为排版任务 ID。
> - `RunVideoScriptGenerate` 的「正常返回示例」中同时出现 `Success: false`、`HttpStatusCode: 403`、`ErrorCode: ScriptNumberExceed`，且 `Output.Text` 内混入了多个 `sessionId` 的 JSON 片段，该示例不可直接作为解析依据。
> - `GetPptInfo` 与 `FetchParseDocumentLayoutTask` 的「请求语法」仅给出 `POST HTTP/1.1`，未透出路径，请通过 OpenAPI Explorer 或 SDK 获取实际 endpoint。

> **注意**：RAM 授权表的「访问级别」列在各文档中填写为 `create` / `get` / `update` / `list`，与说明文字中的 `Write` / `Read` / `List` 三值体系不一致；且查询类接口 `GetSmartClipTask`、`GetPptInfo` 被标为 `create`。编写权限策略时以 `Action` 名称（`aimiaobi:<接口名>`）为准，不要依赖访问级别列推断读写语义。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)


