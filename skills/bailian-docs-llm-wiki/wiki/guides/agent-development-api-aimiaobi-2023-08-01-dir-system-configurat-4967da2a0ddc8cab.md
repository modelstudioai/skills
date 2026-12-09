# agent development api aimiaobi 2023 08 01 dir system configurat 4967da2a0ddc8cab

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本中「系统配置 - 干预配置」目录下的全部 OpenAPI，用于对问答与写作链路的输入/输出进行规则化干预（相似问、关键词、正则、URL 等匹配后返回指定回复）。共 15 个接口，覆盖干预项的增删查改、批量导入导出、全局兜底回复以及异步任务状态查询。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填参数，可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListIntervenes) 中直接调试并生成 SDK 代码。

## 接口总览

完整目录见 [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md)。按用途分组如下：

| 分组 | 接口 | RAM Action / 访问级别 |
| --- | --- | --- |
| 干预项查询 | `ListInterveneCnt`（各分类数量）、`ListIntervenes`（列表） | list |
| 干预项批量操作 | `ImportInterveneFile`（同步导入）、`ImportInterveneFileAsync`（异步导入）、`ExportIntervenes`（导出）、`ClearIntervenes`（清空） | create / create / list / delete |
| 模板 | `GetInterveneTemplateFileUrl` | get |
| 全局回复 | `InsertInterveneGlobalReply`、`GetInterveneGlobalReply` | create / get |
| 干预规则 | `InsertInterveneRule`、`ListInterveneRules`、`GetInterveneRuleDetail`、`DeleteInterveneRule` | create / list / get / delete |
| 导入任务 | `ListInterveneImportTasks`、`GetInterveneImportTaskInfo` | 未透出 / get |

除 `ListInterveneImportTasks` 外，其余接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。

## 核心概念与关键参数

### AgentKey

