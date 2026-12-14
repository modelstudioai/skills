# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本文档汇总了阿里云百炼轻应用中“车机/内容平台新闻热榜互动”模块的核心 API，主要包含 `RunHotTopicChat`（播报单问答）和 `RunHotTopicSummary`（自定义摘要生成）两个接口。这些接口旨在为开发者提供基于热点话题的交互式问答能力以及个性化风格的新闻摘要生成服务，适用于车载娱乐系统或内容聚合平台场景。

## 核心功能与适用场景

该模块主要解决两类需求：一是针对实时热点进行多轮对话和开放域问答，二是基于特定热点生成符合业务风格的摘要。根据 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) 的定义，具体场景划分如下：

*   **获取完整播报单**：使用 `GetHotTopicBroadcast` 查询全量或部分频道热点。
*   **热点问答**：使用 `RunHotTopicChat` 针对播报单内容、新闻详情或互联网开放域信息进行问答。
*   **个性化定制**：若内置播报单不满足需求，可通过 `SubmitCustomHotTopicBroadcastJob` 提交任务，并使用 `RunHotTopicSummary` 生成自定义风格摘要。

> **注意**：文档中提到的 SDK 调用方式存在版本差异。在 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) 中，既提到了旧版的 `alibabacloud-aimiaobi20230801` SDK，也提到了新版的 `alibabacloud-quanmiaolightapp20240801` SDK。建议优先使用对应 `QuanMiaoLightApp` 命名空间的新版 SDK 以获取最新功能支持。

## RunHotTopicChat：播报单问答接口

### 请求语法
```http
POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat HTTP/1.1
```

### 关键参数说明
参考 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md)，以下参数对控制回答范围和模式至关重要：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 阿里云百炼业务空间唯一标识。 |
| `prompt` | string | 否 | 用户具体问题，如“帮我播报体育热点”。 |
| `generateOptions` | array | 否 | **核心配置项**。决定搜索源和能力组合。<br>- `summaryChatGenerate`: 仅基于聚合新闻播报单内信息回答。<br>- `newsChatGenerate`: 允许搜索原始素材及互联网开放域。<br>- 原子能力包括 `categoryRecommend` (频道推荐), `textChatGenerate` (纯问答), `queryRecommend` (Query推荐)。 |
| `hotTopicVersion` | string | 否 | 指定热榜版本，格式如 `2024-09-13_12`。PaaS 调用建议显式指定此参数而非依赖 SaaS 配置。 |
| `taskId` | string | 否 | 对话任务 ID。在多轮对话场景中，需保持此值不变以维持上下文。 |
| `modelId` | string | 否 | 数据模型 ID，默认值为 `qwen-max-latest`。 |

### 返回结果结构
响应包含 `payload.output` 对象，其中：
*   `text`: 生成的答案正文。
*   `articles`: 参照的新闻列表，包含标题、URL、发布时间及相关度评分。
*   `hotTopicSummaries`: 热点摘要列表，包含热度值和文本摘要。
*   `recommendQueries`: 推荐的后续问题列表。

## RunHotTopicSummary：自定义摘要生成接口

### 请求语法
```http
POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary HTTP/1.1
```

### 关键参数说明
根据 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)，此接口主要用于流式生成特定风格的摘要：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 业务空间 ID。 |
| `hotTopicVersion` | string | 是 | 热点播报单版本号，必须与当前有效的热榜版本匹配。 |
| `topicIds` | array | 是 | 需要生成摘要的具体热点话题 ID 列表。 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置对象，用于定义摘要的语气、长度等特征。 |
| `summaryModel` | string | 否 | 指定摘要生成使用的模型，默认可选 `qwen-max`。 |
| `summaryPrompt` | string | 否 | 自定义摘要 Prompt，进一步细化生成要求。 |

### 返回结果结构
响应主要包含 `payload.output.text`，即生成的摘要文本，以及对应的 `topicId` 和 token 消耗统计 (`usage`)。

## 权限与调试

*   **RAM 授权**：调用这两个接口分别需要 `quanmiaolightapp:RunHotTopicChat` 和 `quanmiaolightapp:RunHotTopicSummary` 权限。资源类型为全部资源 (`*`)。
*   **调试工具**：推荐使用 OpenAPI Explorer 进行在线调试，可自动生成 Java/Python SDK 代码示例，避免手动计算签名错误。
*   **常见错误**：若遇到 `403 NoPermission`，请检查 `workspaceId` 是否正确赋值，以及当前 RAM 用户是否具备相应 Action 权限。

## 来源文档

- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)
- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)


