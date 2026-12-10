# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本页面汇总 AiMiaoBi（AI 妙笔）`2023-08-01` 版本 API 中「系统配置 - 干预配置」目录下的全部 15 个接口，覆盖干预项的查询、导入导出、清除，以及干预规则和全局回复的管理。干预配置用于在问答与写作链路中对输入/输出进行人工兜底控制（如命中敏感问题时返回固定话术），所有接口均以 `AgentKey`（业务空间唯一标识）作为必填参数。完整接口清单见 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md)。

## 接口总览

| 分类 | 接口 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| 干预项查询 | ListInterveneCnt | `aimiaobi:ListInterveneCnt` | list |
| 干预项查询 | ListIntervenes | `aimiaobi:ListIntervenes` | list |
| 导入 | ImportInterveneFile（同步） | `aimiaobi:ImportInterveneFile` | create |
| 导入 | ImportInterveneFileAsync（异步） | `aimiaobi:ImportInterveneFileAsync` | create |
| 导入 | GetInterveneTemplateFileUrl | `aimiaobi:GetInterveneTemplateFileUrl` | get |
| 导入任务 | ListInterveneImportTasks | 暂无授权信息透出 | — |
| 导入任务 | GetInterveneImportTaskInfo | `aimiaobi:GetInterveneImportTaskInfo` | get |
| 导出 / 清除 | ExportIntervenes | `aimiaobi:ExportIntervenes` | list |
| 导出 / 清除 | ClearIntervenes | `aimiaobi:ClearIntervenes` | delete |
| 规则管理 | InsertInterveneRule | `aimiaobi:InsertInterveneRule` | create |
| 规则管理 | ListInterveneRules | `aimiaobi:ListInterveneRules` | list |
| 规则管理 | GetInterveneRuleDetail | `aimiaobi:GetInterveneRuleDetail` | get |
| 规则管理 | DeleteInterveneRule | `aimiaobi:DeleteInterveneRule` | delete |
| 全局回复 | InsertInterveneGlobalReply | `aimiaobi:InsertInterveneGlobalReply` | create |
| 全局回复 | GetInterveneGlobalReply | `aimiaobi:GetInterveneGlobalReply` | get |

除 ListInterveneImportTasks 外，所有接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字和关联操作。

## 核心概念与枚举值

### 干预类型（InterveneType）

在 [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) 与 InsertInterveneRule 中使用：

| 值 | 含义 |
| --- | --- |
| 0 | 相似问干预项 |
| 1 | 关键词表达式干预项 |
| 2 | 正则表达式干预项 |
| 3 | 关键词库干预项 |
| 4 | URL 干预 |

> **注意**：`InterveneType` 字段在不同接口中语义不同。在 ListIntervenes / InsertInterveneRule / GetInterveneRuleDetail 中表示上表的干预匹配类型；而在 ListInterveneRules 的返回结果中，同名文档描述为「0-永久生效 / 1-按时间生效」，实际对应的是生效方式（详情接口中该语义由 `EffectConfig.EffectType` 承载）。解析列表接口返回值时请以 GetInterveneRuleDetail 的结构为准。

### 命名空间（Namespace / NamespaceList）

决定干预作用于哪个环节：

- `namespace_qa_query`：问答输入干预
- `namespace_qa_result`：问答结果干预
- `namespace_writing_query`：写作输入干预
- `namespace_writing_result`：写作结果干预
- `namespace_qa_article`：问答参考（仅规则类接口支持）
- `namespace_writing_article`：写作参考（仅规则类接口支持）
- `namespace_writing_image`：智能配图（仅规则类接口支持）

> **注意**：全局回复接口（InsertInterveneGlobalReply / GetInterveneGlobalReply）的 `ReplyType` 仅支持前 4 个命名空间；规则的 `NamespaceList` 额外支持问答参考、写作参考、智能配图三个维度，但 `AnswerConfig.Namespace` 仍只列出前 4 个。

### 其他枚举

- **AnswerType**（答案类型）：`0` 统一回复，`1` 定向回复。
- **EffectType**（生效类型）：`0` 永久生效，`1` 按时间生效（需配合 `StartTime` / `EndTime`，格式 `yyyy-MM-dd HH:mm:ss`）。
- **OperationType**（干预配置项操作类型，InsertInterveneRule）：`0` 新建，`1` 更新，`2` 删除。
- **导入任务 Status**（GetInterveneImportTaskInfo）：`0` 结束，`1` 进行中，`2` 错误，`3` 超时。

