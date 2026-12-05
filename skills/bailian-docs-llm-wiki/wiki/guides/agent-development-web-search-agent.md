# agent development web search agent

千问联网检索 Agent 是百炼应用广场提供的官方应用，可实时检索全网信息、筛选权威来源并提炼要点，支持引用追溯、多轮追问与多模态图像理解问答。开发者在控制台完成应用配置与发布后，通过 DashScope HTTP 接口以 `agent_id` + `agent_version` 调用，适用于需要时效性信息的问答场景。

## 能力概览

根据 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)，核心能力包括：

- **联网检索**：智能改写 query、垂域工具自动锁定检索源、时间区间定向检索、指定网站范围（最多 100 个域名，优先命中后回落全域）
- **多模态输出**：图文并茂（正文穿插图片）、相关视频、百度百科词条下划线
- **本地生活**：基于位置信息的周边 POI 检索（酒店、餐饮、公共设施），可叠加图文并茂展示带图卡片
- **图片理解输入**：单次最多上传 10 张图片，单张 ≤ 4MB，支持 JPG/JPEG、PNG、WebP、BMP、JPE
- **交互增强**：引用角标（样式可配）、1–3 个推荐追问、网页深度阅读

内置工具及对应的 step 标识（详见 [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md)）：

| step 消息 | 工具 |
| --- | --- |
| `tool_calling_search` | 联网搜索 |
| `tool_calling_visit` | 网页阅读 |
| `tool_calling_video_search` | 视频搜索 |
| `tool_calling_lemma_search` | 百度词条 |
| `tool_calling_query_suggesting` | 追问 |
| `tool_calling_image_search` / `tool_calling_image_to_image_search` | 文搜图 / 图搜图（多模态） |
| `tool_calling_poi_search` / `tool_calling_around_search` | 关键字搜索 / 周边搜索（本地生活） |

## 使用方式

### 1. 开通与发布

1. 在百炼控制台「应用广场」进入千问联网检索 Agent 详情页，点击**前往开通**。
2. 在「我的应用」新增应用，完成基础信息、检索配置、策略配置、生成配置。
3. 页面测试通过后点击**发布**，获取 `agent_id` 与 `agent_version` 用于 API 调用。

### 2. 服务接入点与鉴权

按 [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)，当前仅支持华北2（北京）：

```
https://dashscope.aliyuncs.com/api/v2/apps/web-search-agent
```

请求头使用 `Authorization: Bearer <DASHSCOPE_API_KEY>`。

> **注意**：[API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) 中提到"邀测期间，仅百炼**默认业务空间**所属的 API Key 有调用权限"，而产品简介已给出正式计费时间（2026 年 7 月 3 日起收费）。两处描述可能对应不同阶段，若使用非默认业务空间的 API Key 报权限错误，请先切换到默认业务空间的 Key 验证。

### 3. 生成对话

```http
POST /web-search-agent/chat/completions HTTP/1.1
```

关键约束：**`stream` 必须为 `true`**，当前版本仅支持流式响应，传 `false` 或不传会直接失败。请求中提供的动态参数会**覆盖**控制台应用配置中的对应值。

最小请求结构：

```json
{
  "stream": true,
  "input": {
    "messages": [
      {"role": "user", "content": "今天杭州天气如何"}
    ]
  },
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxx",
      "agent_version": "xxx"
    }
  }
}
```

### 4. 多模态文件操作

图片建议提前上传至 OSS 以获得更流畅的问答体验。按 [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)，流程为四步：

1. `POST /file/upload/apply` — 传入 `session_id` 和文件列表（`file_name`、`file_size`、`content_type`），获取预签名 `upload_url`（默认 1 小时过期）和 `file_id`
2. `PUT ${upload_url}` — 直接上传本地文件，需带正确的 `Content-Type`
3. `POST /file/upload/callback` — 确认上传结果（成功返回 `SUCCESS`）
4. `POST /file/info/get` — 获取 `preview_url`，在对话中引用该图片 URL

