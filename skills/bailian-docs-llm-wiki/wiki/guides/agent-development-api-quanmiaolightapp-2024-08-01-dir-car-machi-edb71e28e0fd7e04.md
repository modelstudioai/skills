# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本页面汇总百炼全妙轻应用（QuanMiaoLightApp，API 版本 `2024-08-01`）中"车机网络热点信息互动问答"方向的 API，面向车机与内容平台的新闻热榜播报场景。该目录包含两个核心接口：`RunHotTopicChat`（播报单/热榜问答）和 `RunHotTopicSummary`（热点自定义摘要生成），均通过百炼业务空间（workspaceId）鉴权调用，支持流式返回。完整的接口目录见 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md)。

## 功能概览

| 接口 | 用途 | SDK 归属 |
| --- | --- | --- |
| `RunHotTopicChat` | 对播报单（热榜）、热榜新闻、开放域内容进行问答，含频道推荐、热点推荐、热点内容问答 | `alibabacloud-quanmiaolightapp20240801` |
| `RunHotTopicSummary` | 按指定风格流式生成播报单热点的自定义摘要 | `alibabacloud-quanmiaolightapp20240801` |
| `GetHotTopicBroadcast` | 查询完整播报单（全量或部分频道热点） | `alibabacloud-aimiaobi20230801`（AI 妙笔 SDK） |
| `SubmitCustomHotTopicBroadcastJob` / `GetCustomHotTopicBroadcastJob` | 提交并轮询自定义播报单任务（定制频道、个性化摘要等） | `alibabacloud-aimiaobi20230801` |

> **注意**：热榜相关 API 分布在两个不同的 SDK 中。问答与摘要生成走 `quanmiaolightapp20240801`，而播报单查询与自定义播报单任务走 AI 妙笔的 `aimiaobi20230801`，接入时不要混用客户端。详见 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) 中的"新闻热榜互动全量 API 说明"。

### 典型场景组合

1. **获取播报单**：直接调用 `GetHotTopicBroadcast`。
2. **针对播报单或通用领域问答**：调用 `RunHotTopicChat`。
3. **个性化定制播报单**：`SubmitCustomHotTopicBroadcastJob` 提交任务 → `GetCustomHotTopicBroadcastJob` 轮询状态 → `GetHotTopicBroadcast` 获取结果。

## RunHotTopicChat：播报单（热榜）问答

### 请求

```text
POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat HTTP/1.1
```

RAM 授权 Action：`quanmiaolightapp:RunHotTopicChat`（全部资源）。

### 关键参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，百炼业务空间 ID |
| `prompt` | string | 否 | 用户问题，如"帮我播报体育热点" |
| `modelId` | string | 否 | 数据模型 ID，默认 `qwen-max-latest` |
| `generateOptions` | array\<string\> | 否 | 生成模式组合，默认 `textChatGenerate`，见下文 |
| `taskId` | string | 否 | 对话任务标识，多轮对话保持不变 |
| `originalSessionId` | string | 否 | 原始会话标识，用于重试场景 |
| `hotTopicVersion` | string | 否 | 热榜版本，如 `2024-09-13_12` |
| `category` / `hotTopics` | string / array | 否 | 热榜频道、热点标题列表 |
| `imageCount` | integer | 否 | 配图张数，取值 1–3（不保证有图） |
| `messages` | array\<object\> | 否 | 上下文，role 取 `user` / `assistant` / `system` |
| `stepForBroadcastContentConfig` | object | 否 | 播报内容配置（频道列表、热度权重、话题数量），仅 SaaS 使用 |

### generateOptions 能力组合

- **内置组合**（与控制台选项对应）：
  - `summaryChatGenerate`：仅基于聚合播报单内已有信息回答，等价于 `categoryRecommend + hotTopicSummarySearch + textChatGenerate`。
  - `newsChatGenerate`：允许搜索新闻原始素材与互联网开放域后回答，等价于 `hotTopicNewsSearch + internetSearch + textChatGenerate`。
