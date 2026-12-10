# agent development web search agent

千问联网检索 Agent 是百炼应用广场提供的官方 Agent 应用，可实时检索全网多源信息、筛选权威来源并生成带引用角标的答案，支持多轮追问、图文并茂、百科词条、相关视频与本地生活 POI 检索。开发者在控制台完成应用配置并发布后，通过 DashScope HTTP 接口（`agent_id` + `agent_version`）以流式方式调用；图片理解等多模态能力需先通过文件接口把图片上传到 OSS。

## 能力概览

- **联网检索与生成**：智能改写 query、垂域工具锁定检索源、网页深度阅读、指定站点优先检索。
- **检索策略**：自动判定是否联网、边想边搜（多轮自主决策）、极速模式、自定义触发范围、强制检索。
- **输出增强**：引用角标（可配置样式）、百度百科词条下划线、图文并茂、相关视频、1–3 个推荐追问。
- **多模态**：图片输入理解与检索（文搜图、图搜图）。
- **本地生活**：基于位置信息的周边酒店/餐饮/公共设施检索，配合图文并茂可输出带图 POI 卡片。

详见 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)。

## 接入准备

1. 控制台「应用广场」→ 千问联网检索 Agent → **前往开通**。
2. 「我的应用」新增应用，配置基础信息、检索配置、策略配置、生成配置。
3. 在配置页测试通过后点击**发布**，取得 `agent_id` 与 `agent_version`。
4. 获取 API Key，请求头使用 `Authorization: Bearer <DASHSCOPE_API_KEY>`。

**服务接入点**（见 [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)）：

| 地域 | 地域 ID | 公网地址 | VPC |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `https://dashscope.aliyuncs.com/api/v2/apps/` | 无 |

> **注意**：[API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) 仍写明「邀测期间，仅百炼**默认业务空间**所属的 API Key 有调用权限」，而产品简介已给出正式收费时间。两处描述处于不同阶段，若使用非默认业务空间的 API Key 报 `NotFound`/权限错误，请先切换默认业务空间 Key 验证。

## 关键参数

### 请求体结构（生成对话）

`POST /web-search-agent/chat/completions`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `stream` | bool | 是 | **必须为 `true`**，当前版本仅支持流式；`false` 或缺省会导致请求失败 |
| `input.messages` | array | 是 | 对话消息，`role` 取 `user`/`assistant`，`content` 为消息内容 |
| `input.request_id` | str | 否 | 业务自定义请求 ID，会在 `output.request_id` 回传 |
| `parameters.agent_options.agent_id` | str | 是 | 应用 ID |
| `parameters.agent_options.agent_version` | str | 是 | 应用版本 |

### `agent_options` 可选参数与控制台配置对应关系

| API 参数 | 类型 | 对应控制台配置 / 作用 |
| --- | --- | --- |
| `agent_policy` | str | 策略配置：`standard`（默认，推荐）/ `agentic`（强制边想边搜）/ `turbo`（极速模式） |
| `forced_search` | bool | 强制检索；开启时 `agent_policy` 默认按 `standard` 处理 |
| `system_prompt` | str | 生成配置 system [prompt](prompt.md)（控制台限制 1 万字符） |
| `session_knowledge` | str | session 会话级别知识 |
| `enable_citation` | bool | 引用角标 |
| `enable_lemma` | bool | 百度百科词条 |
| `enable_text_image_mixed` | bool | 图文并茂 |
| `related_video` | bool | 相关视频 |
| `enable_rec_question` | bool | 推荐追问 |
| `show_step_info` | bool | 是否透出工具调用状态信息，默认 `false` |
| `location` | object | 位置信息：`address`/`province`/`city`/`district`/`longitude`/`latitude`（经纬度为字符串，保留 6 位小数） |

> **注意**：请求中传入的动态参数会**直接覆盖**应用配置中的状态值。仅在请求里传部分开关时，其余开关以控制台配置为准，建议把需要确定的行为全部显式传参，避免发布版本变更导致线上行为漂移。完整字段见 [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md)。

### 控制台侧检索配置（无对应 API 动态参数）

- **场景增强**：本地生活等场景可叠加勾选；与「图文并茂」同时开启可展示带图 POI 卡片。
- **智能改写**：标准化重构 query，建议开启。
- **垂域工具**：按上下文自动锁定最佳检索源。
- **信息时效性范围限制**：自定义时间区间定向检索。
- **指定检索范围**：最多添加 100 个网站域名（如 `tieba.baidu.com`），优先命中该范围，无结果时回退全网。
- **单轮检索条数** / **网页深度阅读**：提升召回与效果，但增加耗时。

## 使用方式

### 1. 文本问答（流式）

```bash
curl -N -X POST \
  "https://dashscope.aliyuncs.com/api/v2/apps/web-search-agent/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "stream": true,
    "input": {
      "messages": [{"role": "user", "content": "杭州今天天气怎么样"}]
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
  }'
```

### 2. 解析流式返回

顶层为 `request_id` / `code`（成功 200）/ `message` / `output`；正文在 `output.choices[].message`，尾包 `finish_reason=stop`；`output.usage` 给出 `input_tokens`/`output_tokens`/`total_tokens`。

进度信息位于 `message.extra`：

- `group`：`planning`（规划）/ `generating`（生成）。
- `step`：`planning`、`generating`、`tool_calling`、`tool_calling_{工具名}`。
- `step_change`：`plan_start`/`plan_end`、`generation_start`/`generation_end`、`tool_call_start`/`tool_calling`/`tool_return`。
- `step_info`：可读的工具调用状态文案（需 `show_step_info=true`）。

**建议以 `step` 作为持久化状态判断依据**，`step_change` 与空包中的字段可能缺失。

工具名映射（`step` 后缀）：

