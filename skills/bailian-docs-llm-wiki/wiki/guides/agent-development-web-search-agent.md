# agent development web search agent

千问联网检索 Agent 是百炼平台提供的官方应用，可实时检索全网信息并自动筛选权威来源、提炼要点，支持引用追溯与多轮追问。开发者可通过控制台配置应用参数后发布，再通过 DashScope HTTP API 进行集成调用，适用于需要联网知识增强的对话场景。

## 核心能力

- **联网检索**：实时搜索全网多维多源信息，支持智能改写 query、指定检索范围（最多 100 个域名）、时间区间定向检索
- **多模态理解**：支持图片输入的理解与检索（图搜图、文搜图），单次最多上传 10 张图片，单张上限 4MB，格式支持 JPG/JPEG、PNG、WebP、BMP、JPE
- **图文并茂生成**：在回答中穿插关联图片，输出 HTML `<img>` 标签格式
- **本地生活 POI**：基于位置信息检索周边酒店、餐饮及公共设施，输出结构化卡片
- **增值输出**：百度百科词条、相关视频、推荐追问问题、引用角标

详细的产品功能说明参见 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)。

## 关键参数

### 策略配置（`agent_policy`）

| 值 | 模式 | 说明 |
|---|---|---|
| `standard` | 默认策略（推荐） | 由模型自行判断是否需要联网 |
| `agentic` | 边想边搜 | 根据 query 难度自动决策检索范围及轮次 |
| `turbo` | 极速模式 | 最小化响应时间，适合高并发低延迟场景，召回精度有所牺牲 |

设置 `forced_search=true` 时，所有查询均触发联网检索，此时 `agent_policy` 默认为 `standard`。

### 生成控制参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `enable_citation` | bool | 是否输出引用角标 |
| `enable_text_image_mixed` | bool | 是否图文并茂生成 |
| `enable_lemma` | bool | 是否输出百科词条 |
| `related_video` | bool | 是否附加相关视频 |
| `enable_rec_question` | bool | 是否输出推荐追问 |
| `show_step_info` | bool | 是否展示工具调用状态信息，默认 false |
| `system_prompt` | string | 系统提示词，限制 1 万字符 |
| `location` | object | 位置信息（address/province/city/district/longitude/latitude） |

> **注意**：API 请求中提供的动态参数会直接覆盖控制台应用配置中的对应值。

完整参数列表参见 [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md)。

## 使用方式

### 接入流程

1. **开通应用**：在百炼控制台应用广场找到千问联网检索 Agent，点击"前往开通"
2. **创建并配置应用**：在"我的应用"中新增应用，配置检索策略、生成选项等
3. **测试并发布**：在配置页面测试通过后点击发布
4. **API 调用**：使用发布后的 `agent_id` 和 `agent_version` 调用接口

### 服务接入点

| 地域 | 公网地址 |
|---|---|
| 华北2（北京） | `https://dashscope.aliyuncs.com/api/v2/apps/` |

目前仅支持北京地域，无 VPC 接入地址。详见 [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)。

### 鉴权

使用 DashScope API Key，通过 `Authorization: Bearer <API_KEY>` 请求头传递。邀测期间仅百炼**默认业务空间**的 API Key 有调用权限。

### 生成对话接口

```http
POST /web-search-agent/chat/completions HTTP/1.1
```

**必须设置 `stream=true`**，当前版本仅支持流式响应。请求体核心结构：

```json
{
  "stream": true,
  "input": {
    "messages": [
      {"role": "user", "content": "你的问题"}
    ]
  },
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxx",
      "agent_version": "v1",
      "agent_policy": "standard",
      "enable_citation": true
    }
  }
}
```

流式返回中包含执行阶段信息（`extra.group`/`extra.step`/`extra.step_change`），可用于展示检索进度：

- `planning` → 任务规划阶段
- `tool_calling_{工具名}` → 工具调用阶段（如 `tool_calling_search` 表示联网搜索）
- `generating` → 结果生成阶段

### 多模态文件操作

使用图片理解能力时，需先通过文件接口上传图片至 OSS，再在对话中引用。流程如下：

1. **获取预签名上传地址**：`POST /web-search-agent/file/upload/apply`
2. **执行上传**：`PUT` 到返回的 `upload_url`
3. **回调确认**：`POST /web-search-agent/file/upload/callback`
4. **在对话中使用图片 URL**

上传 URL 默认有效期 1 小时。完整的文件操作接口（查询、删除等）参见 [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)。

## 计费

按量后付费，配置页面测试和 API 调用均计次。2026 年 7 月 3 日起正式收费。

| 服务 | 价格 |
|---|---|
| 基础联网检索（纯文本输入输出） | 22 元/千次 |
| 百科词条 | 16 元/千次 |
| 图片或视频检索 | 20 元/千次 |
| 本地生活卡片 | 10 元/千次 |
| 图片理解 | 4 元/千次 |

每次调用的最终费用根据实际触发的增值服务叠加计算。

## 限制与注意事项

- **仅支持流式响应**：`stream` 必须为 `true`，否则请求失败
- **地域限制**：当前仅支持华北2（北京）公网接入
- **邀测权限**：邀测期间仅默认业务空间的 API Key 可调用
- **图片限制**：单次最多 10 张，单张 ≤ 4MB
- **指定检索域名**：最多配置 100 个网站域名
- **超时处理**：遇到 `ProcessTimeout.Error`（HTTP 400）建议重试
- **配置加载失败**：`LoadConfig.Error` 通常因应用未发布或 `agent_id`/`agent_version` 不正确导致

常见错误码速查：

| HTTP 码 | 错误码 | 排查方向 |
|---|---|---|
| 400 | `InvalidParameter` | 检查参数字段和类型 |
| 400 | `LoadConfig.Error` | 检查应用发布状态和 ID/版本 |
| 400 | `ProcessTimeout.Error` | 重试调用 |
| 404 | `NotFound` | 检查资源路径和权限 |
| 500 | `InternalError` | 提供 request_id 联系技术支持 |

完整错误码列表参见 [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)。

## 来源文档

- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