- **原子能力**：`categoryRecommend`（频道热点推荐）、`textChatGenerate`（问答）、`queryRecommend`（推荐 query，单独结构返回）。
- **搜索源**：`hotTopicSummarySearch`（热榜摘要）、`hotTopicNewsSearch`（热榜新闻详情）、`internetSearch`（互联网通用领域）。

> **注意**：单独使用 `textChatGenerate` 时必须显式指定至少一个搜索源（`internetSearch` / `hotTopicSummarySearch` / `hotTopicNewsSearch`），否则无法检索内容。另外 PaaS 调用建议通过 `hotTopicVersion` 指定播报单版本，而非 `stepForBroadcastContentConfig`。

### 返回结构要点

响应为 `header` + `payload` 结构：

- `header`：`event`（如 `task-finished`）、`sessionId`、`taskId`、`traceId`、错误码/错误信息。
- `payload.output`：
  - `text`：生成的答案正文；
  - `articles`：参照内容列表（标题、正文、来源、相关度 `score`、是否被引用 `select`）；
  - `hotTopicSummaries`：热点列表（热度值、文本摘要、自定义摘要、关联新闻及图片）；
  - `multimodalMedias`：配图（`mediaType` 目前为 `image`）；
  - `recommendQueries`：推荐追问；`searchQuery`：改写后的检索 query；
  - `category` / `keyword` / `location`：新闻场景的频道、关键字、地点识别结果。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`。

## RunHotTopicSummary：热点自定义摘要生成

流式生成指定风格的热点摘要，接口详情见 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)。

### 请求

```text
POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary HTTP/1.1
```

RAM 授权 Action：`quanmiaolightapp:RunHotTopicSummary`（全部资源）。

### 参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，业务空间 ID |
| `hotTopicVersion` | string | 是 | 播报单版本号，如 `2024-10-16_8` |
| `topicIds` | array\<string\> | 是 | 待生成摘要的热点 ID 列表 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置 |
| ├ `summaryModel` | string | 否 | 摘要模型，示例 `qwen-max` |
| ├ `summaryPrompt` | string | 否 | 自定义摘要 Prompt |
| └ `summaryImageCount` | integer | 否 | 摘要配图数量 |

### 返回示例

```json
{
  "header": {
    "event": "task-finished",
    "sessionId": "xxxx",
    "taskId": "xxxx",
    "traceId": "xxxxx"
  },
  "payload": {
    "output": { "text": "这是测试输出", "topicId": "xxx" },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  },
  "requestId": "5D0E915E-655D-59A8-894F-93873F73AAE5"
}
```

## 使用方式

1. **控制台体验**：前往百炼控制台的应用市场"新闻播报"轻应用页面调试效果。
2. **SDK 调用**：参考控制台"API"页签下的 Java / Python 示例代码，使用 `alibabacloud-quanmiaolightapp20240801` SDK。
3. **OpenAPI Explorer 在线调试**：可直接运行接口并自动生成 SDK 示例，免去手工签名：
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicChat`
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicSummary`

## 限制与注意事项

- **权限**：两个接口均需 RAM 授权对应 Action；`workspaceId` 赋值错误会返回 HTTP 403 `NoPermission`（"Please check the assignment of the workspaceId"）。更多错误码见错误中心 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
- **多轮与重试**：多轮对话保持同一 `taskId`；重试时传 `originalSessionId` 关联原始会话。
- **配图**：`imageCount` 上限为 3，且热点不一定有可用图片，客户端需做空图兜底。
- **热度权重**：`customHotValueWeights` 支持 `views` / `comments` / `ups` / `downs` / `publishTime` 五个维度，权重取值 0–10，不传则使用默认计算方式。
- **计费观测**：每次响应的 `usage` 字段返回 token 消耗，可用于用量统计。

> **注意**：原始文档中 `RunHotTopicChat` 的 `messages` 参数表存在字段描述错位（`role` 的描述写为"内容"、`content` 的描述写为"发生时间"），实际语义应为 `role` = 角色、`content` = 消息内容、`createTime` = 时间，以字段名和示例值为准。

## 来源文档

- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)
- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)


