# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 OpenAPI 中「系统配置 - 干预配置」目录下的全部接口，用于对问答与写作链路的输入/输出进行人工干预（相似问、关键词、正则、URL 等匹配后返回指定回复）。共 15 个接口，覆盖干预项的增删查改、批量导入导出、干预规则管理以及全局兜底回复设置。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填参数，可在 OpenAPI Explorer 中直接调试并生成 SDK 代码。

## 接口总览

完整目录见 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md)。按用途分为四组：

### 干预项（Intervene Item）

| 接口 | RAM Action / 访问级别 | 说明 |
| --- | --- | --- |
| ListIntervenes | `aimiaobi:ListIntervenes` / list | 分页列出干预项，可按 `RuleId`、`Query`、`InterveneType` 过滤 |
| ListInterveneCnt | `aimiaobi:ListInterveneCnt` / list | 按 namespace + 干预类型统计数量 |
| ClearIntervenes | `aimiaobi:ClearIntervenes` / delete | 清除该 AgentKey 下**所有**干预内容 |
| ExportIntervenes | `aimiaobi:ExportIntervenes` / list | 导出全部干预项，返回 xls 文件 URL |

### 批量导入

| 接口 | 访问级别 | 说明 |
| --- | --- | --- |
| GetInterveneTemplateFileUrl | get | 获取导入模板文件下载地址 |
| ImportInterveneFile | create | 同步导入干预项文件 |
| ImportInterveneFileAsync | create | 异步导入，返回 `TaskId` |
| ListInterveneImportTasks | （文档未透出授权信息） | 分页列出导入任务及进度 |
| GetInterveneImportTaskInfo | get | 查询单个导入任务的状态与完成百分比 |

### 干预规则（Intervene Rule）

| 接口 | 访问级别 | 说明 |
| --- | --- | --- |
| InsertInterveneRule | create | 新建/更新规则，含答案配置、生效时间、干预项列表 |
| ListInterveneRules | list | 分页列出规则 |
| GetInterveneRuleDetail | get | 按 `RuleId` 查询规则详情 |
| DeleteInterveneRule | delete | 按 `RuleId` 删除规则 |

### 全局回复

| 接口 | 访问级别 | 说明 |
| --- | --- | --- |
| InsertInterveneGlobalReply | create | 设置各 namespace 的全局兜底回复 |
| GetInterveneGlobalReply | get | 读取当前全局回复配置 |

## 关键参数与枚举

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`、`xxx_p_beebot_public`。所有接口共用。
- `PageIndex` / `PageSize`（integer，可选）：分页参数，示例值多为 `1` / `10`。
- 除 `ListInterveneImportTasks` 外，其余接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

### InterveneType（干预项类型）

在 [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) 与 InsertInterveneRule 中定义一致：

| 值 | 含义 |
| --- | --- |
| 0 | 相似问干预项 |
| 1 | 关键词表达式干预项 |
| 2 | 正则表达式干预项 |
| 3 | 关键词库干预项 |
| 4 | URL 干预 |

### Namespace（干预维度）

基础四个维度（全局回复、AnswerConfig 均使用这一组）：

- `namespace_qa_query`：问答输入干预
- `namespace_qa_result`：问答结果干预
- `namespace_writing_query`：写作输入干预
- `namespace_writing_result`：写作结果干预

[InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) 与 GetInterveneRuleDetail 的 `NamespaceList` 额外支持三个维度：`namespace_qa_article`（问答参考）、`namespace_writing_article`（写作参考）、`namespace_writing_image`（智能配图）。

> **注意**：`NamespaceList`（规则级干预维度，7 个枚举）与 `AnswerConfig.Namespace` / 全局回复 `ReplyType`（4 个枚举）取值范围不同。为 article/image 维度配置规则时，答案侧仍只能落在四个基础 namespace 上，不要直接把 `namespace_writing_image` 填入 `AnswerConfig.Namespace`。

### 其他枚举

- `AnswerType`：`0` 统一回复、`1` 定向回复。
- `EffectConfig.EffectType`：`0` 永久生效、`1` 按时间生效（配合 `StartTime` / `EndTime`，格式 `yyyy-MM-dd HH:mm:ss`）。
- `InterveneConfigList[].OperationType`：`0` 新建、`1` 更新、`2` 删除——单条规则内可批量增删改干预项。
- 导入任务 `Status`：`0` 结束、`1` 进行中、`2` 错误、`3` 超时（见 [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md)）。

> **注意**：ListInterveneRules 返回体中的 `InterveneType` 表示的是**生效方式**（`0` 永久生效 / `1` 按时间生效），与干预项的 `InterveneType`（0~4 匹配类型）同名但语义完全不同；同一结构里另有 `EffectTime` 字段。解析时务必区分上下文。

## 使用方式

### 典型流程：批量导入干预项

1. 调用 `GetInterveneTemplateFileUrl` 拿到模板 xls 地址，按模板填写干预 query。
2. 上传文件后，用 `FileUrl`（文件地址）或 `FileKey`（OSS key）调用 `ImportInterveneFileAsync`，同时传 `DocName`。数据量小、需要立即拿到失败明细时用同步版 `ImportInterveneFile`。
3. 从返回的 `Data.TaskId` 出发，轮询 `GetInterveneImportTaskInfo`，直到 `Status=0`（结束）；`Percentage` 为完成百分比。也可用 `ListInterveneImportTasks` 查看历史任务。
4. 检查 `Data.FailIdList`（失败的干预项 id 列表），修正后重新导入。
5. 用 `ListInterveneCnt` 核对各 namespace 下的干预项数量，用 `ExportIntervenes` 导出留档。

### 典型流程：规则化干预

```text
InsertInterveneRule
  AgentKey = "xxxxx_p_efm"
  InterveneRuleConfig:
    RuleName      = "tf-test-rule"
    NamespaceList = ["namespace_qa_query"]
    EffectConfig  = { EffectType: 0 }
    AnswerConfig  = [{ AnswerType: 0, Namespace: "namespace_qa_query",
                       Message: "抱歉我无法回答" }]
    InterveneConfigList = [{ OperationType: 0, InterveneType: 0, Query: "早上好" }]
