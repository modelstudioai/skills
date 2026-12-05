# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组遵循 OpenAI API 规范的 HTTP 端点，统一挂载在 `/compatible-mode/v1` 路径下。开发者只需替换 `api_key`、`base_url`、`model` 三个参数，即可将现有 OpenAI SDK 代码或第三方工具迁移到百炼，调用千问及 DeepSeek、Kimi、GLM、MiniMax 等模型。

## 接口清单

| 接口 | 路径（相对 base_url） | 主要用途 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | 文本对话、Function Calling、流式输出；多模态 content 即 Vision 能力 |
| Responses | `/responses` | Agent 原生能力：内置联网搜索/代码解释器/网页抽取、字符串输入、`previous_response_id` 续接 |
| File | `/files` | 上传文档、Batch 输入文件、调优数据集 |
| Batch | `/batches` | 异步批量任务，费用为实时调用的 50% |
| Embedding | `/embeddings` | 文本向量化 |
| Conversations | `/conversations` | 服务端会话存储，配合 Responses 自动注入上下文 |

此外还有两个特例：Batch Chat 走独立域名 `batch.dashscope.aliyuncs.com` + `/chat/completions`（单请求同步批量推理，限时 5 折）；Token Plan 的决策模型走 `/compatible-mode/v1/systemone`。

**协议选型**：Chat Completions 迁移成本最低，适合存量 OpenAI 应用与第三方工具；Responses 适合需要内置工具与服务端托管对话历史的场景；若需最完整参数集或 Qwen-Audio、稀疏向量等独有能力，改用 DashScope 原生协议；Anthropic SDK 应用则走 Anthropic 兼容 Messages（`/apps/anthropic`）。四者共享同一套模型与 API Key。

## 接入地址与鉴权

### base_url

推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```text
华北2（北京）：  https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：        https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
美国（弗吉尼亚）：https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1
日本（东京）：    https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1
德国（法兰克福）：https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1   # Responses
中国香港：       https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1     # Responses
```

各地域覆盖不一致：Chat/Vision 覆盖北京、新加坡、弗吉尼亚、东京；Responses 额外提供法兰克福与中国香港；Conversations 目前仅北京与新加坡。三方直供模型（硅基流动、月之暗面、快手万擎、稀宇科技等）仅在华北2（北京）可用，且需先在控制台开通服务并确认授权。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至专属域名。Responses 与 Conversations 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已停止维护（Conversations 标注为「即将停止维护」），须改用 `/compatible-mode/v1/responses`、`/compatible-mode/v1/conversations`。

### 鉴权

- 请求头 `Authorization: Bearer <API Key>`。
- API Key **按地域绑定**，跨地域调用返回 HTTP 401 / `invalid_api_key` / `Incorrect API key provided`，这不代表 Key 失效或权限不足。
- 推荐通过环境变量 `DASHSCOPE_API_KEY` 注入，避免硬编码泄露。

### 最小示例

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你是谁？"}],
)
```

## 关键参数

### Chat Completions

- `model`（必选）、`messages`（必选），角色为 `system` / `user` / `assistant`。
- 多模态输入时 `content` 为数组，`type` 取 `text`、`image_url`、`input_audio`、`video`（图片列表）、`video_url`（视频文件）。
- `image_url.detail`：`high`（默认，像素上限 16777216）、`low` / `auto`（上限 2621440），自 Qwen4 起 Max/Plus/Flash 支持；显式传入 `max_pixels` 时优先于 `detail`。
- `fps`：视频抽帧频率，范围 [0.1, 10]，默认 2.0，同时用于告知模型帧间时间间隔。
- 视频以公网 URL 图片列表传入支持 4–8000 张，Base64 列表最多 250 张。
- `stream: true` 开启流式；思考型模型的思维链通过 `delta.reasoning_content` 推送，正文通过 `delta.content` 推送。

### Responses

- `input`：可为字符串或消息数组，角色支持 `user` / `assistant` / `system` / `developer`；内容项类型为 `input_text`、`input_image`、`input_file`（PDF，最大 100 MB）。
- `previous_response_id`：续接上一轮响应，由服务端托管上下文；也可配合 Conversations 自动注入历史。

### 支持的模型

- **Chat / Vision**：Qwen 商业版与开源版、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math、QVQ、Qwen-OCR，以及 DeepSeek、Kimi、GLM、MiniMax。
- **Responses**：以 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 系列为主，另含 `deepseek-v4*`、`glm-5.x`、`kimi-k3*`。**列表外的百炼直供模型仅有基础兼容能力，内置工具等 Agent 能力受限**。
- **Embedding**：`qwen3.7-text-embedding(-flash)`、`text-embedding-v1~v4`。
- 专用模型如意图理解 `tongyi-intent-detect-v3`、OCR `qwen3.5-ocr`、GUI 自动化 `gui-plus` 同样可走本接口，但 System Message 约定与输出结构各有差异（例如 `tongyi-intent-detect-v3` 的工具定义通过 System Message 内联传入，而非标准 `tools` 参数，输出需自行解析标签）。`qwen-deep-research` 仅支持 DashScope。

具体模型名、地域可用性与计费以控制台模型市场为准。

## 典型使用场景

### 1. 迁移存量 OpenAI 应用

只改 `api_key`、`base_url`、`model` 三项。若原代码依赖 DashScope 独有能力（Qwen-Audio、稀疏向量等），需改用原生协议或框架侧的 `ChatTongyi` / `DashScope` 封装。

### 2. 第三方 AI 工具与客户端

Claude Code、Codex、Qwen Code、OpenCode、Cline、Cherry Studio、Chatbox、Qoder、Grok Build、Trae、VS Code 等工具均通过本协议接入。配置要点：

- Base URL **只填到 `/compatible-mode/v1` 层级，不要追加 `/chat/completions`**。例外：VS Code 的 `models[].url` 要求填写含 `/chat/completions` 的完整地址。
- 模型 ID 区分大小写、不带前后缀，且必须在所选方案的支持列表内。
- 部分工具（OpenCode / Kilo CLI 使用 `@ai-sdk/anthropic` 时）走 Anthropic 路径，baseURL 结尾为 `/apps/anthropic/v1`。

### 3. 订阅方案的专属端点

三种计费方案的凭证与地址完全隔离，必须配套使用：

| 方案 | API Key 特征 | OpenAI 兼容 Base URL |
| --- | --- | --- |
| 按量计费 | `sk-` 开头 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `sk-sp-`

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [get started with models](../guides/get-started-with-models.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [image generation](../api/image-generation.md)
- [more models](../api/more-models.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [frameworks](../api/frameworks.md)


