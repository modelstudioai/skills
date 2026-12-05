# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本下「文档管理」目录的全部 API，覆盖创作文章的保存、查询、更新、删除与导出。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填参数，返回结构统一包含 `Code`、`Data`、`HttpStatusCode`、`Message`、`RequestId`、`Success` 六个字段。完整接口清单见 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md)。

## 接口总览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateGeneratedContent | 保存文档（支持富文本） | `aimiaobi:CreateGeneratedContent` | create |
| GetGeneratedContent | 获取单篇文档 | `aimiaobi:GetGeneratedContent` | get |
| ListGeneratedContents | 分页查询文档列表 | `aimiaobi:ListGeneratedContents` | list |
| UpdateGeneratedContent | 更新文档 | `aimiaobi:UpdateGeneratedContent` | update |
| DeleteGeneratedContent | 删除文档 | `aimiaobi:DeleteGeneratedContent` | delete |
| ExportGeneratedContent | 同步导出文档 | `aimiaobi:ExportGeneratedContent` | get |
| GenerateExportWordTask | 创建 Word 异步导出任务 | `aimiaobi:GenerateExportWordTask` | get |
| FetchExportWordTask | 轮询异步导出任务结果 | `aimiaobi:FetchExportWordTask` | get |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 关键概念与公共参数

- **AgentKey**：业务空间唯一标识，所有接口必填，示例形如 `xxxxx_p_efm`。
- **Id**：文档唯一标识（long）。由 `CreateGeneratedContent` 返回的 `Data` 值获得，后续 Get / Update / Delete / Export 均以此定位文档。
- **TaskId**：会话任务唯一标识（string）。默认无需填写，系统自动生成；多次调用传入相同 `TaskId` 表示这些任务属于同一组对话。注意它与异步导出任务返回的 `TaskId` 语义不同。
- **ContentDomain**：内容领域枚举，取值 `media`（传媒）、`government`（政务）、`office`（办公写作）、`market`（营销写作）、`custom`（自定义写作）、`commentGenerate`（观点生成）。
- **Content / ContentText**：分别为富文本正文与纯文本正文，建议同时写入以便检索与导出。

> **注意**：[GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) 中 `ContentDomain` 仅列出 `media`、`government` 两种取值，而 [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) 给出了完整的 6 种枚举。请以列表接口的枚举为准，Get 文档的说明可能未同步更新。

## 文档 CRUD

### 保存文档

参见 [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md)。

必填：`AgentKey`、`TaskId`、`Title`、`Content`。
选填：`Prompt`（最后一次生成的提示词）、`ContentDomain`、`ContentText`、`Uuid`（溯源 UUID）、`Keywords`（字符串数组）。

返回 `Data` 为 long 型文档 ID（示例 `42`），需持久化以供后续操作使用。

> **注意**：该文档一方面标注 `TaskId` 为必填，另一方面在说明中写「TaskId 默认无需填写，系统将自动生成」。实际集成时建议显式生成并复用 `TaskId` 以维持会话分组，不要依赖自动填充行为。此外其正常返回示例中 `Code` 为 `success` 但 `Success` 为 `false`，示例自相矛盾，判断成功与否应以 `Success` 字段为准。

### 获取与更新

- `GetGeneratedContent`：入参 `AgentKey` + `Id`。返回体除正文、标题、关键词外，还包含 `CreateTime`/`UpdateTime`、`CreateUser`/`UpdateUser`、`DeviceId`、`Uuid` 以及 `IgnoreContentAuditWords`（审核忽略词的 JSON 字符串）。
- `UpdateGeneratedContent`：入参 `AgentKey` + `Id` 必填，`Title`、`Content`、`ContentText`、`Prompt`、`Keywords` 均为选填，按需增量更新。返回 `Data` 为 boolean。

> **注意**：`CreateUser`/`UpdateUser` 在参数表中标注为 string（示例 `"1"`），但 JSON 示例中为数字 `1`。反序列化时应做兼容处理。同样，`Keywords` 在 Get 返回中是 JSON 字符串（如 `"[\"教师\",\"乡村\"]"`），而 `KeywordList` 才是数组，二者不要混用。

