# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 API 中「系统配置 - 干预配置」目录下的全部接口，用于对问答与写作场景的输入/输出进行规则化干预。干预体系由**干预项（Intervene）**、**干预规则（InterveneRule）**和**全局回复（GlobalReply）**三层构成，共 15 个接口，覆盖增删查改、批量导入导出与异步任务查询。完整接口清单见 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md)。

## 核心概念

| 概念 | 说明 |
| --- | --- |
| 干预项 | 单条匹配内容（Query），归属于某个 `InterveneType`（相似问 / 关键词 / 正则 / 关键词库 / URL） |
| 干预规则 | 将一组干预项与答案配置（`AnswerConfig`）、生效配置（`EffectConfig`）、命名空间（`NamespaceList`）绑定 |
| 全局回复 | 不依赖具体 Query 的兜底回复，按命名空间维度设置 |

### 干预类型（InterveneType）

| 值 | 含义 |
| --- | --- |
| 0 | 相似问干预项 |
| 1 | 关键词表达式干预项 |
| 2 | 正则表达式干预项 |
| 3 | 关键词库干预项 |
| 4 | URL 干预 |

### 命名空间（Namespace）

| 值 | 含义 | 出现位置 |
| --- | --- | --- |
| `namespace_qa_query` | 问答输入干预 | 全部接口 |
| `namespace_qa_result` | 问答结果干预 | 全部接口 |
| `namespace_writing_query` | 写作输入干预 | 全部接口 |
| `namespace_writing_result` | 写作结果干预 | 全部接口 |
| `namespace_qa_article` | 问答参考 | 仅规则的 `NamespaceList` |
| `namespace_writing_article` | 写作参考 | 仅规则的 `NamespaceList` |
| `namespace_writing_image` | 智能配图 | 仅规则的 `NamespaceList` |

> **注意**：`AnswerConfig.Namespace` 与全局回复的 `ReplyType` 只支持前 4 个命名空间；后 3 个（`*_article`、`writing_image`）仅在 [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) 和 GetInterveneRuleDetail 的 `NamespaceList`（干预维度）中出现，不要混用。

## 接口一览

### 干预项管理

| 接口 | RAM Action / 访问级别 | 关键参数 | 返回要点 |
| --- | --- | --- | --- |
| ListInterveneCnt | `aimiaobi:ListInterveneCnt` / list | `PageIndex`、`PageSize` | `Data.CntList[]`：`namespace` + `interfereType` + `cnt` |
| ListIntervenes | `aimiaobi:ListIntervenes` / list | `RuleId`、`Query`、`InterveneType`、分页 | `Data.InterveneList[]`：`Id`、`Query`；`TotalSize` |
| ImportInterveneFile | `aimiaobi:ImportInterveneFile` / create | `DocName`、`FileUrl`、`FileKey` | `TaskId`、`FailIdList` |
| ImportInterveneFileAsync | `aimiaobi:ImportInterveneFileAsync` / create | 同上 | 同上（异步执行） |
| GetInterveneTemplateFileUrl | `aimiaobi:GetInterveneTemplateFileUrl` / get | 仅 `AgentKey` | `Data.FileUrl`（xls 模板） |
| ExportIntervenes | `aimiaobi:ExportIntervenes` / list | 仅 `AgentKey` | `Data.FileUrl`（导出文件） |
| ClearIntervenes | `aimiaobi:ClearIntervenes` / delete | 仅 `AgentKey` | `TaskId`、`FailIdList` |

### 干预规则管理

| 接口 | RAM Action / 访问级别 | 关键参数 | 返回要点 |
| --- | --- | --- | --- |
| InsertInterveneRule | `aimiaobi:InsertInterveneRule` / create | `InterveneRuleConfig`（含 `RuleId`、`RuleName`、`AnswerConfig`、`EffectConfig`、`InterveneConfigList`、`NamespaceList`） | `Data.RuleId` |
| ListInterveneRules | `aimiaobi:ListInterveneRules` / list | 分页 | `InterveneRuleList[]`、`Count` |
| GetInterveneRuleDetail | `aimiaobi:GetInterveneRuleDetail` / get | `RuleId` | `Data.InterveneRuleDetail` |
| DeleteInterveneRule | `aimiaobi:DeleteInterveneRule` / delete | `RuleId` | `TaskId`、`FailIdList` |

### 全局回复

| 接口 | RAM Action / 访问级别 | 关键参数 |
| --- | --- | --- |
| InsertInterveneGlobalReply | `aimiaobi:InsertInterveneGlobalReply` / create | `ReplyMessagList[]`：`Message` + `ReplyType` |
| GetInterveneGlobalReply | `aimiaobi:GetInterveneGlobalReply` / get | 仅 `AgentKey` |

### 导入任务

| 接口 | 授权信息 | 关键参数 |
| --- | --- | --- |
| ListInterveneImportTasks | 文档标注「暂无授权信息透出」 | 分页 |
| GetInterveneImportTaskInfo | `aimiaobi:GetInterveneImportTaskInfo` / get | `TaskId` |

任务状态枚举（`Status`）：`0` 结束、`1` 进行中、`2` 错误、`3` 超时；配合 `Percentage`（完成百分比）与 `Msg` 判断进度。详见 [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md)。

## 关键参数说明

### 公共参数

- **`AgentKey`（string，必填）**：所有接口的唯一必填参数，业务空间标识，形如 `xxxxx_p_efm`、`xxx_p_beebot_public`。获取方式参见阿里云文档「get-accesskey-appid-and-agentkey」。
- **分页**：`PageIndex`（页号，从 1 开始）、`PageSize`（页尺寸）。ListInterveneImportTasks 示例默认 `PageSize=20`，其余接口示例为 10。

