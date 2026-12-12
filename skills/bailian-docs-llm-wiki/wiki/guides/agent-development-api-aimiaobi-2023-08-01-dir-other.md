# agent development api aimiaobi 2023 08 01 dir other

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本 OpenAPI 中「其他」目录下的 13 个接口，覆盖智能视频剪辑、内容审核、数据集权限管理、OSS 存储配置以及选题/PPT/文档排版等辅助能力。这些接口不属于妙笔的主写作链路，通常作为智能体应用的外围能力被调用，统一以 `WorkspaceId`（业务空间 ID）作为租户隔离标识。

## 接口总览

完整清单见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md)。

| 分组 | 接口 | 用途 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 视频 | RunVideoScriptGenerate | AI 生成视频剪辑脚本（流式） | `aimiaobi:RunVideoScriptGenerate` / create |
| 视频 | SubmitSmartClipTask | 提交智能一键成片任务 | `aimiaobi:SubmitSmartClipTask` / create |
| 视频 | GetSmartClipTask | 查询一键成片任务结果 | `aimiaobi:GetSmartClipTask` / create |
| 审核 | SubmitAuditTask | 提交内容审核任务 | `aimiaobi:SubmitAuditTask` / create |
| 审核 | QueryAuditTask | 查询审核结果 | `aimiaobi:QueryAuditTask` / get |
| 审核 | CancelAuditTask | 取消审核任务 | `aimiaobi:CancelAuditTask` / update |
| 权限 | CreateDataPermissions / DeleteDataPermissions / ListDataPermissions | 数据集权限批量增删与分页查询 | 文档未透出授权信息 |
| 配置 | SaveOrUpdateOssConfig | 保存/更新云存储（OSS）配置 | 文档未透出授权信息 |
| 辅助 | GenerateViewPoint | 生成选题视角 | `aimiaobi:GenerateViewPoint` / list |
| 辅助 | GetPptInfo | 查询 PPT 任务信息与导出链接 | `aimiaobi:GetPptInfo` / create |
| 辅助 | FetchParseDocumentLayoutTask | 获取文档排版任务结构化结果 | 文档未透出授权信息 |

> **注意**：部分接口的 RAM 访问级别标注与语义不符（如 `GetSmartClipTask`、`GetPptInfo` 标为 `create`，`GenerateViewPoint` 标为 `list`）。配置 RAM 策略时以 Action 名称为准，不要依赖访问级别推断读写属性。

## 一、智能视频剪辑

### 1. 生成剪辑脚本

[RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) 采用 `POST /miaobi/runVideoScriptGenerate`，以流式（SSE）方式返回脚本正文。

关键请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| Prompt | string | 是 | 脚本提示词，如「写一篇关于黄山旅游的脚本」 |
| UseSearch | boolean | 否 | 是否先做意图理解再联网检索参考素材 |
| ScriptLength | string | 否 | 字数区间：`20~75`（10~15s）、`75~150`（15~30s）、`150~300`（≈30~60s）、`>=300`（≥60s） |
| Language | string | 否 | `zh-CN`（默认）/ `en-US` |
| ScriptNumber | integer | 否 | 生成篇数，默认 1，**最多 3 篇**；多篇并行流式返回，客户端按 `SessionId` 区分 |

响应分为 `Header`（`Event`、`SessionId`、`TaskId`、`TraceId`、`ErrorCode`/`ErrorMessage`、`StatusCode`）与 `Payload`（`Output.Text` 文本、`Usage` 的 Input/Output/TotalTokens）。仅当 `Content-Type` 为 JSON 时才返回外层的 `RequestId`、`HttpStatusCode`、`Code`、`Message`、`Success`。

已知错误码：`403 / NoPermission`（提示检查 `WorkspaceId` 取值）、`ScriptNumberExceed`（脚本篇数超限）。

### 2. 提交一键成片任务

[SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) 的请求体由四块配置组成：

- **InputConfig（必填）**
  - `VideoIds[]`：素材列表，每项含 `Type` + `Id`。`Type` 取值 `materialId`（妙笔素材库 ID）、`fileKey`（妙笔 FileKey，如 `oss://default/bucket-name/filepath/video.mp4`）、`url`（公网可访问 URL）。
  - `Titles[]`：标题文本列表。
  - `BackgroundMusics[]`、`Stickers[]`：同样使用 `Type`/`Id` 结构；贴纸额外需要 `X`、`Y`、`Width`、`Height`（示例为 0~1 的相对比例）。
  - `SpeechTexts[]`：口播脚本文本，可直接接入上一步生成的脚本。
