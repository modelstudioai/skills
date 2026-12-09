# agent development web search agent

千问联网检索 Agent 是百炼应用广场提供的官方应用，可实时检索全网信息、自动筛选权威来源并提炼要点，支持引用追溯、图文并茂输出与多轮追问。开发者可在控制台完成应用配置与测试后发布，再通过 DashScope HTTP 接口集成到自己的业务中。本文汇总其能力范围、关键参数、调用方式与限制。

## 功能概览

根据 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)，Agent 的能力由四组配置控制：

| 配置组 | 主要能力 |
| --- | --- |
| 检索配置 | 场景增强（本地生活 POI）、智能改写、垂域工具、信息时效性范围、指定检索网站（最多 100 个域名）、单轮检索条数、网页深度阅读 |
| 策略配置 | 自动判定、边想边搜、极速模式、自定义干预搜索触发策略、强制检索 |
| 生成配置 | system [prompt](prompt.md)（上限 1 万字符）、百度词条下划线、图文并茂、相关视频、追问（1–3 个）、引用角标及角标样式 |
| 基础信息 | 应用简介（必填，200 字符）、开场白（500 字符） |

指定检索范围采用"精准优先 + 全域保障"机制：优先从配置的域名取信息，无匹配时回落到全网搜索。

内置工具及其在流式消息中的 `step` 标识（详见 [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md)）：

- 文本问答：`tool_calling_search`（联网搜索）、`tool_calling_visit`（网页阅读）、`tool_calling_video_search`（视频搜索）、`tool_calling_lemma_search`（百度词条）、`tool_calling_query_suggesting`（追问）
- 多模态问答：额外增加 `tool_calling_image_search`（文搜图）、`tool_calling_image_to_image_search`（图搜图）
- 本地生活：`tool_calling_poi_search`（关键字搜索）、`tool_calling_around_search`（周边搜索）

## 接入准备

1. 在百炼控制台应用广场打开千问联网检索 Agent 卡片，点击**前往开通**。
2. 在**我的应用**中新增应用，完成检索/策略/生成配置。
3. 在配置页输入 query 测试，确认回答、参考来源、token 统计与追问符合预期。
4. 点击**发布**，记录 `agent_id` 与 `agent_version`，用于 API 调用。

鉴权使用百炼 API Key（`Authorization: Bearer <API_KEY>`）。服务接入点见 [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)：

| 地域 | 地域 ID | 公网接入地址 | VPC |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `https://dashscope.aliyuncs.com/api/v2/apps/` | 无 |

> **注意**：[API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) 仍写有"邀测期间，仅百炼**默认业务空间**所属的 API Key 有调用权限"，而产品简介已给出正式收费时间。两处描述的阶段不一致，若使用非默认业务空间的 Key 报 `NotFound`，请先切换到默认业务空间验证。

## 生成对话接口

```http
POST /web-search-agent/chat/completions HTTP/1.1
```

完整路径为 `https://dashscope.aliyuncs.com/api/v2/apps/web-search-agent/chat/completions`。

### 请求结构

- `stream`（bool，必填）：**必须为 `true`**，当前版本仅支持流式响应，传 `false` 或不传会直接失败。
- `input.messages`（array，必填）：`role` 取 `user` / `assistant`，`content` 为消息内容；`input.request_id` 可选，用于业务侧自定义追踪。
- `parameters.agent_options`（object，必填）：承载全部 Agent 行为参数。

### 关键参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `agent_id` / `agent_version` | string | 必填，来自已发布应用 |
| `agent_policy` | string | `standard`（默认，推荐）、`agentic`（强制边想边搜）、`turbo`（极速模式） |
| `forced_search` | bool | 强制每次查询联网；开启时 `agent_policy` 默认为 `standard` |
| `system_prompt` | string | 系统提示词 |
| `session_knowledge` | string | session 会话级别知识 |
| `enable_citation` | bool | 输出引用角标 |
| `enable_text_image_mixed` | bool | 图文并茂生成 |
| `enable_lemma` | bool | 输出百科词条 |
| `related_video` | bool | 输出相关视频 |
| `enable_rec_question` | bool | 输出推荐追问 |
| `show_step_info` | bool | 展示工具调用状态信息，默认 `false` |
| `location` | object | `address`、`province`、`city`、`district`、`longitude`、`latitude`（经纬度保留 6 位小数） |

> **注意**：请求中提供的动态参数会**直接覆盖**控制台应用配置中的对应状态值。线上调用建议显式声明关键开关，避免依赖控制台配置产生歧义。

### 返回与流式事件

