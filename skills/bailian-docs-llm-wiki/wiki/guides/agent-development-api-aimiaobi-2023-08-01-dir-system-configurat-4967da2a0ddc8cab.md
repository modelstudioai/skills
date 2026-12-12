# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 OpenAPI 中「系统配置 - 干预配置」目录下的 15 个接口，用于对问答/写作场景的输入与输出进行人工干预（相似问、关键词、正则、URL 等命中后返回指定回复）。所有接口均以业务空间标识 `AgentKey` 为必填参数，返回统一的 `PlainResult` 结构（`Code` / `Data` / `HttpStatusCode` / `Message` / `RequestId` / `Success`）。接口目录见 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md)。

## 接口清单与功能分组

| 分组 | 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 干预项查询 | [ListIntervenes](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) | 分页列出干预项，可按 `RuleId`/`Query`/`InterveneType` 过滤 | `aimiaobi:ListIntervenes` / list |
| 干预项查询 | [ListInterveneCnt](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) | 按 `namespace` + `interfereType` 维度统计干预项数量 | `aimiaobi:ListInterveneCnt` / list |
| 文件导入 | [GetInterveneTemplateFileUrl](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) | 获取导入模板（xls）下载地址 | `aimiaobi:GetInterveneTemplateFileUrl` / get |
| 文件导入 | [ImportInterveneFile](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) | 同步导入干预项文件 | `aimiaobi:ImportInterveneFile` / create |
| 文件导入 | [ImportInterveneFileAsync](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) | 异步导入，返回 `TaskId` | `aimiaobi:ImportInterveneFileAsync` / create |
| 任务查询 | [ListInterveneImportTasks](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) | 分页列出导入任务及进度 | 文档未透出授权信息 |
| 任务查询 | [GetInterveneImportTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) | 按 `TaskId` 查询单个任务状态/百分比 | `aimiaobi:GetInterveneImportTaskInfo` / get |
| 导出与清理 | [ExportIntervenes](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) | 导出全部干预内容，返回 `Data.FileUrl` | `aimiaobi:ExportIntervenes` / list |
| 导出与清理 | [ClearIntervenes](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) | 清除该业务空间下所有干预项（仅需 `AgentKey`） | `aimiaobi:ClearIntervenes` / delete |
| 全局回复 | [InsertInterveneGlobalReply](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) | 按 `ReplyType` 设置兜底回复文案 | `aimiaobi:InsertInterveneGlobalReply` / create |
| 全局回复 | [GetInterveneGlobalReply](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) | 读取全局回复列表 | `aimiaobi:GetInterveneGlobalReply` / get |
| 规则管理 | [InsertInterveneRule](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) | 新建/更新规则（含答案、生效期、干预项增删改） | `aimiaobi:InsertInterveneRule` / create |
| 规则管理 | [ListInterveneRules](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) | 分页列出规则 | `aimiaobi:ListInterveneRules` / list |
| 规则管理 | [GetInterveneRuleDetail](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) | 按 `RuleId` 查询规则详情 | `aimiaobi:GetInterveneRuleDetail` / get |
| 规则管理 | [DeleteInterveneRule](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) | 按 `RuleId` 删除规则 | `aimiaobi:DeleteInterveneRule` / delete |

