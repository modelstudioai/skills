# agent development web search agent

千问联网检索 Agent 是百炼应用广场提供的官方应用，可实时检索全网多源信息、筛选权威来源并生成带引用角标的答案，支持多轮追问、图文并茂、本地生活 POI 与图片理解等多模态场景。开发者在控制台完成应用配置与发布后，即可通过 DashScope HTTP 接口以 `agent_id` + `agent_version` 调用。本页汇总其功能配置、API 参数、调用流程与已知限制。

## 功能与可配置能力

应用配置分为四组，详见 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)：

| 配置组 | 主要项 | 说明 |
| --- | --- | --- |
| 基础信息 | 应用简介（必填，≤200 字符）、开场白（≤500 字符） | 开场白为首次对话的系统首条消息 |
| 检索配置 | 场景增强（本地生活）、智能改写、垂域工具、信息时效性范围、指定检索范围、单轮检索条数、网页深度阅读 | 指定检索范围最多添加 100 个域名，优先命中后再全域兜底；深度阅读与更多检索条数会增加耗时 |
| 策略配置 | 自动判定、边想边搜、极速模式、自定义干预触发、强制检索 | 极速模式以最小 RT 为目标，适合高并发、对召回精度容忍度高的场景 |
| 生成配置 | system prompt（≤1 万字符）、百度词条下划线、图文并茂、相关视频、追问（1–3 个）、引用角标及角标样式 | 追问会参考历史对话与 system prompt |

多模态与位置能力：

- 图片输入：控制台测试单次最多 10 张，单张 ≤4MB，支持 JPG/JPEG、PNG、WebP、BMP、JPE。
- 位置信息：支持自动定位或手动录入；开启「本地生活 + 图文并茂」可输出带实景图的 POI 卡片（距离、地址、营业状态、评分、标签）。

## 接入准备

1. 在百炼控制台应用广场打开千问联网检索 Agent 卡片，首次使用点击**前往开通**。
2. 在**我的应用**中新增应用，完成配置与测试后**发布**，获取 `agent_id` 与 `agent_version`。
3. 获取 API Key 用于鉴权（`Authorization: Bearer <API_KEY>`）。
4. 服务接入点（见 [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)）：

| 地域 | 地域 ID | 公网接入地址 | VPC |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `https://dashscope.aliyuncs.com/api/v2/apps/` | 无 |

> **注意**：[API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) 仍描述为「邀测期间，仅百炼**默认业务空间**所属的 API Key 有调用权限」，而产品简介已给出正式收费时间（2026 年 7 月 3 日起）。两处状态描述不一致，接入前请确认当前业务空间的 API Key 是否具备调用权限。

## 生成对话 API

```http
POST /web-search-agent/chat/completions HTTP/1.1
```

完整路径为 `https://dashscope.aliyuncs.com/api/v2/apps/web-search-agent/chat/completions`。

### 关键请求参数

请求中显式传入的动态参数会**直接覆盖**控制台应用配置的对应状态值。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `stream` | bool | 是 | 必须为 `true`，当前版本仅支持流式；传 `false` 或不传会失败 |
| `input.messages[]` | array | 是 | `role` 取 `user`/`assistant`，`content` 为消息内容 |
| `input.request_id` | str | 否 | 业务自定义请求 ID |
| `parameters.agent_options.agent_id` | string | 是 | 应用 ID |
| `parameters.agent_options.agent_version` | string | 是 | 应用版本 |
| `parameters.agent_options.agent_policy` | string | 否 | `standard`（默认，推荐）/ `agentic`（强制边想边搜）/ `turbo`（极速） |
| `parameters.agent_options.forced_search` | bool | 否 | 强制搜索；开启时 `agent_policy` 默认回落到 `standard` |
| `parameters.agent_options.system_prompt` | string | 否 | 系统提示词 |
| `parameters.agent_options.session_knowledge` | string | 否 | session 会话级别知识 |
| `parameters.agent_options.enable_citation` | bool | 否 | 输出引用信息 |
| `parameters.agent_options.enable_text_image_mixed` | bool | 否 | 图文并茂生成 |
| `parameters.agent_options.enable_lemma` | bool | 否 | 输出百科词条 |
| `parameters.agent_options.related_video` | bool | 否 | 输出相关视频 |
| `parameters.agent_options.enable_rec_question` | bool | 否 | 输出推荐追问 |
| `parameters.agent_options.show_step_info` | bool | 否 | 展示工具调用状态，默认 `false` |
| `parameters.agent_options.location` | object | 否 | `address`/`province`/`city`/`district`/`longitude`/`latitude`，经纬度为字符串、小数点后 6 位 |

最小请求体示例：

```json
{
  "stream": true,
  "input": {
    "messages": [{ "role": "user", "content": "杭州今天天气怎么样" }]
  },
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxx",
      "agent_version": "1",
      "agent_policy": "standard",
      "enable_citation": true,
      "show_step_info": true
    }
  }
}
```

> **注意**：控制台的「自定义干预搜索触发策略」「指定检索范围」「信息时效性范围」「单轮检索条数」「网页深度阅读」「智能改写」「垂域工具」在 [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) 的参数表中没有对应字段，只能在应用配置中设置，无法通过请求动态覆盖。

### 返回结构与流式事件

顶层为 `request_id` / `code`（成功 200）/ `message` / `output`；`output.choices[].message` 含 `role`（`user`/`assistant`/`tool`）、`content`、`reasoning_content`、`tool_calls`、`additional_kwargs.extra_json`（工具结构化返回）、`extra`（步骤状态）、`response_metadata`；`output.usage` 给出 input/output/total tokens。`finish_reason` 仅在尾包为 `stop`。

