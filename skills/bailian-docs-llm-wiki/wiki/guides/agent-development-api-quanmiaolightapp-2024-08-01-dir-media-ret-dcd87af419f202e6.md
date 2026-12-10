# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本页面介绍百炼平台全妙轻应用系列中「传媒/零售文章风格与格式学习」API 目录及其核心接口 `RunStyleWriting`。该接口允许开发者通过学习样本文章提取文体特征，并基于指定主题生成风格一致的创作内容，适用于传媒和零售场景下的自动化文案生产。

## 功能概述

[传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 目录下包含一个 API 接口：

| 接口名称 | 说明 |
|---|---|
| `RunStyleWriting` | 根据学习样本分析文体特征，并按指定主题和风格生成文章内容 |

该接口支持三种处理阶段（通过 `processStage` 参数控制）：

- **`full`**：同时生成特点分析和创作内容
- **`analysisStage`**：仅生成文体特点分析
- **`creationStage`**：仅生成创作内容

此外，可通过 `useSearch` 参数开启互联网自动检索以补充素材。

## 请求方式

```
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

### 路径参数

| 名称 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `workspaceId` | string | 是 | 业务空间 ID，如 `llm-2setzb9xb8mx` |

### 请求参数

以下为 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 接口的完整请求参数：

| 名称 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `learningSamples` | array\<string\> | 否 | 作为学习样本的文章集合，用于提取文体风格特征 |
| `writingTheme` | string | 否 | 写作主题，可自定义调整生成效果 |
| `styleFeature` | string | 否 | 文体特征标识符；若指定，接口将按此特征进行写作，而非从样本中自动提取 |
| `referenceMaterials` | array\<string\> | 否 | 大模型生成内容的参考素材集合 |
| `processStage` | string | 否 | 处理阶段：`full` / `analysisStage` / `creationStage` |
| `useSearch` | boolean | 否 | 是否自动检索互联网补充素材 |

> **注意**：所有请求参数均标记为"非必填"，但实际使用中至少需要提供 `learningSamples` 或 `styleFeature` 之一来定义目标文体风格，否则接口可能无法产出有意义的结果。建议结合 `writingTheme` 一起使用以获得最佳效果。

## 返回结构

接口采用流式输出，返回 JSON 结构如下：

```json
{
  "end": true,
  "header": {
    "event": "task-progress-start-generating",
    "requestId": "0EB27AE3-CA53-5FAE-83C6-EE66CA4DF5DF",
    "sessionId": "3cd10828-0e42-471c-8f1a-931cde20b035",
    "taskId": "d3be9981-ca2d-4e17-bf31-1c0a628e9f99",
    "traceId": "2150451a17191950923411783e2927"
  },
  "payload": {
    "output": {
      "text": "生成的文章内容"
    },
    "usage": {
      "inputTokens": 1816,
      "outputTokens": 96,
      "totalTokens": 1912
    }
  }
}
```

关键字段说明：

| 字段 | 说明 |
|---|---|
| `end` | `true` 表示输出完成 |
| `header.event` | 事件类型，用于判断当前流式阶段 |
| `header.errorCode` / `errorMessage` | 异常时返回错误码和信息 |
| `payload.output.text` | 生成的文本内容 |
| `payload.usage` | Token 用量统计（输入/输出/总计） |

## 授权与权限

调用此接口需要 RAM 权限策略中包含以下 Action：

```
quanmiaolightapp:RunStyleWriting
```

资源类型为全部资源（`*`），不支持资源级授权。

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
|---|---|---|
| 403 | `NoPermission` | 未授权，请检查 `workspaceId` 是否正确赋值 |

更多错误码参见[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

## 使用建议与注意事项

1. **调试**：可在 OpenAPI Explorer 中直接运行 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 接口，免去签名计算，并自动生成 SDK 代码示例。

2. **分阶段调用**：如果只需要分析样本文章的文体特征而不生成新内容，可将 `processStage` 设为 `analysisStage`，将分析结果中的 `styleFeature` 缓存后在后续 `creationStage` 调用中复用，减少重复分析的 Token 消耗。

3. **素材与样本的区别**：`learningSamples` 用于风格学习（提取写法、结构、语气等特征），`referenceMaterials` 用于提供事实性内容素材。两者用途不同，不应混淆。

4. **互联网检索**：开启 `useSearch` 后接口会自动联网补充素材，适用于需要时效性信息的写作场景，但可能增加响应延迟。

## 来源文档

- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)
- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)


