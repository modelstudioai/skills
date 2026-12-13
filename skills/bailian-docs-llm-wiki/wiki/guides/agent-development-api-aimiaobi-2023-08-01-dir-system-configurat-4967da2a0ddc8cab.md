# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本页汇总 AiMiaoBi（全妙）OpenAPI `2023-08-01` 版本中「系统配置 - 干预配置」目录下的 15 个接口，用于对问答/写作链路进行人工干预：维护干预项（相似问、关键词、正则、URL）、干预规则、全局兜底回复，并支持批量导入导出。所有接口均以业务空间标识 `AgentKey` 为必填参数，返回统一的 `PlainResult` 结构。

## 接口清单

完整目录见 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md)。

| 分组 | 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 干预项 | `ListInterveneCnt` | 按 namespace + 干预类型统计数量（分页） | `aimiaobi:ListInterveneCnt` / list |
| 干预项 | `ListIntervenes` | 按规则、Query、干预类型分页查询干预项 | `aimiaobi:ListIntervenes` / list |
| 干预项 | `ClearIntervenes` | 清除全部干预内容 | `aimiaobi:ClearIntervenes` / delete |
| 干预项 | `ExportIntervenes` | 导出全部干预内容，返回 `FileUrl` | `aimiaobi:ExportIntervenes` / list |
| 导入 | `GetInterveneTemplateFileUrl` | 获取导入模板（xls）下载地址 | get |
| 导入 | `ImportInterveneFile` | 同步导入干预文件 | create |
| 导入 | `ImportInterveneFileAsync` | 异步导入干预文件 | create |
| 导入 | `ListInterveneImportTasks` | 分页列出导入任务及进度 | 文档未透出授权信息 |
| 导入 | `GetInterveneImportTaskInfo` | 查询单个导入任务状态/百分比 | get |
| 规则 | `InsertInterveneRule` | 新建/更新干预规则（含干预项增删改） | create |
| 规则 | `ListInterveneRules` | 分页列出规则 | list |
| 规则 | `GetInterveneRuleDetail` | 查询规则详情 | get |
| 规则 | `DeleteInterveneRule` | 删除规则 | delete |
| 全局回复 | `InsertInterveneGlobalReply` | 设置全局回复内容 | create |
| 全局回复 | `GetInterveneGlobalReply` | 读取全局回复内容 | get |

所有已透出授权信息的接口资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`、`..._p_beebot_public`。
- `PageIndex` / `PageSize`（integer，可选）：分页参数，示例值多为 `1` / `10`（`ListInterveneImportTasks` 示例 `PageSize=20`）。

### 干预类型 `InterveneType`（干预项维度）

| 值 | 含义 |
| --- | --- |
| 0 | 相似问干预项 |
| 1 | 关键词表达式干预项 |
| 2 | 正则表达式干预项 |
| 3 | 关键词库干预项 |
| 4 | URL 干预 |

### 干预范围 `Namespace` / `NamespaceList`

- `namespace_qa_query`：问答输入干预
- `namespace_qa_result`：问答结果干预
- `namespace_writing_query`：写作输入干预
- `namespace_writing_result`：写作结果干预
- 仅在 `InsertInterveneRule` / `GetInterveneRuleDetail` 的 `NamespaceList` 中额外出现：`namespace_qa_article`（问答参考）、`namespace_writing_article`（写作参考）、`namespace_writing_image`（智能配图）

> **注意**：`AnswerConfig[].Namespace` 与全局回复的 `ReplyType` 只列出 4 个枚举值，而规则的 `NamespaceList` 列出 7 个。答案配置/全局回复能否使用 `*_article`、`namespace_writing_image` 在原文中未明确，建议以 4 个基础命名空间为准并在 OpenAPI Explorer 中验证。

### 规则结构（`InsertInterveneRule.InterveneRuleConfig`）

- `RuleId`（long，可选）：不传为新建，传入为更新已有规则；`RuleName`（string）。
- `AnswerConfig[]`：`AnswerType`（0-统一回复，1-定向回复）、`Message`（答案内容）、`Namespace`。
- `EffectConfig`：`EffectType`（0-永久生效，1-按时间生效）、`StartTime` / `EndTime`（`yyyy-MM-dd HH:mm:ss`）。
- `InterveneConfigList[]`：`Id`、`Query`、`InterveneType`（见上表）、`OperationType`（0-新建，1-更新，2-删除）。
- `NamespaceList[]`：规则生效的干预维度。

请求体示例（节选字段组合）：

```json
{
  "AgentKey": "xxxxx_p_efm",
  "InterveneRuleConfig": {
    "RuleName": "tf-test-rule",
    "NamespaceList": ["namespace_qa_query"],
    "EffectConfig": { "EffectType": 0 },
    "AnswerConfig": [
      { "AnswerType": 0, "Message": "抱歉我无法回答", "Namespace": "namespace_qa_query" }
    ],
    "InterveneConfigList": [
      { "OperationType": 0, "Query": "早上好", "InterveneType": 0 }
    ]
  }
}
```

详见 [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md)，返回 `Data.RuleId`。

### 全局回复

`InsertInterveneGlobalReply` / `GetInterveneGlobalReply` 使用 `ReplyMessagList[]`（注意原文拼写缺少 `e`），元素含 `Message`（回复内容）与 `ReplyType`（取 4 个基础 namespace 之一）。参考 [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md)。

### 导入参数

`ImportInterveneFile` 与 `ImportInterveneFileAsync` 参数一致：`AgentKey`（必填）、`DocName`（如 `import.xls`）、`FileUrl`（可访问的文件地址）、`FileKey`（OSS key）。返回 `Data.TaskId` 与 `Data.FailIdList`（失败干预项 Id 列表）。

## 使用方式

所有接口可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<Action>`）直接调试并生成 SDK 示例，免去手工签名。

