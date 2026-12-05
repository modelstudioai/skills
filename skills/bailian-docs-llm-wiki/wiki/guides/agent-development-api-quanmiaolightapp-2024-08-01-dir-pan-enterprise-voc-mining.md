# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

泛企业 VOC（Voice of Customer）挖掘是百炼平台全妙轻应用系列中面向企业客户声音分析的能力，通过 `RunEnterpriseVocAnalysis` 接口从用户评论、反馈等文本中提取购买动机、未满足需求、使用场景、正负面观点等结构化维度信息。该能力属于 QuanMiaoLightApp API（版本 2024-08-01），支持自定义标签体系与过滤标签，适用于产品洞察、舆情分析等业务场景。

## 功能概述

根据 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 目录文档，该分类下当前仅包含一个接口：

| 接口 | 说明 |
| --- | --- |
| `RunEnterpriseVocAnalysis` | 企业 VOC 分析，对输入文本执行维度抽取、标签命中判断与摘要输出 |

核心能力包括：

- **维度抽取**：按任务描述（`taskDescription`）定义的维度（如购买动机、未满足需求点、使用场景、正负面观点）从评论列表中抽取关键词和短语，并以评论索引关联结果。
- **业务标签体系**：通过 `tags` 传入标签名称及定义提示词，实现自定义分类打标。
- **过滤标签**：通过 `filterTags` 判断文本是否命中指定标签，返回命中状态与取值（是/否）。
- **溯源**：`sourceTrace=true` 时启用溯源能力。

## 请求方式

```text
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

- **路径参数**：`workspaceId`（string，必填），百炼业务空间唯一标识，形如 `llm-xx`。
- **鉴权**：RAM 权限点为 `quanmiaolightapp:RunEnterpriseVocAnalysis`，资源类型为全部资源（不支持资源级授权），无条件关键字与关联操作。也可在请求体中传入百炼 `apiKey`（形如 `sk-xxxx`）。
- **调试**：可在 OpenAPI Explorer 中直接运行该接口并自动生成 SDK 代码示例，免去手动计算签名。

## 关键请求参数

以下参数整理自 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 接口文档，均为可选：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `content` | string | 待分析的文本内容 |
| `taskDescription` | string | 任务描述，定义抽取维度与角色设定（如数据分析师从评论 JSON 数组中按索引抽取四个维度） |
| `modelId` | string | 模型 ID，示例值 `qwen-max` |
| `outputFormat` | string | 自定义输出格式，如 `{"text1": "xxxx", "text2": "xxxx"}` |
| `extraInfo` | string | 业务补充信息 |
| `tags` | array\<object\> | 业务标签体系，每项含 `tagName`（标签名称）、`tagDefinePrompt`（标签定义提示词） |
| `filterTags` | array\<object\> | 过滤标签，结构同 `tags` |
| `sourceTrace` | boolean | 是否启用溯源 |
| `positiveFilter` | boolean | 正向过滤开关（原文档未提供描述） |
| `apiKey` | string | 百炼 API Key |
| `akProxy` | string | 原文档未提供描述 |

### 模型选择

接口通过 `modelId` 指定分析模型，官方示例值为 `qwen-max`。原始文档未列出完整的可选模型清单，建议以控制台或实际调用验证为准。

## 返回结构

响应分为 `header`、`payload`、`requestId` 三部分：

- **header**：`event`（事件，如 `task-finished`）、`sessionId`、`taskId`、`traceId`、`errorCode`、`errorMessage`。
- **payload.output**：
  - `text`：输出摘要文本；
  - `filterResult.filterResults[]`：过滤结果列表，每项含 `tagName`（命中的标签）、`tagValue`（是/否）、`hit`（boolean，是否命中）；
  - `reasonContent`：推理模型返回的推理内容。
- **payload.usage**：`inputTokens` / `outputTokens` / `totalTokens`，用于统计 token 消耗。

正常返回示例（JSON）：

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

## 限制与注意事项

- **溯源与输出格式互斥**：启用 `sourceTrace` 时不支持自定义 `outputFormat`，二者不可同时使用。
- **权限错误**：HTTP 403 / `NoPermission`（"You are not authorized to perform this action"）通常由 `workspaceId` 赋值错误或 RAM 授权缺失导致，请优先检查业务空间 ID 与权限策略。更多错误码见阿里云错误中心（QuanMiaoLightApp / 2024-08-01）。
- **参数文档不完整**：`positiveFilter`、`akProxy` 在原始文档中无描述，语义需自行验证，生产环境慎用。

> **注意**：[RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 的"正常返回示例"中 `header.errorCode` 仍为 `AccessForbidden`、`errorMessage` 为"错误信息"，这与正常返回语义矛盾，应为文档模板残留。实际开发中请以 `errorCode` 是否为空及 `event` 状态判断请求成败，不要照搬示例中的错误字段。

> **注意**：授权信息表中该操作的访问级别标注为 `none`，且所有请求参数均标记为"否"（非必填），但实际调用至少需要有效的 `workspaceId` 与待分析内容 `content`，否则无法产生有意义的分析结果。文档标注与实际行为可能存在偏差，建议通过 OpenAPI Explorer 实测确认。

## 来源文档

- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)
- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)


