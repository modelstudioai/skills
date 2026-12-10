# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 OpenAPI 中「系统配置 - 干预配置」目录下的 15 个接口，用于在业务空间（AgentKey）维度管理问答/写作链路的干预规则、干预项、全局兜底回复以及批量导入导出任务。干预配置的作用是在模型生成前后强制命中指定回复或屏蔽指定内容，属于运营侧的确定性控制手段，而非模型能力本身。接口清单见 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md)。

## 接口总览

所有接口均为 RPC 风格，产品码 `AiMiaoBi`，版本 `2023-08-01`，可在 OpenAPI Explorer 直接调试并生成 SDK 示例。

| 分组 | 接口 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| 干预项查询 | ListInterveneCnt | `aimiaobi:ListInterveneCnt` | list |
| 干预项查询 | ListIntervenes | `aimiaobi:ListIntervenes` | list |
| 规则管理 | ListInterveneRules | `aimiaobi:ListInterveneRules` | list |
| 规则管理 | GetInterveneRuleDetail | `aimiaobi:GetInterveneRuleDetail` | get |
| 规则管理 | InsertInterveneRule | `aimiaobi:InsertInterveneRule` | create |
| 规则管理 | DeleteInterveneRule | `aimiaobi:DeleteInterveneRule` | delete |
| 全局回复 | InsertInterveneGlobalReply | `aimiaobi:InsertInterveneGlobalReply` | create |
| 全局回复 | GetInterveneGlobalReply | `aimiaobi:GetInterveneGlobalReply` | get |
| 导入导出 | GetInterveneTemplateFileUrl | `aimiaobi:GetInterveneTemplateFileUrl` | get |
| 导入导出 | ImportInterveneFile | `aimiaobi:ImportInterveneFile` | create |
| 导入导出 | ImportInterveneFileAsync | `aimiaobi:ImportInterveneFileAsync` | create |
| 导入导出 | ExportIntervenes | `aimiaobi:ExportIntervenes` | list |
| 导入导出 | ClearIntervenes | `aimiaobi:ClearIntervenes` | delete |
| 任务查询 | ListInterveneImportTasks | 文档未透出 | — |
| 任务查询 | GetInterveneImportTaskInfo | `aimiaobi:GetInterveneImportTaskInfo` | get |

所有已透出授权的接口资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：[ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) 标注「当前 API 暂无授权信息透出」，与同目录其他接口不一致。使用 RAM 子账号调用时若报权限错误，需按实际返回的 Action 名补授权，不要依赖文档表格。

## 关键参数

### 公共参数

- `AgentKey`（string，**必填**）：业务空间唯一标识，所有接口均需传入，形如 `xxxxx_p_efm`、`..._p_beebot_public`。干预数据按 AgentKey 隔离。
- `PageIndex` / `PageSize`（integer，可选）：分页参数，示例值多为 `1` / `10`（导入任务列表示例为 `20`）。
- 返回体统一为 `PlainResult`：`Code`、`Data`、`HttpStatusCode`、`Message`、`RequestId`、`Success`；`Data` 内另有一个干预服务自身的 `Code`。

### 干预类型 InterveneType（干预项维度）

用于 `ListIntervenes` 过滤和 `InsertInterveneRule.InterveneConfigList`：

| 值 | 含义 |
| --- | --- |
| 0 | 相似问干预项 |
| 1 | 关键词表达式干预项 |
| 2 | 正则表达式干预项 |
| 3 | 关键词库干预项 |
| 4 | URL 干预 |

### 命名空间 Namespace（干预作用点）

`NamespaceList` 支持的完整枚举（见 [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md)）：

- `namespace_qa_query`：问答输入干预
- `namespace_qa_result`：问答结果干预
- `namespace_qa_article`：问答参考
- `namespace_writing_query`：写作输入干预
- `namespace_writing_result`：写作结果干预
- `namespace_writing_article`：写作参考
- `namespace_writing_image`：智能配图

> **注意**：`AnswerConfig.Namespace` 与全局回复接口（InsertInterveneGlobalReply / GetInterveneGlobalReply）的 `ReplyType` 只列出 4 个枚举（qa_query、qa_result、writing_query、writing_result），不含 article / image 三类。即「命中范围」可覆盖 7 个作用点，但「固定答案回复」只支持 4 个，配置时不要混用。

### 规则配置结构（InsertInterveneRule）

```
InterveneRuleConfig
├─ RuleId (long)        // 更新已有规则时传入
├─ RuleName (string)
├─ NamespaceList[]      // 命中范围，见上表
├─ AnswerConfig[]       // AnswerType: 0-统一回复 / 1-定向回复; Message; Namespace
├─ EffectConfig         // EffectType: 0-永久生效 / 1-按时间生效; StartTime; EndTime
└─ InterveneConfigList[]// Id; Query; InterveneType(0~4); OperationType: 0-新建 / 1-更新 / 2-删除
```

时间格式为 `yyyy-MM-dd HH:mm:ss`（如 `2023-03-28 06:04:29`）。返回 `Data.RuleId`。

> **注意**：`ListInterveneRules` 返回的 `InterveneType` 语义是**生效类型**（0-永久生效 / 1-按时间生效），与 `ListIntervenes`、`GetInterveneRuleDetail` 中同名字段表示的**干预项类型**（0~4）完全不同。解析列表数据时不要按同一枚举处理。

