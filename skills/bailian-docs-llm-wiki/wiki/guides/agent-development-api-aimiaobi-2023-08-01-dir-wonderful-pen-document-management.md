# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

妙笔文档管理 API（AiMiaoBi 2023-08-01）提供对妙笔创作文章的完整生命周期管理能力，包括保存、查询、更新、删除和导出。所有接口通过 `AgentKey` 标识业务空间，支持富文本与纯文本双格式存储，并可通过异步任务将文档导出为 Word 文件。

## API 总览

本模块共包含 8 个接口，按功能分为三类：

| 分类 | 接口 | 说明 |
|------|------|------|
| **CRUD** | CreateGeneratedContent | 保存文档（支持富文本） |
| | GetGeneratedContent | 获取单篇文档详情 |
| | ListGeneratedContents | 分页查询文档列表 |
| | UpdateGeneratedContent | 更新已有文档 |
| | DeleteGeneratedContent | 删除文档 |
| **同步导出** | ExportGeneratedContent | 直接导出文档，返回结果字符串 |
| **异步导出** | GenerateExportWordTask | 创建 Word 导出任务，返回 TaskId |
| | FetchExportWordTask | 轮询异步导出任务状态及下载链接 |

完整接口目录参见 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md)。

## 公共参数与鉴权

### AgentKey

所有接口的必填参数，用于标识业务空间。获取方式参考阿里云文档「获取 AccessKey、AppId 和 AgentKey」。示例值格式：`xxxxx_p_efm`。

### RAM 授权

每个接口对应独立的 RAM Action，格式为 `aimiaobi:<接口名>`。所有操作的资源类型均为「全部资源」，不支持资源级授权，无条件关键字和关联操作。

| 接口 | RAM Action | 访问级别 |
|------|-----------|---------|
| CreateGeneratedContent | `aimiaobi:CreateGeneratedContent` | create |
| GetGeneratedContent | `aimiaobi:GetGeneratedContent` | get |
| ListGeneratedContents | `aimiaobi:ListGeneratedContents` | list |
| UpdateGeneratedContent | `aimiaobi:UpdateGeneratedContent` | update |
| DeleteGeneratedContent | `aimiaobi:DeleteGeneratedContent` | delete |
| ExportGeneratedContent | `aimiaobi:ExportGeneratedContent` | get |
| GenerateExportWordTask | `aimiaobi:GenerateExportWordTask` | get |
| FetchExportWordTask | `aimiaobi:FetchExportWordTask` | get |

### 统一响应结构

所有接口返回以下公共字段：

```json
{
  "Code": "string",
  "HttpStatusCode": 200,
  "Message": "string",
  "RequestId": "uuid",
  "Success": true,
  "Data": "..."
}
```

`Data` 的类型因接口而异：Create 返回 `long`（文档 ID），Delete/Update 返回 `boolean`，Get/List 返回对象或数组，Export 返回 `string`，异步导出相关接口返回含 `TaskId` 或 `FileUrl` 的对象。

## 核心接口详解

### 保存文档 — CreateGeneratedContent

详见 [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md)。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| AgentKey | string | 是 | 业务空间标识 |
| TaskId | string | 是 | 任务标识；相同 TaskId 的文档属于同一组对话 |
| Title | string | 是 | 文章标题 |
| Content | string | 是 | 正文（富文本） |
| ContentText | string | 否 | 正文（纯文本） |
| Prompt | string | 否 | 最后一次生成的提示词 |
| ContentDomain | string | 否 | 内容领域，如 `government`、`media` |
| Uuid | string | 否 | 溯源 UUID |
| Keywords | array\<string\> | 否 | 关键词列表 |

**返回值：** `Data` 为新创建文档的 `long` 型 ID。

> **注意**：原始文档中 TaskId 标记为"必填"，但说明文字又写"默认无需填写，系统将自动生成"。实际调用时建议传入自定义值或留空由系统生成，以控制对话分组逻辑。

### 查询文档列表 — ListGeneratedContents

详见 [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md)。

