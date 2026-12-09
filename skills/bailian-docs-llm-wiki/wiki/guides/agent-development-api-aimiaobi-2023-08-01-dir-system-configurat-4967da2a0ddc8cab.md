# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本页面汇总 AiMiaoBi（AI 妙笔）`2023-08-01` 版本 API 中「系统配置 - 干预配置」目录下的全部接口，用于对问答与写作场景的输入/输出进行人工干预管理。干预配置支持按规则匹配用户 query 或模型结果，并返回预设回复，适用于内容安全兜底、FAQ 定向回答等场景。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填参数，通过阿里云 OpenAPI 调用。

## 功能概览

根据 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) 目录文档，该模块共包含 15 个接口，按职责可分为四类：

| 分类 | 接口 | 说明 |
| --- | --- | --- |
| 干预项查询 | ListInterveneCnt / ListIntervenes | 统计各命名空间干预项数量；分页列出干预项 |
| 干预项导入导出 | ImportInterveneFile / ImportInterveneFileAsync / GetInterveneTemplateFileUrl / ExportIntervenes / ClearIntervenes | 同步/异步文件导入、模板下载、全量导出、全量清除 |
| 导入任务管理 | ListInterveneImportTasks / GetInterveneImportTaskInfo | 查询导入任务列表及单任务进度 |
| 规则与全局回复 | InsertInterveneRule / ListInterveneRules / GetInterveneRuleDetail / DeleteInterveneRule / InsertInterveneGlobalReply / GetInterveneGlobalReply | 干预规则的增删查，以及全局兜底回复的设置与读取 |

## 关键概念与参数

### AgentKey（必填）

所有接口的公共必填参数，标识业务空间，获取方式参见百炼文档「获取 AccessKey、AppId 与 AgentKey」。示例格式如 `xxxxx_p_efm`、`xxx_p_beebot_public`。

### 干预类型（InterveneType）

在 [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) 与 InsertInterveneRule 中定义：

| 值 | 含义 |
| --- | --- |
| 0 | 相似问干预项 |
| 1 | 关键词表达式干预项 |
| 2 | 正则表达式干预项 |
| 3 | 关键词库干预项 |
| 4 | URL 干预 |

> **注意**：`InterveneType` 字段在不同接口中语义不同。在 ListIntervenes / InsertInterveneRule 的干预配置项中表示上表的匹配类型；而在 ListInterveneRules 的规则级返回中，`InterveneType` 表示生效方式（0-永久生效，1-按时间生效），对应 InsertInterveneRule 中的 `EffectConfig.EffectType`。开发时请以具体接口的字段定义为准。

### 命名空间（Namespace / NamespaceList）

标识干预作用的环节，常见枚举值：

- `namespace_qa_query`：问答输入干预
- `namespace_qa_result`：问答结果干预
- `namespace_writing_query`：写作输入干预
- `namespace_writing_result`：写作结果干预

InsertInterveneRule 和 GetInterveneRuleDetail 的 `NamespaceList` 还额外支持 `namespace_qa_article`（问答参考）、`namespace_writing_article`（写作参考）、`namespace_writing_image`（智能配图）。

> **注意**：AnswerConfig 中的 `Namespace` 枚举仅包含上述 4 个基础值，而规则级 `NamespaceList` 支持 7 个值，两者范围不一致，配置答案时需使用基础 4 值。

### 答案类型（AnswerType）

- `0`：统一回复（所有命中项返回同一内容）
- `1`：定向回复（按干预项分别配置回复）

## 使用方式

### 1. 创建干预规则

调用 [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md)，核心结构 `InterveneRuleConfig` 包含：

- `RuleName` / `RuleId`：规则名称与 ID（更新时传入已有 RuleId）
- `NamespaceList`：干预维度列表
- `EffectConfig`：`EffectType`（0-永久 / 1-按时间）+ `StartTime` / `EndTime`（格式 `yyyy-MM-dd HH:mm:ss`）
- `AnswerConfig[]`：每项含 `AnswerType`、`Message`、`Namespace`
- `InterveneConfigList[]`：干预项配置，每项含 `Query`、`InterveneType`、`OperationType`（0-新建 / 1-更新 / 2-删除）、`Id`

