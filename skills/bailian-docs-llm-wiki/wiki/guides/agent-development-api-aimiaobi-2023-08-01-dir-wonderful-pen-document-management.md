# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本下「文档管理」目录的 8 个 OpenAPI，覆盖妙笔生成文章的保存、查询、更新、删除与导出能力。所有接口以 `AgentKey`（业务空间标识）为必填参数，文档以 `Id`（long）为唯一标识，会话维度以 `TaskId` 串联。导出分为同步导出与「生成任务 + 轮询取结果」的异步 Word 导出两条路径。

## 接口总览

目录索引见 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md)。

| 接口 | 用途 | 关键入参 | Data 类型 | RAM Action / 访问级别 |
| --- | --- | --- | --- | --- |
| CreateGeneratedContent | 保存文档（支持富文本） | Title、Content、TaskId | long（新文档 Id） | `aimiaobi:CreateGeneratedContent` / create |
| GetGeneratedContent | 获取单篇文档 | Id | object | `aimiaobi:GetGeneratedContent` / get |
| ListGeneratedContents | 分页查询文档列表 | Current、Size、Query 等 | array\<object\> | `aimiaobi:ListGeneratedContents` / list |
| UpdateGeneratedContent | 更新文档 | Id + 待更新字段 | boolean | `aimiaobi:UpdateGeneratedContent` / update |
| DeleteGeneratedContent | 删除文档 | Id | boolean | `aimiaobi:DeleteGeneratedContent` / delete |
| ExportGeneratedContent | 导出文档（同步） | Id | string | `aimiaobi:ExportGeneratedContent` / get |
| GenerateExportWordTask | 创建 Word 导出任务 | GeneratedContentId | object（TaskId） | `aimiaobi:GenerateExportWordTask` / get |
| FetchExportWordTask | 查询导出任务结果 | TaskId | object（FileUrl、TaskStats） | `aimiaobi:FetchExportWordTask` / get |

所有接口的资源类型均为「全部资源 `*`」，不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`。
- `Id`（long）：文档唯一标识，用于 Get / Update / Delete / Export。
- `TaskId`（string）：会话任务标识。默认由系统生成；后续任务传入相同 `TaskId` 表示属于同一组对话，可用于按会话聚合文档。

### 内容字段

| 字段 | 说明 |
| --- | --- |
| `Title` | 标题，Create 时必填 |
| `Content` | 正文，富文本，Create 时必填 |
| `ContentText` | 正文，纯文本，可选 |
| `Prompt` | 最后一次生成所用的提示词 |
| `ContentDomain` | 内容领域：`media` 传媒、`government` 政务、`office` 办公、`market` 营销、`custom` 自定义、`commentGenerate` 观点生成 |
| `Keywords` / `Keyword` | 写入时为数组（元素名 `Keyword`）；读取时同时返回 `KeywordList`（array）与 `Keywords`（string） |
| `Uuid` | 溯源唯一标识 |

### 列表查询参数（ListGeneratedContents）

- 时间范围：`StartTime`、`EndTime`，格式 `2024-01-04 11:46:07`。
- 检索：`Title` 按标题过滤；`Query` 支持标题与正文模糊搜索。
- 过滤：`TaskId`、`ContentDomain`、`DataType`（`plainText`/`richText`/`html`/`pdf`/`word`/`excel`/`csv`/`image`/`video`/`audio`）。
- 分页：`Current`（当前页）、`Size`（每页条数，默认 10）；响应回传 `Current`、`Size`、`Total`。
- 列表项除内容字段外还包含 `CreateTime`/`UpdateTime`、`CreateUser`/`UpdateUser`、`DeviceId`、`FileKey`（OSS 路径）与 `FileAttr`（`FileName`、`Width`、`Height`、`TmpUrl`）。

### 导出任务状态（FetchExportWordTask）

`TaskStats` 取值：`PENDING` 待执行、`RUNNING` 执行中、`SUCCESSED` 成功、`SUSPENDED` 暂停、`FAILED` 失败、`CANCELLED` 取消。成功后从 `FileUrl` 下载文件。

## 使用方式

### 1. 保存与读取

调用 [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) 写入生成结果，返回的 `Data` 即文档 `Id`，后续 Update / Delete / Export 均以此 `Id` 定位。

```json
// CreateGeneratedContent 请求要点
{
  "AgentKey": "xxxxx_p_efm",
  "Title": "杭州亚运会",
  "Content": "<p>富文本正文</p>",
  "ContentText": "纯文本正文",
  "ContentDomain": "media",
  "Keywords": ["亚运会", "杭州"]
}
// 响应：{"Code":"success","Data":42,...}  → 文档 Id = 42
```

单篇读取用 `GetGeneratedContent(AgentKey, Id)`；批量检索用 `ListGeneratedContents`，通过 `Query` + `ContentDomain` + 时间范围收窄结果，再按 `Current`/`Size` 翻页。

### 2. 更新与删除

`UpdateGeneratedContent` 除 `AgentKey`、`Id` 外全部字段可选，仅传需要变更的字段（`Title`、`Content`、`ContentText`、`Prompt`、`Keywords`），返回 `Data` 为 boolean。`DeleteGeneratedContent(AgentKey, Id)` 同样返回 boolean。

### 3. 导出

- 同步导出：`ExportGeneratedContent(AgentKey, Id)`，`Data` 为 string（导出结果标识/地址）。
- 异步 Word 导出（推荐用于长文档）：
  1. [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) 传入 `AgentKey` + `GeneratedContentId`（文档 Id），拿到 `Data.TaskId`。
  2. 轮询 [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md)，直到 `TaskStats` 为 `SUCCESSED`，取 `FileUrl` 下载；`FAILED`/`CANCELLED` 需重新发起任务。建议轮询间隔 1–3 秒并设置超时上限。

### 4. 调试与错误处理

各接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateGeneratedContent`。响应统一包含 `Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`；错误码见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。排查问题时请保留 `RequestId`。

