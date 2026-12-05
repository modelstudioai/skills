# agent development api quanmiaolightapp 2024 08 01 dir car machi edb71e28e0fd7e04

本页面汇总百炼全妙轻应用（QuanMiaoLightApp）`2024-08-01` 版本中**车机网络热点信息互动问答**相关 API，面向车机及内容平台的新闻热榜互动场景。核心接口包括 `RunHotTopicChat`（播报单问答）和 `RunHotTopicSummary`（自定义摘要生成），均以流式方式返回结果，支持频道推荐、热点问答、开放域搜索等能力组合。

---

## 接口总览与适用场景

根据 [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) 目录文档，该模块包含两个主要 API：

| 接口 | 用途 | SDK 归属 |
|------|------|----------|
| **RunHotTopicChat** | 对播报单（热榜）、新闻原始素材、互联网开放域内容进行问答 | `alibabacloud-quanmiaolightapp20240801` |
| **RunHotTopicSummary** | 针对指定热点话题，流式生成自定义风格的摘要文本 | `alibabacloud-quanmiaolightapp20240801` |

此外，[RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) 中还列出了 AI 妙笔 SDK（`alibabacloud-aimiaobi20230801`）下的辅助接口：

- **GetHotTopicBroadcast** — 查询完整播报单（常用）
- **SubmitCustomHotTopicBroadcastJob** — 提交自定义播报单任务
- **GetCustomHotTopicBroadcastJob** — 轮询自定义播报单任务状态

### 典型场景映射

| 场景 | 调用链路 |
|------|----------|
| 获取完整播报单 / 部分频道热点 | `GetHotTopicBroadcast` |
| 针对播报单或通用领域问题做问答 | `RunHotTopicChat` |
| 个性化定制播报单（频道、摘要风格等） | `SubmitCustomHotTopicBroadcastJob` → `GetCustomHotTopicBroadcastJob` → `GetHotTopicBroadcast` |
| 对已有热点生成自定义风格摘要 | `RunHotTopicSummary` |

---

## RunHotTopicChat — 关键参数

**请求方式：** `POST /{workspaceId}/quanmiao/lightapp/runHotTopicChat`

### 核心请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 业务空间 ID（路径参数） |
| `prompt` | string | 否 | 用户问题，如"帮我播报体育热点" |
| `modelId` | string | 否 | 模型 ID，默认 `qwen-max-latest` |
| `hotTopicVersion` | string | 否 | 热榜版本号，如 `2024-09-13_12` |
| `category` | string | 否 | 热榜频道，如"体育" |
| `taskId` | string | 否 | 对话任务标识，多轮对话时保持不变 |
| `generateOptions` | array\<string\> | 否 | 生成模式列表，默认 `textChatGenerate` |
| `imageCount` | integer | 否 | 配图张数，取值 `[1-3]` |
| `messages` | array\<object\> | 否 | 上下文消息列表（role: user/assistant/system） |

### generateOptions 能力组合详解

这是 `RunHotTopicChat` 最核心的配置项，决定了问答的搜索范围和回答策略：

**预置组合（推荐直接使用）：**

| 组合名 | 含义 | 包含的原子能力 |
|--------|------|----------------|
| `summaryChatGenerate` | 仅针对播报单内已包含的信息回答 | `categoryRecommend` + `hotTopicSummarySearch` + `textChatGenerate` |
| `newsChatGenerate` | 允许搜索新闻原始素材和互联网开放域后回答 | `hotTopicNewsSearch` + `internetSearch` + `textChatGenerate` |

**原子能力（可自由组合）：**

- `categoryRecommend` — 频道热点推荐
- `textChatGenerate` — 问答生成（单独使用时**必须**搭配至少一个搜索源）
- `queryRecommend` — 开启推荐 query，独立结构返回

**搜索源：**

- `hotTopicSummarySearch` — 热榜摘要搜索
- `hotTopicNewsSearch` — 热榜新闻详情搜索
- `internetSearch` — 互联网通用领域搜索

> **注意**：当 `generateOptions` 仅包含 `textChatGenerate` 时，必须显式指定搜索源（`internetSearch`、`hotTopicSummarySearch`、`hotTopicNewsSearch` 中的至少一个），否则无法正常工作。