执行阶段（`extra.group`）为 `planning` 与 `generating`；`extra.step` 取值 `planning`、`generating`、`tool_calling`、`tool_calling_{工具名}`。事件序列：

- plan：`plan_start` → … → `plan_end`
- generation：`generation_start` → … → `generation_end`
- tool call：`tool_call_start` → `tool_calling`（抛出完整调用参数）→ `tool_return`（携带结构化返回）

解析建议：`step_change` 可能缺失，空包时 `step`/`step_change`/`group` 均可能不存在，**优先依赖持久化的 `step` 字段**做状态机。

工具名映射：

| step | 工具 |
| --- | --- |
| `tool_calling_search` | 联网搜索 |
| `tool_calling_visit` | 网页阅读 |
| `tool_calling_video_search` | 视频搜索 |
| `tool_calling_lemma_search` | 百度词条 |
| `tool_calling_query_suggesting` | 追问 |
| `tool_calling_image_search` / `tool_calling_image_to_image_search` | 文搜图 / 图搜图（多模态） |
| `tool_calling_poi_search` / `tool_calling_around_search` | 关键字搜索 / 周边搜索（本地生活） |

> **注意**：生成对话文档的「工具调用状态信息」表把完成态写作 `tool_calling_return`，而同页示例与事件表使用 `tool_return`。实现时建议以 `tool_return` 为准，并对两种取值做兼容。

### 图文并茂消息协议

开启 `enable_text_image_mixed` 后，正文中以标准 HTML `<img>` 标签穿插图片，属性含 `src`（图片地址）、`data-type=image`、`data-url`（来源网址）、`data-title`、`width`/`height`。同包的 `additional_kwargs` 中：

- `data_type = image` 标识图片消息；
- `data_json` 为当前内容相关的**全部图片集合**（正文只展示一张），每项含 `idx`、`query`、`url`（来源网址）、`title`、`published`、`image_info.{url,width,height}`，可用于实现多图轮播与放大预览。

## 多模态文件操作

为提升带图问答的流畅度，可先把图片上传到 OSS，再在问答中引用图片 URL。流程见 [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)，四个接口均需 `input.session_id`（业务自定义）与 `parameters.agent_options.agent_id`：

| 步骤 | 接口 | 要点 |
| --- | --- | --- |
| 1. 申请上传地址 | `POST /web-search-agent/file/upload/apply` | 传 `input.files[]`（`file_name`、`file_size` 字节、`content_type`）；返回 `upload_tasks[]` 的 `file_id`、`upload_url`、`expire_at`（默认 1 小时） |
| 2. 执行上传 | `PUT ${upload_url}` | `curl -X PUT -T ./test.jpg -H "Content-Type: image/jpeg" <upload_url>` |
| 3. 上传回调 | `POST /web-search-agent/file/upload/callback` | 传 `input.file_id`，`output.result.status = SUCCESS` 表示成功 |
| 4. 查询信息 | `POST /web-search-agent/file/info/get` | 传 `input.file_ids[]`，返回 `preview_url`（预签名，含 `expire_at`）、`status`（如 `done`） |
| 5. 删除文件 | `POST /web-search-agent/file/delete` | 传 `input.file_ids[]`，`status = SUCCESS` |

> **注意**：该文档的 Python 示例在 `files` 元素中额外传了 `file_ext` 字段，但请求参数表未列出该字段；以参数表为准，`file_ext` 视为可选/示例冗余。

## 计费

按量后付费，按使用次数计费，**控制台配置页测试与 API 调用均计次**；单次联网检索的最终费用按实际触发的服务分项累加（价格见产品简介）：

| 类型 | 服务 | 千次调用价格 |
| --- | --- | --- |
| 基础 | 联网检索 Agent 调用（纯文本输入输出） | 22 元 |
| 增值 | 检索词条（百度百科 + 链接） | 16 元 |
| 增值 | 检索图片或视频 | 20 元 |
| 增值 | 检索本地生活卡片 | 10 元 |
| 增值 | 图片理解（带图输入） | 4 元 |

正式收费时间：2026 年 7 月 3 日起。开发期请注意关闭不必要的增值开关（图文并茂、相关视频、词条）以控制成本。

## 限制与注意事项

- **仅支持流式**：`stream` 必须为 `true`，非流式请求直接失败。
- **仅北京地域公网接入**，无 VPC 接入地址。
- **应用必须先发布**：`agent_id`/`agent_version` 错误或未发布会返回 `LoadConfig.Error`。
- **动态参数覆盖控制台配置**，多环境共用同一应用时注意请求侧显式传参带来的行为差异。
- **耗时权衡**：网页深度阅读、单轮检索条数增大、边想边搜（`agentic`）都会提升召回但增加 RT；低延迟场景用 `turbo`。
- **图片限制**：控制台单次 ≤10 张、单张 ≤4MB，格式 JPG/JPEG/PNG/WebP/BMP/JPE；OSS 上传地址与预览地址均为预签名 URL，存在过期时间（上传默认 1 小时），不要长期缓存。
- **空包与字段缺失**：流式包中 `step`、`step_change`、`group` 可能不存在，解析需做空值保护。

### 常见错误码

摘自 [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)：

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 字段名或类型不符合规范 |
| 400 | `LoadConfig.Error` | 应用发布状态、`agent_id`、`agent_version` |
| 400 | `ProcessTimeout.Error` | 深度检索内部超时，建议重试 |
| 400 | `InternalInterface.Error` / `Unclassified.Error` | 内部接口/已知未分类错误，携 request ID 反馈 |
| 404 | `NotFound` / `RequestPath.NotFound` | 资源不存在或无权限；接口路径、异常字符 |
| 500 | `InternalError` | 系统内部异常，携 request ID 反馈 |

## 来源文档

- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


