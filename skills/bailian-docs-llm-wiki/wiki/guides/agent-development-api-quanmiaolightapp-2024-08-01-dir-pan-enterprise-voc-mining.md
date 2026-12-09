# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

泛企业 VOC（Voice of Customer）挖掘是百炼平台全妙轻应用系列提供的 API 能力，用于从用户评论、反馈等文本中提取购买动机、未满足需求、使用场景、正负面观点等结构化信息。该目录当前仅包含一个接口 `RunEnterpriseVocAnalysis`，通过 HTTP POST 调用完成企业级客户声音分析任务。

## 功能概述

根据 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 的目录说明，该模块对外暴露的能力为：

| 接口 | 用途 |
| --- | --- |
| RunEnterpriseVocAnalysis | 对输入文本执行 VOC 分析，输出摘要文本、标签命中结果及 token 消耗 |

典型应用场景包括电商评论洞察、客服工单归因、产品口碑监测等。开发者可通过自定义 `taskDescription` 指定抽取维度，也可通过 `tags` / `filterTags` 传入业务标签体系进行分类与过滤。

## 请求方式

参考 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)，请求语法如下：

```text
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

- **路径参数**：`workspaceId`（string，必填），百炼业务空间唯一标识，形如 `llm-xx`。
- **鉴权**：RAM Action 为 `quanmiaolightapp:RunEnterpriseVocAnalysis`，资源类型为全部资源；同时支持通过请求体中的 `apiKey`（形如 `sk-xxxx`）传入百炼 API Key。
- **调试**：可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例代码。

## 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| taskDescription | string | 否 | 任务描述 Prompt，定义抽取维度（如购买动机、未满足需求点、使用场景、正负面观点） |
| modelId | string | 否 | 模型 ID，例如 `qwen-max` |
| content | string | 否 | 待分析的文本内容 |
| outputFormat | string | 否 | 期望的输出格式，例如 `{"text1": "xxxx", "text2": "xxxx"}` |
| extraInfo | string | 否 | 业务补充信息 |
| tags | array\<object\> | 否 | 业务标签体系，每项含 `tagName`、`tagDefinePrompt` |
| filterTags | array\<object\> | 否 | 过滤标签，结构同 `tags`，用于判定文本是否命中特定标签 |
| sourceTrace | boolean | 否 | 是否启用溯源 |
| positiveFilter | boolean | 否 | 正向过滤开关 |
| apiKey | string | 否 | 百炼 API Key |

> **注意**：`sourceTrace=true` 时不支持自定义 `outputFormat`，两者互斥，请在调用前二选一。

## 返回结构

响应体分为 `header`、`payload`、`requestId` 三部分：

- **header**：包含 `event`（如 `task-finished`）、`sessionId`、`taskId`、`traceId`，以及错误时的 `errorCode` / `errorMessage`。
- **payload.output**：
  - `text`：分析输出的摘要文本。
  - `filterResult.filterResults[]`：每个元素含 `tagName`、`tagValue`（"是"/"否"）、`hit`（boolean），表示过滤标签的命中情况。
  - `reasonContent`：推理模型返回的推理内容（若使用推理模型）。
- **payload.usage**：`inputTokens`、`outputTokens`、`totalTokens`，用于计费与配额统计。

正常返回示例：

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
      "text": "输出摘要文本",
      "filterResult": {
        "filterResults": [
          { "tagName": "标签名", "tagValue": "是", "hit": true }
        ]
      },
      "reasonContent": ""
    },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  },
  "requestId": "49483FFC-0CB9-5163-8D3E-234E276E6DA8"
}
```

## 错误码与限制

| HTTP 状态码 | 错误码 | 含义 |
| --- | --- | --- |
| 403 | NoPermission | workspaceId 未授权，请检查赋值与 RAM 权限 |
| — | AccessForbidden | header 中可能返回的访问拒绝错误码 |

更多错误码见阿里云错误中心（QuanMiaoLightApp / 2024-08-01）。

## 使用建议

1. **Prompt 设计**：在 `taskDescription` 中明确列出抽取维度和输出索引规则（如"索引从 0 开始对应输入 JSON 数组"），可显著提升结构化输出的稳定性。
2. **标签体系**：`tags` 用于分类打标，`filterTags` 用于布尔判定，二者语义不同，不要混用。
3. **溯源与格式**：需要引用原文片段时开启 `sourceTrace`，此时放弃 `outputFormat`，由服务端决定输出结构。
4. **成本控制**：关注返回的 `usage.totalTokens`，长文本建议分批调用。
5. **权限排查**：遇到 403 时优先核对 `workspaceId` 是否属于当前 AK/SK 或 API Key 所在的业务空间。

详细字段定义与变更历史请以 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 官方文档为准。

## 来源文档

- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)
- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)


