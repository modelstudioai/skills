# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本页汇总百炼全妙轻应用（QuanMiaoLightApp，API 版本 `2024-08-01`）中"车机网络热点信息互动问答"目录下的接口，用于车机 / 内容平台的新闻热榜播报与互动问答场景。该目录当前包含两个接口：`RunHotTopicChat`（播报单/热榜问答）与 `RunHotTopicSummary`（热点自定义摘要生成），均以 `POST /{workspaceId}/quanmiao/lightapp/...` 形式调用，返回结构统一为 `header` + `payload`（含 `output`、`usage`）。播报单本身的查询与自定义生成由 AI 妙笔 SDK（`alibabacloud-aimiaobi20230801`）提供，需与本目录接口配合使用。

## 接口与能力范围

根据 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) 目录页，本目录仅收录以下两个 API：

| 接口 | 请求路径 | 能力 |
| --- | --- | --- |
| RunHotTopicChat | `POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat` | 对播报单（热榜）、热榜新闻、开放域内容问答；支持频道推荐、热点推荐、热点内容问答 |
| RunHotTopicSummary | `POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary` | 流式生成指定热点的自定义风格摘要 |

完整链路还涉及另一个 SDK 的接口，见 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) 中的"新闻热榜互动全量 API 说明"：

- **AI 妙笔 SDK（`alibabacloud-aimiaobi20230801`）**
  - `GetHotTopicBroadcast`：查询完整播报单（热榜），常用
  - `SubmitCustomHotTopicBroadcastJob`：提交自定义播报单任务
  - `GetCustomHotTopicBroadcastJob`：获取自定义播报单任务结果
- **全妙轻应用 SDK（`alibabacloud-quanmiaolightapp20240801`）**
  - `RunHotTopicChat`、`RunHotTopicSummary`

### 典型场景组合

| 场景 | 调用顺序 |
| --- | --- |
| 获取完整播报单（全量或部分频道热点） | `GetHotTopicBroadcast` |
| 针对播报单或通用领域问题问答 | `RunHotTopicChat` |
| 内置播报单不满足需求，需定制频道 / 个性化摘要 | `SubmitCustomHotTopicBroadcastJob` → 轮询 `GetCustomHotTopicBroadcastJob` → `GetHotTopicBroadcast` |
| 对已有热点做风格化摘要 | `RunHotTopicSummary` |

## 关键参数

### RunHotTopicChat

除 `workspaceId` 外全部为可选参数（详见 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md)）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | **必填**，路径参数，百炼业务空间 ID（如 `llm-xx`） |
| `modelId` | string | 数据模型 ID，默认 `qwen-max-latest` |
| `modelCustomPromptTemplate` | string | 自定义 [prompt](prompt.md) 模板 |
| `generateOptions` | array\<string\> | 生成模式列表，默认 `textChatGenerate` |
| `prompt` | string | 用户问题，如"帮我播报体育热点" |
| `taskId` | string | 对话任务唯一标识；**多轮对话保持不变** |
| `originalSessionId` | string | 原始会话标识，用于重试场景 |
| `messages` | array\<object\> | 上下文，元素含 `role`（user/assistant/system）、`content`、`createTime` |
| `hotTopicVersion` | string | 热榜版本，如 `2024-09-13_12` |
| `category` / `hotTopics` | string / array | 热榜频道 / 热点标题列表 |
| `imageCount` | integer | 配图张数，取值 1–3，不保证一定有图 |
| `stepForBroadcastContentConfig` | object | 播报内容配置：`categories`、`customHotValueWeights`、`topicCount` |

`generateOptions` 是本接口最核心的开关，分为三层：

- **能力组合（预置）**
  - `summaryChatGenerate` = `categoryRecommend` + `hotTopicSummarySearch` + `textChatGenerate`，对应控制台"仅针对聚合新闻播报单内已包含的信息进行回答"
  - `newsChatGenerate` = `hotTopicNewsSearch` + `internetSearch` + `textChatGenerate`，对应控制台"允许针对新闻的原始素材和互联网开放域进行搜索后回答"
- **原子能力**
  - `categoryRecommend`：频道热点推荐（如"推荐下体育新闻"）
  - `textChatGenerate`：问答生成
  - `queryRecommend`：开启推荐 query，单独结构返回
- **搜索源**
  - `hotTopicSummarySearch`：热榜摘要
  - `hotTopicNewsSearch`：热榜新闻详情
  - `internetSearch`：互联网通用领域

> **注意**：仅使用 `textChatGenerate` 时，**必须显式指定至少一个搜索源**（`internetSearch` / `hotTopicSummarySearch` / `hotTopicNewsSearch`），否则无检索依据。

`customHotValueWeights` 用于自定义热度排序，每项包含 `dimension` 与 `weight`（0–10）；`dimension` 可选 `views`（阅读量）、`comments`（发表观点量）、`ups`（点赞数）、`downs`（点踩数）、`publishTime`（发布时间）。不传则使用默认权重。

