# agent development api aimiaobi 2023 08 01 dir other

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 API 中「其他」目录下的接口，涵盖视频脚本生成、智能一键成片、内容审核、文档排版、PPT 查询、选题视角生成以及数据权限与 OSS 配置管理等功能。这些接口均属于百炼平台全妙解决方案产品体系，面向需要通过 API 集成内容生产与管理能力的开发者。完整的接口目录见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md)。

---

## 接口总览

| 功能分类 | 接口名称 | 说明 |
|---------|---------|------|
| **视频制作** | RunVideoScriptGenerate | AI 生成视频剪辑脚本（流式返回） |
| | SubmitSmartClipTask | 提交智能一键成片任务 |
| | GetSmartClipTask | 查询一键成片任务结果 |
| **内容审核** | SubmitAuditTask | 提交审核任务 |
| | QueryAuditTask | 查询审核结果 |
| | CancelAuditTask | 取消审核任务 |
| **文档处理** | FetchParseDocumentLayoutTask | 获取文档排版解析结果 |
| | GetPptInfo | 查询 PPT 任务信息 |
| **内容辅助** | GenerateViewPoint | 根据文章片段生成选题视角 |
| **权限管理** | CreateDataPermissions | 批量添加数据集权限 |
| | DeleteDataPermissions | 批量删除数据集权限 |
| | ListDataPermissions | 分页查询数据集权限列表 |
| **存储配置** | SaveOrUpdateOssConfig | 配置或更新 OSS 云存储参数 |

---

## 通用约定

### 身份标识

大多数接口使用 `WorkspaceId`（百炼业务空间 ID）作为必填参数来定位租户上下文。

> **注意**：[GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) 使用的是 `AgentKey` 而非 `WorkspaceId`，两者获取方式不同，请勿混用。`AgentKey` 的格式示例为 `c160c841c8e54295bf2f441432785944_p_efm`。

### RAM 授权

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权。RAM Action 格式统一为 `aimiaobi:<接口名>`，例如 `aimiaobi:RunVideoScriptGenerate`。部分较新接口（如 CreateDataPermissions、SaveOrUpdateOssConfig 等）暂无授权信息透出，调用时需确保主账号或对应角色已具备全妙产品的访问权限。

### 响应结构

多数接口采用统一的 `PlainResult` 结构：

```json
{
  "RequestId": "...",
  "Success": true,
  "Code": "...",
  "Message": "...",
  "HttpStatusCode": 200,
  "Data": { ... }
}
```

流式接口（如 RunVideoScriptGenerate）额外包含 `Header`（含 Event、SessionId、TaskId）和 `Payload`（含 Output、Usage）结构。当 `Content-Type` 为 JSON 时，会同时返回顶层的 `RequestId`、`HttpStatusCode`、`Code`、`Message`、`Success` 字段。

---

## 视频制作

### RunVideoScriptGenerate — AI 生成视频剪辑脚本

通过提示词生成视频口播脚本，支持联网检索参考素材、多语言、多篇幅并行生成。详细参数见 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md)。

**请求方式：** `POST /miaobi/runVideoScriptGenerate`

**关键参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| Prompt | string | 是 | 脚本提示词，如"写一篇关于黄山旅游的脚本" |
| UseSearch | boolean | 否 | 是否联网检索参考素材 |
| ScriptLength | string | 否 | 脚本字数范围：`20~75`（10-15s）、`75~150`（15-30s）、`150~300`（30-60s）、`>=300`（≥60s） |
| Language | string | 否 | `zh-CN`（默认）或 `en-US` |
| ScriptNumber | integer | 否 | 生成篇数，默认 1，最多 3。多篇时并行流式返回，客户端通过 `SessionId` 区分 |

**返回要点：**
- 流式返回，`Header.Event` 值为 `result-generated` 时表示生成完成
- `Payload.Output.Text` 包含脚本文本；多篇时以不同 SessionId 对应的 JSON 键值对形式返回
- `Payload.Usage` 包含 InputTokens / OutputTokens / TotalTokens

