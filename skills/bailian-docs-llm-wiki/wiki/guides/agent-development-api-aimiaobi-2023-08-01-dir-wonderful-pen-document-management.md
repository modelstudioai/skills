# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本 OpenAPI 中「文档管理」目录下的全部接口，覆盖妙笔创作文章的保存、查询、更新、删除与导出。文档管理是妙笔内容生产链路的持久化层：生成类接口产出内容后，通过本组接口落库为「文档」（GeneratedContent），再按需检索或导出为文件。接口清单见 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md)。

## 接口清单

| 接口 | RAM Action | 访问级别 | 用途 |
| --- | --- | --- | --- |
| CreateGeneratedContent | `aimiaobi:CreateGeneratedContent` | create | 保存文档（支持富文本） |
| UpdateGeneratedContent | `aimiaobi:UpdateGeneratedContent` | update | 更新文档 |
| GetGeneratedContent | `aimiaobi:GetGeneratedContent` | get | 按 Id 获取单篇文档 |
| ListGeneratedContents | `aimiaobi:ListGeneratedContents` | list | 分页/条件检索文档列表 |
| DeleteGeneratedContent | `aimiaobi:DeleteGeneratedContent` | delete | 删除文档 |
| ExportGeneratedContent | `aimiaobi:ExportGeneratedContent` | get | 导出文档（同步返回字符串） |
| GenerateExportWordTask | `aimiaobi:GenerateExportWordTask` | get | 创建 Word 导出异步任务 |
| FetchExportWordTask | `aimiaobi:FetchExportWordTask` | get | 轮询异步导出任务结果 |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。授权时直接在 RAM 策略 `Action` 中写入上表取值即可。

## 通用约定

- **AgentKey**：所有接口必填，业务空间唯一标识（形如 `xxxxx_p_efm`），用于隔离不同业务空间的文档数据。
- **公共响应结构**：`Code`（业务状态码）、`Message`（错误说明）、`HttpStatusCode`、`RequestId`、`Success`（布尔）、`Data`（业务数据，类型随接口变化）。
- **调试**：可在 OpenAPI Explorer 中直接运行，免签名并自动生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListGeneratedContents`。
- **错误码**：统一参见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：多篇原始文档的「正常返回示例」中 `Code` 取值为 `NoData`、`DataNotExists`，却同时 `Success: true`；[CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) 的示例更是 `Code: success` 而 `Success: false`。这些示例值仅为占位，不要据此判断成功与否，实际请以 `Success` 与 `HttpStatusCode` 为准。

## 写入类接口

### CreateGeneratedContent（保存文档）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| Title | string | 是 | 标题 |
| Content | string | 是 | 正文，富文本 |
| TaskId | string | 是（见下方注意） | 会话任务标识，相同 TaskId 表示同一组对话 |
| ContentText | string | 否 | 正文，纯文本 |
| ContentDomain | string | 否 | 内容领域，如 `government` |
| Prompt | string | 否 | 最后一次生成使用的提示词 |
| Uuid | string | 否 | 溯源 UUID |
| Keywords | array\<string\> | 否 | 关键词列表 |

返回 `Data` 为 `long`，即新建文档的 `Id`，后续更新/导出均依赖该值。

> **注意**：`TaskId` 在保存接口中标注为「必填=是」，但参数说明写明「默认无需填写，系统将自动生成」，而 [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) 中同名字段为「否」。建议按「可选」处理：需要串联多轮会话时显式传入同一 TaskId，否则交由系统生成。

### UpdateGeneratedContent（更新文档）

必填 `AgentKey` + `Id`（long）；可选 `Title`、`Content`（富文本）、`ContentText`（纯文本）、`Prompt`、`Keywords`。返回 `Data` 为 `boolean`。详见 [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md)。

注意该接口**不支持**修改 `ContentDomain`、`TaskId`、`Uuid`，这些字段仅在创建时写入。

### DeleteGeneratedContent（删除文档）

必填 `AgentKey` + `Id`，返回 `Data` 为 `boolean`。删除不可逆，建议删除前先用 GetGeneratedContent 确认目标文档。

## 读取类接口

### GetGeneratedContent

必填 `AgentKey` + `Id`。`Data` 为对象，主要字段：

- 内容：`Title`、`Content`（富文本）、`ContentText`（纯文本）、`Prompt`
- 归属：`TaskId`（会话任务标识）、`ContentDomain`、`DeviceId`、`Uuid`（溯源标识）
- 关键词：`KeywordList`（array）与 `Keywords`（JSON 字符串，如 `["教师","乡村"]`）
- 审计：`IgnoreContentAuditWords`（审核忽略词，JSON 字符串）
- 时间/人：`CreateTime`、`UpdateTime`（`yyyy-MM-dd HH:mm:ss`）、`CreateUser`、`UpdateUser`

> **注意**：[GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) 的参数表将 `CreateUser`/`UpdateUser`/`IgnoreContentAuditWords` 声明为 string，但示例 JSON 中分别返回数字与数组。反序列化时请做兼容处理（宽松类型或先按原始 JSON 解析）。此外该文档仅列出 `media`/`government` 两种 ContentDomain，实际枚举应以列表接口为准（见下文）。

### ListGeneratedContents

检索参数（除 `AgentKey` 外全部可选）：

| 参数 | 说明 |
| --- | --- |
| TaskId | 按会话任务过滤 |
| StartTime / EndTime | 时间区间，格式 `2024-01-04 11:46:07` |
| Title | 标题内容 |
| Query | 关键词，支持标题与正文模糊搜索 |
| ContentDomain | 创作类型分类，见枚举 |
| DataType | 数据类型筛选，见枚举 |
| Current | 当前页码，示例 1 |
| Size | 每页条数，默认 10 |

返回顶层含 `Current`、`Size`、`Total` 分页信息，`Data` 为文档对象数组。列表项字段与 Get 接口基本一致，额外包含：

- `FileKey`：文件唯一标识，形如 `oss://default/oss-bucket-name/aimiaobi/.../1.docx`
- `FileAttr`：`FileName`、`Width`、`Height`、`TmpUrl`（视频临时访问 URL，**1 小时过期**）

