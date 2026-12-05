# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

泛企业 VOC（Voice of Customer）挖掘是百炼平台全妙轻应用系列中面向企业客户声音分析的 API 能力，通过 `RunEnterpriseVocAnalysis` 接口从用户评论、反馈等文本中提取购买动机、未满足需求、使用场景、正负面观点等结构化信息。该接口属于 QuanMiaoLightApp 2024-08-01 版本 API，支持自定义标签体系与过滤规则，适用于产品洞察、舆情分析等业务场景。

## 功能概述

根据 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 目录文档，该模块当前仅包含一个接口：

| 接口 | 说明 |
| --- | --- |
| `RunEnterpriseVocAnalysis` | 企业 VOC 分析，对输入文本进行维度化关键词提取与标签过滤 |

典型分析维度包括：索引定位、购买动机、未满足需求点、使用场景、正负面观点。具体维度可通过 `taskDescription` 自定义。

## 请求方式

```text
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

- **路径参数**：`workspaceId`（string，必填），百炼业务空间唯一标识，形如 `llm-xx`。
- **鉴权**：RAM 权限点为 `quanmiaolightapp:RunEnterpriseVocAnalysis`，资源类型为全部资源（不支持资源级授权）。也可通过请求体中的 `apiKey`（百炼 APIKEY，形如 `sk-xxxx`）鉴权。
- 可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码示例。

## 关键请求参数

以下参数整理自 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `content` | string | 待分析的文本内容（如用户评论列表） |
| `taskDescription` | string | 任务描述，定义分析角色与提取维度（Prompt） |
| `modelId` | string | 模型 ID，示例值为 `qwen-max` |
| `outputFormat` | string | 自定义输出格式，如 `{"text1": "xxxx", "text2": "xxxx"}` |
| `extraInfo` | string | 业务补充信息 |
| `tags` | array\<object\> | 业务标签体系，每项含 `tagName`（标签名称）和 `tagDefinePrompt`（标签定义提示词） |
| `filterTags` | array\<object\> | 过滤标签，结构同 `tags`，用于命中判断 |
| `sourceTrace` | boolean | 是否启用溯源 |
| `positiveFilter` | boolean | 正向过滤开关（原文档未提供描述） |
| `apiKey` | string | 百炼 APIKEY |

> **注意**：启用溯源（`sourceTrace=true`）时**不支持自定义 `outputFormat`**，两者互斥，请勿同时设置。

## 返回结构

响应分为 `header`、`payload`、`requestId` 三部分：

- **header**：`event`（事件，如 `task-finished`）、`sessionId`、`taskId`、`traceId`、`errorCode`、`errorMessage`。
- **payload.output**：
  - `text`：输出摘要文本；
  - `filterResult.filterResults[]`：过滤结果列表，每项含 `tagName`（命中标签）、`tagValue`（是/否）、`hit`（是否命中）；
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

## 错误码与排查

| HTTP 状态码 | 错误码 | 处理建议 |
| --- | --- | --- |
| 403 | `NoPermission` | 检查 `workspaceId` 赋值是否正确，确认 RAM 授权 |
| — | `AccessForbidden` | header 中可能返回的业务错误码，检查 APIKEY 与权限配置 |

更多错误码参见阿里云错误中心（QuanMiaoLightApp / 2024-08-01）。

## 限制与注意事项

1. **溯源与输出格式互斥**：`sourceTrace=true` 时不能自定义 `outputFormat`。
2. **参数均为可选**：除路径参数 `workspaceId` 外，请求体参数在文档中均标注为非必填，但实际调用需至少提供 `content` 与分析任务描述才有意义。
3. **模型选择**：`modelId` 示例为 `qwen-max`，原文档未列出完整支持模型清单，建议以控制台或最新 API 文档为准。
4. **文档完整性**：`positiveFilter`、`akProxy` 等参数在原始文档中缺少描述，语义需通过调试确认。

> **注意**：[泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 目录页仅列出单接口，而 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 详情文档中部分字段（如 `akProxy`）描述为 "none"，属于文档未完善项而非实际取值，集成时请以变更历史与线上 API 元数据为准。

## 来源文档

- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)
- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)