## 关键参数说明

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`。获取方式参见阿里云文档「Get AccessKey AppId and AgentKey」。
- `PageIndex` / `PageSize`（integer，可选）：分页参数，用于 ListInterveneCnt、ListIntervenes、ListInterveneRules、ListInterveneImportTasks。

### 干预项查询

- **ListInterveneCnt**：仅需 `AgentKey` + 分页参数，返回 `Data.CntList`，每项包含 `namespace`、`interfereType`、`cnt`，用于按命名空间和干预类型统计数量。详见 [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md)。
- **ListIntervenes**：可按 `RuleId`（long）、`Query`（问题文本）、`InterveneType` 过滤，返回 `Data.InterveneList`（`Id` + `Query`）及 `TotalSize`。

### 文件导入

同步与异步导入的请求参数一致：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| DocName | string | 否 | 上传文件名，如 `import.xls` |
| FileUrl | string | 否 | 文件下载地址 |
| FileKey | string | 否 | 文件 OSS key |

两者均返回 `Data.TaskId` 和 `Data.FailIdList`（导入失败的干预项 Id 列表）。推荐流程：

1. 调用 GetInterveneTemplateFileUrl 获取模板文件地址（返回 `Data.FileUrl`，xls 格式）。
2. 按模板填写后，通过 `FileUrl` 或 `FileKey` 提交导入。小批量用 ImportInterveneFile（同步），大批量用 [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md)。
3. 用返回的 `TaskId` 调用 GetInterveneImportTaskInfo 轮询进度（`Percentage` 完成百分比、`Status` 状态），或用 ListInterveneImportTasks 分页查看全部任务。

> **注意**：GetInterveneImportTaskInfo 文档中对 `TaskId` 的说明写有「当后续任务填写的 TaskId 相同时，表示这些任务属于同一组对话」，该描述疑似从对话类接口复制而来，与导入任务场景不符；此处 `TaskId` 应理解为导入接口返回的任务唯一标识。

### 规则管理

[InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) 的核心结构为 `InterveneRuleConfig`：

```json
{
  "AgentKey": "xxxxx_p_efm",
  "InterveneRuleConfig": {
    "RuleName": "tf-test-rule",
    "RuleId": 2,
    "InterveneType": 0,
    "NamespaceList": ["namespace_qa_query"],
    "EffectConfig": {
      "EffectType": 1,
      "StartTime": "2023-03-28 06:04:29",
      "EndTime": "2023-03-28 06:04:29"
    },
    "AnswerConfig": [
      {
        "AnswerType": 0,
        "Namespace": "namespace_qa_query",
        "Message": "抱歉我无法回答"
      }
    ],
    "InterveneConfigList": [
      { "Id": "37249", "OperationType": 0, "Query": "早上好" }
    ]
  }
}
```

- 新建规则不传 `RuleId`，成功后返回 `Data.RuleId`；携带已有 `RuleId` 并通过 `InterveneConfigList[].OperationType`（0/1/2）可对规则下的干预项做增删改。
- ListInterveneRules 返回规则摘要（含 `Count`、`CreateTime`、`EffectTime`）；GetInterveneRuleDetail 按 `RuleId` 返回完整结构（含 `EffectConfig`）。
- DeleteInterveneRule 按 `RuleId` 删除，返回 `TaskId` 与 `FailIdList`。

### 全局回复

InsertInterveneGlobalReply 通过 `ReplyMessagList` 数组设置各命名空间的兜底回复：

```json
{
  "AgentKey": "xxx_efm",
  "ReplyMessagList": [
    { "ReplyType": "namespace_qa_query", "Message": "抱歉，问题我无法回答" }
  ]
}
```

GetInterveneGlobalReply 仅需 `AgentKey`，返回同结构的 `Data.ReplyMessagList`。注意字段名为 `ReplyMessagList`（原文如此，缺少一个 e），编码时不要写成 `ReplyMessageList`。

### 导出与清除

- **ExportIntervenes**：仅需 `AgentKey`，返回 `Data.FileUrl`（xls 文件下载地址），导出全部干预内容。
- **ClearIntervenes**：仅需 `AgentKey`，清除该业务空间下所有干预项，返回 `TaskId` 与 `FailIdList`。属 delete 级别操作且不可按条件筛选，调用前建议先 ExportIntervenes 备份。

## 使用方式

- 所有接口可在 OpenAPI Explorer 直接调试并自动生成 SDK 示例，入口统一为 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`。
- RAM 授权时在策略 `Action` 中填写 `aimiaobi:<接口名>`；由于均为「全部资源」授权，无法限定到单个业务空间。
- 通用返回结构：外层 `Code` / `HttpStatusCode` / `Message` / `RequestId` / `Success`，业务数据在 `Data` 中，部分接口的 `Data.Code` 为干预服务内部状态码（200 或 0）。判断成功建议以外层 `Success == true` 为准。
- 错误码统一参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制和注意事项

- `AgentKey` 为所有接口必填；缺失或错误将导致鉴权/定位业务空间失败。
- 导入文件为 xls 格式，务必先通过 GetInterveneTemplateFileUrl 获取官方模板；导入后检查 `FailIdList`，非空表示部分条目失败。
- 异步导入必须轮询任务状态（Status=0 才算结束），不要在提交后立即认为数据已生效。
- `RuleId` 声明类型为 long，但多个文档示例值给出的是字符串（如 `mqtt_outRule_1679019634514`、`mr-iuo9pi9w555phfbb`）。

> **注意**：多处原始文档存在类型与示例不一致的问题：① `RuleId`、`TaskId` 声明为 long/string 但示例混用数字与带前缀字符串；② 外层 `Code` 声明为 string，示例中却出现 `"success"`、`"0"`、`0` 三种取值；③ ListInterveneImportTasks 的 `Status` 声明为 integer 但示例值写作 `Success`。开发时应做宽松解析（字符串/数字兼容），并以线上实际返回为准。

- ListInterveneImportTasks 当前无 RAM 授权信息透出，若使用精细化权限策略需另行验证该接口的可调用性。
- ClearIntervenes 为全量删除，无按规则/命名空间的部分清除能力；如需精细删除请使用 DeleteInterveneRule 或 InsertInterveneRule 的 `OperationType=2`。

## 来源文档

- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefileasync)
- [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getintervenetemplatefileurl)
- [ClearIntervenes - 清除所有干预项](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-clearintervenes)
- [GetInterveneGlobalReply - 获得干预全局回复内容](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneglobalreply)
- [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenerules)
- [GetInterveneRuleDetail - 获得干预规则的详情](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneruledetail)
- [ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listinterveneimporttasks)
- [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertintervenerule)
- [DeleteInterveneRule - 删除干预规则](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteintervenerule)
- [ExportIntervenes - 导出干预项内容](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportintervenes)
- [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneimporttaskinfo)


