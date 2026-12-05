# agent development api aimiaobi 2023 08 01 dir other

本页面汇总 AiMiaoBi（全妙）`2023-08-01` 版本 API 中"其他"分类下的接口，涵盖视频脚本生成、智能剪辑、内容审核、文档排版、PPT 查询、数据权限管理和 OSS 配置等功能。这些接口服务于百炼平台全妙解决方案产品的辅助能力，开发者可按需集成到自有业务流程中。完整接口目录见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md)。

---

## 接口总览

| 功能域 | 接口名称 | 说明 |
|--------|----------|------|
| 视频脚本 | `RunVideoScriptGenerate` | AI 生成视频剪辑脚本（流式返回） |
| 智能剪辑 | `SubmitSmartClipTask` | 提交一键成片任务 |
| 智能剪辑 | `GetSmartClipTask` | 查询剪辑任务结果 |
| 内容审核 | `SubmitAuditTask` | 提交审核任务 |
| 内容审核 | `QueryAuditTask` | 查询审核结果 |
| 内容审核 | `CancelAuditTask` | 取消审核任务 |
| 文档处理 | `FetchParseDocumentLayoutTask` | 获取文档排版解析结果 |
| PPT | `GetPptInfo` | 查询 PPT 任务信息 |
| 选题 | `GenerateViewPoint` | 生成选题视角 |
| 权限管理 | `CreateDataPermissions` | 批量添加数据集权限 |
| 权限管理 | `DeleteDataPermissions` | 批量删除数据集权限 |
| 权限管理 | `ListDataPermissions` | 列出数据集权限 |
| 存储配置 | `SaveOrUpdateOssConfig` | 配置 OSS 云存储参数 |

---

## 通用约定

### 鉴权与业务空间

所有接口均需要 `WorkspaceId`（百炼业务空间 ID），格式为 `llm-xxx`。RAM 授权 Action 前缀统一为 `aimiaobi:`，资源类型为全部资源（`*`）。

> **注意**：[GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) 使用 `AgentKey` 而非 `WorkspaceId` 作为业务空间标识，与其他接口不一致。调用时需注意区分。

### 异步任务模式

智能剪辑、内容审核、文档排版等耗时操作采用**提交-轮询**模式：
1. 调用 `Submit*` 接口提交任务，获取 `TaskId`
2. 调用 `Get*` / `Query*` / `Fetch*` 接口轮询状态
3. 任务状态枚举：`PENDING` → `RUNNING` → `SUCCESSED` / `FAILED` / `CANCELED`

### 响应结构

同步接口统一返回：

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

流式接口（如 `RunVideoScriptGenerate`）额外包含 `Header`（含 `Event`、`SessionId`、`TaskId`）和 `Payload`（含 `Output.Text`、`Usage`）。

---

## 核心功能详解

### 1. 视频脚本生成 — RunVideoScriptGenerate

通过提示词生成视频口播脚本，支持联网检索和多篇并行生成。详见 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md)。

**请求方式**：`POST /miaobi/runVideoScriptGenerate`

**关键参数**：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `Prompt` | string | 是 | 脚本提示词，如"写一篇关于黄山旅游的脚本" |
| `UseSearch` | boolean | 否 | 是否联网检索参考素材 |
| `ScriptLength` | string | 否 | 篇幅控制：`20~75`(10-15s)、`75~150`(15-30s)、`150~300`(30-60s)、`>=300`(≥60s) |
| `Language` | string | 否 | `zh-CN`（默认）或 `en-US` |
| `ScriptNumber` | integer | 否 | 生成篇数，默认 1，最多 3。多篇时通过不同 `SessionId` 区分流式结果 |

**限制**：`ScriptNumber` 超过 3 会返回错误码 `ScriptNumberExceed`。

### 2. 智能剪辑 — SubmitSmartClipTask / GetSmartClipTask

提交一键成片任务并通过轮询获取结果。详见 [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) 和 [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md)。

**输入配置 (`InputConfig`)**：

- **VideoIds**（必填）：视频素材列表，每项包含 `Type`（`materialId` / `fileKey` / `url`）和 `Id`
- **SpeechTexts**：口播脚本文本数组
- **BackgroundMusics**：背景音乐素材列表
- **Stickers**：贴纸列表，需指定坐标 (`X`, `Y`) 和尺寸 (`Width`, `Height`)，值为 0~1 的百分比

**输出配置 (`OutputConfig`)**：

| 参数 | 说明 |
|------|------|
| `FileName` | 必须包含 `{index}` 占位符，如 `test_{index}.mp4` |
| `Width` / `Height` | 输出分辨率，如 1920×1080 |
| `Count` | 输出视频数量 |
| `MaxDuration` | 最大时长（秒） |

**剪辑配置 (`EditingConfig`)**：

