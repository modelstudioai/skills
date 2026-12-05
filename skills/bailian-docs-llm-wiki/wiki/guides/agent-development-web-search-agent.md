# agent development web search agent

千问联网检索 Agent 是百炼平台提供的官方应用，可实时检索全网信息并自动生成带引用来源的回答。它支持文本问答、图文并茂输出、多模态图片理解、本地生活 POI 检索等能力，通过 DashScope HTTP API 以流式方式对外提供服务。开发者可在控制台完成应用配置后，通过 API 集成到自己的业务系统中。

## 核心能力与功能

根据 [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md)，该 Agent 提供以下主要能力：

- **联网检索**：实时搜索全网多维多源信息，自动筛选权威来源并提炼要点
- **引用追溯**：在生成内容中自动添加数字角标，标注信息来源
- **图文并茂**：在回答中穿插上下文关联图片
- **百科词条**：自动解析语义结构并优选百度百科代表性词条
- **相关视频**：附加与上下文相关的视频素材
- **追问推荐**：生成 1-3 个相关问题提示，支持多轮对话
- **本地生活**：基于位置的周边酒店、餐饮及公共设施精准检索（POI 卡片）
- **多模态图片理解**：支持输入图片进行理解及检索（图搜图、文搜图）

### 内置工具列表

| 工具 step 标识 | 工具名称 | 类别 |
|---|---|---|
| `tool_calling_search` | 联网搜索 | 文本问答 |
| `tool_calling_visit` | 网页阅读 | 文本问答 |
| `tool_calling_video_search` | 视频搜索 | 文本问答 |
| `tool_calling_lemma_search` | 百度词条 | 文本问答 |
| `tool_calling_query_suggesting` | 追问 | 文本问答 |
| `tool_calling_image_search` | 文搜图 | 多模态 |
| `tool_calling_image_to_image_search` | 图搜图 | 多模态 |
| `tool_calling_poi_search` | 关键字搜索 | 本地生活 |
| `tool_calling_around_search` | 周边搜索 | 本地生活 |

## 关键参数

### 请求参数（生成对话接口）

根据 [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) 文档，核心请求参数如下：

| 参数 | 类型 | 必须 | 说明 |
|---|---|---|---|
| `stream` | bool | 是 | **必须为 true**，当前仅支持流式响应 |
| `input.messages` | array | 是 | 对话消息，role 枚举：`user`、`assistant` |
| `parameters.agent_options.agent_id` | string | 是 | 应用 ID |
| `parameters.agent_options.agent_version` | string | 是 | 应用版本 |
| `parameters.agent_options.agent_policy` | string | 否 | 执行策略：`standard`（默认）、`agentic`（边想边搜）、`turbo`（极速模式） |
| `parameters.agent_options.forced_search` | bool | 否 | 强制搜索，开启时 policy 默认为 standard |
| `parameters.agent_options.system_prompt` | string | 否 | 系统提示词（限 1 万字符） |
| `parameters.agent_options.enable_citation` | bool | 否 | 是否透出引用信息 |
| `parameters.agent_options.enable_text_image_mixed` | bool | 否 | 是否图文并茂 |
| `parameters.agent_options.enable_lemma` | bool | 否 | 是否透出百科词条 |
| `parameters.agent_options.related_video` | bool | 否 | 是否透出相关视频 |
| `parameters.agent_options.enable_rec_question` | bool | 否 | 是否透出追问 |
| `parameters.agent_options.show_step_info` | bool | 否 | 是否展示工具调用状态，默认 false |
| `parameters.agent_options.location` | object | 否 | 位置信息（含 address/province/city/district/longitude/latitude） |

> **注意**：请求中提供的动态参数会直接覆盖控制台应用配置中的对应值。

### 执行策略说明

| 策略 | 适用场景 |
|---|---|
| `standard` | 默认推荐，由模型自行判断是否需要联网 |
| `agentic` | 边想边搜，模型根据 query 难度自动决策检索范围及轮次 |
| `turbo` | 极速模式，最小化响应时间，适合高并发低延迟场景，召回精度有所牺牲 |

### 返回结构要点

- `output.choices[].message.content`：生成内容（str 或 array）
- `output.choices[].message.reasoning_content`：思考内容
- `output.choices[].message.tool_calls`：工具调用信息
- `output.choices[].message.extra`：步骤状态（group / step / step_change）
- `output.usage`：token 用量统计（input_tokens / output_tokens / total_tokens）
- `finish_reason`：仅尾包输出 `stop`

## 使用方式

### 服务接入点

根据 [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md)：

| 地域 | 公网接入地址 |
|---|---|
| 华北2（北京）cn-beijing | `https://dashscope.aliyuncs.com/api/v2/apps/` |

完整请求路径示例：
```
POST https://dashscope.aliyuncs.com/api/v2/apps/web-search-agent/chat/completions
```

### 鉴权