返回 `Data.RuleId` 供后续查询/删除使用。配套接口：ListInterveneRules（分页列出）、GetInterveneRuleDetail（按 RuleId 查详情）、DeleteInterveneRule（按 RuleId 删除，返回 TaskId 与 FailIdList）。

### 2. 批量导入干预项

推荐流程：

1. 调用 GetInterveneTemplateFileUrl 获取 `.xls` 模板下载地址；
2. 按模板填写后，通过 `FileUrl`（文件 URL）或 `FileKey`（OSS key）+ `DocName` 提交导入：
   - 小批量用 ImportInterveneFile（同步）；
   - 大批量用 [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md)，返回 `TaskId`；
3. 用 GetInterveneImportTaskInfo（传 TaskId）或 ListInterveneImportTasks 轮询进度。任务状态枚举：`0`-结束、`1`-进行中、`2`-错误、`3`-超时，`Percentage` 为完成百分比。

导入返回的 `FailIdList` 列出失败条目 ID，需检查后重新导入。ExportIntervenes 可导出全量干预内容为文件 URL；ClearIntervenes 清空当前 AgentKey 下所有干预项（delete 级别操作，谨慎调用）。

### 3. 设置全局兜底回复

调用 InsertInterveneGlobalReply，传入 `ReplyMessagList[]`（每项含 `Message` 与 `ReplyType`，ReplyType 取四个基础 namespace 值），例如设置 `namespace_qa_query` 的回复为「抱歉，问题我无法回答」。用 GetInterveneGlobalReply 读取当前配置。

### 4. 查询与统计

- ListInterveneCnt：按 `namespace` + `interfereType` 返回各类干预项数量（`CntList`），支持分页；
- ListIntervenes：支持按 `RuleId`、`Query`、`InterveneType` 过滤，分页返回干预项 `Id` 与 `Query`。

## 权限与调用

- 所有接口均通过 RAM 授权，Action 格式为 `aimiaobi:<接口名>`，资源类型为「全部资源」（不支持资源级授权），无条件关键字与关联操作。访问级别：查询类为 `list`/`get`，写入类为 `create`，DeleteInterveneRule 与 ClearIntervenes 为 `delete`。
- 可在 OpenAPI Explorer（`api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`）在线调试并自动生成 SDK 示例代码。
- 错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 限制与注意事项

- 分页参数 `PageIndex` / `PageSize` 均为可选，建议显式传入以控制返回规模。
- 写操作（导入、清除、删除规则）多为异步任务模式，返回 `TaskId` 后应轮询任务状态确认最终结果，不能仅凭 HTTP 200 判定成功；同时检查响应体的 `Success` 与 `Data.FailIdList`。
- 外层 `Code` 为字符串状态码（如 `"success"`），`Data.Code` 为干预服务内部整型状态码（如 `200`），二者需分别判断。

> **注意**：部分文档存在字段类型与示例不一致的情况：ListIntervenes 的 `RuleId` 声明为 long 但示例值为字符串 `mqtt_outRule_1679019634514`；ListInterveneRules 的 `RuleId` 示例为 `mr-iuo9pi9w555phfbb`；多个接口返回参数表中 `Code` 声明为 string 而 JSON 示例为数字 `0`。建议以实际接口返回为准做兼容解析。

> **注意**：ListInterveneImportTasks 文档标注「当前 API 暂无授权信息透出」，与其他接口的 RAM 授权说明不一致，接入 RAM 策略时建议先验证该接口权限行为。另外 GetInterveneImportTaskInfo 中关于「TaskId 相同表示同一组对话」的说明疑似复用自会话类接口模板，在导入任务场景下 TaskId 即导入任务的唯一标识。

## 来源文档

- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
- [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getintervenetemplatefileurl)
- [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefileasync)
- [ClearIntervenes - 清除所有干预项](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-clearintervenes)
- [GetInterveneGlobalReply - 获得干预全局回复内容](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneglobalreply)
- [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenerules)
- [ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listinterveneimporttasks)
- [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertintervenerule)
- [DeleteInterveneRule - 删除干预规则](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteintervenerule)
- [ExportIntervenes - 导出干预项内容](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportintervenes)
- [GetInterveneRuleDetail - 获得干预规则的详情](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneruledetail)
- [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneimporttaskinfo)


