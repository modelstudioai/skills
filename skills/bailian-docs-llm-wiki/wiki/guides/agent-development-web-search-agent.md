# agent development web search agent

千问联网检索 Agent 是百炼应用广场提供的官方应用，可实时检索全网信息、筛选权威来源并生成带引用角标的答案，支持多轮追问、图文并茂、百科词条、相关视频与本地生活 POI 卡片等增值输出。开发者在控制台完成应用配置并发布后，通过 DashScope HTTP 接口（`agent_id` + `agent_version`）以流式方式调用，也可上传图片进行多模态检索问答。本页汇总能力清单、关键请求参数、调用流程与常见限制。

## 能力与输出形态

基础能力为联网检索 + 生成（纯文本输入输出），在此之上可叠加增值服务：

| 能力 | 说明 | 对应开关（API） |
| --- | --- | --- |
| 联网检索 | 基础搜索、网页深度阅读 | 默认能力 |
| 引用角标 | 在引用段落追加数字角标，可追溯来源 | `enable_citation` |
| 百科词条 | 输出百度百科词条并附链接 | `enable_lemma` |
| 图文并茂 | 正文穿插上下文相关图片 | `enable_text_image_mixed` |
| 相关视频 | 结果底部附加相关视频 | `related_video` |
| 推荐追问 | 生成 1–3 个相关问题 | `enable_rec_question` |
| 本地生活 POI | 酒店/餐饮等结构化卡片，依赖位置信息 | `location` + 控制台「本地生活」 |
| 图片理解 | 输入图片进行理解与检索（图搜图/文搜图） | 多模态文件接口 + 对话 |

控制台侧还可配置智能改写、垂域工具、信息时效性范围、指定检索范围（最多 100 个域名，优先命中后再全域兜底）、单轮检索条数、网页深度阅读、system prompt（≤1 万字符）等，详见 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)。

> **注意**：产品简介的计费表将「联网检索 Agent 调用」描述为"仅支持文字形式的输入和输出"，但同一文档的增值服务与 [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) 均明确支持图片输入与多模态问答。应理解为：基础服务计费项只覆盖文本链路，图片理解单独计费，而非产品不支持多模态。

## 接入与鉴权

- 协议：DashScope HTTP，Base URL `https://dashscope.aliyuncs.com/api/v2/apps/web-search-agent`
- 地域：仅华北2（北京）`cn-beijing`，无 VPC 接入地址，见 [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)
- 鉴权：`Authorization: Bearer ${DASHSCOPE_API_KEY}`

> **注意**：API 概览仍写明"邀测期间，仅百炼**默认业务空间**所属的 API Key 有调用权限"，而产品简介已给出正式收费时间（2026 年 7 月 3 日起）。两处状态描述不一致，接入前请以控制台开通页与最新计费公告为准；若调用返回 404 `NotFound`，优先排查 API Key 所属业务空间。

## 生成对话接口

```http
POST /web-search-agent/chat/completions HTTP/1.1
```

请求体三段结构：`stream` / `input` / `parameters.agent_options`。**请求中显式传入的动态参数会直接覆盖控制台应用配置中的对应状态值。**

### 必填参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `stream` | bool | 必须为 `true`，当前版本仅支持流式；传 `false` 或不传直接失败 |
| `input.messages` | array | 对话消息，`role` 取 `user`/`assistant`，`content` 为字符串 |
| `parameters.agent_options.agent_id` | string | 应用 ID |
| `parameters.agent_options.agent_version` | string | 应用版本（需已发布） |

### 常用可选参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `input.request_id` | str | 业务自定义请求 ID，回传于 `output.request_id` |
| `agent_options.agent_policy` | string | `standard`（默认推荐）/ `agentic`（强制边想边搜）/ `turbo`（极速模式） |
| `agent_options.forced_search` | bool | 强制联网检索；开启时 `agent_policy` 回落为 `standard` |
| `agent_options.system_prompt` | string | 系统提示词 |
| `agent_options.session_knowledge` | string | session 级会话知识 |
| `agent_options.show_step_info` | bool | 是否输出工具调用状态信息，默认 `false` |
| `agent_options.location` | object | `address`/`province`/`city`/`district`/`longitude`/`latitude`（经纬度为字符串，保留 6 位小数） |

其余输出开关见上表。完整字段与返回结构见 [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md)。

### 返回与流式事件

关键返回字段：`output.choices[].message.content`（`str` 或 `array[object]`）、`reasoning_content`（思考）、`tool_calls`、`additional_kwargs.extra_json`（工具结构化结果）、`extra`（步骤状态）、`response_metadata`、`output.usage.{input,output,total}_tokens`；`finish_reason` 仅在尾包为 `stop`。

执行阶段 `extra.group` 为 `planning` / `generating`；`extra.step` 取值 `planning`、`generating`、`tool_calling_{工具名}`。事件序列：

- plan / generation：`xxx_start` → 中间包（`step_change` 为空）→ `xxx_end`
- 工具调用：`tool_call_start` → `tool_calling`（抛出完整调用参数）→ `tool_return`（携带结构化返回）

工具名映射（`step` 后缀）：`search` 联网搜索、`visit` 网页阅读、`video_search` 视频搜索、`lemma_search` 百度词条、`query_suggesting` 追问、`image_search` 文搜图、`image_to_image_search` 图搜图、`poi_search` 关键字搜索、`around_search` 周边搜索。