## 导出类接口

平台提供两条导出路径：

**1）同步导出 —— ExportGeneratedContent**

入参 `AgentKey` + `Id`，`Data` 为 `string`。原始文档未明确该字符串的语义（示例值为 `xxx`），若需要确定性的文件下载地址，建议使用异步 Word 导出链路。参见 [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md)。

**2）异步 Word 导出 —— GenerateExportWordTask + FetchExportWordTask**

调用流程：

1. `GenerateExportWordTask(AgentKey, GeneratedContentId)` → 返回 `Data.TaskId`。注意此处文档 ID 的参数名是 `GeneratedContentId`（integer），而非其他接口的 `Id`（long）。
2. 以该 `TaskId` 轮询 `FetchExportWordTask(AgentKey, TaskId)`。
3. 当 `Data.TaskStats == SUCCESSED` 时，从 `Data.FileUrl` 下载文件；`FAILED`/`CANCELLED` 时终止轮询并做失败处理。

任务状态枚举（`TaskStats`）：`PENDING` 待执行、`RUNNING` 执行中、`SUCCESSED` 成功、`SUSPENDED` 暂停、`FAILED` 失败、`CANCELLED` 取消。注意成功态拼写为 `SUCCESSED`（非 `SUCCESS`/`SUCCEEDED`），字符串比较时不要写错。

> **注意**：[FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) 将 `TaskId` 标为「必填=否」，但不传任务 ID 无法定位结果，实践中应视为必填；其示例 `FileUrl` 为 `http://xxx/xxx.xls`，与「导出 Word」的接口语义不符，属示例残留。另外该文档的 `TaskStats` 示例值直接把枚举说明整段填入，真实响应只会是单个枚举值。

> **注意**：[GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) 的请求语法仅给出 `POST HTTP/1.1`（缺少路径），且授权访问级别标为 `get` 而实际为创建任务的写操作。请以 OpenAPI Explorer 生成的 SDK 为准，不要手工拼接请求行；配置 RAM 策略时按文档给出的 `get` 级别声明 Action 即可。

## 枚举参考

**ContentDomain（内容领域 / 创作类型）**

| 值 | 含义 |
| --- | --- |
| media | 传媒写作 |
| government | 政府公文 / 政务写作 |
| office | 办公写作 |
| market | 营销写作 |
| custom | 自定义写作 |
| commentGenerate | 观点生成 |

**DataType（列表筛选的数据类型）**

`plainText`、`richText`、`html`、`pdf`、`word`、`excel`、`csv`、`image`、`video`、`audio`。

## 限制与注意事项

- **数据隔离**：所有读写都必须携带正确的 `AgentKey`，跨业务空间无法访问文档；`Id` 仅在所属业务空间内唯一。
- **富文本与纯文本双写**：`Content` 与 `ContentText` 建议同时写入，前者用于渲染与导出，后者用于 `Query` 模糊搜索与纯文本场景；只写其一会影响检索或展示效果。
- **关键词字段不对称**：写入用 `Keywords`（array），读取同时返回 `KeywordList`（array）与 `Keywords`（string/JSON 字符串），客户端需按接口方向选择字段。
- **临时链接时效**：列表返回的 `FileAttr.TmpUrl` 1 小时过期，不可持久化缓存；需要长期访问请保存 `FileKey` 并重新获取。
- **异步导出需轮询**：不要期望 `GenerateExportWordTask` 直接返回文件；应设置轮询间隔与超时上限，并对 `SUSPENDED` 状态做兜底（避免无限等待）。
- **分页默认值**：`Size` 默认 10，批量拉取时需显式设置并结合 `Total` 翻页。
- **iframe 集成**：全妙产品支持 iframe 嵌入，若走前端嵌入方案而非纯 API 集成，参见「客户对接_全妙公有云 iframe 定制方案」。
- **变更历史**：接口字段可能随版本调整，接入前建议核对 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/<接口名>#workbench-doc-change-demo`。

## 来源文档

- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)