### 删除文档

`DeleteGeneratedContent` 入参 `AgentKey` + `Id`，返回 `Data` 为 boolean。

> **注意**：其「正常返回示例」中 `Code` 为 `DataNotExists`、`Message` 为「数据不存在」，却同时给出 `Success: true`、`Data: true`。该示例实为异常场景，不能作为成功判据；删除不存在的文档时应检查 `Code`。

### 列表查询

`ListGeneratedContents` 支持以下筛选与分页参数（均选填）：

| 参数 | 说明 |
| --- | --- |
| `TaskId` | 按会话任务过滤 |
| `StartTime` / `EndTime` | 时间范围，格式 `2024-01-04 11:46:07` |
| `Title` | 标题内容 |
| `Query` | 标题与正文模糊搜索 |
| `ContentDomain` | 内容领域枚举 |
| `DataType` | 数据类型：`plainText`/`richText`/`html`/`pdf`/`word`/`excel`/`csv`/`image`/`video`/`audio` |
| `Current` / `Size` | 页码 / 每页条数，`Size` 默认 10 |

返回顶层含 `Current`、`Size`、`Total` 用于分页；`Data` 为文档对象数组，字段与 Get 基本一致，额外提供 `FileKey`（OSS 路径）与 `FileAttr`（`FileName`、`Width`、`Height`、`TmpUrl`）。其中 `TmpUrl` 为临时访问地址，**1 小时后过期**，不可长期缓存或落库。

## 文档导出

平台提供两条导出路径：

1. **同步导出** — `ExportGeneratedContent`，入参 `AgentKey` + `Id`，`Data` 直接返回字符串结果。适合小体量、即时获取的场景。
2. **异步 Word 导出** — 先调 [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) 创建任务，再用 [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) 轮询。

典型流程：

```text
CreateGeneratedContent → Data(文档 Id)
        ↓
GenerateExportWordTask(AgentKey, GeneratedContentId=Id) → Data.TaskId
        ↓
FetchExportWordTask(AgentKey, TaskId) 轮询
        ↓
TaskStats == SUCCESSED → 下载 Data.FileUrl
```

`GenerateExportWordTask` 的文档标识参数名为 **`GeneratedContentId`（integer）**，而非其他接口的 `Id`（long），传参时需注意区分。

`FetchExportWordTask` 返回 `Data.TaskStats` 与 `Data.FileUrl`，任务状态枚举：

| 状态 | 含义 |
| --- | --- |
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELLED` | 取消 |

> **注意**：`FetchExportWordTask` 文档中 `TaskId` 标注为「否」（非必填），但不传 `TaskId` 无法定位具体任务，实践中应始终传入 `GenerateExportWordTask` 返回的值。另外该接口示例的 `FileUrl` 为 `http://xxx/xxx.xls`（Excel 后缀），与「导出 Word」的接口语义不符，属示例占位值，实际后缀以返回为准。

## 使用方式与限制

- **调试**：所有接口均可在 OpenAPI Explorer 中直接运行，免去签名计算，并可自动生成 SDK 代码示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateGeneratedContent`。
- **请求方法**：`GenerateExportWordTask` 明确为 `POST`；其余接口文档未给出请求语法段，建议统一按 OpenAPI Explorer 生成的 SDK 调用，避免手写签名与方法不匹配。
- **权限**：需在 RAM 策略的 `Action` 中授予对应 `aimiaobi:*` 权限；由于不支持资源级授权，授权粒度只能到「全部资源」，无法按 `AgentKey` 或文档 ID 做隔离，多租户场景需在应用层自行校验归属。
- **成功判定**：优先使用 `Success` 布尔值，并结合 `Code` 排除 `NoData`、`DataNotExists` 等业务态；`HttpStatusCode` 为 200 不代表业务成功。
- **错误码**：统一查阅[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **前端集成**：全妙产品支持 iframe 嵌入，若只需界面级接入而非 API 编排，可参考「客户对接_全妙公有云 iframe 定制方案」，无需自行实现文档管理逻辑。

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