### InsertInterveneRule 结构

```json
{
  "AgentKey": "xxxxx_p_efm",
  "InterveneRuleConfig": {
    "RuleId": 2,
    "RuleName": "tf-test-rule",
    "NamespaceList": ["namespace_qa_query"],
    "EffectConfig": {
      "EffectType": 1,
      "StartTime": "2023-03-28 06:04:29",
      "EndTime": "2023-03-28 06:04:29"
    },
    "AnswerConfig": [
      { "AnswerType": 0, "Message": "抱歉我无法回答", "Namespace": "namespace_qa_query" }
    ],
    "InterveneConfigList": [
      { "Id": "37249", "OperationType": 0, "Query": "早上好", "InterveneType": 0 }
    ]
  }
}
```

- `EffectType`：`0` 永久生效、`1` 按时间生效（需配 `StartTime`/`EndTime`，格式 `yyyy-MM-dd HH:mm:ss`）。
- `AnswerType`：`0` 统一回复、`1` 定向回复。
- `OperationType`（干预项操作）：`0` 新建、`1` 更新、`2` 删除。传入已有 `RuleId` 即可对规则做增量维护。

> **注意**：`InterveneType` 字段在规则相关接口中语义不一致——[ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) 的返回中它表示生效类型（0 永久 / 1 按时间），而 GetInterveneRuleDetail 的返回中它表示干预项类型（0~4）。解析列表结果时请以 `EffectTime` 与详情接口交叉校验。

### 导入文件参数

`DocName`（文件名）、`FileUrl`（可访问的文件地址）、`FileKey`（OSS Key）三者均为可选，实际使用时至少提供 `FileUrl` 或 `FileKey` 之一。模板通过 GetInterveneTemplateFileUrl 获取（`.xls`）。

> **注意**：同步导入接口 ImportInterveneFile 的 `FileKey` 示例值写作 `import.xsl`（疑似 `.xls` 笔误），且 `FileUrl` 示例为 `http://`，而异步接口示例为 `https://`。建议统一使用 `.xls` 后缀与 HTTPS 地址。

## 典型使用流程

1. **准备模板**：调用 GetInterveneTemplateFileUrl 下载 xls 模板，按列填写干预 Query。
2. **批量导入**：小批量用 ImportInterveneFile；大批量用 ImportInterveneFileAsync，拿到 `TaskId`。
3. **轮询进度**：用 GetInterveneImportTaskInfo（单任务）或 ListInterveneImportTasks（列表）查询 `Status`/`Percentage`，直到 `Status=0`。
4. **建规则**：调用 InsertInterveneRule，把导入的干预项 `Id` 填入 `InterveneConfigList`，配置 `AnswerConfig` 与 `NamespaceList`。
5. **兜底回复**：调用 InsertInterveneGlobalReply 设置各命名空间的全局回复，用 GetInterveneGlobalReply 校验。
6. **核对与清理**：ListInterveneCnt 按 namespace/类型统计数量，ListIntervenes 按 `RuleId`/`Query`/`InterveneType` 过滤明细；ExportIntervenes 导出备份后再考虑 ClearIntervenes。

## 返回结构与错误处理

所有接口返回统一的 `PlainResult` 包装：

| 字段 | 说明 |
| --- | --- |
| `Code` | 外层状态码 |
| `Data.Code` | 干预服务内部状态码 |
| `HttpStatusCode` | HTTP 状态码，正常 200 |
| `Message` | 错误说明 |
| `RequestId` | 请求唯一标识，排障时提供 |
| `Success` | `true`/`false` |

> **注意**：`Code` 字段类型在各文档中不统一——部分接口声明为 string 且示例为 `"success"`（ListInterveneCnt、ImportInterveneFile、ClearIntervenes、DeleteInterveneRule 等），另一部分示例为数字 `0`（ListIntervenes、GetInterveneGlobalReply、ExportIntervenes、GetInterveneRuleDetail 等）；`Data.Code` 同样存在 `200` 与 `0` 两种取值。客户端应优先以 `Success` 与 `HttpStatusCode` 判定成功，避免对 `Code` 做严格类型断言。

> **注意**：`TaskId`、`RuleId`、`FailIdList` 元素在参数表中声明为 string/long，但 JSON 示例里常出现无引号的数字（如 `"TaskId": 4829`、`"FailIdList": [1234]`）。反序列化时建议按宽松类型（字符串或数字皆可）处理。

其他调试与限制：

- 所有接口均可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<Action>`）直接调试并生成 SDK 示例，免去手工签名。
- 除 ListInterveneImportTasks 外，所有接口均**不支持资源级授权**（资源类型为「全部资源」），RAM 策略需按 `aimiaobi:<Action>` 粒度授予；写操作分别为 create（导入、插入）与 delete（清除、删除规则）。
- `ClearIntervenes` 会清除该 `AgentKey` 下**所有**干预内容，属不可逆操作，务必先 ExportIntervenes 备份。
- 导入/清除/删除类接口返回的 `FailIdList` 非空时表示部分失败，需针对失败 Id 重试，不能仅凭 `Success=true` 认为全量成功。
- 错误码统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 来源文档

- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
- [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefileasync)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getintervenetemplatefileurl)
- [ClearIntervenes - 清除所有干预项](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-clearintervenes)
- [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenerules)
- [GetInterveneGlobalReply - 获得干预全局回复内容](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneglobalreply)
- [ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listinterveneimporttasks)
- [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertintervenerule)
- [GetInterveneRuleDetail - 获得干预规则的详情](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneruledetail)
- [DeleteInterveneRule - 删除干预规则](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteintervenerule)
- [ExportIntervenes - 导出干预项内容](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportintervenes)
- [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneimporttaskinfo)