所有接口的必填参数，标识业务空间，形如 `xxxxx_p_efm`、`xxx_p_beebot_public`。获取方式参见官方文档 [AgentKey](https://help.aliyun.com/zh/model-studio/get-accesskey-appid-and-agentkey)。

### InterveneType（干预项匹配类型）

在 [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) 与 `InsertInterveneRule`、`GetInterveneRuleDetail` 中含义一致：

| 值 | 含义 |
| --- | --- |
| 0 | 相似问干预项 |
| 1 | 关键词表达式干预项 |
| 2 | 正则表达式干预项 |
| 3 | 关键词库干预项 |
| 4 | URL 干预 |

> **注意**：[ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) 返回体中的 `InterveneType` 被标注为「0-永久生效 / 1-按时间生效」，与其他接口的匹配类型枚举冲突。该语义实际对应 `EffectConfig.EffectType`，列表接口此处应为文档笔误，建议以 `GetInterveneRuleDetail` 的结构为准。

### Namespace（干预维度）

基础四个维度在所有接口中通用：

- `namespace_qa_query`：问答输入干预
- `namespace_qa_result`：问答结果干预
- `namespace_writing_query`：写作输入干预
- `namespace_writing_result`：写作结果干预

`InsertInterveneRule` / `GetInterveneRuleDetail` 的 `NamespaceList` 额外支持 `namespace_qa_article`（问答参考）、`namespace_writing_article`（写作参考）、`namespace_writing_image`（智能配图）。

> **注意**：`AnswerConfig.Namespace` 与全局回复的 `ReplyType` 仅列出基础四个维度，扩展维度只在规则的 `NamespaceList` 中出现；对扩展维度配置定向回复是否生效需实测确认。

### AnswerType 与 EffectType

- `AnswerType`：`0` 统一回复，`1` 定向回复；配合 `Message` 指定回复文案。
- `EffectType`：`0` 永久生效，`1` 按时间生效（需同时提供 `StartTime` / `EndTime`，格式 `yyyy-MM-dd HH:mm:ss`）。

### 分页参数

`PageIndex`（页号，从 1 开始）、`PageSize`（页尺寸，示例多为 10，`ListInterveneImportTasks` 示例为 20），均为可选。返回体中 `TotalSize` / `PageCnt` / `Count` 命名不统一，需按接口分别解析。

## 使用方式

### 1. 批量导入干预项

推荐流程：

1. 调用 `GetInterveneTemplateFileUrl` 获取 `.xls` 模板下载地址，按模板填写干预 query。
2. 上传文件后，用 `FileUrl`（可访问的文件地址）或 `FileKey`（OSS key）调用导入接口，`DocName` 传文件名。
3. 大文件走异步：[ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) 返回 `TaskId`，随后轮询 `GetInterveneImportTaskInfo` 或 `ListInterveneImportTasks`。
4. 检查返回的 `FailIdList`（导入失败的干预项 id），必要时修正后重导。

同步导入 `ImportInterveneFile` 参数与异步版本完全一致，同样返回 `TaskId` 与 `FailIdList`。

任务状态枚举（`GetInterveneImportTaskInfo`）：`0` 结束、`1` 进行中、`2` 错误、`3` 超时；`Percentage` 为完成百分比。

> **注意**：`GetInterveneImportTaskInfo` 中 `TaskId` 的参数说明写的是「默认无需填写，系统自动生成，相同 TaskId 表示同一组对话」，这明显是从会话类接口复制而来的描述，与本接口「查询指定导入任务」的语义不符。实际使用时应传入导入接口返回的 `TaskId`。

### 2. 配置干预规则

通过 [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) 一次性提交规则及其干预项，请求体核心结构 `InterveneRuleConfig`：

```json
{
  "AgentKey": "xxxxx_p_efm",
  "InterveneRuleConfig": {
    "RuleName": "tf-test-rule",
    "InterveneType": 0,
    "NamespaceList": ["namespace_qa_query"],
    "EffectConfig": { "EffectType": 0 },
    "AnswerConfig": [
      { "AnswerType": 0, "Namespace": "namespace_qa_query", "Message": "抱歉我无法回答" }
    ],
    "InterveneConfigList": [
      { "OperationType": 0, "Query": "早上好" }
    ]
  }
}
```

- `InterveneConfigList[].OperationType`：`0` 新建、`1` 更新、`2` 删除；更新/删除时需带 `Id`。
- 传入 `RuleId` 表示在既有规则上操作，返回值给出 `RuleId`。
- 查询用 `ListInterveneRules`（分页）+ `GetInterveneRuleDetail`（按 `RuleId`），删除用 `DeleteInterveneRule`。

### 3. 全局兜底回复

`InsertInterveneGlobalReply` 按 `ReplyType`（四个基础 namespace）设置 `ReplyMessagList[].Message`，用于命中干预但无具体答案时的统一话术；`GetInterveneGlobalReply` 读取当前配置。注意字段名为 `ReplyMessagList`（原文即缺少 `e`），不要写成 `ReplyMessageList`。

### 4. 导出与清空

- `ExportIntervenes`：仅需 `AgentKey`，返回 `Data.FileUrl`（`.xls`）。
- `ClearIntervenes`：清除该业务空间下**所有**干预内容，属 delete 级别操作，返回 `FailIdList` 与 `TaskId`。生产环境调用前建议先 `ExportIntervenes` 备份。

## 返回结构与错误处理

统一为 `PlainResult` 包装：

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

判定成功建议以 `Success == true` 且 `HttpStatusCode == 200` 为准，再校验 `Data.Code`（干预服务内部状态码），最后处理 `Data.FailIdList` 中的部分失败项。

> **注意**：外层 `Code` 的类型在各文档中不一致——部分接口标为 string 且示例 `"success"`，另一部分标为 string 但示例值为 `0`（JSON 示例中实际是数字）；`Data.Code` 则有 `200` 与 `0` 两种示例。反序列化时应做宽松兼容（如按 `interface{}` / `JsonElement` 接收），不要硬编码类型或取值。

更多错误码见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 限制与注意事项

- **权限**：需在 RAM 策略中授予对应 `aimiaobi:*` Action；所有接口不支持资源级授权，授权粒度只能到「全部资源」，无法按 `AgentKey` 隔离，多租户场景需在应用层自行校验。
- **破坏性操作**：`ClearIntervenes` 无过滤参数，一次清空整个业务空间的干预项；`DeleteInterveneRule` 的 `RuleId` 虽标为「非必填」，但不传时行为未定义，务必显式传值。
- **文件格式**：模板与导出均为 `.xls`；导入接口的 `DocName` / `FileUrl` / `FileKey` 全部标为可选，但实际至少需要提供一种文件定位方式（`FileUrl` 或 `FileKey`）。
- **示例值不可信**：多处示例存在类型错配（如 `RuleId` 声明 long 却给出 `mr-iuo9pi9w555phfbb`、`mqtt_outRule_1679019634514` 等字符串；`Status` 声明 integer 却示例 `Success`），以参数类型列为准并以实际返回校验。
- **文档截断**：`ListInterveneRules`、`GetInterveneRuleDetail`、`InsertInterveneRule` 的原始文档 JSON 示例不完整，字段以参数表为准。
- **幂等性**：导入类接口未提供幂等键，重复提交同一文件可能产生重复干预项，建议导入前先 `ListInterveneCnt` / `ExportIntervenes` 核对。

## 来源文档

- [ListInterveneCnt - 获得所有干预项的数量](../../raw/_short/api-aimiaobi-2023-08-01-listintervenecnt-2d93b76026d1ed5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenecnt)
- [ListIntervenes - 列出干预项](../../raw/_short/api-aimiaobi-2023-08-01-listintervenes-aeda2abf29c49a64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenes)
- [ImportInterveneFile - 同步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefile-a4d65125f35c2f6b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefile)
- [系统配置-干预配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-afe8318aae6afbad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-intervention-configuration)
- [ImportInterveneFileAsync - 异步导入干预项文件](../../raw/_short/api-aimiaobi-2023-08-01-importintervenefileasync-34c43150e55a6512.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-importintervenefileasync)
- [InsertInterveneGlobalReply - 插入干预全局回复项](../../raw/_short/api-aimiaobi-2023-08-01-insertinterveneglobalrep-298cfcee20646204.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertinterveneglobalreply)
- [GetInterveneTemplateFileUrl - 获得干预导入模版文件地址](../../raw/_short/api-aimiaobi-2023-08-01-getintervenetemplatefile-fe147f4cb14c0790.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getintervenetemplatefileurl)
- [ClearIntervenes - 清除所有干预项](../../raw/_short/api-aimiaobi-2023-08-01-clearintervenes-aa9df2177225ab48.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-clearintervenes)
- [GetInterveneGlobalReply - 获得干预全局回复内容](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneglobalreply-cea7cb5dcdfaf5ab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneglobalreply)
- [ListInterveneRules - 列出干预规则](../../raw/_short/api-aimiaobi-2023-08-01-listintervenerules-b783831749be3506.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listintervenerules)
- [ListInterveneImportTasks - 列出干预项导入任务](../../raw/_short/api-aimiaobi-2023-08-01-listinterveneimporttasks-e3b269367d9de10e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listinterveneimporttasks)
- [GetInterveneRuleDetail - 获得干预规则的详情](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneruledetail-2a38c8e60d5f6b9b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneruledetail)
- [InsertInterveneRule - 插入干预规则](../../raw/_short/api-aimiaobi-2023-08-01-insertintervenerule-5f3a709565c0df27.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-insertintervenerule)
- [ExportIntervenes - 导出干预项内容](../../raw/_short/api-aimiaobi-2023-08-01-exportintervenes-665adb0369561931.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportintervenes)
- [DeleteInterveneRule - 删除干预规则](../../raw/_short/api-aimiaobi-2023-08-01-deleteintervenerule-85d7c16bea7a6615.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteintervenerule)
- [GetInterveneImportTaskInfo - 获得干预项目导入任务信息](../../raw/_short/api-aimiaobi-2023-08-01-getinterveneimporttaskin-3a75bb78582f514b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getinterveneimporttaskinfo)


