# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本页面汇总百炼全妙轻应用（QuanMiaoLightApp，API 版本 2024-08-01）中"车机网络热点信息互动问答"目录下的 API，面向车机座舱、内容平台等新闻热榜互动场景。该目录当前包含两个接口：`RunHotTopicChat`（播报单/热榜问答）与 `RunHotTopicSummary`（播报单热点自定义摘要生成），二者均以流式方式返回结果，并共用 `header` / `payload` / `usage` 的响应结构。目录索引见 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md)。

## 接口清单与能力划分

| 接口 | 请求路径 | 能力 |
| --- | --- | --- |
| RunHotTopicChat | `POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat` | 对播报单（热榜）、热榜新闻、开放域内容做问答，含频道推荐、热点推荐、热点内容问答 |
| RunHotTopicSummary | `POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary` | 针对指定热点话题，流式生成自定义风格的摘要 |

新闻热榜互动的完整链路还依赖 **AI 妙笔 SDK（`alibabacloud-aimiaobi20230801`）** 下的接口，它们不属于本目录：

- `GetHotTopicBroadcast`：查询完整播报单（热榜），常用；
- `SubmitCustomHotTopicBroadcastJob`：提交自定义播报单任务；
- `GetCustomHotTopicBroadcastJob`：轮询自定义播报单任务状态与结果。

典型场景组合（详见 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md)）：

1. 获取全量或部分频道热点：`GetHotTopicBroadcast`；
2. 针对播报单或通用领域问答：`RunHotTopicChat`；
3. 内置播报单不满足需求（自定义频道、个性化摘要）：`SubmitCustomHotTopicBroadcastJob` → `GetCustomHotTopicBroadcastJob` → `GetHotTopicBroadcast`。

> **注意**：播报单查询与自定义播报单任务接口位于 AI 妙笔 SDK（`aimiaobi20230801`），而问答与摘要接口位于全妙轻应用 SDK（`quanmiaolightapp20240801`）。集成时需同时引入两个 SDK，不要按同一命名空间查找。

## 模型与生成能力（generateOptions）

`RunHotTopicChat` 的 `modelId` 默认 `qwen-max-latest`；`RunHotTopicSummary` 通过 `summaryModel` 指定摘要模型（文档示例为 `qwen-max`）。

`generateOptions` 是数组，默认 `textChatGenerate`，由"能力组合 / 原子能力 / 搜索源"三层构成：

**能力组合（与控制台第三步选项一一对应）**

- `summaryChatGenerate`：仅针对聚合新闻播报单内已包含的信息回答，等价于 `categoryRecommend` + `hotTopicSummarySearch` + `textChatGenerate`；
- `newsChatGenerate`：允许针对新闻原始素材与互联网开放域搜索后回答，等价于 `hotTopicNewsSearch` + `internetSearch` + `textChatGenerate`。

**原子能力**

- `categoryRecommend`：频道热点推荐（如"推荐下体育新闻"）；
- `textChatGenerate`：问答生成；
- `queryRecommend`：开启推荐 query，结果以独立结构返回。

**搜索源**

- `hotTopicSummarySearch`：热榜摘要搜索源；
- `hotTopicNewsSearch`：热榜新闻详情搜索源；
- `internetSearch`：互联网通用领域搜索源。

> **注意**：仅使用 `textChatGenerate` 时**必须**显式指定至少一个搜索源（`internetSearch` / `hotTopicSummarySearch` / `hotTopicNewsSearch`），否则无检索上下文可用。

## 关键参数

### RunHotTopicChat

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，百炼业务空间 ID（如 `llm-xx`） |
| `modelId` | string | 否 | 默认 `qwen-max-latest` |
| `modelCustomPromptTemplate` | string | 否 | 自定义 prompt 模板 |
| `generateOptions` | array\<string\> | 否 | 生成模式组合，默认 `textChatGenerate` |
| `prompt` | string | 否 | 用户问题，如"帮我播报体育热点" |
| `taskId` | string | 否 | 对话任务标识，**多轮对话保持不变** |
| `originalSessionId` | string | 否 | 原始会话标识，用于重试场景 |
| `messages` | array\<object\> | 否 | 上下文，元素含 `role`（user/assistant/system）、`content`、`createTime` |
| `hotTopicVersion` | string | 否 | 热榜版本，如 `2024-09-13_12` |
| `category` | string | 否 | 热榜频道，如"体育" |
| `hotTopics` | array\<string\> | 否 | 热点标题列表 |
| `imageCount` | integer | 否 | 配图张数，取值 1–3，不保证每条都有图 |
| `stepForBroadcastContentConfig` | object | 否 | 播报内容配置：`categories`、`customHotValueWeights`、`topicCount` |

`customHotValueWeights` 用于自定义热度计算：`dimension` 取 `views`（阅读量）、`comments`（发表观点量）、`ups`（点赞）、`downs`（点踩）、`publishTime`（发布时间）；`weight` 取 0–10。不传则使用默认权重。

