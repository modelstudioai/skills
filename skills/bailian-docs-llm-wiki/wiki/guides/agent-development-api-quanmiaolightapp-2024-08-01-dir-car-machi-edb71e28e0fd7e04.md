# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本页面汇总百炼全妙轻应用（QuanMiaoLightApp，API 版本 `2024-08-01`）中"车机网络热点信息互动问答"方向的 API，面向车机及内容平台的新闻热榜场景。该目录提供两个核心接口：**RunHotTopicChat**（播报单/热榜问答）和 **RunHotTopicSummary**（热点自定义摘要生成），均通过 SDK `alibabacloud-quanmiaolightapp20240801` 调用。完整的接口目录见 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md)。

## 功能概览与关联 API

本方向覆盖三类典型场景：

| 场景 | 接口 | 所属 SDK |
| --- | --- | --- |
| 获取完整播报单（全量或部分频道热点） | `GetHotTopicBroadcast` | AI 妙笔 `alibabacloud-aimiaobi20230801` |
| 针对播报单或开放域问题做问答 | `RunHotTopicChat` | 全妙轻应用 `alibabacloud-quanmiaolightapp20240801` |
| 个性化定制播报单（频道、摘要风格等） | `SubmitCustomHotTopicBroadcastJob` → `GetCustomHotTopicBroadcastJob`（轮询）→ `GetHotTopicBroadcast` | AI 妙笔 SDK |
| 流式生成自定义风格的热点摘要 | `RunHotTopicSummary` | 全妙轻应用 SDK |

> **注意**：查询播报单与自定义播报单任务相关接口位于 **AI 妙笔 SDK（2023-08-01）**，而非本目录的全妙轻应用 SDK（2024-08-01）。集成时请勿混用两套 SDK 的客户端。

## RunHotTopicChat：播报单（热榜）问答

支持对播报单、热榜新闻、开放域内容进行问答，包括频道推荐、热点推荐、热点内容问答等。详见 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md)。

### 请求语法

```text
POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat HTTP/1.1
```

RAM 授权 Action：`quanmiaolightapp:RunHotTopicChat`（全部资源，无资源级授权）。

### 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，百炼业务空间 ID（如 `llm-xx`） |
| `modelId` | string | 否 | 数据模型 ID，默认 `qwen-max-latest` |
| `prompt` | string | 否 | 用户问题，如"帮我播报体育热点" |
| `generateOptions` | array\<string\> | 否 | 生成模式列表，默认 `textChatGenerate`，详见下文 |
| `taskId` | string | 否 | 对话任务唯一标识，**多轮对话时保持不变** |
| `originalSessionId` | string | 否 | 原始会话标识，用于重试场景 |
| `hotTopicVersion` | string | 否 | 热榜版本，如 `2024-09-13_12` |
| `category` | string | 否 | 热榜频道，如"体育" |
| `hotTopics` | array\<string\> | 否 | 热点标题名称列表 |
| `imageCount` | integer | 否 | 配图张数，取值 `[1-3]`，不保证一定有图 |
| `messages` | array\<object\> | 否 | 上下文，含 `role`（user/assistant/system）、`content`、`createTime` |
| `modelCustomPromptTemplate` | string | 否 | 自定义 [prompt](prompt.md) 模板 |
| `stepForBroadcastContentConfig` | object | 否 | 播报内容配置（频道列表、热度权重、话题数量），**仅 SaaS 使用** |

### generateOptions 能力组合

`generateOptions` 分为三层，可按需组合：

- **内置能力组合**（与控制台第三步选项对应）：
  - `summaryChatGenerate`：仅基于聚合播报单内已有信息回答 = `categoryRecommend` + `hotTopicSummarySearch` + `textChatGenerate`
  - `newsChatGenerate`：允许搜索新闻原始素材和互联网开放域后回答 = `hotTopicNewsSearch` + `internetSearch` + `textChatGenerate`
- **原子能力**：
  - `categoryRecommend`：频道热点推荐（如"推荐下体育新闻"）
  - `textChatGenerate`：问答；**单独使用时必须显式指定至少一个搜索源**
  - `queryRecommend`：开启推荐 query，以独立结构返回
