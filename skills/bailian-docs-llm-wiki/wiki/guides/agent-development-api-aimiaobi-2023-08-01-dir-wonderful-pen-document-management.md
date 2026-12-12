# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本下「文档管理」目录的 8 个 OpenAPI，覆盖妙笔创作文章的保存、查询、更新、删除与导出。所有接口以 `AgentKey`（业务空间唯一标识）做数据隔离，文档主键为 `Id`（long），会话维度主键为 `TaskId`（string）。导出分为同步返回和异步任务两条链路，异步链路需轮询任务状态获取文件 URL。

## 接口总览

目录索引见 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md)。

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateGeneratedContent | 保存文档（支持富文本） | `aimiaobi:CreateGeneratedContent` | create |
| GetGeneratedContent | 获取单篇文档 | `aimiaobi:GetGeneratedContent` | get |
| ListGeneratedContents | 分页查询文档列表 | `aimiaobi:ListGeneratedContents` | list |
| UpdateGeneratedContent | 更新文档 | `aimiaobi:UpdateGeneratedContent` | update |
| DeleteGeneratedContent | 删除文档 | `aimiaobi:DeleteGeneratedContent` | delete |
| ExportGeneratedContent | 导出文档（同步返回字符串数据） | `aimiaobi:ExportGeneratedContent` | get |
| GenerateExportWordTask | 创建 Word 导出异步任务 | `aimiaobi:GenerateExportWordTask` | get |
| FetchExportWordTask | 获取异步导出任务结果 | `aimiaobi:FetchExportWordTask` | get |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 通用约定

- **AgentKey**：所有接口必填，业务空间唯一标识，示例 `xxxxx_p_efm`。获取方式参见阿里云文档「获取 AccessKey、AppId 与 AgentKey」。
- **公共返回字段**：`Code`（状态码）、`Message`（错误说明）、`HttpStatusCode`、`RequestId`、`Success`（boolean）。业务数据在 `Data` 中，类型随接口变化：
  - Create：`Data` 为 long（新建文档 Id）
  - Update / Delete：`Data` 为 boolean
  - Get：`Data` 为 object
  - List：`Data` 为 array\<object\>，并额外返回 `Current`、`Size`、`Total`
  - Export：`Data` 为 string
  - GenerateExportWordTask：`Data.TaskId`；FetchExportWordTask：`Data.FileUrl` + `Data.TaskStats`
- **调试**：可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<Action>`）直接运行并生成 SDK 示例，免去签名计算。
- **错误码**：统一参见 AiMiaoBi 2023-08-01 错误中心。

> **注意**：多篇文档的「正常返回示例」中示例值互相矛盾，例如 [CreateGeneratedContent - 保存文档](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-creategeneratedcontent.md) 示例为 `Code: success` 但 `Success: false`；[DeleteGeneratedContent - 删除文档](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-deletegeneratedcontent.md) 示例为 `Code: DataNotExists`、`Message: 数据不存在` 却 `Success: true`。这些是文档占位示例，**不要**据此推断字段语义；实际判断成功请以 `Success` 与 `HttpStatusCode` 为准，并结合 `Code`/`Message` 处理异常。

## 关键参数

### 写入：CreateGeneratedContent

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| TaskId | string | 是 | 会话任务标识；相同 TaskId 表示同一组对话 |
| Title | string | 是 | 标题 |
| Content | string | 是 | 正文（富文本） |
| ContentText | string | 否 | 正文（纯文本） |
| ContentDomain | string | 否 | 内容领域，如 `government` |
| Prompt | string | 否 | 最后一次生成的提示词 |
| Uuid | string | 否 | 溯源 UUID |
| Keywords | array\<string\> | 否 | 关键词列表（元素字段名 `Keyword`） |

> **注意**：`TaskId` 在参数表中标记为「必填=是」，但同一行的说明写「默认无需填写，系统将自动生成」。二者矛盾，建议调用方显式生成并传入 `TaskId`（便于把多轮创作归入同一会话），不要依赖自动生成功能。

### 更新：UpdateGeneratedContent

必填 `AgentKey` + `Id`（long）；可选 `Title`、`Content`（富文本）、`ContentText`（纯文本）、`Prompt`、`Keywords`。该接口不支持修改 `ContentDomain`、`TaskId`、`Uuid`。

### 读取：GetGeneratedContent / ListGeneratedContents

单篇查询必填 `AgentKey` + `Id`。返回的文档对象主要字段：

- 内容：`Title`、`Content`（富文本）、`ContentText`（纯文本）、`ContentDomain`
- 会话与溯源：`TaskId`、`Uuid`、`Prompt`、`DeviceId`
- 关键词：`KeywordList`（array\<string\>）与 `Keywords`（JSON 字符串，如 `["教师","乡村"]`）
- 审计与时间：`CreateTime`、`UpdateTime`、`CreateUser`、`UpdateUser`（格式 `2024-01-04 11:46:07`）
- 仅 Get 返回：`IgnoreContentAuditWords`（审核忽略词对象列表，JSON 字符串）
- 仅 List 返回：`FileKey`（如 `oss://.../1.docx`）、`FileAttr`（`FileName`、`Width`、`Height`、`TmpUrl`）