所有已透出授权信息的接口资源类型均为「全部资源（`*`）」，不支持资源级授权，也无条件关键字与关联操作。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`、`xxx_p_beebot_public`。所有接口都必须传入。
- `PageIndex` / `PageSize`（integer，可选）：分页参数，示例值分别为 `1` / `10`（`ListInterveneImportTasks` 示例 `PageSize=20`）。
- 返回体：`Success`（boolean）为总体成功标志，`HttpStatusCode` 为 HTTP 状态码，`Data.Code` 为干预服务自身的状态码（示例中出现 `0` 与 `200` 两种），排查问题时需同时看这三层。

### 干预类型 `InterveneType`

用于 `ListIntervenes` 过滤和 `InsertInterveneRule.InterveneConfigList`：

| 值 | 含义 |
| --- | --- |
| 0 | 相似问干预项 |
| 1 | 关键词表达式干预项 |
| 2 | 正则表达式干预项 |
| 3 | 关键词库干预项 |
| 4 | URL 干预 |

### 干预维度 `Namespace` / `NamespaceList` / `ReplyType`

| 值 | 含义 | 出现位置 |
| --- | --- | --- |
| `namespace_qa_query` | 问答输入干预 | 全部接口 |
| `namespace_qa_result` | 问答结果干预 | 全部接口 |
| `namespace_writing_query` | 写作输入干预 | 全部接口 |
| `namespace_writing_result` | 写作结果干预 | 全部接口 |
| `namespace_qa_article` | 问答参考 | 仅规则的 `NamespaceList` |
| `namespace_writing_article` | 写作参考 | 仅规则的 `NamespaceList` |
| `namespace_writing_image` | 智能配图 | 仅规则的 `NamespaceList` |

> **注意**：`AnswerConfig.Namespace`、全局回复的 `ReplyType` 只枚举了前 4 个值，而 `InsertInterveneRule` / `GetInterveneRuleDetail` 的 `NamespaceList`（干预维度）额外支持 `namespace_qa_article`、`namespace_writing_article`、`namespace_writing_image`。即「可干预的维度」比「可配置回复文案的维度」更多，参考类/配图类维度不要期望能配置 `AnswerConfig`。

### 规则配置（InsertInterveneRule）

`InterveneRuleConfig` 对象包含：

- `RuleId`（long，可选）+ `RuleName`（string）：不传 `RuleId` 视为新建，返回 `Data.RuleId`。
- `AnswerConfig[]`：`AnswerType`（`0` 统一回复 / `1` 定向回复）、`Message`（回复文案）、`Namespace`。
- `EffectConfig`：`EffectType`（`0` 永久生效 / `1` 按时间生效）、`StartTime`、`EndTime`，时间格式 `yyyy-MM-dd HH:mm:ss`（如 `2023-03-28 06:04:29`）。
- `InterveneConfigList[]`：`Id`、`Query`（干预 query）、`InterveneType`、`OperationType`（`0` 新建 / `1` 更新 / `2` 删除）。同一接口即可完成规则下干预项的增删改。
- `NamespaceList[]`：规则作用的干预维度。

### 文件导入参数

`ImportInterveneFile` 与 `ImportInterveneFileAsync` 参数一致：`DocName`（如 `import.xls`）、`FileUrl`（可访问的文件地址）、`FileKey`（OSS key），三者均为可选，实际使用时至少提供 `FileUrl` 或 `FileKey` 之一。返回 `Data.TaskId` 与 `Data.FailIdList`（导入失败的干预项 id 列表）。

### 任务状态

`GetInterveneImportTaskInfo` 返回 `Data.Status`：`Status`（`0` 结束 / `1` 进行中 / `2` 错误 / `3` 超时）、`Percentage`（完成百分比）、`Msg`、`TaskId`、`TaskName`。`ListInterveneImportTasks` 的 `StatusList[]` 结构相同，另带 `PageIndex` / `PageSize` / `TotalSize`。

## 使用方式

所有接口可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<Action>`）直接调试并生成 SDK 示例，无需自行计算签名。

### 批量导入干预项

1. 调用 `GetInterveneTemplateFileUrl` 获取模板 xls，按模板填写干预 query 等内容。
2. 将文件上传至可访问地址或 OSS，调用 `ImportInterveneFileAsync`（大批量推荐）或 `ImportInterveneFile`（小批量），拿到 `TaskId`。
3. 轮询 `GetInterveneImportTaskInfo`，直到 `Status=0`（结束）；`Status=2/3` 表示错误/超时，需检查文件后重试。
4. 检查返回的 `FailIdList`，对失败项单独修正；用 `ListIntervenes` / `ListInterveneCnt` 校验落库结果。

### 规则化管理