支持多维度筛选和分页：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| AgentKey | string | 是 | 业务空间标识 |
| TaskId | string | 否 | 按会话任务筛选 |
| StartTime / EndTime | string | 否 | 时间范围，格式 `yyyy-MM-dd HH:mm:ss` |
| Title | string | 否 | 按标题筛选 |
| Query | string | 否 | 模糊搜索（标题+正文） |
| ContentDomain | string | 否 | 内容领域枚举（见下文） |
| DataType | string | 否 | 数据类型筛选 |
| Current | integer | 否 | 页码，默认 1 |
| Size | integer | 否 | 每页条数，默认 10 |

**ContentDomain 枚举值：**

| 值 | 含义 |
|----|------|
| `media` | 传媒写作 |
| `government` | 政府公文写作 |
| `office` | 办公写作 |
| `market` | 营销写作 |
| `custom` | 自定义写作 |
| `commentGenerate` | 观点生成 |

**DataType 枚举值：** `plainText`、`richText`、`html`、`pdf`、`word`、`excel`、`csv`、`image`、`video`、`audio`。

返回结果包含分页信息（`Current`、`Size`、`Total`）和文档数组，每条记录含 `Id`、`Title`、`Content`、`ContentText`、`ContentDomain`、`CreateTime`、`UpdateTime`、`TaskId`、`Keywords`、`FileKey`、`FileAttr` 等字段。其中 `FileAttr.TmpUrl` 为临时访问链接，**有效期 1 小时**。

### 获取 / 更新 / 删除单篇文档

这三个接口均以 `AgentKey` + `Id`（long 型文档 ID）定位目标文档：

- **GetGeneratedContent**：返回完整文档对象，额外包含 `IgnoreContentAuditWords`（审核忽略词列表，JSON 字符串）。
- **UpdateGeneratedContent**：可选更新 `Title`、`Content`、`ContentText`、`Prompt`、`Keywords`，返回 `boolean` 表示是否成功。
- **DeleteGeneratedContent**：无额外参数，返回 `boolean`。

> **注意**：GetGeneratedContent 返回的 `ContentDomain` 描述仅列出 `media`（新闻）和 `government`（政务）两种，而 ListGeneratedContents 列出了 6 种枚举值。以 List 接口的完整枚举为准。

### 导出文档

提供两种导出路径：

**方式一：同步导出 — ExportGeneratedContent**

传入 `AgentKey` + `Id`，`Data` 直接返回导出结果字符串。适用于轻量场景。

**方式二：异步 Word 导出（推荐）**

分两步完成：

1. 调用 [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md)，传入 `AgentKey` + `GeneratedContentId`（integer），获得 `TaskId`。
2. 使用 `TaskId` 轮询 FetchExportWordTask，检查 `TaskStats` 状态：

| 状态值 | 含义 |
|--------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELLED` | 取消 |

任务成功后，`Data.FileUrl` 即为可下载的文件地址。

> **注意**：GenerateExportWordTask 的文档 ID 参数名为 `GeneratedContentId`（integer 类型），而其他接口使用 `Id`（long 类型）。调用时注意参数名和类型的差异。另外，FetchExportWordTask 示例中 FileUrl 后缀为 `.xls`，但该接口定位为 Word 导出，实际返回格式应以运行时结果为准。

## 典型调用流程

```
1. CreateGeneratedContent  →  获得文档 Id
2. GetGeneratedContent / ListGeneratedContents  →  查询确认
3. UpdateGeneratedContent  →  修改内容（可选）
4. GenerateExportWordTask(GeneratedContentId=Id)  →  获得 TaskId
5. FetchExportWordTask(TaskId)  →  轮询至 SUCCESSED，取 FileUrl 下载
6. DeleteGeneratedContent  →  清理（可选）
```

## 限制与注意事项

- **临时链接时效**：ListGeneratedContents 返回的 `FileAttr.TmpUrl` 有效期仅 1 小时，需及时下载或重新获取。
- **富文本与纯文本**：Create 和 Update 均支持同时传入 `Content`（富文本）和 `ContentText`（纯文本），建议保持一致以避免检索与展示不匹配。
- **TaskId 语义**：在 Create 和 List 中，TaskId 用于将多篇文档归入同一对话组；在异步导出中，TaskId 则是导出任务的唯一标识，二者含义不同，不可混用。
- **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试并自动生成 SDK 代码。
- **错误码**：统一查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **iframe 嵌入**：全妙产品支持 iframe 嵌入集成，具体方案参见客户对接文档。

## 来源文档

- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)