- **OutputConfig**：`FileName`（**必须包含 `{index}` 占位符**，如 `test_{index}.mp4`）、`Width`/`Height`、`Count`、`MaxDuration`（秒）、`SaveToGeneratedContent`（是否存入内容管理）。
- **EditingConfig**
  - `TitleConfig`：`X`/`Y`、`TimelineIn`/`TimelineOut`、`Alignment`（九宫格，如 `TopLeft`、`CenterCenter`、`BottomRight`）。
  - `MediaConfig.Volume`：素材原声音量，0 为静音。
  - `SpeechConfig`：`Volume` ∈ [0, 10.0]（默认 1）、`Voice`（多个音色英文逗号分隔，随机选一个）、`Style`（`Gentle`/`Serious`/`Entertainment`）、`SpeechRate` ∈ [-500, 500]。
  - `AsrConfig`：字幕位置、`Font`（默认 `SimSun`）、`FontColor`（`#ffffff`）、`FontSize`（默认 0，最大 5000）、`Spacing`、`Alignment`。
  - `BackgroundMusicConfig`：`Volume` ∈ [0, 10.0]、`Style`（`bgm-beauty`/`bgm-chinese-style`/`bgm-cuisine`/`bgm-dynamic`/`bgm-quirky`/`bgm-relaxing`/`bgm-romantic`/`bgm-upbeat`）。
- **ExtendParam**：字符串形式的扩展参数，会与 `inputConfig`、`outputConfig`、`editingConfig` 合并。

坐标与字号规则：`X`/`Y` 取值在 `[0, 0.9999]` 时表示相对输出视频宽/高的占比，取值 `>=2` 的整数时表示绝对像素，默认 0，并按素材与成片尺寸缩放。

语速换算：小于 1 倍速用系数 0.002，大于 1 倍速用 0.001。例如 0.8 倍速 ≈ `(1-1/0.8)/0.002 = -125`，1.2 倍速 ≈ `(1-1/1.2)/0.001 = 166`。

> **注意**：`SpeechConfig` 中同时指定 `Voice` 与 `Style` 时以 `Voice` 优先；`BackgroundMusicConfig.Style` 在 `InputConfig.BackgroundMusics` 已显式指定音乐时不生效。

> **注意**：原始文档中 SubmitSmartClipTask 的「返回参数」章节被截断，仅可见 `Code`、`Data.TaskId`。实际返回结构请以 OpenAPI Explorer 或最新官方文档为准。

### 3. 轮询任务结果

[GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) 入参为 `WorkspaceId` + `TaskId`，返回：

- `Data.Status`：`PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `CANCELED`，失败时看 `ErrorMessage`。
- `Data.SubJobs[]`：每个子任务含 `SubJobId`、`Status`、`ErrorMessage`、`FileKey`，以及 `FileAttr`（`FileName`、`FileLength`、`TmpUrl`、`Duration`、`Height`、`Width`）。

`FileAttr.TmpUrl` 为临时下载地址，**1 小时后过期**，需要长期保存请及时转存到自有 OSS。

> **注意**：GetSmartClipTask 的 `TaskId` 在参数表中标为「必填」，但描述文字沿用了「默认无需填写，系统将自动生成，相同 TaskId 表示同一组对话」的模板说明，二者矛盾。查询场景下应传入 SubmitSmartClipTask 返回的 `TaskId`。

## 二、内容审核

三个接口构成「提交 → 轮询 → 取消」的异步闭环：

1. [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md)：可传 `ArticleId`（已存在的文章）或 `Content` / `HtmlContent` + `Title`（直接送审文本），返回 `Data.TaskId`。该文档同时说明全妙产品支持 iframe 嵌入定制。
2. [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md)：`ContentAuditTaskId` 与 `ArticleId` **二选一**，`WorkspaceId` 可选。返回 `Data` 包含 `Content`、`HtmlContent`、`Title`、`AuditTime`，以及 `Response.Header`（`Event`、`ErrorCode`、`SessionId`、`TaskId`）与 `Response.Payload.Output.Text`（**JSON 数组结构的审核结论**）和 `Usage` token 统计。
3. [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md)：同样按 `ContentAuditTaskId` 或 `ArticleId` 定位任务，`Data` 为 boolean 表示是否取消成功。

> **注意**：QueryAuditTask 同时返回整型 `TaskStatus`（0 待执行、1 执行中、2 成功、3 暂停、4 失败、6 取消）与字符串 `Status`（`PENDING`/`RUNNING`/`SUCCESSED`/`SUSPENDED`/`FAILED`/`CANCELLED`），两套枚举语义重复且拼写不一致（剪辑接口用 `CANCELED`，审核/排版接口用 `CANCELLED`）。建议以字符串 `Status` 为准做状态机判断，并对两种拼写做兼容。

## 三、数据集权限管理

用于控制 RAM 子账号 / 角色对系统数据集（如联网检索源）的访问。

- **CreateDataPermissions**：`WorkspaceId`、`DataType`（当前仅 `dataset`）、`DataId`（如 `SystemSearch.QuarkCommonNews`）、`PermissionUserInfos[]`。用户标识规则：RAM 子账号填账号 aliuid；角色用户填 `AssumedRoleUser${roleId}`。`PermissionUsername` 可选。
- **DeleteDataPermissions**：`WorkspaceId` + `Ids[]`（integer 类型的权限主键 ID，来自 List 接口）。
- **ListDataPermissions**：`WorkspaceId` 必填，`DataType`、`DataId`、`PageSize`、`PageNumber`（默认 1）可选；返回 `Data[]`（`Id`、`UserId`、`Username`、`DataType`、`DataId`、`Permission`、`CreateUser`、`CreateTime`）与 `TotalCount`、`PageNumber`、`PageSize`。`Permission` 目前默认只读 `read`。

典型流程：List 查出 `Id` → Delete 批量回收；Create 时不需要 `Id`，由服务端生成。

## 四、OSS 存储配置

[SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) 用于配置业务空间的云存储参数：请求侧 `WorkspaceId`（必填）、`BucketName`、`EndPoint`（如 `oss-cn-shanghai.aliyuncs.com`）；返回 `Data.BucketName`、`Data.Endpoint`、`Data.Enable`（`1` 可用 / `0` 不可用）。

> **注意**：请求参数名为 `EndPoint`（大写 P），返回字段名为 `Endpoint`（小写 p），序列化时不要复用同一个字段名。该配置直接影响一键成片中 `fileKey` 形式素材（`oss://default/bucket-name/...`）的解析，建议在使用剪辑能力前先完成配置。