| 后缀 | 工具 | 类别 |
| --- | --- | --- |
| `search` / `visit` | 联网搜索 / 网页阅读 | 文本 |
| `video_search` / `lemma_search` / `query_suggesting` | 视频搜索 / 百度词条 / 追问 | 文本 |
| `image_search` / `image_to_image_search` | 文搜图 / 图搜图 | 多模态 |
| `poi_search` / `around_search` | 关键字搜索 / 周边搜索 | 本地生活 |

> **注意**：原文「工具调用状态信息」表中把完成状态写作 `tool_calling_return`，而事件枚举表与示例 JSON 使用 `tool_return`。以 `tool_return` 为准实现状态机，并对未知取值做兜底。

### 3. 图文并茂消息解析

开启 `enable_text_image_mixed` 后，正文中会插入标准 HTML `<img>` 标签，属性含 `data-type=image`、`src`（图片地址）、`data-url`（来源网页）、`data-title`、`width`/`height`。同时 `message.additional_kwargs` 携带：

- `data_type=image`；
- `data_json`：当前内容相关的**全部**图片集合（正文只展示一张），元素含 `idx`、`query`、`url`、`title`、`published`、`image_info.{url,width,height}`，可用于实现多图轮播与放大预览。

工具返回的结构化数据在 `message.additional_kwargs.extra_json`。

### 4. 多模态图片上传流程

图片需先上传到 OSS，再在问答中引用已上传的图片 URL，流程见 [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)：

1. `POST /web-search-agent/file/upload/apply`：传 `input.session_id` 与 `input.files[]`（`file_name`、`file_size` 字节、`content_type`），返回 `upload_tasks[]`（`file_id`、`upload_url`、`expire_at`，**预签名地址默认 1 小时过期**）。
2. `PUT` 上传：`curl -X PUT -T ./test.jpg -H "Content-Type: image/jpeg" <upload_url>`。
3. `POST /web-search-agent/file/upload/callback`：传 `session_id` + `file_id`，`output.result.status=SUCCESS` 表示成功。
4. `POST /web-search-agent/file/info/get`：传 `file_ids`，获取 `preview_url`（预签名，含 `expire_at`）与 `status`（如 `done`）。
5. `POST /web-search-agent/file/delete`：传 `file_ids` 清理文件，`status=SUCCESS`。

所有文件接口同样需要 `parameters.agent_options.agent_id`，且 `session_id` 由业务自定义、需在同一批文件操作中保持一致。

## 计费

按量后付费，**开通后按使用次数计费，控制台配置页测试与 API 调用均计次**。单次联网检索费用按实际触发的服务叠加：

| 类型 | 服务 | 价格 |
| --- | --- | --- |
| 基础 | 联网检索 Agent 调用（纯文本输入输出） | 22 元/千次 |
| 增值 | 检索词条（百度百科） | 16 元/千次 |
| 增值 | 检索图片或视频 | 20 元/千次 |
| 增值 | 检索本地生活卡片 | 10 元/千次 |
| 增值 | 图片理解（图片输入） | 4 元/千次 |

> **注意**：产品简介标注「2026 年 7 月 3 日起正式收费」，与 API 文档中的「邀测期间」表述并存；上线前请以控制台计费页与最新公告确认当前是否已计费。成本敏感的调用建议关闭 `enable_lemma`、`related_video`、`enable_text_image_mixed` 等增值开关，并注意调试阶段的测试同样计次。

## 限制与注意事项

- **仅流式**：`stream` 必须为 `true`，不支持非流式返回。
- **地域**：目前仅 `cn-beijing` 公网接入，无 VPC 接入地址。
- **应用必须先发布**：未发布或 `agent_id`/`agent_version` 不匹配会返回 `LoadConfig.Error`。
- **图片上传限制（控制台测试）**：单次最多 10 张，单张 ≤ 4MB，支持 JPG/JPEG、PNG、WebP、BMP、JPE。
- **文本长度**：应用简介 ≤ 200 字符，开场白 ≤ 500 字符，system [prompt](prompt.md) ≤ 1 万字符；指定检索域名 ≤ 100 个。
- **延迟权衡**：`turbo` 极速模式牺牲召回精度换取低 RT；网页深度阅读、增大单轮检索条数、`agentic` 多轮检索都会显著增加耗时。深度检索可能触发 `ProcessTimeout.Error`，需实现重试。
- **预签名 URL 有时效**：上传地址默认 1 小时过期，`preview_url` 也带 `expire_at`，不要长期缓存。
- **协议字段可能缺失**：空包中 `step`/`step_change`/`group` 可能不存在；`content` 类型为 `str | array[object]`，解析时需兼容。

> **注意**：产品简介把「仅支持文字形式的输入和输出」列为基础服务能力，图片输入属于「图片理解」增值服务；同时 [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) 下的生成对话文档中 `input.messages[].content` 仅标注为 `str`，未给出多模态消息体的完整字段示例。接入图片问答前建议先以控制台测试确认返回结构，或联系技术支持获取多模态消息协议。

## 常见错误码

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 参数字段名或类型不符合规范 |
| 400 | `LoadConfig.Error` | 应用未发布、`agent_id`/`agent_version` 错误 |
| 400 | `ProcessTimeout.Error` | 深度检索内部超时，建议重试 |
| 400 | `InternalInterface.Error` / `Unclassified.Error` | 服务内部错误，携请求 ID 报障 |
| 404 | `NotFound` | 资源不存在或无权限（含业务空间限制） |
| 404 | `RequestPath.NotFound` | 接口路径错误或含异常字符 |
| 500 | `InternalError` | 系统未知异常，携请求 ID 报障 |

完整列表见 [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)，入口目录见 [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md)。

## 来源文档

- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


