# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本页面汇总百炼平台 QuanMiaoLightApp（全妙轻应用）2024-08-01 版本中「传媒/零售文章风格与格式学习」目录下的 API。该能力通过学习用户提供的样本文章，提取文体特征并按指定主题生成风格一致的内容，适用于传媒稿件撰写、零售营销文案等场景。当前目录下仅包含一个接口 `RunStyleWriting`。

## 功能概述

根据 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 的目录定义，该分组提供以下接口：

| 接口 | 说明 |
| --- | --- |
| RunStyleWriting | 基于学习样本进行文体特点分析，并按主题创作内容 |

接口支持三种处理阶段：仅做特点分析、仅做内容创作、或两者一次性完成；同时可选开启互联网检索以补充素材。输出为流式事件结构，携带 token 用量统计。

## 请求方式

```text
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

**路径参数**

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 业务空间 ID，例如 `llm-2setzb9xb8mx` |

可在 OpenAPI Explorer 中直接调试该接口，免去自行计算签名的步骤，调试成功后可自动生成 SDK 代码示例。详见 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)。

## 关键请求参数

以下参数均为**非必填**，但实际使用中至少需要提供学习样本或文体特征之一，否则无法体现"风格学习"的效果。

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| learningSamples | array\<string\> | 作为学习样本的文章集合，模型从中提取文体特征 |
| writingTheme | string | 写作主题，可自定义调整生成效果，如"帮我写一篇关于妙笔产品的文案" |
| styleFeature | string | 文体特征标识符。**指定后接口将按该特征写作**，可跳过样本分析直接使用已有特征描述 |
| referenceMaterials | array\<string\> | 供大模型生成内容时使用的素材集合 |
| processStage | string | 处理阶段：`full`（特点分析 + 创作）、`analysisStage`（仅特点分析）、`creationStage`（仅创作） |
| useSearch | boolean | 是否自动检索互联网补充素材 |

### 典型组合用法

- **先分析后创作**：第一次调用传 `learningSamples` + `processStage=analysisStage`，拿到文体特征文本；第二次调用把该文本填入 `styleFeature`，配合 `writingTheme` 与 `processStage=creationStage` 生成内容。这样可复用同一套风格批量出稿。
- **一步到位**：传 `learningSamples` + `writingTheme` + `processStage=full`。
- **热点类稿件**：开启 `useSearch=true`，并通过 `referenceMaterials` 补充自有事实素材。

## 返回结构

响应为流式事件对象，主要字段如下（完整字段见 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 返回参数章节）：

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| end | boolean | 输出是否完成，`true` 表示结束 |
| header | object | 流式输出头，含通用信息 |
| header.event | string | 事件类型，如 `task-progress-start-generating` |
| header.eventInfo | string | 事件描述 |
| header.requestId / sessionId / taskId / traceId | string | 请求、会话、任务与链路追踪 ID |
| header.errorCode / errorMessage | string | 异常错误码与信息 |
| payload.output.text | string | 生成的文本内容 |
| payload.usage | object | `inputTokens` / `outputTokens` / `totalTokens` |

正常返回示例：

```json
{
  "end": true,
  "header": {
    "event": "task-progress-start-generating",
    "eventInfo": "模型生成事件",
    "requestId": "0EB27AE3-CA53-5FAE-83C6-EE66CA4DF5DF",
    "sessionId": "3cd10828-0e42-471c-8f1a-931cde20b035",
    "taskId": "d3be9981-ca2d-4e17-bf31-1c0a628e9f99",
    "traceId": "2150451a17191950923411783e2927"
  },
  "payload": {
    "output": { "text": "这是测试输出" },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

> **注意**：原文的"正常返回示例"中仍保留了 `errorCode: "403"` 与 `errorMessage: "Pop sign mismatch..."` 字段，这是文档模板残留，并非成功响应的真实内容。集成时应以 `header.errorCode` 是否存在来判断异常，不要照抄示例中的错误字段。

## 权限与鉴权

RAM 授权信息：

| 操作 | 访问级别 | 资源类型 | 条件关键字 | 关联操作 |
| --- | --- | --- | --- | --- |
| `quanmiaolightapp:RunStyleWriting` | none | 全部资源（`*`） | 无 | 无 |

该操作不支持资源级授权，需在 RAM 策略中对全部资源授予权限。

> **注意**：原文将访问级别标注为 `none`，未归入 Write/Read/List 任一类别，属于文档未完善之处。由于该接口会触发模型生成并产生 token 计费，建议按写操作（Write）的最小权限原则进行授权管理。

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action, Please check the assignment of the workspaceId. | 检查 `workspaceId` 是否正确、当前账号是否有该业务空间权限 |

更多错误码参见阿里云[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

## 限制与注意事项

1. **workspaceId 必填且需匹配**：路径参数缺失或与授权空间不一致会直接返回 403 NoPermission，这是最常见的接入失败原因。
2. **所有 body 参数标称非必填**：但不传 `learningSamples` 也不传 `styleFeature` 时，风格学习无从谈起，退化为普通主题写作。生产环境建议在客户端侧做参数校验。
3. **processStage 与参数需配套**：`creationStage` 依赖已有的文体特征（通常来自上一轮 `analysisStage` 的输出），单独调用而不提供 `styleFeature` 可能得不到预期风格。
4. **流式消费**：响应按事件分片返回，需循环读取直到 `end=true`；`payload` 的结构随 `event` 变化，解析时应做兼容处理，不要假设每个分片都含 `output.text`。
5. **useSearch 的影响**：开启互联网检索会引入外部内容并增加耗时与输入 token，对事实准确性要求高的稿件仍需人工复核。
6. **成本核算**：以 `payload.usage.totalTokens` 为准累计用量；分片响应中的 usage 可能是增量或累计值，接入时需实测确认后再做计费统计。
7. **版本固定**：本文对应 API 版本 `2024-08-01`，接口变更请跟踪阿里云[变更历史](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/RunStyleWriting#workbench-doc-change-demo)。

## 来源文档

- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)
- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)


