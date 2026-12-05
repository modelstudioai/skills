# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本页面介绍百炼平台全妙轻应用系列中「传媒/零售文章风格与格式学习」API 目录下的 `RunStyleWriting` 接口。该接口用于根据用户提供的样本文章学习写作风格，并按照指定主题生成符合该风格的内容，适用于传媒和零售场景下的自动化文案创作。

## 功能概述

`RunStyleWriting` 提供以下核心能力：

- **风格学习**：通过传入样本文章（`learningSamples`），自动分析并提取文体特征。
- **风格化写作**：基于学习到的风格特征或手动指定的 `styleFeature`，围绕用户给定的写作主题生成内容。
- **素材补充**：支持传入参考素材（`referenceMaterials`），也可开启互联网自动检索（`useSearch`）补充素材。
- **分阶段处理**：可控制仅执行风格分析、仅执行内容创作，或两者同时执行。

详细接口定义参见 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)。

## 请求方式

```
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

### 路径参数

| 名称 | 类型 | 必填 | 说明 |
|------|------|------|------|
| workspaceId | string | 是 | 业务空间 ID，例如 `llm-2setzb9xb8mx` |

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
|------|------|------|------|
| learningSamples | array\<string\> | 否 | 作为学习样本的文章集合，接口会从中提取文体特征 |
| writingTheme | string | 否 | 写作主题，如"帮我写一篇关于妙笔产品的文案" |
| styleFeature | string | 否 | 文体特征标识符；若指定，则跳过样本分析，直接按此特征写作 |
| referenceMaterials | array\<string\> | 否 | 供大模型生成内容时参考的素材集合 |
| processStage | string | 否 | 处理阶段：`full`（分析+创作）、`analysisStage`（仅分析）、`creationStage`（仅创作） |
| useSearch | boolean | 否 | 是否自动检索互联网补充素材 |

> **注意**：所有请求参数均标记为"非必填"，但实际使用时至少需要提供 `learningSamples` 或 `styleFeature` 之一来确定写作风格，同时需要 `writingTheme` 来指定创作方向，否则接口行为未明确定义。建议开发者参照 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 目录页确认最新参数要求。

## 返回结构

接口采用流式输出，返回 JSON 结构包含以下关键字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| end | boolean | `true` 表示输出完成 |
| header.event | string | 事件类型，如 `task-progress-start-generating` |
| header.sessionId | string | 会话 ID |
| header.taskId | string | 生成任务 ID |
| header.errorCode | string | 异常错误码（正常时无值） |
| header.errorMessage | string | 异常错误信息 |
| payload.output.text | string | 生成的文本内容 |
| payload.usage.inputTokens | integer | 输入 Token 数 |
| payload.usage.outputTokens | integer | 输出 Token 数 |
| payload.usage.totalTokens | integer | 总 Token 数 |

### 返回示例

```json
{
  "end": true,
  "header": {
    "event": "task-progress-start-generating",
    "requestId": "0EB27AE3-CA53-5FAE-83C6-EE66CA4DF5DF",
    "sessionId": "3cd10828-0e42-471c-8f1a-931cde20b035",
    "taskId": "d3be9981-ca2d-4e17-bf31-1c0a628e9f99"
  },
  "payload": {
    "output": {
      "text": "这是测试输出"
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  }
}
```

## 授权与权限

调用此接口需要 RAM 权限策略中包含 `quanmiaolightapp:RunStyleWriting` 操作授权，资源类型为全部资源（`*`）。

常见错误码：

| HTTP 状态码 | 错误码 | 说明 |
|-------------|--------|------|
| 403 | NoPermission | workspaceId 赋值错误或无权限，请检查业务空间配置 |

更多错误码可访问[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

## 使用建议与限制

1. **调试**：可在 OpenAPI Explorer 中直接运行该接口，自动生成 SDK 代码示例，免去签名计算。完整调试说明见 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)。
2. **processStage 选择**：如果仅需获取风格分析结果用于后续自定义流程，使用 `analysisStage`；如果已有明确的 `styleFeature`，可直接使用 `creationStage` 跳过分析步骤以降低延迟和 Token 消耗。
3. **useSearch 开销**：开启互联网检索会增加处理时间和潜在的 Token 用量，按需启用。
4. **流式消费**：返回为流式事件，客户端需持续读取直到 `end` 为 `true`，并关注 `header.errorCode` 以处理中途异常。

## 来源文档

- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)
- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)