## 限制和注意事项

- **临时链接有效期**：列表返回的 `FileAttr.TmpUrl` 为视频文件临时访问 URL，1 小时过期，不要持久化存储；需要长期访问请重新查询或使用 `FileKey`。
- **权限**：所有操作仅支持「全部资源」授权，无法按文档或业务空间做资源级隔离，需在应用层用 `AgentKey` 自行做租户隔离。
- **富文本与纯文本双写**：`Content` 与 `ContentText` 建议同时写入，否则列表的 `Query` 正文模糊搜索可能命中不到预期结果。
- **iframe 集成**：全妙产品支持 iframe 嵌入，`GenerateExportWordTask` 文档中指向「客户对接_全妙公有云 iframe 定制方案」，与本页 API 调用方式互为补充。

> **注意**：`CreateGeneratedContent` 的参数表将 `TaskId` 标为「必填=是」，但同一表格的说明又写明「TaskId 默认无需填写，系统将自动生成」。实际语义为可选（用于串联同一组对话），以说明为准；若 SDK 强校验，可显式传入自生成的会话 Id。

> **注意**：`FetchExportWordTask` 的 `TaskId` 标为「必填=否」，但不传任务 Id 无法定位导出任务，调用时应始终传入 `GenerateExportWordTask` 返回的 `TaskId`。

> **注意**：`ContentDomain` 枚举在不同文档中不一致——[GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) 仅列出 `media`/`government`，而 [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) 列出 6 种取值。请以列表接口的完整枚举为准，Get 文档的枚举说明已过时。

> **注意**：官方示例存在自相矛盾之处，不要据此判断业务结果：`CreateGeneratedContent` 示例中 `Code=success` 却 `Success=false`；`DeleteGeneratedContent` 示例中 `Code=DataNotExists`、`Message=数据不存在` 却 `Success=true`；`FetchExportWordTask` 示例的 `TaskStats` 直接填入了枚举说明文本、`FileUrl` 示例为 `.xls`（Word 导出场景应为文档文件）。判断成功与否请综合 `Success`、`Code` 与 `Data` 内容，并对 `DataNotExists`/`NoData` 做兜底。

> **注意**：部分返回字段的声明类型与示例不符：`CreateUser`/`UpdateUser` 声明为 string 但示例为数字；`IgnoreContentAuditWords` 声明为 json 字符串但示例为数组；`Keywords` 在写入侧是数组、读取侧是 JSON 字符串。反序列化时建议做宽松处理（字符串/数字、字符串/数组兼容）。

> **注意**：`GenerateExportWordTask` 的请求语法标注为 `POST`，而授权访问级别为 `get`；两者不冲突（HTTP 方法与 RAM 访问级别分类维度不同），实际调用以 `POST` 为准。

## 来源文档

- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)


