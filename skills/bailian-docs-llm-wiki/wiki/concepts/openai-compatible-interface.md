# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组遵循 OpenAI API 规范的 HTTP 端点，请求体、响应结构与错误码均与 OpenAI SDK 对齐。开发者只需替换 `api_key`、`base_url`、`model` 三个参数，即可把现有 OpenAI 代码或第三方工具指向百炼模型，无需改造业务逻辑。

## 接口族与路径

所有路径相对于 `base_url`（即域名 + `/compatible-mode/v1`）。

| 接口 | 路径 | 主要用途 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | 文本对话、Function Calling、流式输出 |
| Responses | `/responses` | Agent 原生能力：内置联网搜索/代码解释器/网页抽取、字符串输入、`previous_response_id` 续接 |
| Vision | `/chat/completions`（多模态 content） | 图像/视频理解、OCR |
| Embedding | `/embeddings` | 文本向量化 |
| File | `/files` | 上传文档、Batch 输入文件、调优数据集 |
| Batch | `/batches` | 异步批量任务，费用为实时调用 50% |
| Conversations | `/conversations` | 服务端会话存储，配合 Responses 自动注入上下文 |

与之并列的还有 Anthropic 兼容 Messages（`/apps/anthropic/v1/messages`）和 DashScope 原生协议。四者共享同一套模型与 API Key，差异在参数命名、上下文管理方式与功能覆盖：需要最完整参数集或 Qwen-Audio、稀疏向量等独有能力时改用 DashScope；需要服务端托管对话历史与内置工具时选 Responses。

## 接入地址与鉴权

推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```text
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1       # 华北2（北京）
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1   # 新加坡
https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1        # 美国（弗吉尼亚）
https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1   # 日本（东京）
https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1     # 德国（法兰克福）
https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1      # 中国香港
```

- 鉴权统一使用 `Authorization: Bearer <API Key>`，建议通过环境变量 `DASHSCOPE_API_KEY` 注入。
- **API Key 按地域绑定**，跨地域调用返回 401 / `invalid_api_key`，这不代表 Key 失效。
- 各地域接口覆盖不一致：Chat/Vision 覆盖北京、新加坡、弗吉尼亚、东京；Responses 额外提供法兰克福与中国香港；Conversations 目前仅北京与新加坡。
- 旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移。Responses 与 Conversations 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已停止维护，须改用 `/compatible-mode/v1/responses`、`/compatible-mode/v1/conversations`。

## 在不同场景中的使用

### 应用开发与框架集成

OpenAI SDK 直接改 `base_url` 即可；LangChain / LangChain4j 有官方集成，LlamaIndex 可用 `OpenAILike`（`llama-index-llms-openai-like`）以兼容模式接入，设置 `is_chat_model=True`。需要 DashScope 独有能力时改用 `ChatTongyi` / `DashScope` 原生封装。

### 第三方工具与客户端

Qoder、Grok Build、Trae、VS Code、Cline、Claude Code、Codex、Qwen Code、OpenCode、Cherry Studio、Chatbox 等工具均通过 OpenAI 兼容端点接入。多数工具提供内置 provider 向导（Base URL 已预置）与手动配置文件两条路径。**Base URL 只填到 `/compatible-mode/v1` 层级，不要追加 `/chat/completions`**；例外是 VS Code 的 `models[].url` 需填写含 `/chat/completions` 的完整地址。

### 订阅方案的专属端点

三种计费方案的凭证与地址完全隔离，必须配套使用：

| 方案 | API Key 特征 | OpenAI 兼容 Base URL |
| --- | --- | --- |
| Token Plan | `sk-sp-` 开头 | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | Coding Plan 专属 Key | `https://coding.dashscope.aliyuncs.com/v1` |
| 按量计费 | `sk-` 开头 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |

混用会走按量计费通道产生扣费，或返回 401/403。Coding Plan 仅限编程工具交互式使用，禁止 API 直接调用与自动化脚本。Token Plan 的决策模型走独立路径 `/compatible-mode/v1/systemone`；图像生成、视频生成、语音合成/识别、实时语音对话不在兼容协议覆盖范围内，需调用各自原生接口。

### 推理加速与容量方案

Prime 模式、吞吐预留（标准/高速）、DTU 独占部署、批量推理、机密推理、智能路由全部兼容 OpenAI 协议，**接入时仅需替换 `model` 参数**：Prime 填 Prime 模型 ID（如 `glm-5.2-fast-preview`），吞吐预留填购买后生成的专属模型 code。注意 GLM-5.2 的 Prime 模型名不是 `glm-5.2-prime`。

### 专用模型与多模态

意图理解 `tongyi-intent-detect-v3`、OCR 系列（`qwen3.5-ocr`、`qwen-vl-ocr` 等）、GUI 自动化 `gui-plus` 均可走兼容接口，但各有约定：意图理解的工具定义通过 System Message 内联传入而非标准 `tools` 参数，输出为带 `<tags>` / `<tool_call>` / `<content>` 标签的文本，需自行解析。`qwen-deep-research` 仅支持 DashScope。图像生成部分模型支持兼容协议，其余走 DashScope HTTP/SDK。

## 关键参数

**Chat Completions**

- `model`、`messages` 必选，角色为 `system` / `user` / `assistant`。
- 多模态输入时 `content` 为数组，`type` 取 `text`、`image_url`、`input_audio`、`video`（图片列表）、`video_url`（视频文件）。
- `image_url.detail`：`high`（默认，像素上限 16777216）、`low` / `auto`（上限 2621440），自 Qwen4 起 Max/Plus/Flash 支持；显式传 `max_pixels` 时优先于 `detail`。
- `fps`：视频抽帧频率，[0.1, 10]，默认 2.0，同时用于告知模型帧间时间间隔。视频以公网 URL 图片列表传入支持 4–8000 张，Base64 列表最多 250 张。
- `stream`：流式输出；思考型模型通过 `delta.reasoning_content` 与 `delta.content` 分别推送。

**Responses**

- `input` 可为字符串或消息数组，角色支持 `user` / `assistant` / `system` / `developer`；内容项类型为 `input_text`、`input_image`、`input_file`（PDF，最大 100 MB）。
- `previous_response_id` 续接上一轮，或由 Conversations 自动注入上下文。

**思考模式**：各工具开启方式不同，常见字段为 `enable_thinking`、`thinking.budgetTokens`、`reasoning_effort`（`qwen4-max` 默认 `high`），预算不得超过模型的思维链上限。

## 模型覆盖与排查

Chat 支持 Qwen 商业版与开源版、Qwen-VL/Coder/Omni/Math 及 DeepSeek、Kimi、GLM、MiniMax；Responses 以 qwen4-max、qwen3.8/3.7/3.6/3.5 系列为主，列表外的直供模型仅有基础兼容能力，内置工具等 Agent 能力受限。三方直供模型仅在华北2（北京）可用，需先在控制台开通并确认授权。模型 ID 区分大小写、不带前后缀，具体以控制台模型市场为准。

遇到 401 / 403 / 404 / 连接失败时依次核对：endpoint 地域 → Key 所属地域与方案 → `base

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [image generation](../api/image-generation.md)
- [more models](../api/more-models.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [frameworks](../api/frameworks.md)