**批量导入流程**

1. `GetInterveneTemplateFileUrl` 获取模板 xls 地址并填写干预项。
2. 上传文件后调用 `ImportInterveneFileAsync`（大批量推荐）或 `ImportInterveneFile`（小批量同步），拿到 `TaskId`。
3. 轮询 [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) 查看 `Data.Status.Status` 与 `Percentage`；也可用 `ListInterveneImportTasks` 批量查看。
4. 用 `ListInterveneCnt` / `ListIntervenes` 校验结果，必要时用 `ExportIntervenes` 导出核对。

任务状态枚举：`0`-结束、`1`-进行中、`2`-错误、`3`-超时。

**规则维护流程**：`InsertInterveneRule`（新建，返回 RuleId）→ `ListInterveneRules` / `GetInterveneRuleDetail`（查询）→ 携带 `RuleId` 再次 `InsertInterveneRule`（更新，干预项通过 `OperationType` 增删改）→ `DeleteInterveneRule`（删除）。

**兜底回复**：`InsertInterveneGlobalReply` 设置后，用 `GetInterveneGlobalReply` 确认落库内容。

## 返回结构与错误处理

统一外层字段：`Code`、`Data`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。写类接口的 `Data` 内通常还含干预服务自身的 `Code`（示例 200 或 0）、`TaskId`、`FailIdList`。

判定建议：先看 HTTP 状态码与 `Success`，再检查 `Data.Code`，最后检查 `FailIdList` 是否为空——`Success=true` 并不保证所有条目导入成功。错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：外层 `Code` 在参数表中标注为 string，但各接口示例混用 `"success"` 与 `0`；`Data.Code` 同样在不同接口示例中为 `200` 或 `0`。反序列化时应使用宽松类型（如 `JsonNode`/`interface{}`），不要硬编码字符串或整型。

## 限制与注意事项

- **破坏性操作**：`ClearIntervenes` 会清除该 `AgentKey` 下所有干预内容，且无按类型/规则过滤参数；执行前建议先 `ExportIntervenes` 备份。`DeleteInterveneRule` 的 `RuleId` 在文档中标为「可选」，为避免误删务必显式传入。
- **字段类型与示例不一致**：`RuleId` 声明为 long，但 [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) 示例值为 `mqtt_outRule_1679019634514`、`ListInterveneRules` 示例值为 `mr-iuo9pi9w555phfbb`（字符串）。以 long 型数值 Id 为准，字符串示例疑为历史遗留。
- **同名字段语义冲突**：`ListInterveneRules` 返回的规则对象中 `InterveneType` 被解释为「0-永久生效 / 1-按时间生效」，而 `GetInterveneRuleDetail` 中同名字段为干预项类型（0~4）。读取列表时不要按干预项类型解析该字段，生效方式请以详情接口的 `EffectConfig.EffectType` 为准。
- **分页字段命名不统一**：`ListInterveneCnt` 用 `PageCnt`（总页数），`ListIntervenes` 用 `TotalSize`（描述写作「总页书」），`ListInterveneImportTasks` 的 `TotalSize` 描述为「总页数」但示例为 0。翻页逻辑建议以「返回条数 < PageSize」作为终止条件，而非依赖总数字段语义。
- **TaskId 说明疑似串文**：`GetInterveneImportTaskInfo` 中 `TaskId` 标为可选，并附「默认无需填写，系统自动生成；相同 TaskId 表示同一组对话」的说明，这与「查询指定导入任务」的语义不符（疑为其他接口文案复用）。查询时请显式传入导入接口返回的 `TaskId`。
- **授权信息缺失**：`ListInterveneImportTasks` 标注「当前 API 暂无授权信息透出」，配置 RAM 策略时无法从文档确定 Action，建议按 `aimiaobi:ListInterveneImportTasks` 试探或改用 `GetInterveneImportTaskInfo`。
- **文件参数三选一关系未定义**：`DocName` / `FileUrl` / `FileKey` 均为可选，原文未说明组合约束；实践中建议至少提供 `FileUrl` 或 `FileKey`，并保证 `DocName` 后缀与实际文件一致（模板为 `.xls`）。
- 干预项的删除/更新需通过 `InsertInterveneRule` 的 `InterveneConfigList[].OperationType` 完成，目录中没有独立的单条干预项删除接口。

## 来源文档

- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefileasync)
- [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getintervenetemplatefileurl)
- [ClearIntervenes - 清除所有干预项](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-clearintervenes)
- [GetInterveneGlobalReply - 获得干预全局回复内容](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneglobalreply)
- [ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listinterveneimporttasks)
- [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenerules)
- [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertintervenerule)
- [GetInterveneRuleDetail - 获得干预规则的详情](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneruledetail)
- [DeleteInterveneRule - 删除干预规则](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteintervenerule)
- [ExportIntervenes - 导出干预项内容](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportintervenes)
- [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneimporttaskinfo)