## 使用方式

### 1. 批量导入干预项（推荐异步）

1. 调用 `GetInterveneTemplateFileUrl` 获取模板文件地址（返回 `Data.FileUrl`，xls 格式）。
2. 按模板填写后上传，得到 `FileUrl`（HTTP 地址）或 `FileKey`（OSS key），并指定 `DocName`。
3. 调用 [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) 提交，拿到 `Data.TaskId`；数据量小、需立即拿到结果时用同步版 `ImportInterveneFile`（参数完全一致）。
4. 轮询 `GetInterveneImportTaskInfo(AgentKey, TaskId)` 或分页 `ListInterveneImportTasks` 查看进度。
5. 检查返回的 `Data.FailIdList`，对失败条目修正后重新导入。

任务状态 `Status` 枚举：`0`-结束、`1`-进行中、`2`-错误、`3`-超时；`Percentage` 为完成百分比（0~100），`Msg` 为任务信息。

> **注意**：`GetInterveneImportTaskInfo` 的 `TaskId` 参数说明写着「默认无需填写，系统将自动生成……相同 TaskId 表示同一组对话」，这是从对话类接口误抄的描述。查询导入任务时必须传入导入接口返回的 TaskId，否则无法定位任务。

### 2. 配置规则与兜底回复

- 新建/更新规则：`InsertInterveneRule`，通过 `InterveneConfigList[].OperationType` 在同一次调用中完成干预项的新建（0）、更新（1）、删除（2）。
- 查看规则：`ListInterveneRules` 分页拿 `RuleId`，再用 `GetInterveneRuleDetail` 取完整 `AnswerConfig` / `EffectConfig` / `NamespaceList`。
- 删除规则：`DeleteInterveneRule(AgentKey, RuleId)`，返回 `TaskId` 与 `FailIdList`。
- 全局兜底：`InsertInterveneGlobalReply` 传 `ReplyMessagList[{Message, ReplyType}]` 批量设置各作用点的统一回复（如「抱歉，问题我无法回答」），用 `GetInterveneGlobalReply` 回读校验。注意字段名拼写为 `ReplyMessagList`（缺少 e），不是 `ReplyMessageList`。

### 3. 盘点与清理

- `ListInterveneCnt`：按 `namespace` + `interfereType` 维度返回数量，元素形如 `{"namespace":"namespace_qa_query","interfereType":0,"cnt":10}`，适合做配置巡检看板。
- `ListIntervenes`：支持按 `RuleId`、`Query`、`InterveneType` 过滤，返回 `InterveneList[{Id, Query}]`。
- `ExportIntervenes`：导出全部干预内容，返回 `Data.FileUrl`。
- `ClearIntervenes`：清空该 AgentKey 下**所有**干预内容，仅需 `AgentKey`。

## 限制与注意事项

- **ClearIntervenes 不可逆且无过滤条件**：只按 AgentKey 全量清除，无法按规则或 namespace 局部清理。执行前先 `ExportIntervenes` 备份；局部删除请用 `DeleteInterveneRule` 或 `OperationType=2`。
- **写操作是任务化的**：Import / Clear / Delete / InsertGlobalReply 均返回 `TaskId` + `FailIdList`，`Success=true` 只代表请求被受理，不代表全部条目生效。必须校验 `FailIdList` 并轮询任务状态。
- **返回码类型不统一**：文档中顶层 `Code` 声明为 string，但示例既有 `"success"`（ListInterveneCnt、ImportInterveneFile、ClearIntervenes 等）也有 `0`（ListIntervenes、GetInterveneGlobalReply、ExportIntervenes 等）；`Data.Code` 同样存在 `200` 与 `0` 两种示例。

> **注意**：不要硬编码判断 `Code == "success"` 或 `Code == 0`。建议以 `HttpStatusCode == 200 && Success == true` 作为主判据，`Code`/`Data.Code` 仅作日志参考。

- **ID 字段类型与示例矛盾**：`RuleId` 声明为 long，但 `ListIntervenes` 示例值为 `mqtt_outRule_1679019634514`、`ListInterveneRules` 示例值为 `mr-iuo9pi9w555phfbb`（字符串前缀 ID），而 `ListInterveneRules` 的 JSON 示例又返回 `RuleId: 0`。反序列化时建议按宽松类型（string/number 兼容）处理，避免解析异常。
- **分页字段语义存疑**：`ListIntervenes.TotalSize` 描述为「总页书（总页数）」，但示例值为 `1` 且与 `PageSize=10` 并存，实际更接近总记录数；`ListInterveneCnt` 另有明确的 `PageCnt`（总页数）。分页逻辑请以实际返回为准做验证。
- **文件参数**：`ImportInterveneFile` 的 `FileKey` 示例写作 `import.xsl`（应为 `.xls` 笔误）；`DocName`、`FileUrl`、`FileKey` 在文档中均标为「否」，但实际导入至少需要提供一种文件定位方式，建议同时传 `DocName` 与 `FileUrl`/`FileKey`。
- **权限最小化**：写类接口为 create、清理类为 delete，且都是「全部资源」级别，无法按业务空间做资源级隔离。多租户场景需在应用层自行校验 AgentKey 归属。
- 错误码统一参见 AiMiaoBi 2023-08-01 错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`）。

## 来源文档

- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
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