### SubmitSmartClipTask — 提交智能一键成片任务

将视频素材、背景音乐、贴纸、口播脚本等组合提交，由系统自动剪辑成片。详细参数见 [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md)。

**核心输入结构（InputConfig）：**

- **VideoIds**（必填）：视频素材列表，每项包含 `Type`（`materialId` / `fileKey` / `url`）和 `Id`
- **Titles**：标题列表
- **BackgroundMusics**：背景音乐列表，ID 类型同上
- **Stickers**：贴纸列表，需指定坐标（X/Y）、尺寸（Width/Height）及素材 ID
- **SpeechTexts**：口播脚本文本列表

**输出配置（OutputConfig）：**

| 参数 | 说明 |
|------|------|
| FileName | 输出文件名，必须包含 `{index}` 占位符 |
| Width / Height | 输出分辨率，如 1920×1080 |
| Count | 输出视频数量 |
| MaxDuration | 最大时长（秒） |
| SaveToGeneratedContent | 是否保存至内容管理 |

**剪辑配置（EditingConfig）：**

- **TitleConfig**：标题位置（Alignment 九宫格）、出现/消失时间、坐标（支持百分比和像素）
- **MediaConfig**：素材音量（0 为静音）
- **SpeechConfig**：口播音色（Voice）、风格（Style: Gentle/Serious/Entertainment）、语速（SpeechRate: -500~500）、音量（0~10.0）
- **AsrConfig**：字幕字体、颜色、字号、位置、字间距
- **BackgroundMusicConfig**：背景音乐音量及风格（bgm-beauty / bgm-chinese-style / bgm-cuisine 等 8 种预设）

> **注意**：SpeechConfig 中若同时指定 `Voice` 和 `Style`，优先使用 `Voice`。BackgroundMusicConfig 的 `Style` 字段在 InputConfig 已配置背景音乐时不生效。

**返回：** `Data.TaskId` 用于后续查询。

### GetSmartClipTask — 获取智能剪辑任务结果

通过 `WorkspaceId` + `TaskId` 查询成片任务状态。详见 [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md)。

**任务状态枚举：** `PENDING` → `RUNNING` → `SUCCESSED` / `FAILED` / `CANCELED`

**返回要点：**
- `Data.SubJobs[]` 包含每个子任务的状态、FileKey、文件属性（文件名、大小、时长、分辨率）
- `FileAttr.TmpUrl` 为临时访问 URL，**有效期 1 小时**，需及时下载或转存

---

## 内容审核

三个接口构成完整的审核生命周期：提交 → 查询 → 取消。

### SubmitAuditTask

提交待审核内容，支持传入纯文本（`Content`）或 HTML 格式（`HtmlContent`），可附带 `Title` 和 `ArticleId`。返回 `Data.TaskId`。

该接口同时支持 iframe 嵌入方式对接，具体参见原始文档中的链接说明。

### QueryAuditTask

通过 `ContentAuditTaskId` 或 `ArticleId`（二选一）查询审核结果。

**返回结构：**
- `Data.TaskStatus`：整数状态码（0=待执行, 1=执行中, 2=成功, 3=暂停, 4=失败, 6=取消）
- `Data.Status`：字符串状态（PENDING / RUNNING / SUCCESSED / SUSPENDED / FAILED / CANCELLED）
- `Data.Response.Payload.Output.Text`：审核结果（JSON 数组结构）
- `Data.Response.Payload.Usage`：Token 用量统计
- `Data.Content` / `Data.HtmlContent`：审核时的原文

> **注意**：QueryAuditTask 返回中同时存在 `TaskStatus`（integer）和 `Status`（string）两种状态表示，开发时建议以 `Status` 字符串字段为准，与其他异步任务接口保持一致。

### CancelAuditTask

通过 `ContentAuditTaskId` 或 `ArticleId`（二选一）取消进行中的审核任务。返回 `Data`（boolean）表示是否取消成功。RAM 访问级别为 `update`。

---

## 文档处理与内容辅助

### FetchParseDocumentLayoutTask

