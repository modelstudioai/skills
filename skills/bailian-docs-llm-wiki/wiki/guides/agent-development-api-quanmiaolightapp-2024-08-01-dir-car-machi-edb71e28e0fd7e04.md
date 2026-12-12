# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本页汇总阿里云百炼「全妙轻应用」中**车机网络热点信息互动问答**目录下的 API（产品代号 `QuanMiaoLightApp`，版本 `2024-08-01`），面向车机、内容平台等新闻热榜互动场景。该目录当前包含两个接口：`RunHotTopicChat`（播报单/热榜问答）与 `RunHotTopicSummary`（播报单热点自定义摘要生成），均以 `POST /{workspaceId}/quanmiao/lightapp/...` 形式调用并以流式事件返回结果。目录索引见 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md)。

## 接口一览

| 接口 | 请求路径 | 用途 | RAM Action |
| --- | --- | --- | --- |
| RunHotTopicChat | `POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat` | 对播报单（热榜）、热榜新闻、开放域内容问答；支持频道推荐、热点推荐 | `quanmiaolightapp:RunHotTopicChat` |
| RunHotTopicSummary | `POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary` | 流式生成指定热点的自定义风格摘要 | `quanmiaolightapp:RunHotTopicSummary` |

两个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 支持的模型与生成能力

### 模型

- `RunHotTopicChat`：通过 `modelId` 指定，默认 `qwen-max-latest`；可用 `modelCustomPromptTemplate` 覆盖 prompt 模板。
- `RunHotTopicSummary`：通过 `stepForCustomSummaryStyleConfig.summaryModel` 指定（示例值 `qwen-max`），可用 `summaryPrompt` 自定义摘要风格。

> **注意**：两个接口的模型参数名与默认值不一致——问答接口为 `modelId`（默认 `qwen-max-latest`），摘要接口为 `summaryModel`（文档仅给出示例 `qwen-max`，未声明默认值）。跨接口复用配置时不要直接套用同一字段名。

### generateOptions（仅 RunHotTopicChat）

`generateOptions` 为字符串数组，默认 `textChatGenerate`，可按「能力组合 / 原子能力 / 搜索源」三层自由组合：

**能力组合（与控制台第三步选项对应）**

| 取值 | 含义 | 等价原子能力组合 |
| --- | --- | --- |
| `summaryChatGenerate` | 仅针对聚合新闻播报单内已包含的信息回答 | `categoryRecommend` + `hotTopicSummarySearch` + `textChatGenerate` |
| `newsChatGenerate` | 允许针对新闻原始素材与互联网开放域搜索后回答 | `hotTopicNewsSearch` + `internetSearch` + `textChatGenerate` |

**原子能力**

- `categoryRecommend`：频道热点推荐（如「推荐下体育新闻」）。
- `textChatGenerate`：问答生成。
- `queryRecommend`：开启 query 推荐，结果单独结构返回（`recommendQueries`）。

**搜索源**

- `hotTopicSummarySearch`：热榜摘要搜索源。
- `hotTopicNewsSearch`：热榜新闻详情搜索源。
- `internetSearch`：互联网通用领域搜索源。

> **注意**：单独使用 `textChatGenerate` 时**必须**显式指定至少一个搜索源，否则无检索上下文可用。

## 关键参数

### RunHotTopicChat

详见 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，百炼业务空间标识，如 `llm-xx` |
| `prompt` | string | 否 | 用户问题，如「帮我播报体育热点」 |
| `modelId` | string | 否 | 默认 `qwen-max-latest` |
| `modelCustomPromptTemplate` | string | 否 | 自定义 prompt 模板 |
| `generateOptions` | array\<string\> | 否 | 生成模式，默认 `textChatGenerate` |
| `taskId` | string | 否 | 对话任务标识，**多轮对话保持不变** |
| `originalSessionId` | string | 否 | 原始会话标识，用于重试场景 |
| `messages` | array\<object\> | 否 | 上下文，元素含 `role`（user/assistant/system）、`content`、`createTime` |
| `hotTopicVersion` | string | 否 | 热榜版本，如 `2024-09-13_12` |
| `category` | string | 否 | 热榜频道，如「体育」 |
| `hotTopics` | array\<string\> | 否 | 热点标题名称列表 |
| `imageCount` | integer | 否 | 配图张数，取值 1–3，不保证一定有图 |
| `stepForBroadcastContentConfig` | object | 否 | 播报内容配置，**仅 SaaS 使用** |

`stepForBroadcastContentConfig` 子字段：

- `categories`：选择的频道列表。
- `topicCount`：话题数量（示例 20）。
- `customHotValueWeights`：热度计算维度列表，不传走默认。每项含 `dimension` 与 `weight`（0–10）。`dimension` 可选 `views`（阅读量）、`comments`（发表观点量）、`ups`（点赞数）、`downs`（点踩数）、`publishTime`（发布时间）。

> **注意**：原文参数表中 `messages` 的字段描述存在错位——`role` 被标注为「内容」、`content` 被标注为「发生时间」、`createTime` 被标注为「时间」。按语义应为：`role` = 角色，`content` = 内容，`createTime` = 发生时间（示例 `2024-12-10 18:51:29`）。