### 返回结构要点

返回为流式 JSON，每条消息包含 `header`（事件状态）和 `payload`（业务数据）：

- `header.event` — 事件类型，如 `task-finished`
- `payload.output.text` — 生成的答案正文
- `payload.output.articles` — 参照内容列表（含标题、URL、相关度评分）
- `payload.output.hotTopicSummaries` — 热点列表（含热度值、摘要、配图）
- `payload.output.recommendQueries` — 推荐追问列表
- `payload.usage` — token 消耗统计（inputTokens / outputTokens / totalTokens）

---

## RunHotTopicSummary — 关键参数

**请求方式：** `POST /{workspaceId}/quanmiao/lightapp/runHotTopicSummary`

根据 [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md)，该接口用于对指定热点话题流式生成自定义风格摘要。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 业务空间 ID（路径参数） |
| `hotTopicVersion` | string | 是 | 热点播报单版本号，如 `2024-10-16_8` |
| `topicIds` | array\<string\> | 是 | 要进行摘要的热点话题 ID 列表 |
| `stepForCustomSummaryStyleConfig` | object | 是 | 自定义输出风格配置 |
| ├─ `summaryModel` | string | 否 | 摘要模型，如 `qwen-max` |
| ├─ `summaryPrompt` | string | 否 | 自定义摘要 Prompt |
| └─ `summaryImageCount` | integer | 否 | 摘要配图数量 |

### 返回结构

```json
{
  "header": {
    "event": "task-finished",
    "sessionId": "xxxx",
    "taskId": "xxxx"
  },
  "payload": {
    "output": {
      "text": "生成的摘要文本",
      "topicId": "xxx"
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  },
  "requestId": "5D0E915E-..."
}
```

---

## 使用方式

### SDK 调用

两个接口均属于 `alibabacloud-quanmiaolightapp20240801` SDK。推荐前往[百炼控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/news-broadcast)的 **"API"页签**获取 Java / Python 示例代码。

### OpenAPI Explorer 调试

可直接在 OpenAPI Explorer 中运行接口，免去签名计算：

- RunHotTopicChat：`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicChat`
- RunHotTopicSummary：`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunHotTopicSummary`

### RAM 授权

两个接口的 RAM Action 分别为：

- `quanmiaolightapp:RunHotTopicChat`
- `quanmiaolightapp:RunHotTopicSummary`

资源类型均为**全部资源**（不支持资源级授权），无关联操作依赖。

---

## 限制与注意事项

1. **配图不保证**：`imageCount` 设置配图张数（1-3），但实际返回不一定都有图，需做空值兼容。

2. **SaaS vs PaaS 调用差异**：`RunHotTopicChat` 的 `stepForBroadcastContentConfig` 参数仅供 SaaS 场景使用；PaaS 调用建议通过 `hotTopicVersion` 指定播报单版本。

3. **多轮对话**：通过保持 `taskId` 不变实现多轮上下文关联；重试场景使用 `originalSessionId` 传入原始会话标识。

4. **错误处理**：常见错误码 `403 NoPermission`，提示检查 `workspaceId` 赋值是否正确。完整错误码参见 [错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

> **注意**：`RunHotTopicChat` 文档中 `messages` 数组的字段描述存在标注错位——`role` 字段的描述写成了"内容"，`content` 字段的描述写成了"发生时间"。实际语义应为：`role` = 角色（user/assistant/system），`content` = 消息内容，`createTime` = 时间戳。开发时请以字段名为准，不要依赖描述文本。

## 来源文档

- [车机网络热点信息互动问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-car-machine--5ac049dfb43b2428.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-car-machine-network-hot-information-interactive-question-and-answer)
- [RunHotTopicSummary - 播报单热点自定义摘要生成](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicsumma-f768f0c808d06be2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicsummary)
- [RunHotTopicChat - 播报单（热榜）问答](../../raw/_short/api-quanmiaolightapp-2024-08-01-runhottopicchat-f7b74f0dfe8703b5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runhottopicchat)