- **搜索源**：`hotTopicSummarySearch`（热榜摘要）、`hotTopicNewsSearch`（热榜新闻详情）、`internetSearch`（互联网通用领域）

### 热度权重配置（SaaS 场景）

`stepForBroadcastContentConfig.customHotValueWeights` 支持按维度设置权重（0–10）：`views`（阅读量）、`comments`（发表观点量）、`ups`（点赞数）、`downs`（点踩数）、`publishTime`（发布时间）。不传则使用默认权重。

> **注意**：原文档明确 `stepForBroadcastContentConfig` 仅供 SaaS 使用，**PaaS 调用建议改用 `hotTopicVersion` 指定播报单版本**。另外，原文档 `messages` 参数表中 `role`/`content`/`createTime` 的描述存在错位（如 `content` 被标注为"发生时间"），实际语义应为角色、消息内容、消息时间，以字段名为准。

### 返回结构要点

响应为 `header` + `payload` 结构：

- `header`：`errorCode`、`errorMessage`、`event`（如 `task-finished`）、`sessionId`、`taskId`、`traceId`
- `payload.output`：
  - `text`：生成的答案正文
  - `articles`：参照内容列表（标题、正文、摘要、来源、相关度 `score`、是否参照 `select`）
  - `hotTopicSummaries`：热点列表（热度值 `hotValue`/`customHotValue`、文本摘要、新闻列表、配图 `multimodalMedias`）
  - `recommendQueries`：推荐 query 列表
  - `searchQuery`：改写后的 query
  - `category` / `keyword` / `location`：新闻场景的频道、关键字、地点识别结果
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`

## RunHotTopicSummary：热点自定义摘要生成

流式生成播报单热点下自定义风格的摘要。详见 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)。

### 请求语法

```text
POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary HTTP/1.1
```

RAM 授权 Action：`quanmiaolightapp:RunHotTopicSummary`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，业务空间 ID |
| `hotTopicVersion` | string | 是 | 播报单版本号，如 `2024-10-16_8` |
| `topicIds` | array\<string\> | 是 | 待生成摘要的热点话题 ID 列表 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置 |
| ├ `summaryModel` | string | 否 | 摘要模型，示例 `qwen-max` |
| ├ `summaryPrompt` | string | 否 | 自定义摘要 Prompt |
| └ `summaryImageCount` | integer | 否 | 摘要图片数量 |

> **注意**：两个接口的默认/示例模型不一致——`RunHotTopicChat` 默认 `qwen-max-latest`，而 `RunHotTopicSummary` 示例为 `qwen-max`。如需固定模型行为，建议显式传入模型参数。此外，`hotTopicVersion` 在 Chat 接口中可选、在 Summary 接口中**必填**，且两处示例格式略有差异（`2024-09-13_12` vs `2024-10-16_8`），请以实际播报单版本号为准。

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
    "output": {
      "text": "这是测试输出",
      "topicId": "xxx"
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  },
  "requestId": "5D0E915E-655D-59A8-894F-93873F73AAE5"
}
```

## 使用方式

1. **控制台体验与示例代码**：前往[百炼控制台新闻播报轻应用页面](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/news-broadcast)，"API"页签提供 Java、Python SDK 调用示例。
2. **在线调试**：可在 OpenAPI Explorer 直接运行接口并自动生成 SDK 代码：
   - [RunHotTopicChat 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicChat)
   - [RunHotTopicSummary 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicSummary)
3. **前置准备**：获取 `workspaceId`（业务空间 ID），并为 RAM 用户/角色授予对应 Action 权限。

## 限制与注意事项

- **多轮对话**：同一对话内需保持 `taskId` 不变；重试场景使用 `originalSessionId`。
- **搜索源约束**：`generateOptions` 仅含 `textChatGenerate` 时必须显式指定搜索源，否则无法检索内容。
- **配图不保证**：`imageCount` 取值 1–3，但返回不一定包含图片。
- **常见错误码**：HTTP 403 `NoPermission` —— 检查 `workspaceId` 赋值及 RAM 授权；更多错误码见[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
- **计费参考**：两个接口均返回 `usage`（输入/输出/总 token），可用于用量统计。

## 来源文档

- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)
- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)


