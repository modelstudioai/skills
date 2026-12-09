# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本页面汇总百炼平台 QuanMiaoLightApp（2024-08-01 版本）中「传媒/零售文章风格与格式学习」目录下的 API 能力。该目录当前提供 `RunStyleWriting` 接口，用于基于样本文章学习文体特征并按指定主题生成内容，支持流式输出与分阶段处理。适用于需要模仿特定写作风格进行批量内容生产的传媒、零售场景。

## 功能概述

根据 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 的目录定义，该模块仅包含一个接口：

| 接口 | 用途 |
| --- | --- |
| `RunStyleWriting` | 学习样本文章的文体特征，按主题生成符合该风格的内容 |

核心能力包括：
- **风格学习**：从 `learningSamples` 中提取文体特征。
- **定向创作**：结合 `writingTheme` 与 `referenceMaterials` 生成新内容。
- **阶段控制**：通过 `processStage` 选择仅分析、仅创作或完整流程。
- **联网补充**：可选开启互联网检索以丰富素材。

## 请求方式

```http
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

- **路径参数**：`workspaceId`（string，必填），业务空间 ID，获取方式参见应用调用文档。
- **授权 Action**：`quanmiaolightapp:RunStyleWriting`，资源类型为全部资源（不支持资源级授权）。
- 可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码。

详细字段定义见 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)。

## 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `learningSamples` | array\<string\> | 否 | 作为风格学习样本的文章集合 |
| `writingTheme` | string | 否 | 写作主题，可自定义调整效果 |
| `styleFeature` | string | 否 | 显式指定文体特征标识符；传入后接口按此特征写作，不再依赖样本推断 |
| `referenceMaterials` | array\<string\> | 否 | 供大模型生成时参考的内容素材 |
| `processStage` | string | 否 | `full`（分析+创作）、`analysisStage`（仅分析）、`creationStage`（仅创作） |
| `useSearch` | boolean | 否 | 是否自动检索互联网补充素材 |

> **注意**：所有请求参数在原始文档中均标记为"否"（非必填），但实际使用中若既不传 `learningSamples` 也不传 `styleFeature`，风格学习将缺乏依据。建议至少提供其中之一以保证输出质量。

## 返回结构

接口采用流式响应，每次推送包含 `header` 与 `payload`：

- **header**：通用元信息，含 `event`（如 `task-progress-start-generating`）、`sessionId`、`taskId`、`requestId`、`traceId`，以及异常时的 `errorCode` / `errorMessage`。
- **payload.output.text**：生成的文本片段。
- **payload.usage**：Token 用量（`inputTokens` / `outputTokens` / `totalTokens`）。
- **end**：布尔值，`true` 表示本次任务输出完成。

正常返回示例：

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
    "output": { "text": "这是测试输出" },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

> **注意**：[RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 原文的"正常返回示例"中同时包含了 `errorCode: "403"` 和 `errorMessage`，这与成功响应的语义矛盾，应为文档示例拼接错误。集成时请以 `end=true` 且无 `errorCode` 作为成功判定依据。

## 错误码

| HTTP Status | 错误码 | 含义 |
| --- | --- | --- |
| 403 | NoPermission | workspaceId 赋值错误或 RAM 未授权 `quanmiaolightapp:RunStyleWriting` |

更多错误码请参考阿里云 API 错误中心（QuanMiaoLightApp / 2024-08-01）。

## 使用建议与限制

1. **分阶段调用**：若需先审核风格分析结果再触发创作，可先用 `processStage=analysisStage` 获取特征，再将结果作为 `styleFeature` 传入 `creationStage`，避免重复学习开销。
2. **样本与素材区分**：`learningSamples` 决定"怎么写"，`referenceMaterials` 决定"写什么"，二者不可混用。
3. **流式消费**：客户端需按 SSE/流式协议逐条解析，依据 `end` 字段终止读取，不要等待单一 JSON 响应。
4. **权限前置检查**：调用前确认 RAM 策略已授予对应 Action，且 `workspaceId` 属于当前账号可访问的业务空间。
5. **变更追踪**：接口行为可能随版本更新调整，上线前请核对 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 目录下最新的变更历史链接。

## 来源文档

- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)
- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)