> **注意**：原文「工具调用状态信息」表中把完成态写作 `tool_calling_return`，而事件枚举表与示例 JSON 均为 `tool_return`。请以 `tool_return` 为准；同时由于模型原因 `step_change` 可能缺失，**状态判断应优先依赖持久化字段 `step`**，空包时 `step`/`step_change`/`group` 都可能不存在。

### 图文并茂消息协议

开启后正文以标准 HTML `<img>` 标签穿插图片，属性含 `data-type=image`、`src`（图片地址）、`data-url`（来源网址）、`data-title`、`width`/`height`。同包 `additional_kwargs` 中：

- `data_type = image`
- `data_json`：当前内容相关的**全部**图片集合（正文只展示一张），每项含 `idx`、`query`、`url`（来源页）、`title`、`published`、`image_info.{url,width,height}`

前端可据此实现多图轮播与放大预览。

## 多模态图片上传流程

图片建议先上传至 OSS，再在对话中引用 URL，可获得更流畅的问答体验。四个接口均以 `input.session_id`（业务自定义）+ `parameters.agent_options.agent_id` 为公共参数，详见 [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)。

| 步骤 | 路径 | 要点 |
| --- | --- | --- |
| 1. 申请上传地址 | `POST /file/upload/apply` | 传 `files[].{file_name,file_size,content_type}`，返回 `upload_tasks[].{file_id,upload_url,expire_at}`，预签名 URL 默认 1 小时过期 |
| 2. 执行上传 | `PUT ${upload_url}` | `curl -X PUT -T ./test.jpg -H "Content-Type: image/jpeg" ${upload_url}`，Content-Type 需与申请时一致 |
| 3. 上传回调 | `POST /file/upload/callback` | 传 `file_id`，`output.result.status = SUCCESS` 表示成功 |
| 4. 查询信息 | `POST /file/info/get` | 传 `file_ids`，返回 `preview_url`（预签名，含 `expire_at`）、`status`（如 `done`） |
| 5. 删除文件 | `POST /file/delete` | 传 `file_ids`，`status = SUCCESS` |

Python 调用骨架（节选自官方示例）：

```python
BASE_URL = "https://dashscope.aliyuncs.com/api/v2/apps/web-search-agent"
headers = {
    "Authorization": f'Bearer {os.getenv("DASHSCOPE_API_KEY", "")}',
    "Content-Type": "application/json",
}
payload = {
    "input": {"session_id": "session-456",
              "files": [{"file_name": "test_1.jpg", "file_size": 1024000,
                         "content_type": "image/jpeg", "file_ext": "jpg"}]},
    "parameters": {"agent_options": {"agent_id": "aid-xxx"}},
}
r = requests.post(f"{BASE_URL}/file/upload/apply", json=payload, headers=headers)
task = r.json()["output"]["result"]["upload_tasks"][0]
```

> **注意**：`file_ext` 出现在官方 Python 示例中，但未列入 apply 接口的请求参数表；`output.result` 在 info/get、delete 接口的参数表中被标为 object，实际字段却按数组（`result[].file_id`）描述。解析响应时建议对 dict/list 两种形态做兼容。

## 使用流程（控制台 → API）

1. 应用广场进入「千问联网检索Agent」卡片，首次点击**前往开通**。
2. **我的应用**中新增应用，获取应用 key / `agent_id`。
3. 配置基础信息（应用简介必填 ≤200 字符，开场白 ≤500 字符）、检索配置、策略配置、生成配置。
4. 在测试框验证效果（可查看来源链接、token 统计与推荐追问）。
5. 点击**发布**，用发布后的 `agent_version` 调用 API。

策略配置与 API 的对应关系：自动判定/自定义干预 → `standard`；边想边搜 → `agentic`；极速模式 → `turbo`；强制检索 → `forced_search=true`。

## 限制与注意事项

- **仅流式**：`stream` 必须为 `true`。
- **地域单一**：只有北京公网接入点，无 VPC 地址。
- **图片上传限制（控制台测试）**：单次最多 10 张，单张 ≤4MB，格式 JPG/JPEG、PNG、WebP、BMP、JPE。
- **指定检索范围**：最多 100 个域名，命中不足时会回落到全网搜索，不能当作硬性白名单。
- **性能取舍**：单轮检索条数越多、开启网页深度阅读或 `agentic` 都会增加耗时；`turbo` 以 RT 最小化为目标，召回精度下降，仅建议用于高并发、低延迟且容忍精度损失的场景。
- **计费**：按量后付费，按使用次数计费，**控制台配置页测试与 API 调用同样计次**。基础服务 22 元/千次；增值服务分别计费：检索词条 16、图片/视频 20、本地生活卡片 10、图片理解 4（元/千次）。一次请求的最终费用按实际触发的服务叠加。
- **配置覆盖**：API 动态参数覆盖控制台配置，线上灰度时注意不要意外关闭引用、图文等已配置能力。

### 常见错误码

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 字段名、类型不符合规范 |
| 400 | `LoadConfig.Error` | 应用未发布，或 `agent_id`/`agent_version` 错误 |
| 404 | `NotFound` | 资源不存在或无权限（含 API Key 业务空间问题） |
| 404 | `RequestPath.NotFound` | 接口路径错误或含异常字符 |
| 400 | `ProcessTimeout.Error` | 深度检索内部超时，建议重试 |
| 400 | `InternalInterface.Error` / `Unclassified.Error` | 服务内部问题，携 request ID 报障 |
| 500 | `InternalError` | 未知异常，携 request ID 报障 |

完整列表见 [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md)，文档入口见 [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md)。

## 来源文档

- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