→ Data.RuleId
```

拿到 `RuleId` 后可用 `GetInterveneRuleDetail` 查看详情、`ListIntervenes(RuleId=...)` 查看归属该项规则的干预项、`DeleteInterveneRule` 删除规则。更新规则时复用 `InsertInterveneRule` 并带上 `RuleId`，通过 `InterveneConfigList[].OperationType` 表达增/改/删。

### 全局兜底回复

`InsertInterveneGlobalReply` 接收 `ReplyMessagList`（数组，每项含 `Message` 与 `ReplyType`），可为四个基础 namespace 分别设置命中干预后的统一话术；`GetInterveneGlobalReply` 读回同一结构。注意字段名在原始文档中拼写为 `ReplyMessagList`（缺少 `e`），SDK 生成后请以实际字段为准。

### 返回结构约定

所有接口返回统一的 PlainResult 包装：

```json
{
  "Code": "success",
  "Data": { "...": "...", "Code": 200 },
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "3f7045e099474ba28ceca1b4eb6d6e21",
  "Success": true
}
```

- 外层 `Code`：网关状态码；`Data.Code`：干预服务自身状态码。判断成功建议以 `Success` + `HttpStatusCode` 为主。
- 写类接口（导入、清除、删除规则、设置全局回复）普遍返回 `Data.TaskId` 与 `Data.FailIdList`。
- 文件类接口（模板、导出）返回 `Data.FileUrl`。

> **注意**：外层 `Code` 在不同接口文档中示例值不一致——部分接口标注为 string `"success"`（如 ListInterveneCnt、ImportInterveneFile），部分标注为 `0`（如 ListIntervenes、ExportIntervenes、GetInterveneGlobalReply），且 JSON 示例中出现数字 `0` 与声明的 string 类型冲突。客户端反序列化时应做宽松处理，不要硬编码比较字符串。

> **注意**：`RuleId` 声明为 long，但 ListIntervenes / ListInterveneRules 的示例值给出的是 `mqtt_outRule_1679019634514`、`mr-iuo9pi9w555phfbb` 这类字符串。以 long 型数值 ID 为准，字符串示例疑为历史遗留。

## 限制与注意事项

- **破坏性操作**：`ClearIntervenes` 会清空整个 AgentKey 下的全部干预内容，仅需 `AgentKey` 一个参数、无二次确认。生产环境调用前建议先 `ExportIntervenes` 备份。
- **权限粒度**：所有接口均为「全部资源」授权，无法按业务空间做资源级隔离；需在应用层自行约束 `AgentKey` 的可写范围。`ListInterveneImportTasks` 文档标注「暂无授权信息透出」，配置 RAM 策略时需实测验证。
- **同步 vs 异步导入**：同步接口在大批量文件下可能超时，推荐默认走异步 + 任务轮询。`ImportInterveneFile` 的 `FileKey` 示例写作 `import.xsl`（疑似 `.xls` 笔误），扩展名请以模板文件为准。
- **TaskId 语义**：GetInterveneImportTaskInfo 文档中对 `TaskId` 的说明为「默认无需填写，系统自动生成；相同 TaskId 表示同一组对话」，该描述与导入任务场景不符，疑为其他接口文案复用。实际使用时应传入导入接口返回的 `TaskId`。
- **分页字段不统一**：ListIntervenes / ListInterveneImportTasks 用 `TotalSize`，ListInterveneCnt 用 `PageCnt`，ListInterveneRules 用 `Count`。封装通用分页逻辑时需按接口适配。
- **错误码**：各接口未单独列举错误码，统一参见 AiMiaoBi 2023-08-01 的错误中心。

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