- **SpeechConfig**：口播音色 (`Voice`)、语速 (`SpeechRate`，-500~500 对应 0.5x~2.0x)、音量 (`Volume`，0~10)
- **AsrConfig**：字幕字体、颜色、字号、位置对齐
- **BackgroundMusicConfig**：背景音乐音量和风格（`bgm-beauty`、`bgm-chinese-style` 等 8 种预设）
- **TitleConfig**：标题文字位置和出现/消失时间

**查询结果**：`GetSmartClipTask` 返回子任务列表 (`SubJobs`)，每个子任务包含视频文件属性（时长、分辨率）和临时访问 URL（**1 小时过期**）。

### 3. 内容审核 — SubmitAuditTask / QueryAuditTask / CancelAuditTask

支持对文章内容进行合规审核，可传入纯文本或 HTML 格式内容。

**提交审核** ([SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md))：

| 参数 | 说明 |
|------|------|
| `ArticleId` | 已有文章 ID（与 Content 二选一） |
| `Content` | 待审核纯文本 |
| `HtmlContent` | 待审核 HTML 内容 |
| `Title` | 文章标题 |

**查询结果** ([QueryAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md))：

- 通过 `ContentAuditTaskId` 或 `ArticleId` 查询（二选一）
- `TaskStatus` 整型状态码：0=待执行、1=执行中、2=成功、3=暂停、4=失败、6=取消
- 审核结果在 `Data.Response.Payload.Output.Text` 中，为 JSON 数组结构

> **注意**：`QueryAuditTask` 同时返回整型 `TaskStatus` 和字符串 `Status` 两种状态表示，开发时建议以 `TaskStatus` 为准做逻辑判断，`Status` 字段用于展示。

**取消审核**：`CancelAuditTask` 同样支持 `ContentAuditTaskId` 或 `ArticleId` 二选一，返回布尔值表示是否取消成功。

### 4. 文档排版解析 — FetchParseDocumentLayoutTask

获取文档排版任务的结构化解析结果。

**返回的元素类型**：

`HEADING`、`H1`~`H6`（各级标题）、`PARAGRAPH`（段落）、`SIGNATURE`（落款）、`FOOTNOTE`（脚注）、`TABLE`（表格）、`CODE_BLOCK`（代码块）、`ATTACHMENT`（附件）、`BLOCKQUOTE`（引用）

每个元素包含 `Index`（顺序）、`Type`、`Content`（原始内容）和 `FormatContent`（去除编号后的标题内容）。

### 5. PPT 查询 — GetPptInfo

查询 PPT 生成任务的状态和导出文件链接。返回 `ExportFileLink` 数组，包含可下载的 `.pptx` 文件 URL。

### 6. 选题视角 — GenerateViewPoint

基于传入的文章片段 (`ReferenceData.MiniDoc`) 生成多个选题视角，返回 `Data[].Point` 数组。

### 7. 数据权限管理

三个接口配合使用，管理数据集级别的用户访问权限：

- **CreateDataPermissions**：批量授权，`DataType` 目前仅支持 `dataset`，用户标识支持 RAM 子账号 aliuid 和角色用户 `AssumedRoleUser${roleId}`
- **DeleteDataPermissions**：按权限 ID 数组批量删除
- **ListDataPermissions**：分页查询，支持按 `DataType` 和 `DataId` 过滤，默认权限为只读 (`read`)

### 8. OSS 配置 — SaveOrUpdateOssConfig

配置业务空间的 OSS 存储参数（`BucketName`、`EndPoint`），用于智能剪辑等功能的素材存储。返回 `Enable` 字段标识配置是否可用（`1`=可用，`0`=不可用）。

---

## 限制与注意事项

1. **临时 URL 有效期**：`GetSmartClipTask` 返回的视频 `TmpUrl` 仅 1 小时有效，需及时下载或转存。
2. **脚本篇数上限**：`RunVideoScriptGenerate` 的 `ScriptNumber` 最大为 3，超出返回 `ScriptNumberExceed`。
3. **文件名模板**：`SubmitSmartClipTask` 的 `OutputConfig.FileName` 必须包含 `{index}` 占位符。
4. **坐标体系**：剪辑配置中的坐标支持百分比（0~0.9999）和绝对像素（≥2 的整数）两种模式，会根据素材与成片尺寸自动缩放。
5. **口播语速换算**：`SpeechRate` 取值 -500~500，小于 1 倍速用系数 0.002，大于 1 倍速用系数 0.001（如 0.8x → -125，1.2x → 166）。
6. **权限类型**：`CreateDataPermissions` 当前仅支持 `dataset` 类型，权限默认为只读。
7. **调试工具**：所有接口均可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 在线调试并自动生成 SDK 代码。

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


