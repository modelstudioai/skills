# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一套与 OpenAI API 请求/响应格式对齐的接入协议，路径统一以 `/compatible-mode/v1` 为前缀。开发者只需修改 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 应用或 LangChain 等框架迁移到百炼平台，调用 Qwen 系列及第三方模型。

## 接口家族

| 接口 | 路径后缀 | 用途 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | 通用文本/多模态对话，支持 function call / tool_calls |
| Responses | `/responses` | 内置工具（联网搜索、代码解释器、文搜图）、服务端上下文管理 |
| Embedding | `/embeddings` | text-embedding-v1~v4、qwen3.7-text-embedding(-flash) |
| Files | `/files` | Qwen-Long、Qwen-Doc-Turbo、Batch、Fine-tune 的文件管理 |
| Batch File | `/files` + `/batches` | 离线批量推理 |
| Conversations | `/conversations` | 配合 Responses API 维护会话 |
| Agents / Sessions / Environments / Vaults | 见 Agents API | 智能体、会话、运行环境、密钥库的资源管理 |
| 决策模型 | `/systemone` | 结构化判定（分类/是非/评分），不生成文本 |

Vision 能力复用 `/chat/completions`，通过多模态消息传入图片；意图理解（tongyi-intent-detect-v3）、Qwen-OCR、GUI-Plus、Qwen-MT 文本翻译等专用模型同样走该端点。

## 接入地址与鉴权

按量计费的标准 base_url：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
```

`{WorkspaceId}` 在控制台「业务空间详情」查看。可用地域：`cn-beijing`、`ap-southeast-1`、`us-east-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`。各地域覆盖不一致，三方直供模型（DeepSeek、Kimi、GLM、MiniMax）仅在华北2（北京）可用且需先在控制台开通。

不同计费方案的 Base URL 互不通用：

| 方案 | OpenAI 兼容 Base URL |
| --- | --- |
| 按量计费 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` |
| Batch Chat | `https://batch.dashscope.aliyuncs.com/compatible-mode/v1` |

鉴权统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`。**API Key 按地域和计费方案绑定**，跨地域调用返回 HTTP 401（`invalid_api_key`），这是地域不匹配而非 Key 失效。

> 旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用但建议迁移；Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须改用 `/compatible-mode/v1/responses`。

## 最小示例

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    stream=True,
    stream_options={"include_usage": True},
)
for chunk in completion:
    print(chunk.model_dump_json())
```

## 关键参数

### Chat Completions

- `model`、`messages` 必选。
- `messages[].content` 为 string（纯文本）或 array（多模态）。array 元素 `type`：`text`、`image_url`、`input_audio`、`video`（图片列表形式）、`video_url`（视频文件）。
- 图像 `detail`：`high`（默认，上限 16777216 像素）/ `low` / `auto`（等同 low，上限 2621440 像素）；显式传 `max_pixels` 时以其为准。自 Qwen4 起 Max/Plus/Flash 支持 `detail`。
- 流式输出用 `stream=True`，配合 `stream_options.include_usage` 获取用量。
- 工具定义方式与 OpenAI 一致。

### Responses

相比 Chat Completions 的增益：

- 内置工具，无需自行实现搜索/代码执行。
- `input` 可直接传字符串，也可为消息数组。
- `previous_response_id` 串联多轮，无需手动拼消息历史；响应 ID 有效期 **7 天**。
- 请求头 `x-dashscope-session-cache: enable` 开启服务端上下文缓存。
- `background=true` 转为异步任务，先提交后轮询，适合报告生成、多步工具调用。

### 应用调用中的 Responses

Flow Agent 的应用调用也提供 OpenAI 兼容的 Responses 模式，端点为 `POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`，仅华北2（北京）可用。注意此处沿用 `dashscope.aliyuncs.com` 域名，与模型调用的业务空间专属域名不同，以各接口文档为准。

## 客户端与开发工具接入

Cherry Studio、Chatbox、WorkBuddy、Grok Build（原 Cursor）、Cline、Trae 等工具均通过「自定义 OpenAI 供应商」方式接入：填 Base URL + API Key + 模型 ID 即可。Token Plan 支持 `auto` 模型标识由平台自动路由。

限制：WorkBuddy 自定义模型仅支持 Chat Completions，不支持 Responses；千问Go 仅支持 Token Plan。

## 兼容性边界

- **Qwen-Audio 不支持 OpenAI 兼容协议**，只能走 [DashScope 原生协议](dashscope-native-protocol.md)；多模态 Embedding（如 qwen3-vl-embedding）同样不兼容。
- 图像生成、视频生成、语音合成/识别、实时语音对话不在兼容协议覆盖范围内，需调用各自原生接口。
- Responses API 中，非阿里云百炼直供的文本模型仅有基础兼容能力，内置工具等 Agent 能力受限。
- 部分模型的响应结构偏离标准 OpenAI 格式：意图理解模型返回 `<tags>` / `<tool_call>` / `<content>` 标签文本，需正则提取后再 `json.loads`，**不要**按标准 `tool_calls` 字段解析。
- QwQ 不建议设置 System Message；QVQ 设置 System Message 不生效。
- Batch Chat 保持同步调用方式，请求排队后一次性返回，默认超时 3600 秒，费用为实时调用的 50%。

集成时以百炼文档为准，遇到参数差异优先查阅对应模型的 API 参考页。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [flow agent api](../api/flow-agent-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [image generation](../api/image-generation.md)
- [decision model](../api/decision-model.md)
- [more models](../api/more-models.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)


