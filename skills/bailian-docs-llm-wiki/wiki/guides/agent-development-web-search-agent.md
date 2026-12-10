# agent development web search agent

千问联网检索 Agent 是百炼平台提供的官方应用，可实时检索全网信息并自动筛选权威来源、提炼要点，支持引用追溯与多轮追问。开发者可通过控制台配置应用后，使用 DashScope HTTP API 进行集成调用，支持文本问答和多模态图像理解。本文档汇总了该 Agent 的功能配置、API 接口、关键参数及使用限制。

## 功能概览

根据[千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)，核心能力包括：

- **联网检索**：实时搜索全网多维多源信息，支持智能改写优化检索匹配度
- **场景增强**：本地生活 POI 检索（酒店、餐饮等）、图文并茂输出、相关视频附加
- **百科词条**：自动解析语义结构并优选百度百科代表性词条
- **多模态理解**：支持图片输入的理解及检索（图搜图、文搜图）
- **引用追溯**：生成内容中自动增加数字角标标注信息来源
- **追问推荐**：生成结果后附带 1-3 个相关问题提示

### 策略模式

| 模式 | 说明 |
|------|------|
| `standard` | 默认策略，由模型自行判断是否需要联网（推荐） |
| `agentic` | 边想边搜，模型根据 query 难易程度自动决策检索范围及轮次 |
| `turbo` | 极速模式，最小化响应时间，适用于高并发低延迟场景 |

此外还支持**强制检索**（所有查询均触发联网）和**自定义干预**（自然语言控制检索触发条件）。

## API 接入

### 服务地址与鉴权

根据[服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)：

| 地域 | 公网接入地址 |
|------|-------------|
| 华北2（北京） | `https://dashscope.aliyuncs.com/api/v2/apps/` |

鉴权方式：请求头携带 `Authorization: Bearer {DASHSCOPE_API_KEY}`。

> **注意**：根据 [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md)，邀测期间仅百炼**默认业务空间**所属的 API Key 有调用权限。

### 生成对话接口

```http
POST /web-search-agent/chat/completions HTTP/1.1
```

详细参数见[生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md)。

#### 必填参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `stream` | bool | **必须为 true**，当前版本仅支持流式响应 |
| `input.messages` | array[object] | 对话消息，role 枚举：`user`、`assistant` |
| `parameters.agent_options.agent_id` | string | 应用 ID |
| `parameters.agent_options.agent_version` | string | 应用版本 |

#### 可选参数（动态覆盖应用配置）

| 参数 | 类型 | 说明 |
|------|------|------|
| `agent_policy` | string | 执行策略：`standard` / `agentic` / `turbo` |
| `forced_search` | bool | 强制搜索（开启时 agent_policy 默认为 standard） |
| `enable_citation` | bool | 是否透出引用信息 |
| `enable_text_image_mixed` | bool | 是否图文并茂生成 |
| `enable_lemma` | bool | 是否透出百科词条 |
| `related_video` | bool | 是否透出相关视频 |
| `enable_rec_question` | bool | 是否透出追问问题 |
| `show_step_info` | bool | 是否展示工具调用状态信息（默认 false） |
| `system_prompt` | string | 系统提示词 |
| `session_knowledge` | string | session 会话级别知识 |
| `location` | object | 位置信息（含 address/province/city/district/longitude/latitude） |

> **注意**：请求中提供动态参数后，将直接覆盖应用配置中的对应值。

#### 返回结构

流式返回中关键字段：

- `output.choices[].message.content`：生成内容（str 或 array[object]）
- `output.choices[].message.reasoning_content`：思考内容
- `output.choices[].message.tool_calls`：工具调用信息
- `output.choices[].message.extra`：步骤状态信息（group/step/step_change）
- `output.usage`：token 用量统计（input_tokens/output_tokens/total_tokens）
- `output.choices[].finish_reason`：仅尾包输出 `stop`

### 多模态文件操作接口

用于提前上传图片到 OSS，在对话时引用已上传的图片 URL 以获得更流畅体验。详见[多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)。

| 接口 | 路径 | 用途 |
|------|------|------|
| 获取上传地址 | `POST /web-search-agent/file/upload/apply` | 获取预签名 OSS 上传 URL（有效期 1 小时） |
| 执行上传 | `PUT ${upload_url}` | 将本地文件上传至 OSS |
| 上传回调 | `POST /web-search-agent/file/upload/callback` | 确认上传状态 |
| 获取文件信息 | `POST /web-search-agent/file/info/get` | 查看文件状态及预览 URL |
| 删除文件 | `POST /web-search-agent/file/delete` | 删除已上传文件 |

所有文件接口均需传入 `input.session_id`（业务自定义）和 `parameters.agent_options.agent_id`。

## 工具调用与执行阶段

流式响应中通过 `extra.step` 字段标识当前调用的工具：

| step 值 | 工具 |
|---------|------|
| `tool_calling_search` | 联网搜索 |
| `tool_calling_visit` | 网页深度阅读 |
| `tool_calling_video_search` | 视频搜索 |
| `tool_calling_lemma_search` | 百度词条 |
| `tool_calling_query_suggesting` | 追问 |
| `tool_calling_image_search` | 文搜图 |
| `tool_calling_image_to_image_search` | 图搜图 |
| `tool_calling_poi_search` | 本地生活关键字搜索 |
| `tool_calling_around_search` | 周边搜索 |

执行阶段分为 `planning`（规划）和 `generating`（生成），每个阶段包含 start/end 事件。工具调用经历 `tool_call_start` → `tool_calling` → `tool_return` 三个事件。

## 计费规则

按量后付费，配置页面测试和 API 调用均计次。正式收费时间为 **2026 年 7 月 3 日**起。

| 服务类型 | 服务名 | 千次调用价格 |
|----------|--------|-------------|
| 基础服务 | 联网检索 Agent 调用 | 22 元 |
| 增值服务 | 检索词条 | 16 元 |
| 增值服务 | 检索图片或视频 | 20 元 |
| 增值服务 | 检索本地生活卡片 | 10 元 |
| 增值服务 | 图片理解 | 4 元 |

每次调用的最终费用根据实际使用的服务组合分别计费。

## 限制与注意事项

- **仅支持流式响应**：`stream` 必须设为 `true`，否则请求失败
- **图片上传限制**：单次最多 10 张，单张上限 4MB，支持 JPG/JPEG/PNG/WebP/BMP/JPE
- **指定检索范围**：最多配置 100 个网站域名
- **system prompt**：限制 1 万字符
- **应用简介**：限制 200 字符；开场白限制 500 字符
- **VPC 接入**：当前不支持，仅提供公网接入
- **超时处理**：深度检索可能触发 `ProcessTimeout.Error`，建议重试

### 常见错误码

| HTTP 码 | 错误码 | 排查建议 |
|---------|--------|----------|
| 400 | `InvalidParameter` | 检查请求参数字段或类型 |
| 400 | `LoadConfig.Error` | 检查应用发布状态、agent_id、agent_version |
| 400 | `ProcessTimeout.Error` | 内部执行超时，建议重试 |
| 404 | `NotFound` | 检查请求地址、配置参数、文件参数 |
| 500 | `InternalError` | 提供 request_id 联系技术支持 |

完整错误码列表参见[错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)。

## 来源文档

- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