## 五、其他辅助接口

- **GenerateViewPoint**：生成选题视角。入参为 `AgentKey`（必填）与可选的 `ReferenceData.MiniDoc[]`（文章片段数组），返回 `Data[].Point`。
  > **注意**：该接口使用旧版鉴权标识 `AgentKey`，而非本目录其余接口统一使用的 `WorkspaceId`，接入时需单独获取 AgentKey，不要混用。
- **GetPptInfo**：按 `TaskId` 查询 PPT 任务，`WorkspaceId`、`ExternalUserId` 均为可选。返回 `Query`（原始输入）、`PptProcessId`、`PptArtifactId`、`PptArtifactCover`、`ExportTaskId` 与 `ExportFileLink[]`（`.pptx` 下载链接）。
- **FetchParseDocumentLayoutTask**：入参 `WorkspaceId` + `TaskId`，返回 `Data.TaskStats` 与 `Data.LayoutResult.Elements[]`。每个元素含 `Index`、`Type`、`Content`、`FormatContent`（标题去掉数字标号后的纯文本）。`Type` 支持 `HEADING`、`H1`~`H6`、`PARAGRAPH`、`SIGNATURE`、`FOOTNOTE`、`TABLE`、`CODE_BLOCK`、`ATTACHMENT`、`BLOCKQUOTE`。
  > **注意**：该接口 `TaskId` 的描述写作「待排版内容」，与字段名及示例值（任务 ID）不符；另外其状态字段名为 `TaskStats`（非 `TaskStatus`），解析时需注意。

## 使用方式与通用约定

1. **调试**：所有接口均可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ApiName>`）直接运行，免手工签名，并可自动生成 SDK 示例代码。
2. **公共响应结构**：绝大多数接口返回 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode` + `Data`。判断成功应以 `Success` 为准——文档示例中普遍存在 `Success: true` 却搭配 `Code: "NoData"` / `"DataNotExists"`、`HttpStatusCode: 400` 的占位示例值，这些是文档示例噪声，不代表真实语义。
3. **异步任务模式**：剪辑与审核均为「Submit 拿 TaskId → 轮询 Get/Query → 必要时 Cancel」；流式接口（RunVideoScriptGenerate）则按 `Header.Event`（如 `result-generated`）与 `SessionId` 处理增量输出。
4. **权限**：需要为 RAM 用户/角色授予对应 `aimiaobi:*` Action；本目录接口均为「全部资源」级授权，不支持资源级细分，也无条件关键字与关联操作。
5. **错误码**：统一查阅[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)；接口变更以官方「变更历史」为准。

## 限制与注意事项汇总

- `ScriptNumber` 最多 3 篇，超出返回 `ScriptNumberExceed`。
- 输出文件名必须包含 `{index}`，否则多视频输出无法区分。
- 成片临时 URL 有效期 1 小时。
- 音量取值范围 [0, 10.0]；语速 [-500, 500]；字幕字号最大 5000。
- 数据权限当前仅支持 `dataset` 类型，权限值仅 `read`。
- 素材 `Type` 为 `url` 时必须是公网可访问地址；`fileKey` 依赖 OSS 配置正确且 `Enable=1`。
- 部分接口（SaveOrUpdateOssConfig、三个 DataPermissions 接口、FetchParseDocumentLayoutTask）文档未透出 RAM 授权信息，最小权限策略需通过实测或工单确认。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)


