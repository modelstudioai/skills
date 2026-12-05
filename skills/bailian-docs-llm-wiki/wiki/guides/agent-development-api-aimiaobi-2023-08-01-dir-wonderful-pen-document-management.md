# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

妙笔（AiMiaoBi）文档管理 API 提供了对 AI 生成文章的全生命周期管理能力，涵盖文档的创建、查询、更新、删除及导出操作。该接口组属于 AiMiaoBi 2023-08-01 版本，所有接口均需通过 `AgentKey` 标识业务空间，支持富文本与纯文本两种内容格式。开发者可通过这些 API 将妙笔的内容创作能力集成到自有系统中。

## API 总览

根据 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) 目录，本模块包含以下 8 个接口：

| 接口 | 功能 | RAM Action | 访问级别 |
|------|------|------------|----------|
| CreateGeneratedContent | 保存文档 | `aimiaobi:CreateGeneratedContent` | create |
| GetGeneratedContent | 获取单篇文档 | `aimiaobi:GetGeneratedContent` | get |
| ListGeneratedContents | 获取文档列表（分页） | `aimiaobi:ListGeneratedContents` | list |
| UpdateGeneratedContent | 更新文档 | `aimiaobi:UpdateGeneratedContent` | update |
| DeleteGeneratedContent | 删除文档 | `aimiaobi:DeleteGeneratedContent` | delete |
| ExportGeneratedContent | 同步导出文档 | `aimiaobi:ExportGeneratedContent` | get |
| GenerateExportWordTask | 创建异步 Word 导出任务 | `aimiaobi:GenerateExportWordTask` | get |
| FetchExportWordTask | 查询异步导出任务结果 | `aimiaobi:FetchExportWordTask` | get |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 公共参数

### 请求公共参数

所有接口均需要传入 `AgentKey`（string，必填），用于标识业务空间。获取方式参见阿里云文档中的 AgentKey 说明页。

### 响应公共结构

```json
{
  "Code": "success",
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "uuid",
  "Success": true,
  "Data": ...
}
```

- `Success`：布尔值，标识请求是否成功。
- `Code`：业务状态码，如 `NoData`、`DataNotExists` 等。
- `RequestId`：请求唯一标识，用于排查问题。

## 核心接口详解

### 创建文档 — CreateGeneratedContent

用于保存妙笔中创作的文章，详见 [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md)。

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| AgentKey | string | 是 | 业务空间标识 |
| TaskId | string | 是 | 任务标识；相同 TaskId 的任务属于同一组对话 |
| Title | string | 是 | 文章标题 |
| Content | string | 是 | 正文（富文本） |
| ContentText | string | 否 | 正文（纯文本） |
| Prompt | string | 否 | 最后一次生成的提示词 |
| ContentDomain | string | 否 | 内容领域，如 `government`、`media` |
| Keywords | array | 否 | 关键词列表 |
| Uuid | string | 否 | 溯源 UUID |

**返回值：** `Data` 为 `long` 类型，即新创建文档的唯一 ID。

> **注意**：`TaskId` 在文档中标注为"必填"，但说明中又提到"默认无需填写，系统将自动生成"。实际使用时建议显式传入以确保会话关联的正确性。

### 查询文档 — GetGeneratedContent / ListGeneratedContents

**GetGeneratedContent** 通过 `Id`（long）获取单篇文档完整信息，返回字段包括：`Content`、`ContentText`、`Title`、`Prompt`、`TaskId`、`ContentDomain`、`KeywordList`、`CreateTime`、`UpdateTime`、`Uuid`、`IgnoreContentAuditWords` 等。

**ListGeneratedContents** 支持分页和多条件筛选，详见 [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md)。

**列表筛选参数：**

| 参数 | 说明 |
|------|------|
| TaskId | 按会话任务筛选 |
| StartTime / EndTime | 时间范围，格式 `yyyy-MM-dd HH:mm:ss` |
| Title | 按标题筛选 |
| Query | 模糊搜索（标题+正文） |
| ContentDomain | 内容领域枚举：`media`、`government`、`office`、`market`、`custom`、`commentGenerate` |
| DataType | 数据类型：`plainText`、`richText`、`html`、`pdf`、`word`、`excel`、`csv`、`image`、`video`、`audio` |
| Current / Size | 分页参数，Size 默认 10 |

列表返回额外包含 `FileKey`（OSS 路径）和 `FileAttr`（文件属性，含 `FileName`、`Width`、`Height`、`TmpUrl`）。其中 `TmpUrl` 为临时访问链接，**有效期 1 小时**。

### 更新文档 — UpdateGeneratedContent

通过 `Id`（long，必填）定位文档，可更新 `Title`、`Content`、`ContentText`、`Prompt`、`Keywords` 等字段，均为可选。返回 `Data` 为布尔值，表示更新是否成功。

### 删除文档 — DeleteGeneratedContent

通过 `Id`（long，必填）删除文档。返回 `Data` 为布尔值。当文档不存在时，`Code` 返回 `DataNotExists`。

### 导出文档

平台提供两种导出方式：

#### 同步导出 — ExportGeneratedContent

传入 `Id` 即可导出，`Data` 返回字符串（推测为文件 URL 或内容）。适用于轻量级导出场景。

#### 异步 Word 导出 — GenerateExportWordTask + FetchExportWordTask

适用于大文档导出，采用异步任务模式：

1. **提交任务**：调用 [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md)，传入 `GeneratedContentId`（integer），返回 `TaskId`。
2. **轮询结果**：调用 FetchExportWordTask，传入 `TaskId`，检查 `TaskStats` 状态。

**任务状态枚举：**

| 状态 | 含义 |
|------|------|
| PENDING | 待执行 |
| RUNNING | 执行中 |
| SUCCESSED | 成功 |
| SUSPENDED | 暂停 |
| FAILED | 失败 |
| CANCELLED | 取消 |

任务成功后，`FileUrl` 字段返回导出文件的下载地址。

> **注意**：GenerateExportWordTask 的文档 ID 参数名为 `GeneratedContentId`（integer 类型），而其他接口使用 `Id`（long 类型）。调用时需注意参数名和类型的差异。

## 典型调用流程

```
1. CreateGeneratedContent → 获得文档 Id
2. GetGeneratedContent(Id) → 查看文档详情
3. UpdateGeneratedContent(Id, ...) → 修改内容
4. GenerateExportWordTask(GeneratedContentId=Id) → 获得 TaskId
5. FetchExportWordTask(TaskId) → 轮询直到 SUCCESSED，获取 FileUrl
6. DeleteGeneratedContent(Id) → 清理不再需要的文档
```

## 限制与注意事项

- **权限配置**：所有接口需在 RAM 策略中授予对应的 `aimiaobi:*` Action 权限，资源范围为全部资源（`*`）。
- **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/) 中在线调试，自动生成 SDK 代码示例。
- **iframe 嵌入**：全妙产品支持 iframe 嵌入方案，具体参考客户对接文档。
- **临时 URL 时效**：ListGeneratedContents 返回的 `FileAttr.TmpUrl` 有效期仅 1 小时，需及时下载或刷新。
- **错误码**：统一查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)