> **注意**：PaaS 调用建议直接使用 `hotTopicVersion` 指定热榜版本，而非 `stepForBroadcastContentConfig`（后者仅 SaaS 场景使用）。

### RunHotTopicSummary

详见 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，业务空间 ID |
| `hotTopicVersion` | string | 是 | 热点播报单版本号，如 `2024-10-16_8` |
| `topicIds` | array\<string\> | 是 | 待生成摘要的热点话题 ID 列表 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置 |
| ├ `summaryImageCount` | integer | 否 | 摘要图片数量 |
| ├ `summaryModel` | string | 否 | 摘要模型，如 `qwen-max` |
| └ `summaryPrompt` | string | 否 | 自定义摘要 Prompt |

> **注意**：`hotTopicVersion` 在问答接口中为选填、在摘要接口中为必填；且摘要接口按 `topicIds`（热点 ID）定位，问答接口按 `hotTopics`（热点标题）定位，两者不可混用。版本号示例格式也不统一（`2024-09-13_12` 与 `2024-10-16_8`），实际取值应以 `GetHotTopicBroadcast` 返回的版本为准。

## 返回结构

两个接口返回结构一致，均为 `header` + `payload` + `requestId`：

- `header`：`event`（如 `task-finished`）、`errorCode`、`errorMessage`、`eventInfo`（仅 Chat）、`sessionId`、`taskId`、`traceId`。
- `payload.usage`：`inputTokens`、`outputTokens`、`totalTokens`。
- `payload.output`：
  - **Chat**：`text`（生成正文/答案）、`searchQuery`（改写后 query）、`recommendQueries`（推荐 query 列表）、`category` / `keyword` / `location`（频道、关键字、地点识别）、`articles`（参照内容：`title`、`content`、`summary`、`url`、`pubTime`、`score`、`searchSourceName`、`select`）、`hotTopicSummaries`（热点列表：`hotTopic`、`hotTopicVersion`、`hotValue`、`customHotValue`、`textSummary`、`customTextSummary`、`news`、`images`、`url`、`pubTime`）、`multimodalMedias`（配图：`fileUrl`、`mediaType`（`image`）、`sortScore`）。
  - **Summary**：`text`（摘要文本）、`topicId`（热点 ID）。

Summary 正常返回示例：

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

> **注意**：原文返回示例中 `header.errorCode` 填了 `AccessForbidden`，这是文档占位示例而非正常返回值；实际应以 `event` 与 `errorCode` 是否为空判断成功与否。

## 使用方式

### 调用与调试

- SDK：`alibabacloud-quanmiaolightapp20240801`（Java / Python）。示例代码可在[百炼控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/news-broadcast)对应轻应用的「API」页签下获取。
- 在线调试：OpenAPI Explorer 可直接运行并自动生成 SDK 代码，免去签名计算：
  - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicChat`
  - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicSummary`

### 与 AI 妙笔 SDK 的配合

热榜数据的获取与定制在 **AI 妙笔 SDK（`alibabacloud-aimiaobi20230801`）** 下，问答与摘要在全妙轻应用 SDK 下，典型编排：

| 场景 | 调用链 |
| --- | --- |
| 获取完整播报单（全量或部分频道） | `GetHotTopicBroadcast` |
| 针对播报单或通用领域问答 | `RunHotTopicChat` |
| 内置播报单不满足需求，需定制频道/摘要 | `SubmitCustomHotTopicBroadcastJob` → 轮询 `GetCustomHotTopicBroadcastJob` → `GetHotTopicBroadcast` |
| 对指定热点生成自定义风格摘要 | `GetHotTopicBroadcast` 取 `hotTopicVersion` + `topicIds` → `RunHotTopicSummary` |

### 多轮与重试

- 多轮对话：复用同一 `taskId`，并通过 `messages` 传入历史上下文。
- 重试：传入 `originalSessionId` 指向原始会话。
- 排障：保留返回的 `traceId`（全链路标识）与 `requestId`。

## 限制与注意事项

1. **权限**：需为 RAM 用户/角色授予对应 Action；资源类型为「全部资源」，无法按业务空间做资源级授权。Summary 接口已知错误码：HTTP 403 / `NoPermission` —「You are not authorized to perform this action, Please check the assignment of the workspaceId.」，优先排查 `workspaceId` 是否正确赋值。完整错误码见[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
2. **配图不保证**：`imageCount` 取值 1–3，`summaryImageCount` 同理，实际返回可能无图，客户端需做空值兜底。
3. **热度权重范围**：`customHotValueWeights.weight` 限定 0–10，不传则使用默认权重。
4. **流式消费**：两个接口均为流式输出，需按 `header.event` 处理增量与 `task-finished` 终止事件，并累计 `usage` 做成本统计。
5. **跨产品依赖**：播报单查询/自定义任务属于 AI 妙笔（2023-08-01）产品，与本目录接口不在同一 SDK 与 endpoint 下，需分别初始化客户端。

> **注意**：[RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) 原文在返回参数 `usage.totalTokens` 处被截断，其「示例」「错误码」「变更历史」章节缺失；Summary 接口则标注「暂无变更历史」。集成前建议以 OpenAPI Explorer 的实时元数据为准。

## 来源文档

- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)
- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)


