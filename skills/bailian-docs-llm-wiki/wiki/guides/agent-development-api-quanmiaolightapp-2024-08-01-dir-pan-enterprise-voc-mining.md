# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

本页面整理百炼「全妙轻应用」系列中 **泛企业 VOC 挖掘** 目录下的 API（版本 `2024-08-01`），当前该目录仅包含 `RunEnterpriseVocAnalysis` 一个接口，用于对企业用户评论、反馈等文本做结构化 VOC（Voice of Customer）分析。接口支持自定义任务描述、标签体系与过滤标签，可返回摘要文本、标签命中结果与 token 消耗，适用于购买动机、未满足需求、使用场景、正负面观点等维度的批量抽取。

## 接口清单与能力

根据 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 目录页，该能力域下只有一个 API：

| 接口 | 说明 |
| --- | --- |
| `RunEnterpriseVocAnalysis` | 企业 VOC 分析，从文本中抽取维度关键词/短语并按标签体系过滤 |

核心能力（详见 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)）：

- **维度抽取**：通过 `taskDescription` 指定抽取维度，官方示例给出「索引 / 购买动机 / 未满足需求点 / 使用场景 / 正负面观点」四类维度 + 评论索引。
- **标签体系**：`tags` 定义业务标签及标签定义提示词（`tagDefinePrompt`）。
- **标签过滤**：`filterTags` 定义过滤标签，返回 `filterResults`（命中标签、命中值「是/否」、`hit` 布尔值）。
- **溯源与推理**：`sourceTrace` 开启溯源；`reasonContent` 返回推理模型的推理内容。
- **模型可选**：通过 `modelId` 指定模型，文档示例值为 `qwen-max`（文档未给出完整可选模型清单）。

## 关键参数

### 请求语法与路径参数

```text
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

| 名称 | 位置 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- | --- |
| `workspaceId` | path | string | 是 | 百炼业务空间唯一标识，示例 `llm-xx` |

### 请求参数（Body）

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| `taskDescription` | string | 任务描述，定义抽取维度与角色设定 |
| `modelId` | string | 模型 ID，示例 `qwen-max` |
| `content` | string | 待分析文本内容 |
| `outputFormat` | string | 输出格式约束，如 `{"text1": "xxxx", "text2": "xxxx"}` |
| `extraInfo` | string | 业务补充信息 |
| `tags` | array\<object\> | 业务标签体系，元素含 `tagName`、`tagDefinePrompt` |
| `filterTags` | array\<object\> | 过滤标签，元素含 `tagName`、`tagDefinePrompt` |
| `apiKey` | string | 百炼 API Key，示例 `sk-xxxx` |
| `sourceTrace` | boolean | 是否启用溯源；**启用时不支持自定义 `outputFormat`** |
| `positiveFilter` | boolean | 文档未提供描述 |
| `akProxy` | string | 文档未提供描述（值为 `none`） |

> **注意**：官方参数表中所有 Body 参数均标注为「否」（非必填），但 `content`、`apiKey` 在实际调用中通常是必需的；`akProxy`、`positiveFilter` 在原文中缺少语义说明，接入前建议先在 OpenAPI Explorer 中验证行为，不要依赖默认值假设。

### 返回参数

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| `header.event` | string | 事件类型，如 `task-finished` |
| `header.errorCode` / `errorMessage` | string | 错误码与错误描述 |
| `header.sessionId` / `taskId` / `traceId` | string | 会话、任务、全链路唯一标识 |
| `payload.output.text` | string | 输出摘要文本 |
| `payload.output.filterResult.filterResults[]` | array\<object\> | `tagName`（命中标签）、`tagValue`（是/否）、`hit`（是否命中） |
| `payload.output.reasonContent` | string | 推理模型返回的推理内容 |
| `payload.usage` | object | `inputTokens`、`outputTokens`、`totalTokens` |
| `requestId` | string | 请求 ID |

## 使用方式

1. **获取 `workspaceId`**：从百炼控制台业务空间获取，拼接到请求路径中。
2. **配置 RAM 权限**：权限点为 `quanmiaolightapp:RunEnterpriseVocAnalysis`，访问级别标注为 `none`，资源类型为「全部资源」（`*`），即**不支持资源级授权**，无关联操作。
3. **调试**：可在 OpenAPI Explorer 中直接运行该接口（免签名计算），运行成功后自动生成 SDK 示例代码。
4. **构造请求**：填写 `content` + `taskDescription`（+ 可选 `tags` / `filterTags` / `outputFormat`），指定 `modelId`。
5. **解析响应**：以 `header.event == task-finished` 判断任务结束，读取 `payload.output.text` 与 `filterResults`，并用 `usage` 做成本统计。

正常返回示例（摘自 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)）：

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

### 错误码

| HTTP status code | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 403 | `NoPermission` | You are not authorized to perform this action, Please check the assignment of the workspaceId. | 检查 `workspaceId` 是否正确、RAM 是否已授权 |

完整错误码见阿里云错误中心（产品 `QuanMiaoLightApp`，版本 `2024-08-01`）。

## 限制和注意事项

- **溯源与输出格式互斥**：`sourceTrace=true` 时不支持自定义 `outputFormat`，需要严格 JSON 结构时不要开启溯源。
- **授权粒度**：该操作不支持资源级授权，只能对「全部资源」授权，无法按业务空间做细粒度隔离。
- **模型清单未穷举**：文档仅给出 `qwen-max` 示例，其他模型是否可用需自行验证；`reasonContent` 仅在使用推理模型时有内容。
- **输出为文本**：`payload.output.text` 是字符串，即使指定了 JSON 形式的 `outputFormat`，仍需业务侧自行反序列化并做容错。
- **文档一致性问题**：

> **注意**：原文「正常返回示例」中仍保留了 `"errorCode": "AccessForbidden"` 与 `"errorMessage": "错误信息"`，这与「正常返回」语义矛盾，应视为模板占位值；实际成功响应不应包含错误码，请以 `header.event` 和 HTTP 状态码判断结果。

> **注意**：目录页 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 仅列出 `RunEnterpriseVocAnalysis`，未提供批量/异步任务查询接口；若需批量处理长评论列表，需在客户端自行分片与并发控制，并关注 `usage` 中的 token 消耗。

- **变更历史**：接口参数可能随版本调整，上线前请核对阿里云 OpenAPI 门户中 `RunEnterpriseVocAnalysis` 的变更详情。

## 来源文档

- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)
- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)