> **注意**：`stepForBroadcastContentConfig` 原文标注"仅 SaaS 用，PaaS 调用建议走 `hotTopicVersion`"。通过 API 集成时应优先传 `hotTopicVersion` 锁定播报单版本，避免依赖该配置对象。

> **注意**：原文参数表中 `messages` 子字段的描述存在错位（`role` 行写"内容"、`content` 行写"发生时间"、`createTime` 行写"时间"）。按字段名语义使用：`role` 为角色、`content` 为消息内容、`createTime` 为时间戳（如 `2024-12-10 18:51:29`）。

### RunHotTopicSummary

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，业务空间 ID |
| `hotTopicVersion` | string | 是 | 播报单版本号，如 `2024-10-16_8` |
| `topicIds` | array\<string\> | 是 | 待生成摘要的热点话题 ID 列表 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置 |
| └ `summaryImageCount` | integer | 否 | 摘要配图数量 |
| └ `summaryModel` | string | 否 | 摘要模型，如 `qwen-max` |
| └ `summaryPrompt` | string | 否 | 自定义摘要 Prompt |

> **注意**：`hotTopicVersion` 在 `RunHotTopicChat` 中为可选，在 `RunHotTopicSummary` 中为必填；且两文档示例格式不一致（`2024-09-13_12` 与 `2024-10-16_8`，小时位是否补零不同）。建议直接透传 `GetHotTopicBroadcast` 返回的版本号字符串，不要自行拼接。

## 返回结构

两个接口共用 `header` + `payload` 结构：

- `header`：`errorCode`、`errorMessage`、`event`（如 `task-finished`）、`eventInfo`、`sessionId`、`taskId`、`traceId`；
- `payload.usage`：`inputTokens`、`outputTokens`、`totalTokens`；
- 顶层 `requestId`。

`RunHotTopicChat` 的 `payload.output` 主要字段：

- `text`：生成正文（答案）；
- `searchQuery`：改写后的 query；
- `articles[]`：参照内容，含 `title`、`content`、`summary`、`url`、`pubTime`、`score`（相关度）、`searchSourceName`、`select`（是否被参照）；
- `hotTopicSummaries[]`：热点列表，含 `hotTopic`、`hotTopicVersion`、`hotValue`、`customHotValue`、`textSummary`、`customTextSummary`、`url`、`pubTime`、`news[]`（`title`/`url`/`images[]`）、`multimodalMedias[]`（`fileUrl`、`mediaType`，目前仅 `image`、`sortScore`）；
- `recommendQueries[]`：推荐 query（需开启 `queryRecommend`）；
- `category` / `keyword` / `location`：新闻播报场景的频道、关键字、地点识别结果。

`RunHotTopicSummary` 的 `payload.output` 仅含 `text`（摘要文本）与 `topicId`，返回示例见 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)。

> **注意**：`RunHotTopicChat` 原文的返回参数表在 `usage.totalTokens` 处被截断，且未提供返回示例与错误码表；`requestId` 等顶层字段需参照 `RunHotTopicSummary` 的结构或以实际响应为准。

## 使用方式

1. **控制台体验与示例**：在百炼控制台"全妙轻应用 → 新闻播报"页面可直接体验，其 **API 页签**提供 Java、Python 的 SDK 调用示例，推荐以此为准生成集成代码。
2. **OpenAPI Explorer 调试**：免签名直接运行并自动生成 SDK 代码：
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicChat`
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicSummary`
3. **SDK**：引入 `alibabacloud-quanmiaolightapp20240801`（问答/摘要）与 `alibabacloud-aimiaobi20230801`（播报单查询/自定义任务）。
4. **RAM 授权**：在权限策略 `Action` 中授予 `quanmiaolightapp:RunHotTopicChat`、`quanmiaolightapp:RunHotTopicSummary`。两者均不支持资源级授权，资源需写 `*`（全部资源），无条件关键字与关联操作。

## 限制与注意事项

- **流式响应**：两个接口均为流式输出，需按 `header.event` 判断结束（`task-finished`），并通过 `header.errorCode` / `errorMessage` 处理流内错误，不能仅依赖 HTTP 状态码。
- **多轮与重试**：多轮对话保持 `taskId` 不变；重试时通过 `originalSessionId` 关联原始会话，避免重复计费与上下文断裂。
- **配图不保证**：`imageCount` 取值 1–3，但热点不一定有配图，客户端需处理 `multimodalMedias` 为空的情况。
- **热度权重范围**：`weight` 限定 0–10，超出范围行为未定义。
- **典型错误码**：HTTP 403 `NoPermission` —— "You are not authorized to perform this action, Please check the assignment of the workspaceId."，优先排查 `workspaceId` 取值与 RAM 授权；完整列表见[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
- **版本时效性**：热榜数据按 `hotTopicVersion`（形如 `日期_小时`）分版本，问答与摘要应使用同一版本以保证内容一致；跨版本引用 `topicIds` 可能失效。
- **变更历史**：`RunHotTopicSummary` 文档标注"暂无变更历史"，接口稳定性以线上错误中心与 OpenAPI 元数据为准。

## 来源文档

- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)
- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)


