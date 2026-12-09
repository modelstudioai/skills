# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

妙笔（AiMiaoBi）文档管理 API 提供对 AI 生成文章的全生命周期管理能力，包括创建、查询、更新、删除和导出。该接口组属于 AiMiaoBi 2023-08-01 版本，所有操作均需通过 `AgentKey` 标识业务空间，支持富文本和纯文本两种内容格式。

## API 总览

[妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) 包含以下 8 个接口：

| 接口 | 功能 | RAM Action |
|------|------|------------|
| CreateGeneratedContent | 保存文档 | `aimiaobi:CreateGeneratedContent` |
| GetGeneratedContent | 获取单篇文档 | `aimiaobi:GetGeneratedContent` |
| ListGeneratedContents | 获取文档列表（分页） | `aimiaobi:ListGeneratedContents` |
| UpdateGeneratedContent | 更新文档 | `aimiaobi:UpdateGeneratedContent` |
| DeleteGeneratedContent | 删除文档 | `aimiaobi:DeleteGeneratedContent` |
| ExportGeneratedContent | 同步导出文档 | `aimiaobi:ExportGeneratedContent` |
| GenerateExportWordTask | 创建异步 Word 导出任务 | `aimiaobi:GenerateExportWordTask` |
| FetchExportWordTask | 查询异步导出任务结果 | `aimiaobi:FetchExportWordTask` |

## 公共参数

所有接口共享以下请求/响应结构：

**请求公共参数：**
- `AgentKey`（string，必填）：业务空间唯一标识，格式如 `xxxxx_p_efm`

**响应公共字段：**
- `Code`（string）：业务状态码
- `HttpStatusCode`（integer）：HTTP 状态码
- `Message`（string）：错误说明
- `RequestId`（string）：请求唯一标识
- `Success`（boolean）：是否成功

## 核心接口详解

### 创建文档 — CreateGeneratedContent

[CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) 用于保存妙笔中创作的文章，支持富文本。

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| TaskId | string | 是 | 任务标识，相同 TaskId 表示同一组对话；默认无需填写，系统自动生成 |
| Title | string | 是 | 文章标题 |
| Content | string | 是 | 正文（富文本） |
| ContentText | string | 否 | 正文（纯文本） |
| ContentDomain | string | 否 | 内容领域，如 `government`、`media` |
| Prompt | string | 否 | 最后一次生成的提示词 |
| Keywords | array | 否 | 关键词列表 |
| Uuid | string | 否 | 溯源 UUID |

**返回值：** `Data` 为 `long` 类型，即新创建文档的 ID。

### 查询文档列表 — ListGeneratedContents

[ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) 支持多维度筛选和分页查询。

**筛选参数：**

| 参数 | 说明 |
|------|------|
| TaskId | 按会话任务筛选 |
| StartTime / EndTime | 时间范围，格式 `2024-01-04 11:46:07` |
| Title | 按标题筛选 |
| Query | 模糊搜索（标题+正文） |
| ContentDomain | 内容领域枚举：`media`、`government`、`office`、`market`、`custom`、`commentGenerate` |
| DataType | 数据类型：`plainText`、`richText`、`html`、`pdf`、`word`、`excel`、`csv`、`image`、`video`、`audio` |
| Current | 页码，默认 1 |
| Size | 每页条数，默认 10 |

**返回结构：** 分页响应，包含 `Current`、`Size`、`Total` 及 `Data` 数组。每条文档记录包含 `Id`、`Title`、`Content`、`ContentText`、`ContentDomain`、`CreateTime`、`UpdateTime`、`TaskId`、`KeywordList`、`FileKey`、`FileAttr` 等字段。

### 异步导出 Word 文档

导出 Word 采用异步两步模式：

1. **提交任务** — [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md)：传入 `AgentKey` + `GeneratedContentId`（integer），返回 `TaskId`。
2. **轮询结果** — FetchExportWordTask：传入 `AgentKey` + `TaskId`，返回 `FileUrl`（下载地址）和 `TaskStats`（任务状态）。

**任务状态枚举：**
- `PENDING` — 待执行
- `RUNNING` — 执行中
- `SUCCESSED` — 成功
- `SUSPENDED` — 暂停
- `FAILED` — 失败
- `CANCELLED` — 取消

> **注意**：FetchExportWordTask 的 `TaskId` 参数标记为"否"（非必填），但实际使用中必须传入 GenerateExportWordTask 返回的 TaskId 才能获取对应结果。此外，示例中 FileUrl 后缀为 `.xls`，与"导出 Word"的语义不一致，疑为文档示例错误，实际应以返回的真实 URL 为准。

### 同步导出 — ExportGeneratedContent

直接传入 `AgentKey` + `Id`（long），返回 `Data`（string），为导出内容的直接结果（非异步任务）。适用于轻量导出场景。

### 更新与删除

- **UpdateGeneratedContent**：传入 `Id`（long，必填），可更新 `Title`、`Content`、`ContentText`、`Prompt`、`Keywords`，均为可选。返回 `Data`（boolean）。
- **DeleteGeneratedContent**：传入 `Id`（long，必填），返回 `Data`（boolean）。

## 使用方式

所有接口通过阿里云 OpenAPI 调用，支持：
- **OpenAPI Explorer** 在线调试（免签名计算）
- **SDK** 集成（Explorer 可自动生成代码示例）
- **HTTP POST** 直接请求

全妙产品支持 iframe 嵌入集成，具体参考客户对接文档。

## 限制与注意事项

1. **权限模型**：所有接口的资源类型均为"全部资源"（`*`），不支持资源级授权，需通过 RAM 策略的 `Action` 字段控制访问。
2. **TaskId 语义**：CreateGeneratedContent 中 TaskId 标记为必填，但说明指出"默认无需填写，系统自动生成"。建议首次创建时留空或传空字符串，后续同组对话复用返回的 TaskId。
3. **ContentDomain 枚举差异**：GetGeneratedContent 返回描述仅列出 `media`（新闻）和 `government`（政务），而 ListGeneratedContents 列出完整 6 种枚举值。以 ListGeneratedContents 的枚举为准。
4. **文件临时 URL**：ListGeneratedContents 返回的 `FileAttr.TmpUrl` 有效期为 1 小时，过期后需重新获取。
5. **错误码**：统一参考 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)


