# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

泛企业 VOC 挖掘是百炼「全妙轻应用」系列（QuanMiaoLightApp，API 版本 2024-08-01）下面向企业客户声音（Voice of Customer）分析的能力目录，当前仅包含 `RunEnterpriseVocAnalysis` 一个接口。该接口接收评论/文本内容，结合任务描述与标签体系，输出结构化的维度抽取结果与过滤标签命中结果。本文汇总接口清单、请求参数、返回结构与调用注意事项，供集成开发参考。

## 能力与接口清单

根据目录页 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md)，该目录下只有一个 API：

| 接口 | 说明 |
| --- | --- |
| `RunEnterpriseVocAnalysis` | 企业 VOC 分析：从文本/评论中抽取维度关键词与短语，并按过滤标签体系判定命中情况 |

典型分析维度（来自 `taskDescription` 的官方示例）：

- **索引**：输入评论 JSON 数组中的下标（从 0 开始），标识该条评论的抽取结果。
- **购买动机**：用户购买产品的原因、需求或驱动力。
- **未满足需求点**：使用过程中提到的未满足需求或问题。
- **使用场景**：具体使用场景、使用方式或环境。
- **正负面观点**：明确的正面/负面评价。

模型侧通过 `modelId` 指定，文档示例值为 `qwen-max`；返回中的 `reasonContent` 用于承载推理模型的思考内容。

## 使用方式

### 请求语法与路径参数

```text
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

| 名称 | 类型 | 必填 | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间唯一标识 | `llm-xx` |

`workspaceId` 的获取方式参见业务空间/应用 ID 获取文档（`application-api-reference/application-call/obtain-the-app-id-and-workspace-id`）。

### 鉴权

- RAM 权限点：`quanmiaolightapp:RunEnterpriseVocAnalysis`，资源类型为「全部资源」（`*`），无条件关键字与关联操作，详见 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 的授权信息表。
- 请求体可携带百炼 `apiKey`（示例 `sk-xxxx`）。
- 可在 OpenAPI Explorer 中直接调试，免签名计算，并自动生成 SDK 示例代码。

## 关键参数

### 请求体（Body）

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `content` | string | 否 | 待分析的文本内容（可为评论 JSON 数组文本） |
| `taskDescription` | string | 否 | 任务描述，定义抽取维度与角色设定 |
| `modelId` | string | 否 | 模型 ID，如 `qwen-max` |
| `outputFormat` | string | 否 | 输出格式约束，如 `按照如下格式输出：{"text1": "xxxx", "text2": "xxxx"}` |
| `extraInfo` | string | 否 | 业务补充信息 |
| `tags` | array\<object\> | 否 | 业务标签体系，元素含 `tagName`、`tagDefinePrompt` |
| `filterTags` | array\<object\> | 否 | 过滤标签，元素含 `tagName`、`tagDefinePrompt` |
| `sourceTrace` | boolean | 否 | 是否启用溯源；启用时不支持自定义 `outputFormat` |
| `positiveFilter` | boolean | 否 | 文档未给出描述（正向过滤开关，语义需实测确认） |
| `apiKey` | string | 否 | 百炼 API Key |
| `akProxy` | string | 否 | 文档描述为 `none`，未公开说明 |

请求体示意（字段取自官方参数表，非原文完整示例）：

```json
{
  "content": "[\"续航很好但充电太慢\", \"客服响应及时\"]",
  "taskDescription": "你是一名经验丰富的数据分析师……提取索引、购买动机、未满足需求点、使用场景、正负面观点。",
  "modelId": "qwen-max",
  "outputFormat": "按照如下格式输出：{\"text1\": \"xxxx\", \"text2\": \"xxxx\"}",
  "tags": [{ "tagName": "续航", "tagDefinePrompt": "与电池续航相关的评价" }],
  "filterTags": [{ "tagName": "是否负面", "tagDefinePrompt": "判断评论是否表达负面观点" }],
  "sourceTrace": false
}
```

### 返回结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `header.event` | string | 事件类型，如 `task-finished` |
| `header.errorCode` / `errorMessage` | string | 错误码与错误描述 |
| `header.sessionId` / `taskId` / `traceId` | string | 会话、任务、全链路唯一标识 |
| `payload.output.text` | string | 输出摘要文本（按 `outputFormat` 约束的结构化文本） |
| `payload.output.filterResult.filterResults[]` | array\<object\> | 过滤结果：`tagName`（命中标签）、`tagValue`（是/否）、`hit`（boolean） |
| `payload.output.reasonContent` | string | 推理模型返回的推理内容 |
| `payload.usage` | object | `inputTokens`、`outputTokens`、`totalTokens` |
| `requestId` | string | 请求 ID |

正常返回示例（摘自 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)）：

```json
{
  "header": {
    "errorCode": "AccessForbidden",
    "errorMessage": "错误信息",
    "event": "task-finished",
    "sessionId": "xxxx",
    "taskId": "xxxx",
    "traceId": "xxxxx"
  },
  "payload": {
    "output": {
      "text": "输出摘要文本\n\n",
      "filterResult": {
        "filterResults": [{ "tagName": "过滤标签命中的标签", "tagValue": "是", "hit": true }]
      },
      "reasonContent": ""
    },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  },
  "requestId": "49483FFC-0CB9-5163-8D3E-234E276E6DA8"
}
```

> **注意**：上述「正常返回示例」中仍保留了 `errorCode: AccessForbidden` 与 `errorMessage: 错误信息`，这是文档占位值而非成功态取值。实际集成时应以 `header.event == "task-finished"` 且 `errorCode` 为空作为成功判据，不要照抄示例中的错误码字段。

## 限制和注意事项

1. **溯源与自定义输出互斥**：`sourceTrace = true` 时不支持自定义 `outputFormat`，两者只能择一使用。
2. **参数必填性存疑**：参数表中除 `workspaceId` 外全部标注为「否」，但 `content` 为空时无分析对象。

> **注意**：原文将 `content`、`taskDescription`、`modelId` 均标为非必填，这与接口语义（必须有输入文本）不一致，建议按「`content` 实际必填、`modelId` 建议显式指定」处理，避免依赖服务端默认值。

3. **未公开字段**：`akProxy` 的描述与示例均为 `none`，`positiveFilter` 无描述，属于未完整公开字段，生产环境不建议依赖。
4. **输出为文本而非强类型 JSON**：`payload.output.text` 是字符串，结构化结果需自行解析；使用 `outputFormat` 时仍应做 JSON 解析容错。
5. **标签体系需给出定义**：`tags` / `filterTags` 的 `tagDefinePrompt` 是模型判定依据，定义模糊会直接影响 `hit` 与 `tagValue` 的准确性。
6. **批量评论需自带索引**：官方任务描述示例要求以输入 JSON 数组下标（从 0 开始）标识结果归属，批量分析时请保持输入顺序稳定。
7. **计费与容量**：返回的 `usage` 给出 token 消耗，长文本批量分析需自行分片并统计成本；原文未给出 QPS、文本长度上限等配额，需以控制台/限流文档为准。

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 403 | `NoPermission` | You are not authorized to perform this action, Please check the assignment of the workspaceId. | 检查 `workspaceId` 是否正确、RAM 是否授予 `quanmiaolightapp:RunEnterpriseVocAnalysis` |

更多错误码见 QuanMiaoLightApp 2024-08-01 错误中心；接口字段变更以官方变更历史为准（目录与接口页均指向同一版本 `2024-08-01`，参见 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md)）。

## 来源文档

- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)
- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)