### RunHotTopicSummary

必填项明显更多，见 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，业务空间 ID |
| `hotTopicVersion` | string | 是 | 热点播报单版本号，如 `2024-10-16_8` |
| `topicIds` | array\<string\> | 是 | 待生成摘要的热点 ID 列表 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置 |
| `stepForCustomSummaryStyleConfig.summaryImageCount` | integer | 否 | 摘要图片数量 |
| `stepForCustomSummaryStyleConfig.summaryModel` | string | 否 | 摘要模型，示例 `qwen-max` |
| `stepForCustomSummaryStyleConfig.summaryPrompt` | string | 否 | 自定义摘要 Prompt |

> **注意**：`hotTopicVersion` 在 `RunHotTopicChat` 中为可选，在 `RunHotTopicSummary` 中为必填；两接口的模型参数名也不同（`modelId` 默认 `qwen-max-latest` vs `summaryModel` 示例 `qwen-max`），跨接口复用配置时不要直接照搬。

## 返回结构

两接口返回体结构一致：

- `header`：`errorCode`、`errorMessage`、`event`（如 `task-finished`）、`sessionId`、`taskId`、`traceId`（`RunHotTopicChat` 另有 `eventInfo`）
- `payload.output`
  - `RunHotTopicChat`：`text`（答案正文）、`articles`（参照内容：`title`/`content`/`summary`/`url`/`pubTime`/`score`/`searchSourceName`/`select`）、`hotTopicSummaries`（`hotTopic`、`hotValue`、`customHotValue`、`textSummary`、`customTextSummary`、`news`、`images`、`multimodalMedias`）、`recommendQueries`、`searchQuery`（改写后 query）、`category`/`keyword`/`location`（频道、关键字、地点识别）
  - `RunHotTopicSummary`：`text`（摘要文本）、`topicId`
- `payload.usage`：`inputTokens`、`outputTokens`、`totalTokens`
- `requestId`

`RunHotTopicSummary` 正常返回示例：

```json
{
  "header": {
    "errorCode": "AccessForbidden",
    "errorMessage": "错误信息",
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

> **注意**：官方"正常返回示例"中 `header.errorCode` 仍填充为 `AccessForbidden`，这是文档示例占位值，不代表成功响应会带错误码。实际判断请以 `event`（如 `task-finished`）与 `errorCode` 是否为空为准。

## 使用方式

1. **控制台体验与取参**：在百炼控制台"新闻播报"轻应用页调试效果，`generateOptions` 的两个预置组合与控制台第三步的两个选项一一对应。
2. **SDK 调用**：使用 `alibabacloud-quanmiaolightapp20240801`；Java / Python 示例可在控制台该应用的 **"API" 页签**下获取。播报单查询相关接口需引入 `alibabacloud-aimiaobi20230801`。
3. **在线调试**：OpenAPI Explorer 可直接运行并自动生成 SDK 代码，免去签名计算：
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicChat`
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicSummary`
4. **多轮与重试**：多轮对话保持同一 `taskId`，并通过 `messages` 传入上下文；重试时传 `originalSessionId` 关联原始会话。
5. **流式消费**：`RunHotTopicSummary` 为流式生成，按 `header.event` 判断结束（`task-finished`），累积 `payload.output.text`。

## 权限、限制与注意事项

- **RAM 授权**：Action 分别为 `quanmiaolightapp:RunHotTopicChat`、`quanmiaolightapp:RunHotTopicSummary`；资源类型为"全部资源"（`*`），不支持资源级授权，无条件关键字与关联操作。
- **错误码**：`403 / NoPermission` — `You are not authorized to perform this action, Please check the assignment of the workspaceId.`，优先排查 `workspaceId` 是否正确、当前账号是否属于该业务空间。更多错误码见错误中心 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
- **SaaS / PaaS 差异**：`stepForBroadcastContentConfig` 仅供 SaaS 使用；**PaaS 调用建议改用 `hotTopicVersion`** 指定播报单版本，避免两套配置冲突。
- **配图不保证**：`imageCount` 取值 1–3，但实际返回可能无图；`multimodalMedias.mediaType` 目前仅 `image`。
- **热度权重范围**：`weight` 限定 0–10，超出范围行为未定义。

> **注意**：[RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) 的请求参数表中 `messages` 子字段描述存在错位（`role` 被标注为"内容"、`content` 被标注为"发生时间"、`createTime` 被标注为"时间"）。按字段名与示例值理解应为：`role` = 角色（user/assistant/system）、`content` = 消息内容、`createTime` = 消息时间（如 `2024-12-10 18:51:29`）。

> **注意**：该文档的返回参数表在 `usage.totalTokens` 处被截断，且未列出 `requestId` 与错误码章节；`RunHotTopicSummary` 文档则完整给出。集成时建议以 OpenAPI Explorer 的实时元数据为准。

## 来源文档

- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)
- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)