[ListGeneratedContents - 获取文档列表](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-listgeneratedcontents.md) 的筛选与分页参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| TaskId | string | 按会话任务过滤 |
| StartTime / EndTime | string | 时间区间，`yyyy-MM-dd HH:mm:ss` |
| Title | string | 标题内容 |
| Query | string | 关键词，支持标题与正文模糊搜索 |
| ContentDomain | string | 创作类型分类，见下方枚举 |
| DataType | string | 数据类型筛选：`plainText`、`richText`、`html`、`pdf`、`word`、`excel`、`csv`、`image`、`video`、`audio` |
| Current | integer | 当前页码 |
| Size | integer | 每页条数，默认 10 |

`ContentDomain` 枚举：`media`（传媒写作）、`government`（政府公文写作）、`office`（办公写作）、`market`（营销写作）、`custom`（自定义写作）、`commentGenerate`（观点生成）。

> **注意**：[GetGeneratedContent - 获取文档](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-getgeneratedcontent.md) 中 `ContentDomain` 仅描述 `media`/`government` 两种，属于旧描述；请以 ListGeneratedContents 的 6 项枚举为准。另外 `CreateUser`/`UpdateUser` 声明为 string，但示例 JSON 中为数字（`1`、`123`），解析时应做兼容处理。

### 导出：同步与异步

- **ExportGeneratedContent**：必填 `AgentKey` + `Id`，`Data` 为 string，一次调用直接返回业务数据。
- **GenerateExportWordTask**：必填 `AgentKey` + `GeneratedContentId`（integer，文档唯一标识），返回 `Data.TaskId`。请求语法为 `POST`。
- **FetchExportWordTask**：必填 `AgentKey`，`TaskId` 传入上一步返回的任务 ID，返回 `Data.FileUrl` 与 `Data.TaskStats`。

`TaskStats` 取值：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。注意成功态拼写为 `SUCCESSED`，不是 `SUCCEEDED`。

> **注意**：[FetchExportWordTask - 获取导出文档任务结果](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-fetchexportwordtask.md) 将 `TaskId` 标为「必填=否」，但缺少任务 ID 无法定位结果，实际调用必须传入；其示例 `FileUrl` 为 `http://xxx/xxx.xls`，与「导出 Word」的语义不一致，属示例占位，实际返回格式以任务产物为准。此外 `GenerateExportWordTask` 是创建任务的写操作，但授权表中访问级别标为 `get`，配置 RAM 策略时按文档给出的 Action 名授权即可。

## 使用方式

### 典型流程

1. 创作完成后调用 `CreateGeneratedContent` 保存文章，记录返回的 `Data`（文档 Id）与传入的 `TaskId`。
2. 需要修改时调用 `UpdateGeneratedContent`（传 `Id`）；回显编辑页用 `GetGeneratedContent`。
3. 历史列表页用 `ListGeneratedContents`，通过 `TaskId`/`Query`/`ContentDomain`/时间区间筛选，`Current` + `Size` 分页。
4. 导出 Word：`GenerateExportWordTask`（传 `GeneratedContentId`）→ 拿到 `TaskId` → 轮询 `FetchExportWordTask` 直到 `TaskStats` 为 `SUCCESSED`，取 `FileUrl` 下载；`FAILED`/`CANCELLED` 时终止并提示。
5. 不再需要的文档用 `DeleteGeneratedContent` 清理。

### 异步导出伪代码

```python
task_id = generate_export_word_task(AgentKey=agent_key,
                                    GeneratedContentId=doc_id)["Data"]["TaskId"]

while True:
    data = fetch_export_word_task(AgentKey=agent_key, TaskId=task_id)["Data"]
    state = data["TaskStats"]
    if state == "SUCCESSED":
        download(data["FileUrl"])
        break
    if state in ("FAILED", "CANCELLED"):
        raise RuntimeError(f"export task {task_id} {state}")
    time.sleep(2)  # PENDING / RUNNING / SUSPENDED 继续等待
```

### 集成方式

除 OpenAPI 直连外，全妙产品支持 iframe 嵌入，参见「客户对接_全妙公有云 iframe 定制方案」，适合把妙笔创作与文档管理界面直接嵌入自有系统。

## 限制和注意事项

- **数据隔离**：`AgentKey` 决定可见数据范围，跨业务空间无法通过 `Id` 访问他人文档。
- **权限粒度**：全部接口只支持「全部资源」授权，无法按文档或业务空间做资源级 RAM 限制，需在应用层自行做权限校验。
- **主键类型不一致**：`CreateGeneratedContent` 返回 `Data` 为 long；`Get/Update/Delete/Export` 的 `Id` 为 long；而 `GenerateExportWordTask` 的 `GeneratedContentId` 声明为 integer。传递大 Id 时注意 SDK 的整型宽度。
- **富文本与纯文本双字段**：`Content` 为富文本、`ContentText` 为纯文本，二者需调用方自行保持一致，接口不会自动互转。
- **关键词双表示**：写入用 `Keywords`（array），读取同时返回 `KeywordList`（array）和 `Keywords`（JSON 字符串），解析时区分接口方向。
- **临时 URL 有效期**：列表返回的 `FileAttr.TmpUrl` 为视频临时访问地址，**1 小时过期**，不可持久化缓存；`FileKey` 为 OSS 路径，需另行换取可访问链接。
- **异步任务无回调**：导出任务只能轮询 `FetchExportWordTask`，需自行控制轮询间隔与超时，并处理 `SUSPENDED` 状态长期不推进的情况。
- **删除不可逆**：`DeleteGeneratedContent` 返回 boolean，删除前应确认 `Id` 归属，接口无软删除/恢复说明。
- **示例值不可信**：多篇文档的示例 JSON 存在字段类型与语义不一致（详见上文各处「注意」），联调时以 OpenAPI Explorer 的实际返回为准。

## 来源文档

- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)


