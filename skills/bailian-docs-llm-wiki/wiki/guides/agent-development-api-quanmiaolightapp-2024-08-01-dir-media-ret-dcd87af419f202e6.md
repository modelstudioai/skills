# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本页面介绍百炼平台全妙轻应用系列中「传媒/零售文章风格与格式学习」API 目录下的接口能力。该目录当前包含 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 接口，用于根据学习样本分析文体特征并生成风格一致的文章内容，适用于传媒和零售场景的文案创作。

## 功能概述

[传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 目录提供以下核心能力：

- **文体特征分析**：从用户提供的样本文章中提取写作风格、结构特点等特征
- **风格化内容创作**：基于分析出的文体特征或用户指定的特征描述，生成符合目标风格的文章
- **互联网素材补充**：可选开启自动检索互联网信息作为创作素材

## 关键参数

### 路径参数

| 名称 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 业务空间 ID，如 `llm-2setzb9xb8mx` |

### 请求参数（Body）

| 名称 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `learningSamples` | array\<string\> | 否 | 学习样本文章集合，用于分析文体特征 |
| `writingTheme` | string | 否 | 写作主题，支持自定义调整 |
| `styleFeature` | string | 否 | 文体特征标识符；指定后按该特征进行写作，跳过样本分析 |
| `referenceMaterials` | array\<string\> | 否 | 内容素材集合，供大模型生成时参考 |
| `processStage` | string | 否 | 处理阶段：`full`（分析+创作）、`analysisStage`（仅分析）、`creationStage`（仅创作） |
| `useSearch` | boolean | 否 | 是否自动检索互联网补充素材 |

### 返回结构

响应为流式输出，核心字段：

```json
{
  "end": true,
  "header": {
    "event": "task-progress-start-generating",
    "sessionId": "...",
    "taskId": "...",
    "requestId": "..."
  },
  "payload": {
    "output": { "text": "生成的文章内容" },
    "usage": { "inputTokens": 1816, "outputTokens": 96, "totalTokens": 1912 }
  }
}
```

- `end`：标识输出是否完成
- `header.event`：事件类型，用于区分不同阶段的流式消息
- `payload.output.text`：实际生成的文本内容
- `payload.usage`：Token 用量统计

## 使用方式

### 请求语法

```
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

### 典型调用流程

1. **完整流程**（`processStage=full`）：传入 `learningSamples` + `writingTheme`，接口先分析样本风格再创作内容
2. **仅分析**（`processStage=analysisStage`）：传入 `learningSamples`，获取文体特征描述
3. **仅创作**（`processStage=creationStage`）：传入 `styleFeature` + `writingTheme`（可选 `referenceMaterials`），直接按指定风格生成

### RAM 授权

调用需在 RAM 策略中授予 `quanmiaolightapp:RunStyleWriting` 权限，资源类型为全部资源。

### 调试

可通过 OpenAPI Explorer 在线调试，自动生成 SDK 代码示例。详见 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 接口文档。

## 限制和注意事项

- 所有请求参数均为非必填，但实际使用中至少需要提供 `learningSamples` 或 `styleFeature` 之一才能产生有意义的输出
- `workspaceId` 必须正确赋值，否则返回 403 错误（`NoPermission`）
- 接口采用流式输出，客户端需处理 SSE 事件流，通过 `end=true` 判断生成完成

> **注意**：`processStage` 参数的三个取值（`full`、`analysisStage`、`creationStage`）在原始文档中未标注默认值。建议开发者显式指定该参数以避免歧义。

### 错误码

| HTTP 状态码 | 错误码 | 说明 |
|------------|--------|------|
| 403 | NoPermission | workspaceId 赋值错误或无权限 |

更多错误码参考阿里云错误中心。

## 来源文档

- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)
- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)