响应主体为 `output.choices[].message`，包含 `content`、`reasoning_content`（思考内容）、`tool_calls`（工具名与参数）、`additional_kwargs.extra_json`（工具结构化返回）、`extra`（步骤状态）与 `response_metadata`；用量在 `output.usage`（`input_tokens` / `output_tokens` / `total_tokens`）。尾包 `finish_reason` 为 `stop`。

`extra` 中的执行阶段（`group`）分为 `planning` 与 `generating`，事件序列为：

- plan：`plan_start` → 规划中 → `plan_end`
- generation：`generation_start` → 生成中 → `generation_end`
- tool call：`tool_call_start` → `tool_calling`（抛出完整调用参数）→ `tool_return`（携带结构化结果）

解析建议：优先使用持久化字段 `step` 判断状态，`step_change` 在部分包中可能缺失；空包时 `step`、`step_change`、`group` 均可能不存在。

### 图文并茂消息协议

开启图文并茂后，正文中以 HTML `<img>` 标签穿插图片，属性含 `src`（图片地址）、`data-type=image`、`data-url`（来源网址）、`data-title`、`width` / `height`。同一位置的完整图片集合放在 `additional_kwargs.data_json` 中（正文只展示一张），每项包含 `idx`、`url`、`title`、`published` 及 `image_info.url/width/height`，可用于实现多图轮播。

## 多模态文件操作

图片理解场景建议先上传图片再发起问答，以获得更流畅的体验。流程见 [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)，四个接口均以 `POST` 调用，公共参数为 `input.session_id`（业务自定义）与 `parameters.agent_options.agent_id`：

| 步骤 | 路径 | 要点 |
| --- | --- | --- |
| 1. 申请上传地址 | `/web-search-agent/file/upload/apply` | 传 `files[].file_name/file_size/content_type`，返回 `file_id`、`upload_url`、`expire_at`（默认 1 小时） |
| 2. 执行上传 | OSS 预签名地址 | `curl -X PUT -T ./test.jpg -H "Content-Type: image/jpeg" ${upload_url}` |
| 3. 上传回调 | `/web-search-agent/file/upload/callback` | 传 `file_id`，`status=SUCCESS` 表示成功 |
| 4. 查询/删除 | `/web-search-agent/file/info/get`、`/web-search-agent/file/delete` | 传 `file_ids` 数组；查询返回 `preview_url` 及其过期时间 |

拿到 `preview_url` 后即可在对话请求中引用该图片 URL 进行联网多模态问答。

## 计费

按量后付费，**配置页面测试与 API 调用均计次**。每次检索按实际使用的服务分别计费：

| 类型 | 服务 | 千次调用价格 |
| --- | --- | --- |
| 基础服务 | 联网检索 Agent 调用（纯文本输入输出） | 22 元 |
| 增值服务 | 检索词条（百度百科词条 + 链接） | 16 元 |
| 增值服务 | 检索图片或视频 | 20 元 |
| 增值服务 | 检索本地生活卡片 | 10 元 |
| 增值服务 | 图片理解（图片输入） | 4 元 |

> **注意**：产品简介标注"2026 年 7 月 3 日起正式收费"，与 API 文档中的"邀测期间"表述并存。实际计费口径请以控制台账单与最新公告为准；成本敏感场景应关闭不必要的增值开关（图文并茂、相关视频、词条等）。

## 限制与注意事项

- **仅支持流式**：`stream` 必须为 `true`，不支持一次性返回完整结果。
- **附件限制**：单次最多 10 张图片，单张不超过 4MB，格式限 JPG/JPEG、PNG、WebP、BMP、JPE。
- **配置长度**：应用简介 200 字符、开场白 500 字符、system [prompt](prompt.md) 1 万字符；指定检索域名最多 100 个。
- **性能取舍**：单轮检索条数越多、开启网页深度阅读或边想边搜，召回更全但耗时更长；`turbo` 极速模式以 RT 优先，仅适合对延迟敏感、可容忍召回精度下降的场景。
- **地域限制**：目前仅提供华北2（北京）公网接入点，无 VPC 接入地址。
- **发布依赖**：未发布或 `agent_id`/`agent_version` 不匹配会返回 `LoadConfig.Error`。

### 常见错误码

依据 [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)：

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 检查字段名与数据类型是否符合规范 |
| 400 | `LoadConfig.Error` | 检查应用发布状态、`agent_id`、`agent_version` |
| 400 | `ProcessTimeout.Error` | 深度检索内部超时，建议重试 |
| 400 | `InternalInterface.Error` / `Unclassified.Error` | 携带 request ID 联系技术支持 |
| 404 | `NotFound` / `RequestPath.NotFound` | 检查请求路径、资源权限与文件参数 |
| 500 | `InternalError` | 系统内部异常，提供 request ID 排查 |

## 来源文档

- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


