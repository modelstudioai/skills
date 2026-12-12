# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

本页整理百炼「全妙轻应用」系列中 **泛企业 VOC 挖掘** 目录下的 API（产品代码 `QuanMiaoLightApp`，版本 `2024-08-01`）。该目录当前仅包含一个接口 `RunEnterpriseVocAnalysis`，用于对企业场景下的用户评论、反馈等文本做结构化 VOC（Voice of Customer）分析，如提取购买动机、未满足需求点、使用场景、正负面观点，并按自定义标签体系做命中过滤。以下内容面向需要直接调用 OpenAPI 的开发者，覆盖请求方式、参数语义、返回结构与调用限制。

## 接口清单与能力

根据 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 的目录定义，该分组下只有一个 API：

| 接口 | 说明 |
| --- | --- |
| `RunEnterpriseVocAnalysis` | 企业 VOC 分析，输入文本 + 任务描述 + 标签体系，输出摘要文本、标签过滤结果与 token 用量 |

能力要点（详见 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)）：

- **自定义抽取维度**：通过 `taskDescription` 用自然语言描述抽取任务（示例中给出「索引 / 购买动机 / 未满足需求点 / 使用场景 / 正负面观点」五个维度）。
- **业务标签体系**：`tags` 定义标签名与标签定义提示词，由模型判定文本是否属于该标签。
- **过滤标签**：`filterTags` 用于二次筛选，返回每个标签的命中情况（`hit`、`tagValue` 为「是 / 否」）。
- **模型可选**：通过 `modelId` 指定推理模型，示例值为 `qwen-max`。
- **溯源与推理内容**：`sourceTrace` 开启溯源；返回体中的 `reasonContent` 承载推理模型的思考内容。

## 请求方式与鉴权

```text
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

- **路径参数**：`workspaceId`（string，必填），百炼业务空间唯一标识，示例 `llm-xx`。
- **RAM 授权**：Action 为 `quanmiaolightapp:RunEnterpriseVocAnalysis`，资源类型为「全部资源」（`*`），无条件关键字、无关联操作。
- **API Key**：请求体中的 `apiKey` 传百炼 APIKEY（示例 `sk-xxxx`）。
- 可在 OpenAPI Explorer 中直接调试，免去签名计算，并自动生成 SDK 示例代码。

> **注意**：授权表中该操作的「访问级别」标注为 `none`，而非文档说明里列举的 Write/Read/List，配置 RAM 策略时请以 Action 名称为准，不要依赖访问级别做分级判断。

## 关键请求参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `taskDescription` | string | 任务描述，定义抽取维度与角色设定，是决定输出质量的核心字段 |
| `content` | string | 待分析文本内容；示例任务描述中要求输入为「评论 JSON 数组」并按索引对齐 |
| `modelId` | string | 模型 ID，如 `qwen-max` |
| `outputFormat` | string | 输出格式约束，如 `按照如下格式输出：{"text1": "xxxx", "text2": "xxxx"}` |
| `extraInfo` | string | 业务补充信息 |
| `tags` | array\<object\> | 业务标签体系，元素含 `tagName`、`tagDefinePrompt` |
| `filterTags` | array\<object\> | 过滤标签，结构同 `tags` |
| `sourceTrace` | boolean | 是否启用溯源 |
| `positiveFilter` | boolean | 文档未给出描述，语义需实测确认 |
| `akProxy` | string | 文档未给出描述（值为 none） |
| `apiKey` | string | 百炼 APIKEY |

> **注意**：参数表中所有请求参数（含 `content`、`taskDescription`）均标注为「否」（非必填），但从功能语义看，缺少待分析文本与任务描述无法产出有效结果。建议按必填处理 `content` 与 `taskDescription`，其余按需传入。

## 返回结构

响应分为 `header`、`payload`、`requestId` 三部分：

- `header`：`event`（如 `task-finished`）、`errorCode`、`errorMessage`、`sessionId`、`taskId`、`traceId`。
- `payload.output`：
  - `text`：输出摘要文本；
  - `filterResult.filterResults[]`：`tagName`（命中的过滤标签）、`tagValue`（是 / 否）、`hit`（boolean）；
  - `reasonContent`：推理模型返回的推理内容。
- `payload.usage`：`inputTokens`、`outputTokens`、`totalTokens`。
- `requestId`：请求唯一标识，排障时提供该值。

正常返回示例（节选自 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)）：

```json
{
  "header": {
    "event": "task-finished",
    "sessionId": "xxxx",
    "taskId": "xxxx",
    "traceId": "xxxxx"
  },
  "payload": {
    "output": {
      "text": "输出摘要文本\n\n",
      "filterResult": {
        "filterResults": [
          { "tagName": "过滤标签命中的标签", "tagValue": "是", "hit": true }
        ]
      },
      "reasonContent": ""
    },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  },
  "requestId": "49483FFC-0CB9-5163-8D3E-234E276E6DA8"
}
```

> **注意**：原文的「正常返回示例」中同时出现 `errorCode: "AccessForbidden"` 与 `event: "task-finished"`，属于示例拼接问题。实际调用请以 `header.errorCode` 是否为空作为成功判据，不要照抄示例中的错误码字段。

## 使用建议

1. **先定标签体系再写任务描述**：`tags` / `filterTags` 中的 `tagDefinePrompt` 应写清判定边界（正例、反例），避免标签语义重叠导致 `hit` 抖动。
2. **批量评论按数组传入**：若需要逐条对齐结果，在 `taskDescription` 中显式要求输出「索引（从 0 开始）」，并在 `content` 中传入评论 JSON 数组。
3. **结构化输出**：需要下游程序解析时使用 `outputFormat` 固定 JSON schema；需要溯源定位原文时改用 `sourceTrace`（二者互斥，见下）。
4. **成本核算**：以 `payload.usage.totalTokens` 为准做用量统计，`modelId` 换用更大模型会显著影响 token 消耗与延迟。
5. **链路排查**：保留 `requestId`、`header.traceId`、`taskId`，便于定位单次分析任务。

## 限制与注意事项

- **溯源与自定义输出格式互斥**：`sourceTrace = true` 时不支持自定义 `outputFormat`。需要严格 JSON 输出的场景请关闭溯源。
- **workspaceId 必须正确**：错误码 `403 / NoPermission`（`You are not authorized to perform this action, Please check the assignment of the workspaceId.`）通常由业务空间 ID 传错或 RAM 未授权导致。
- **文档未覆盖的字段**：`akProxy`、`positiveFilter` 在原文中无描述与示例，属于未公开说明的参数，生产环境不建议依赖。
- **模型可用性**：文档仅给出 `qwen-max` 示例，未列出完整可选模型清单；`reasonContent` 仅在使用推理类模型时才会有内容。
- **错误码与变更**：完整错误码见错误中心 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`；接口字段可能随版本调整，集成前请核对官方变更历史。

## 来源文档

- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)
- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)