获取文档排版解析结果，将非结构化内容转为结构化元素列表。

**请求参数：** `WorkspaceId`（必填）+ `TaskId`（必填）

**返回 `Data.LayoutResult.Elements[]`：**

| 字段 | 说明 |
|------|------|
| Index | 元素顺序索引 |
| Type | 元素类型：HEADING / H1-H6 / PARAGRAPH / SIGNATURE / FOOTNOTE / TABLE / CODE_BLOCK / ATTACHMENT / BLOCKQUOTE |
| Content | 原始内容 |
| FormatContent | 格式化内容（如标题去除数字编号后的文本） |

任务状态通过 `Data.TaskStats` 返回，枚举值与审核任务一致。

### GetPptInfo

查询 PPT 生成任务信息。参数均为可选：`WorkspaceId`、`ExternalUserId`、`TaskId`。

返回包含 PPT 流程 ID（`PptProcessId`）、作品 ID（`PptArtifactId`）、封面图 URL（`PptArtifactCover`）、导出文件链接列表（`ExportFileLink[]`）。

### GenerateViewPoint

根据传入的文章片段（`ReferenceData.MiniDoc[]`）生成选题视角。使用 `AgentKey` 鉴权（非 WorkspaceId）。返回 `Data[].Point` 为生成的视角文本。

---

## 权限管理

三个接口管理数据集级别的访问权限，当前仅支持 `DataType = "dataset"`。

### CreateDataPermissions

批量为用户分配数据集权限。

| 参数 | 说明 |
|------|------|
| DataType | 固定 `dataset` |
| DataId | 数据集标识，如 `SystemSearch.QuarkCommonNews` |
| PermissionUserInfos[] | 用户列表：`PermissionUserId`（RAM 子账号 aliuid 或 `AssumedRoleUser${roleId}`）、`PermissionUsername`（可选） |

### DeleteDataPermissions

通过 `Ids`（integer 数组，即权限记录主键）批量删除权限。主键可通过 ListDataPermissions 获取。

### ListDataPermissions

分页查询权限列表，支持按 `DataType` 和 `DataId` 过滤。返回每条记录的 `Id`、`UserId`、`Username`、`Permission`（默认 `read`）、创建者及时间。分页参数：`PageNumber`（默认 1）、`PageSize`。

---

## 存储配置

### SaveOrUpdateOssConfig

配置工作空间的 OSS 存储参数。

| 参数 | 必填 | 说明 |
|------|------|------|
| WorkspaceId | 是 | 业务空间 ID |
| BucketName | 否 | OSS Bucket 名称 |
| EndPoint | 否 | OSS Endpoint，如 `oss-cn-shanghai.aliyuncs.com` |

返回 `Data.Enable`（`"1"` 可用 / `"0"` 不可用）表示配置是否生效。此接口为幂等操作，重复调用会更新已有配置。

---

## 限制与注意事项

1. **脚本篇数上限**：RunVideoScriptGenerate 的 `ScriptNumber` 最大为 3，超出返回错误码 `ScriptNumberExceed`。
2. **临时 URL 时效**：GetSmartClipTask 返回的 `TmpUrl` 有效期仅 1 小时，需在业务侧及时持久化。
3. **素材 ID 类型一致性**：SubmitSmartClipTask 中 VideoIds、BackgroundMusics、Stickers 的 `Type` 字段取值范围相同（`materialId` / `fileKey` / `url`），使用 `url` 类型时需确保链接可公开访问。
4. **坐标双模式**：剪辑配置中的 X/Y 坐标支持百分比（0~0.9999）和绝对像素（≥2 的整数）两种模式，会根据素材与成片尺寸自动缩放。
5. **权限接口无 RAM Action 透出**：CreateDataPermissions、DeleteDataPermissions、ListDataPermissions、SaveOrUpdateOssConfig 等接口暂无独立 RAM 授权信息，需通过产品级权限控制访问。
6. **错误码查阅**：所有接口共享同一错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`，常见错误如 `NoPermission`（403）通常由 WorkspaceId 赋值错误引起。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)


