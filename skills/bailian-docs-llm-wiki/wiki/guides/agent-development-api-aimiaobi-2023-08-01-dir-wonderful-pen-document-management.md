# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

妙笔（AiMiaoBi）文档管理 API 提供对 AI 创作文章的完整生命周期管理能力，包括保存、查询、更新、删除和导出。所有接口属于 `AiMiaoBi/2023-08-01` 版本，通过阿里云 OpenAPI 调用，支持 RAM 权限控制。本文档汇总了 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) 目录下全部 8 个接口的核心参数与使用方式。

## 接口总览

| 接口 | 功能 | 访问级别 |
|------|------|----------|
| CreateGeneratedContent | 保存文档（支持富文本） | create |
| GetGeneratedContent | 获取单篇文档详情 | get |
| ListGeneratedContents | 分页查询文档列表 | list |
| UpdateGeneratedContent | 更新已有文档 | update |
| DeleteGeneratedContent | 删除文档 | delete |
| ExportGeneratedContent | 同步导出文档 | get |
| GenerateExportWordTask | 创建异步 Word 导出任务 | get |
| FetchExportWordTask | 获取异步导出任务结果 | get |

## 公共参数

所有接口均需传入 `AgentKey`（string，必填），即业务空间唯一标识，格式示例：`xxxxx_p_efm`。获取方式参见阿里云文档"获取 AccessKey、AppId 和 AgentKey"。

所有接口返回统一结构：

```json
{
  "Code": "success",
  "Data": "...",
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "uuid",
  "Success": true
}
```

## 文档 CRUD 操作

### 保存文档 — CreateGeneratedContent

详细参数见 [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md)。

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| TaskId | string | 是 | 会话任务标识。相同 TaskId 的文档属于同一组对话，系统可自动生成 |
| Title | string | 是 | 文章标题 |
| Content | string | 是 | 正文（富文本） |
| ContentText | string | 否 | 正文（纯文本） |
| ContentDomain | string | 否 | 内容领域，如 `government`、`media` |
| Prompt | string | 否 | 最后一次生成的提示词 |
| Keywords | array | 否 | 关键词列表 |
| Uuid | string | 否 | 溯源 UUID |

**返回值：** `Data` 为 `long` 类型，即新建文档的 ID。

> **注意**：原始文档示例中 `Success: false` 与 `Code: "success"` 同时出现，属于示例数据不一致，实际调用以 `Success` 字段为准判断是否成功。

### 获取文档 — GetGeneratedContent

请求参数：`AgentKey` + `Id`（long，文档唯一标识）。

返回 `Data` 对象包含完整文档信息：`Content`、`ContentText`、`Title`、`Prompt`、`TaskId`、`ContentDomain`、`KeywordList`、`CreateTime`、`UpdateTime`、`CreateUser`、`UpdateUser`、`Uuid`、`IgnoreContentAuditWords` 等字段。

### 获取文档列表 — ListGeneratedContents

详细参数见 [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md)。

**筛选参数：**

| 参数 | 类型 | 说明 |
|------|------|------|
| TaskId | string | 按会话任务筛选 |
| StartTime / EndTime | string | 时间范围，格式 `yyyy-MM-dd HH:mm:ss` |
| Title | string | 按标题筛选 |
| Query | string | 模糊搜索（标题+正文） |
| ContentDomain | string | 内容领域枚举：`media`、`government`、`office`、`market`、`custom`、`commentGenerate` |
| DataType | string | 数据类型：`plainText`、`richText`、`html`、`pdf`、`word`、`excel`、`csv`、`image`、`video`、`audio` |
| Current | integer | 页码，默认 1 |
| Size | integer | 每页条数，默认 10 |

返回分页结构，包含 `Current`、`Size`、`Total` 及 `Data` 数组。列表项额外包含 `FileKey`（OSS 路径）和 `FileAttr`（文件属性，含 `FileName`、`Width`、`Height`、`TmpUrl`）。

> **注意**：`FileAttr.TmpUrl` 为临时访问 URL，有效期 1 小时，过期后需重新获取。

### 更新文档 — UpdateGeneratedContent

请求参数：`AgentKey` + `Id`（必填），可选更新 `Title`、`Content`、`ContentText`、`Prompt`、`Keywords`。返回 `Data` 为 `boolean`。

### 删除文档 — DeleteGeneratedContent

请求参数：`AgentKey` + `Id`（必填）。返回 `Data` 为 `boolean`。错误码 `DataNotExists` 表示文档不存在。

## 文档导出

妙笔提供两种导出方式：

### 同步导出 — ExportGeneratedContent

请求参数：`AgentKey` + `Id`。返回 `Data` 为 `string`（导出内容或下载链接）。适用于轻量级导出场景。

### 异步 Word 导出

分两步完成：

1. **创建任务** — 调用 [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md)，传入 `AgentKey` + `GeneratedContentId`（integer），返回 `TaskId`。
2. **轮询结果** — 调用 FetchExportWordTask，传入 `AgentKey` + `TaskId`，返回 `FileUrl`（下载地址）和 `TaskStats`（任务状态）。

**任务状态枚举：**

| 状态值 | 含义 |
|--------|------|
| PENDING | 待执行 |
| RUNNING | 执行中 |
| SUCCESSED | 成功 |
| SUSPENDED | 暂停 |
| FAILED | 失败 |
| CANCELLED | 取消 |

> **注意**：GenerateExportWordTask 的文档 ID 参数名为 `GeneratedContentId`（integer 类型），而其他接口使用 `Id`（long 类型），开发时注意区分。

## 限制与注意事项

- **权限控制**：所有接口资源类型为"全部资源"，不支持资源级授权。需在 RAM 策略中配置对应 `aimiaobi:<ActionName>` 权限。
- **调试工具**：可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 在线调试，自动生成 SDK 代码。
- **错误处理**：统一错误码参考[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **iframe 嵌入**：全妙产品支持 iframe 嵌入集成，具体方案参见客户对接文档。

## 来源文档

- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)