另有 `POST /file/delete` 用于清理已上传文件。所有文件接口均需携带 `parameters.agent_options.agent_id`。

## 关键参数

均位于 `parameters.agent_options` 下：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `agent_id` / `agent_version` | string | 必填，应用 ID 与版本 |
| `system_prompt` | string | 系统提示词，控制台限制 1 万字符 |
| `session_knowledge` | string | session 会话级别知识 |
| `agent_policy` | string | `standard`（默认，推荐）/ `agentic`（强制边想边搜）/ `turbo`（极速模式） |
| `forced_search` | bool | 强制每次查询联网检索；开启时 `agent_policy` 默认为 `standard` |
| `enable_citation` | bool | 输出引用角标 |
| `enable_text_image_mixed` | bool | 图文并茂生成 |
| `enable_lemma` | bool | 输出百科词条 |
| `related_video` | bool | 输出相关视频 |
| `enable_rec_question` | bool | 输出推荐追问 |
| `show_step_info` | bool | 展示工具调用状态信息，默认 `false` |
| `location` | object | 位置信息：`address`、`province`、`city`、`district`、`longitude`、`latitude`（经纬度小数点后 6 位） |

**策略选择建议**：`turbo` 以最小化响应时间为目标，仅适合高并发、低延迟且对召回精度容忍度较高的场景；需要复杂多轮检索时用 `agentic`；一般场景用 `standard`。

### 流式响应解析

响应通过 `output.choices[].message.extra` 透出执行状态：

- `group`：执行阶段，`planning`（规划）/ `generating`（生成）
- `step`：持久化步骤标识，如 `planning`、`generating`、`tool_calling_{工具名}`
- `step_change`：事件，`plan_start/plan_end`、`generation_start/generation_end`、`tool_call_start/tool_calling/tool_return`

> **注意**：由于模型原因，`step_change` 可能缺失，空包时 `step`、`step_change`、`group` 均可能不存在。解析时应以持久化的 `step` 字段为准，不要依赖 `step_change` 做状态机判断。

图文并茂消息中，图片以 HTML `<img>` 标签内嵌正文（含 `src`、`data-url` 来源网址、`data-title`、宽高等属性）；`additional_kwargs.data_json` 包含该处全部相关图片集合（正文只展示一张），每项含 `idx`、`url`、`title`、`published`、`image_info` 等字段。工具返回的结构化信息在 `additional_kwargs.extra_json` 中。

用量统计见 `output.usage`（`input_tokens` / `output_tokens` / `total_tokens`）。

## 计费

按量后付费，**控制台测试和 API 调用均计次**。每次调用的最终费用按实际使用的服务叠加：

| 服务 | 千次调用价格 |
| --- | --- |
| 联网检索 Agent 调用（基础，纯文本） | 22 元 |
| 检索词条（增值服务） | 16 元 |
| 检索图片或视频（增值服务） | 20 元 |
| 检索本地生活卡片（增值服务） | 10 元 |
| 图片理解（增值服务） | 4 元 |

开启图文并茂、词条、视频、本地生活等增值功能会产生额外费用，按需开启。

## 限制与注意事项

- **仅支持流式**：`stream=false` 请求直接失败。
- **仅北京地域**：无 VPC 接入地址，只能走公网。
- **动态参数覆盖配置**：API 传参会覆盖控制台配置，多处调用同一应用时注意参数一致性。
- **性能权衡**：单轮检索条数越多、开启网页深度阅读，效果越好但耗时越长。
- **指定检索范围是软约束**：目标网站无匹配信息时会回落到其他网站，并非严格白名单。
- **常见错误码**（完整列表见 [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)）：
  - `LoadConfig.Error`（400）：检查应用是否已发布、`agent_id` / `agent_version` 是否正确
  - `InvalidParameter` / `ParamValue.Error`（400）：检查参数字段与类型
  - `ProcessTimeout.Error`（400）：深度检索内部超时，建议重试
  - `NotFound`（404）：资源不存在或无权限，检查请求地址与文件参数

## 来源文档

- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


