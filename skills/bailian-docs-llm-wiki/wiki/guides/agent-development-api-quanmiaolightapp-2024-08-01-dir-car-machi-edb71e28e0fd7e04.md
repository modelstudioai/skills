# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本文档介绍阿里云百炼轻应用中“车机/内容平台新闻热榜互动”模块的核心 API，主要包含 `RunHotTopicChat`（播报单问答）和 `RunHotTopicSummary`（自定义摘要生成）。这些接口旨在为开发者提供基于实时热点、新闻聚合及开放域搜索的智能问答与内容生成能力，适用于车载助手或资讯类应用。

## 核心功能与场景

该模块通过组合不同的原子能力和搜索源，支持以下典型业务场景：

1.  **获取完整播报单**：查询全量或部分频道的热点信息。
2.  **智能问答**：针对播报单内容或通用领域问题进行多轮对话。
3.  **个性化定制**：当内置播报单不满足需求时，支持提交自定义任务以生成特定频道或风格的摘要。

具体 API 明细如下：
*   **AI 妙笔 SDK (`alibabacloud-aimiaobi20230801`)**：
    *   `GetHotTopicBroadcast`：查询完整播报单（常用）。
    *   `SubmitCustomHotTopicBroadcastJob` / `GetCustomHotTopicBroadcastJob`：处理自定义播报单任务。
*   **百炼全妙轻应用 SDK (`alibabacloud-quanmiaolightapp20240801`)**：
    *   `RunHotTopicChat`：执行播报单问答（常用）。
    *   `RunHotTopicSummary`：生成自定义风格热点摘要。

详细的功能列表和场景映射请参考 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md)。

## RunHotTopicChat - 播报单问答

此接口用于对播报单、新闻及开放域内容进行问答，支持频道推荐、热点推荐等交互。

### 关键参数说明

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 阿里云百炼业务空间唯一标识。 |
| `prompt` | string | 否 | 用户输入的问题，例如“帮我播报体育热点”。 |
| `taskId` | string | 否 | 对话任务 ID。**注意**：在多轮对话中，此值需保持不变以维持上下文。 |
| `generateOptions` | array | 否 | 生成模式列表，默认 `textChatGenerate`。可选组合包括：<br>1. `summaryChatGenerate`：仅基于聚合新闻回答。<br>2. `newsChatGenerate`：允许搜索原始素材和互联网开放域。<br>3. 原子能力如 `categoryRecommend` (频道推荐), `queryRecommend` (Query 推荐) 等。 |
| `modelId` | string | 否 | 数据模型 ID，默认 `qwen-max-latest`。 |
| `hotTopicVersion` | string | 否 | 指定热榜版本，格式如 `2024-09-13_12`。 |
| `imageCount` | integer | 否 | 配图张数，取值范围 [1-3]。 |

更多参数细节及返回结构（如 `articles`, `hotTopicSummaries`, `recommendQueries` 等字段），请查阅 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md)。

### 使用方式

请求语法为 POST 方法：
```http
POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat HTTP/1.1
```

建议通过 OpenAPI Explorer 进行调试，或直接参考控制台“API”页签下的 Java/Python SDK 示例代码。

## RunHotTopicSummary - 自定义摘要生成

此接口用于流式生成播报单热点下自定义风格的摘要，适合需要特定语气或格式的内容输出场景。

### 关键参数说明

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 业务空间 ID。 |
| `hotTopicVersion` | string | 是 | 热点播报单版本号。 |
| `topicIds` | array | 是 | 需要进行摘要生成的热点话题 ID 列表。 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置对象。 |
| `summaryModel` | string | 否 | 摘要使用的模型，默认 `qwen-max`。 |
| `summaryPrompt` | string | 否 | 自定义摘要 Prompt，用于控制生成风格。 |

返回结果包含 `text`（摘要文本）、`topicId` 以及 token 消耗统计。具体定义见 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)。

## 限制与注意事项

1.  **SDK 选择**：
    *   若需调用 `RunHotTopicChat` 和 `RunHotTopicSummary`，请使用 `alibabacloud-quanmiaolightapp20240801` SDK。
    *   若需查询基础播报单或提交自定义任务，可能涉及 `alibabacloud-aimiaobi20230801` SDK。
2.  **多轮对话状态管理**：在调用 `RunHotTopicChat` 时，务必正确维护 `taskId`，否则可能导致上下文丢失。
3.  **权限配置**：调用前需确保 RAM 用户或角色拥有 `quanmiaolightapp:RunHotTopicChat` 或 `quanmiaolightapp:RunHotTopicSummary` 的权限。
4.  **文档一致性提示**：
    > **注意**：在部分旧版文档或不同 SDK 包中，接口归属可能存在差异。当前标准以 `alibabacloud-quanmiaolightapp20240801` 为准，若发现 `GetHotTopicBroadcast` 等接口在两个 SDK 中均有提及，建议优先使用百炼轻应用 SDK 以保持与 `RunHotTopicChat` 的一致性。

## 来源文档

- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)
- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)


