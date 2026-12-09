# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本页面汇总阿里云百炼全妙轻应用（QuanMiaoLightApp，API 版本 `2024-08-01`）中「车机网络热点信息互动问答」目录下的 API，面向车机与内容平台的新闻热榜互动场景。该目录提供播报单（热榜）问答与热点自定义摘要生成两个核心接口，支持频道推荐、热点问答、开放域搜索和个性化摘要等能力。完整接口清单见 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md)。

## 支持的接口与功能

| 接口 | 所属 SDK | 功能 |
| --- | --- | --- |
| RunHotTopicChat | alibabacloud-quanmiaolightapp20240801 | 播报单（热榜）、热榜新闻、开放域内容问答；频道推荐、热点推荐 |
| RunHotTopicSummary | alibabacloud-quanmiaolightapp20240801 | 流式生成自定义风格的热点摘要 |
| GetHotTopicBroadcast | alibabacloud-aimiaobi20230801 | 查询完整播报单（热榜），常用 |
| SubmitCustomHotTopicBroadcastJob | alibabacloud-aimiaobi20230801 | 提交自定义播报单任务 |
| GetCustomHotTopicBroadcastJob | alibabacloud-aimiaobi20230801 | 获取自定义播报单任务结果 |

> **注意**：热榜互动的全量 API 分布在两个 SDK 中。问答与摘要接口属于 `alibabacloud-quanmiaolightapp20240801`，而播报单查询与自定义播报单任务接口属于 AI 妙笔 SDK `alibabacloud-aimiaobi20230801`，集成时不要混用依赖包。

### 典型场景组合

- **获取播报单**：直接调用 `GetHotTopicBroadcast`，可取全量或指定频道热点。
- **针对播报单/通用问题问答**：调用 `RunHotTopicChat`。
- **个性化定制播报单**（自定义频道、摘要风格等）：`SubmitCustomHotTopicBroadcastJob` 提交任务 → `GetCustomHotTopicBroadcastJob` 轮询任务状态 → `GetHotTopicBroadcast` 获取结果。

## RunHotTopicChat：播报单（热榜）问答

请求语法：

```text
POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat HTTP/1.1
```

RAM 授权 Action：`quanmiaolightapp:RunHotTopicChat`（全部资源）。详细参数定义见 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md)。

### 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 百炼业务空间 ID（路径参数），如 `llm-xx` |
| modelId | string | 否 | 数据模型 ID，默认 `qwen-max-latest` |
| [prompt](prompt.md) | string | 否 | 用户问题，如"帮我播报体育热点" |
| generateOptions | array\<string\> | 否 | 生成模式列表，默认 `textChatGenerate`，详见下文 |
| taskId | string | 否 | 对话任务唯一标识，多轮对话保持不变 |
| originalSessionId | string | 否 | 原始会话标识，用于重试场景 |
| hotTopicVersion | string | 否 | 热榜版本，如 `2024-09-13_12` |
| category | string | 否 | 热榜频道，如"体育" |
| hotTopics | array\<string\> | 否 | 热点标题名称列表 |
| imageCount | integer | 否 | 配图张数，取值 1–3，不保证每条都有图 |
| messages | array\<object\> | 否 | 上下文，role 支持 user / assistant / system |
| modelCustomPromptTemplate | string | 否 | 自定义 [prompt](prompt.md) 模板 |
| stepForBroadcastContentConfig | object | 否 | 播报内容配置（频道列表、热度权重、话题数量），仅 SaaS 使用 |

### generateOptions 能力组合

内置组合（与控制台选项对应）：

- `summaryChatGenerate`：仅针对聚合播报单内已包含的信息回答，等价于 `categoryRecommend + hotTopicSummarySearch + textChatGenerate`。
- `newsChatGenerate`：允许对新闻原始素材和互联网开放域搜索后回答，等价于 `hotTopicNewsSearch + internetSearch + textChatGenerate`。

原子能力（可按需自由组合）：

- `categoryRecommend`：频道热点推荐（如"推荐下体育新闻"）。
- `textChatGenerate`：问答生成。**单独使用时必须显式指定至少一个搜索源**。
- `queryRecommend`：开启推荐 query，结果单独结构返回。

搜索源：