使用百炼平台 API Key，通过 HTTP Header `Authorization: Bearer <API_KEY>` 传递。邀测期间仅**默认业务空间**所属的 API Key 有调用权限。

### 开通与发布流程

1. 在百炼控制台应用广场找到「千问联网检索 Agent」，点击前往开通
2. 进入「我的应用」新增应用，获取 `agent_id`
3. 配置检索策略、生成选项等参数
4. 测试通过后点击发布，获取 `agent_version`
5. 通过 API 正式调用

### 多模态文件上传流程

使用图片理解能力时，需先通过文件接口上传图片到 OSS，再在对话中引用。根据 [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md)，流程如下：

1. **申请上传地址**：`POST /web-search-agent/file/upload/apply` → 获取预签名 URL（有效期 1 小时）
2. **执行上传**：`PUT` 文件到预签名 URL
3. **回调确认**：`POST /web-search-agent/file/upload/callback` → 确认上传成功
4. **查询文件信息**：`POST /web-search-agent/file/info/get` → 获取 preview_url
5. **删除文件**（可选）：`POST /web-search-agent/file/delete`

Python 示例（文件上传）：

```python
import os, requests

BASE_URL = "https://dashscope.aliyuncs.com/api/v2/apps/web-search-agent"
headers = {
    'Authorization': f'Bearer {os.getenv("DASHSCOPE_API_KEY")}',
    'Content-Type': 'application/json'
}

# 1. 获取上传 URL
resp = requests.post(f"{BASE_URL}/file/upload/apply", json={
    "input": {"session_id": "my-session", "files": [
        {"file_name": "photo.jpg", "file_size": 1024000, "content_type": "image/jpeg"}
    ]},
    "parameters": {"agent_options": {"agent_id": "aid-xxx"}}
}, headers=headers)
task = resp.json()["output"]["result"]["upload_tasks"][0]

# 2. PUT 上传
requests.put(task["upload_url"], data=open("photo.jpg", "rb"),
             headers={"Content-Type": "image/jpeg"})

# 3. 回调确认
requests.post(f"{BASE_URL}/file/upload/callback", json={
    "input": {"session_id": "my-session", "file_id": task["file_id"]},
    "parameters": {"agent_options": {"agent_id": "aid-xxx"}}
}, headers=headers)
```

## 计费规则

按量后付费，配置页面测试和 API 调用均计次。每次调用的最终费用根据实际使用的服务分别计费：

| 服务类型 | 服务名 | 千次调用价格 |
|---|---|---|
| 基础服务 | 联网检索 Agent 调用（纯文本） | 22 元 |
| 增值服务 | 检索词条（百度百科） | 16 元 |
| 增值服务 | 检索图片或视频 | 20 元 |
| 增值服务 | 检索本地生活卡片 | 10 元 |
| 增值服务 | 图片理解 | 4 元 |

> **注意**：产品简介中标注正式收费时间为 2026 年 7 月 3 日，在此之前可能处于免费邀测阶段，具体以控制台实际状态为准。

## 限制和注意事项

- **仅支持流式响应**：`stream` 必须设为 `true`，否则请求失败
- **图片上传限制**：单次最多 10 张，单张上限 4MB，支持 JPG/JPEG、PNG、WebP、BMP、JPE
- **指定检索范围**：最多配置 100 个网站域名
- **system_prompt**：限制 1 万字符
- **应用简介**：限制 200 字符；开场白限制 500 字符
- **预签名 URL 有效期**：默认 1 小时，过期需重新申请
- **邀测期间权限**：仅默认业务空间的 API Key 可调用
- **无 VPC 接入**：当前仅提供公网接入地址

### 常见错误码

| HTTP 码 | 错误码 | 排查建议 |
|---|---|---|
| 400 | `InvalidParameter` | 检查请求参数字段和类型 |
| 400 | `LoadConfig.Error` | 检查应用发布状态、agent_id、agent_version |
| 400 | `ProcessTimeout.Error` | 内部执行超时，建议重试 |
| 404 | `NotFound` | 检查请求地址和配置参数 |
| 404 | `RequestPath.NotFound` | 检查接口路径是否正确 |
| 500 | `InternalError` | 提供 request_id 联系技术支持 |

## 来源文档

- [官方应用-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent)
- [千问联网检索Agent产品简介](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api)
- [API概览](../../raw/_short/web-search-agent-api-overview-4402c32ee9e36409.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-overview)
- [生成对话](../../raw/_short/web-search-agent-api-chat-adceeb947019e2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat)
- [服务接入点](../../raw/_short/service-access-point-d0d1e9dc9580f93c.md) · [官网](https://help.aliyun.com/zh/model-studio/service-access-point)
- [多模态文件操作](../../raw/_short/web-search-agent-api-chat-multimodal-file-2e8dc72577de1b26.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-api-chat-multimodal-file)
- [错误码-千问联网检索Agent](../../raw/application-user-guide/agent-development/application-gallery/web-search-agent/web-search-agent-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-agent-error-code)


