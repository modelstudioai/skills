# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

泛企业 VOC（Voice of Customer）挖掘是百炼平台全妙轻应用系列中面向企业客户声音分析的能力，通过 `RunEnterpriseVocAnalysis` 接口从用户评论、反馈等非结构化文本中提取购买动机、未满足需求点、使用场景、正负面观点等维度的结构化信息。该能力属于 QuanMiaoLightApp API（版本 2024-08-01），支持自定义标签体系与过滤规则，适用于产品洞察、舆情分析等业务场景。

## 接口概览

根据 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 目录页，当前该分类下仅包含一个接口：

| 接口名称 | 功能说明 |
|---|---|
| `RunEnterpriseVocAnalysis` | 企业 VOC 分析，对输入文本进行多维度结构化提取与标签过滤 |

详细参数与调用方式参见 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)。

## 支持的模型

请求参数 `modelId` 用于指定推理模型，示例值为 `qwen-max`。开发者可根据业务需要传入其他百炼平台支持的模型 ID。

> **注意**：原始文档未列出完整的可选模型列表，建议参考百炼平台模型广场确认可用模型及其兼容性。

## 关键参数

### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `workspaceId` | string | 是 | 百炼业务空间唯一标识，格式如 `llm-xx` |

### 核心请求参数

以下参数整理自 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 接口文档：

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `content` | string | 否 | 待分析的文本内容 |
| `taskDescription` | string | 否 | 任务描述，用于指导模型提取维度（如购买动机、未满足需求点、使用场景、正负面观点） |
| `modelId` | string | 否 | 推理模型 ID，如 `qwen-max` |
| `outputFormat` | string | 否 | 自定义输出格式，如 `{"text1": "xxxx", "text2": "xxxx"}` |
| `extraInfo` | string | 否 | 业务补充信息 |
| `apiKey` | string | 否 | 百炼 API Key，格式如 `sk-xxxx` |
| `sourceTrace` | boolean | 否 | 是否启用溯源。**启用时不支持自定义 outputFormat** |
| `positiveFilter` | boolean | 否 | 正向过滤开关（文档未提供详细描述） |

### 标签体系参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `tags` | array\<object\> | 业务标签体系，每个对象包含 `tagName`（标签名称）和 `tagDefinePrompt`（标签定义提示词） |
| `filterTags` | array\<object\> | 过滤标签，结构同 `tags`，用于对分析结果进行二次筛选 |

## 使用方式

### 请求语法

```http
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

### 调试

可在 OpenAPI Explorer 中直接运行该接口，免去签名计算。运行成功后可自动生成 SDK 代码示例。

### RAM 授权

调用前需为 RAM 用户或角色授予以下权限：

| Action | 访问级别 | 资源类型 |
|---|---|---|
| `quanmiaolightapp:RunEnterpriseVocAnalysis` | none | 全部资源（`*`） |

### 返回结构

响应为 JSON 格式，核心字段如下：

```json
{
  "header": {
    "errorCode": "",
    "errorMessage": "",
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
          {
            "tagName": "命中的标签名",
            "tagValue": "是",
            "hit": true
          }
        ]
      },
      "reasonContent": ""
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  },
  "requestId": "49483FFC-0CB9-5163-8D3E-234E276E6DA8"
}
```

关键字段说明：

- **`header.event`**：事件状态，正常完成时为 `task-finished`。
- **`payload.output.text`**：模型输出的结构化分析摘要。
- **`payload.output.filterResult.filterResults`**：过滤标签命中结果，`hit` 为 `true` 表示命中，`tagValue` 取值"是"/"否"。
- **`payload.output.reasonContent`**：推理模型返回的推理过程内容（如有）。
- **`payload.usage`**：本次调用的 token 消耗统计。

## 限制和注意事项

1. **溯源与输出格式互斥**：当 `sourceTrace` 设为 `true` 时，不可同时指定自定义 `outputFormat`，否则行为未定义。
2. **权限校验**：若返回 HTTP 403 且错误码为 `NoPermission`，请检查 `workspaceId` 是否正确赋值以及 RAM 权限是否已配置。
3. **参数均为非必填**：除路径参数 `workspaceId` 外，所有请求参数均标记为非必填，但实际调用时至少应提供 `content` 和 `taskDescription` 以获得有意义的分析结果。
4. **`akProxy` 参数**：文档中该参数的描述和示例值均为 `none`，用途不明，建议非必要不传。

> **注意**：[泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 目录页仅列出单一接口，未提供版本变更或废弃说明。如需了解接口演进历史，请参考阿里云 OpenAPI 门户的变更详情页面。

## 来源文档

- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)
- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)