- `hotTopicSummarySearch`：热榜摘要搜索源。
- `hotTopicNewsSearch`：热榜新闻详情搜索源。
- `internetSearch`：互联网通用领域搜索源。

### 热度权重配置（customHotValueWeights）

在 `stepForBroadcastContentConfig` 中可自定义热度计算维度，不传则使用默认权重：

| dimension | 含义 | weight 范围 |
| --- | --- | --- |
| views | 阅读量 | 0–10 |
| comments | 发表观点量 | 0–10 |
| ups | 点赞数 | 0–10 |
| downs | 点踩数 | 0–10 |
| publishTime | 发布时间 | 0–10 |

> **注意**：`stepForBroadcastContentConfig` 仅供 SaaS 场景使用，PaaS 调用建议改用 `hotTopicVersion` 指定播报单版本。

### 返回结构要点

响应分为 `header` 与 `payload` 两部分：

- `header`：`errorCode` / `errorMessage` / `event`（如 `task-finished`）/ `sessionId` / `taskId` / `traceId`。
- `payload.output`：
  - `text`：生成的答案正文；
  - `articles`：参照内容列表（标题、正文、摘要、来源、相关度 score、是否被引用 select）；
  - `hotTopicSummaries`：热点列表（热度值、自定义热度值、文本摘要、关联新闻及图片）；
  - `multimodalMedias`：配图（fileUrl、mediaType=image、sortScore）；
  - `recommendQueries`：推荐追问列表；
  - `searchQuery`：改写后的检索 query；
  - `category` / `keyword` / `location`：新闻场景的频道、关键字、地点识别结果。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`。

## RunHotTopicSummary：热点自定义摘要生成

以流式方式生成播报单热点下自定义风格的摘要。请求语法：

```text
POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary HTTP/1.1
```

RAM 授权 Action：`quanmiaolightapp:RunHotTopicSummary`（全部资源）。完整定义见 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 业务空间 ID（路径参数） |
| hotTopicVersion | string | 是 | 热点播报单版本号，如 `2024-10-16_8` |
| topicIds | array\<string\> | 是 | 待生成摘要的热点话题 ID 列表 |
| stepForCustomSummaryStyleConfig | object | 是 | 自定义输出风格配置 |
| ├ summaryModel | string | 否 | 摘要模型，如 `qwen-max` |
| ├ summaryPrompt | string | 否 | 自定义摘要 Prompt |
| └ summaryImageCount | integer | 否 | 摘要配图数量 |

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

出错时 `header.errorCode` / `header.errorMessage` 携带错误信息（如 `AccessForbidden`）。已知错误码：HTTP 403 `NoPermission`，提示检查 `workspaceId` 赋值是否正确。

## 使用方式

1. **控制台体验**：前往百炼控制台「应用广场 → 全妙 → 新闻播报」页面在线体验。
2. **SDK 调用**：参考控制台该应用「API」页签下的 Java / Python 示例代码，依赖 `alibabacloud-quanmiaolightapp20240801` SDK。
3. **在线调试**：可在 OpenAPI Explorer 中直接运行接口并自动生成 SDK 示例：
   - RunHotTopicChat：`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicChat`
   - RunHotTopicSummary：`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicSummary`

## 限制与注意事项

- `workspaceId` 为两个接口的必填路径参数，权限不足会返回 403 `NoPermission`，请先确认业务空间归属与 RAM 授权。
- `RunHotTopicChat` 中 `generateOptions` 仅含 `textChatGenerate` 时必须搭配搜索源，否则无法检索到参照内容。
- 多轮对话需保持 `taskId` 不变；重试场景通过 `originalSessionId` 关联原始会话。
- `imageCount` 上限为 3，且配图不保证存在；`RunHotTopicSummary` 的配图数量由 `summaryImageCount` 控制。
- 两接口默认模型不一致：`RunHotTopicChat` 默认 `qwen-max-latest`，`RunHotTopicSummary` 示例为 `qwen-max`，如需固定模型版本请显式传参。
- 关注 `payload.usage` 中的 token 消耗，用于成本核算。

> **注意**：[RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) 原文中 `messages` 子字段的描述存在错位（`role` 标注为"内容"、`content` 标注为"发生时间"）。按字段语义应为：`role` = 角色（user/assistant/system），`content` = 消息内容，`createTime` = 时间，开发时请以实际语义为准。

## 来源文档

- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)
- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)


