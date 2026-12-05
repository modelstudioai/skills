# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本文档汇总百炼平台全妙轻应用（QuanMiaoLightApp）`2024-08-01` 版本中**车机网络热点信息互动问答**相关 API，涵盖播报单问答与热点摘要生成两大核心接口。这些接口面向车机及内容平台场景，支持对新闻热榜进行流式问答、频道推荐和自定义风格摘要输出。完整接口目录见 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md)。

---

## 接口总览

| 接口 | 用途 | SDK 归属 |
|------|------|----------|
| **RunHotTopicChat** | 播报单（热榜）问答：频道推荐、热点推荐、开放域问答 | `alibabacloud-quanmiaolightapp20240801` |
| **RunHotTopicSummary** | 播报单热点自定义摘要生成（流式） | `alibabacloud-quanmiaolightapp20240801` |
| GetHotTopicBroadcast | 查询完整播报单（热榜） | `alibabacloud-aimiaobi20230801` |
| SubmitCustomHotTopicBroadcastJob | 提交自定义播报单任务 | `alibabacloud-aimiaobi20230801` |
| GetCustomHotTopicBroadcastJob | 获取自定义播报单任务结果 | `alibabacloud-aimiaobi20230801` |

> **注意**：`GetHotTopicBroadcast` 等播报单管理接口属于 AI 妙笔 SDK（`aimiaobi20230801`），而非全妙轻应用 SDK（`quanmiaolightapp20240801`）。集成时需注意区分依赖包。详见 [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) 中的全量 API 说明。

---

## RunHotTopicChat — 播报单问答

### 请求语法

```
POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat HTTP/1.1
```

### 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 路径参数，业务空间 ID |
| `prompt` | string | 否 | 用户问题，如"帮我播报体育热点" |
| `modelId` | string | 否 | 模型 ID，默认 `qwen-max-latest` |
| `hotTopicVersion` | string | 否 | 热榜版本号，如 `2024-09-13_12` |
| `category` | string | 否 | 热榜频道，如"体育" |
| `generateOptions` | array\<string\> | 否 | 生成模式列表，默认 `textChatGenerate` |
| `taskId` | string | 否 | 对话任务标识，多轮对话时保持不变 |
| `messages` | array\<object\> | 否 | 上下文消息列表（role/content/createTime） |
| `imageCount` | integer | 否 | 配图张数，取值 `[1-3]`，不保证都有图 |
| `modelCustomPromptTemplate` | string | 否 | 自定义 prompt 模板 |

### generateOptions 详解

该参数控制问答的能力组合与搜索源，分为三个层级：

**预设能力组合（推荐直接使用）：**
- `summaryChatGenerate` — 仅针对播报单内已有信息回答（含 `categoryRecommend` + `hotTopicSummarySearch` + `textChatGenerate`）
- `newsChatGenerate` — 允许搜索新闻原始素材和互联网开放域后回答（含 `hotTopicNewsSearch` + `internetSearch` + `textChatGenerate`）

**原子能力（可自由组合）：**
- `categoryRecommend` — 频道热点推荐
- `textChatGenerate` — 文本问答（单独使用时必须指定至少一个搜索源）
- `queryRecommend` — 开启推荐 query，独立结构返回

**搜索源：**
- `hotTopicSummarySearch` — 热榜摘要搜索
- `hotTopicNewsSearch` — 热榜新闻详情搜索
- `internetSearch` — 互联网通用领域搜索

### 返回结构要点

响应为流式事件，`header.event` 标识事件类型（如 `task-finished`）。`payload.output` 包含：

- `text` — 生成的答案正文
- `articles` — 参照内容列表（含标题、摘要、来源、相关度评分）
- `hotTopicSummaries` — 热点列表（含热度值、文本摘要、新闻列表、配图）
- `recommendQueries` — 推荐追问列表
- `searchQuery` — 改写后的检索 query
- `category` / `keyword` / `location` — 场景识别结果（频道、关键字、地点）
- `usage` — token 消耗统计（inputTokens / outputTokens / totalTokens）

---

## RunHotTopicSummary — 热点自定义摘要生成

### 请求语法

```
POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary HTTP/1.1
```

### 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 路径参数，业务空间 ID |
| `hotTopicVersion` | string | 是 | 热点播报单版本号，如 `2024-10-16_8` |
| `topicIds` | array\<string\> | 是 | 要生成摘要的热点话题 ID 列表 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置 |
| ├ `summaryModel` | string | 否 | 摘要模型，如 `qwen-max` |
| ├ `summaryPrompt` | string | 否 | 自定义摘要 Prompt |
| └ `summaryImageCount` | integer | 否 | 摘要配图数量 |

详细参数定义参见 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)。

### 返回结构

流式返回，每个事件包含：
- `header` — errorCode / errorMessage / event / sessionId / taskId / traceId
- `payload.output.text` — 输出的摘要文本
- `payload.output.topicId` — 对应的热点 ID
- `payload.usage` — token 消耗

---

## 典型使用场景

| 场景 | 调用方式 |
|------|----------|
| 获取完整播报单或指定频道热点 | `GetHotTopicBroadcast`（AI 妙笔 SDK） |
| 对播报单或通用领域做问答 | `RunHotTopicChat` |
| 内置播报单不满足需求，需个性化定制频道/摘要 | `SubmitCustomHotTopicBroadcastJob` → 轮询 `GetCustomHotTopicBroadcastJob` → `GetHotTopicBroadcast` |
| 对指定热点生成自定义风格摘要 | `RunHotTopicSummary` |

---

## 授权与错误处理

两个接口均需在 RAM 权限策略中授予对应 Action：

- `quanmiaolightapp:RunHotTopicChat`
- `quanmiaolightapp:RunHotTopicSummary`

资源类型为全部资源（`*`），无额外条件关键字或关联操作要求。

常见错误码：

| HTTP 状态码 | 错误码 | 含义 |
|-------------|--------|------|
| 403 | `NoPermission` | workspaceId 赋值错误或未授权 |
| — | `AccessForbidden` | 访问被禁止 |
| — | `InvalidParam` | 参数校验失败 |

可通过 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicChat) 在线调试，自动生成 SDK 代码示例。

---

## 限制与注意事项

1. **SDK 调用示例**：请前往[百炼控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/news-broadcast)"API"页签获取 Java / Python 示例代码。
2. **配图不保证**：`imageCount` 设置配图张数（1-3），但实际返回不一定都有图片。
3. **PaaS vs SaaS**：`stepForBroadcastContentConfig` 参数仅供 SaaS 场景使用；PaaS 调用建议通过 `hotTopicVersion` 指定播报单版本。
4. **多轮对话**：使用 `taskId` 保持同一会话，配合 `messages` 传入历史上下文；重试场景使用 `originalSessionId`。
5. **textChatGenerate 单独使用**时必须显式指定搜索源（`internetSearch` / `hotTopicSummarySearch` / `hotTopicNewsSearch`），否则无法检索内容。

## 来源文档

- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)
- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)