1. `InsertInterveneRule` 创建规则：设置 `NamespaceList`、`AnswerConfig`、`EffectConfig`，并在 `InterveneConfigList` 中以 `OperationType=0` 添加干预项。
2. `ListInterveneRules` → `GetInterveneRuleDetail` 查看规则及其答案、生效期配置。
3. 再次调用 `InsertInterveneRule` 并带上 `RuleId`，用 `OperationType=1/2` 更新或删除规则下的干预项。
4. `DeleteInterveneRule` 删除整条规则；`ClearIntervenes` 清空整个业务空间的干预项。

### 兜底回复与备份

- 用 `InsertInterveneGlobalReply` 按 `ReplyType` 分别设置问答输入/结果、写作输入/结果的兜底文案（如「抱歉，问题我无法回答」），用 `GetInterveneGlobalReply` 回读确认。
- 变更前用 `ExportIntervenes` 导出 `FileUrl` 做备份，便于误操作后重新导入。

## 限制和注意事项

- `ClearIntervenes` 与 `DeleteInterveneRule` 为 delete 级别操作且不可撤销，`ClearIntervenes` 只需 `AgentKey` 即会清空全部干预项，生产环境务必先 `ExportIntervenes` 备份并做二次确认。
- 写操作（导入、插入规则、清空、删除）普遍返回 `TaskId` 与 `FailIdList`：`Success=true` 只代表请求被受理，不代表全部条目成功，必须检查 `FailIdList` 与任务状态。
- 干预项/规则数量上限、导入文件大小与行数限制、异步任务并发与保留时长在原始文档中均未说明，需以控制台配额或实测为准。
- 错误码统一参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：`Code` 字段在参数表中标注为 string，但多数示例里外层 `Code` 返回数字 `0`，另一些返回字符串 `"success"`；`Data.Code` 也存在 `0` 与 `200` 两种取值。客户端不要对 `Code` 做严格类型/取值断言，建议以 `Success` + `HttpStatusCode` 判定成败。

> **注意**：`RuleId` 声明为 long，但 `ListIntervenes` 的示例值为 `mqtt_outRule_1679019634514`、`ListInterveneRules` 的示例值为 `mr-iuo9pi9w555phfbb`（字符串形式），与 `GetInterveneRuleDetail` 示例 `100418` 不一致。以 long 型数值 id 为准，字符串示例疑为历史遗留。

> **注意**：同名字段语义在不同接口中不同——`ListIntervenes` / `InsertInterveneRule.InterveneConfigList` 的 `InterveneType` 表示干预类型（0~4），而 `ListInterveneRules` 返回的 `InterveneType`（0 永久生效 / 1 按时间生效）实际对应 `EffectConfig.EffectType`；`GetInterveneRuleDetail` 的 `InterveneType` 又回到 0~4 的干预类型语义。解析规则列表时不要直接复用干预项的枚举映射。

> **注意**：分页总数字段命名与释义不统一：`ListIntervenes` 用 `TotalSize`（文档写作「总页书」，应为总条数）、`ListInterveneCnt` 用 `PageCnt`（总页数）、`ListInterveneImportTasks` 的 `TotalSize` 标注为「总页数」但示例为 `0`。建议以实际返回数据校验分页逻辑，不要依赖字段描述。

> **注意**：`GetInterveneImportTaskInfo` 中 `TaskId` 的说明为「默认无需填写，系统将自动生成……相同 TaskId 表示同一组对话」，这段描述来自对话类接口，与导入任务查询场景不符；查询任务时应传入导入接口返回的 `TaskId`。此外 `ListInterveneImportTasks` 文档标注「当前 API 暂无授权信息透出」，RAM 子账号调用前需确认权限策略。

## 来源文档

- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
- [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefileasync)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [ClearIntervenes - 清除所有干预项](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-clearintervenes)
- [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getintervenetemplatefileurl)
- [GetInterveneGlobalReply - 获得干预全局回复内容](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneglobalreply)
- [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenerules)
- [ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listinterveneimporttasks)
- [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertintervenerule)
- [GetInterveneRuleDetail - 获得干预规则的详情](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneruledetail)
- [DeleteInterveneRule - 删除干预规则](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteintervenerule)
- [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneimporttaskinfo)
- [ExportIntervenes - 导出干预项内容](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportintervenes)


