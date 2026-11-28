# qwen api reference

阿里云百炼平台提供多种 API 协议兼容的千问（Qwen）模型调用方式，包括 OpenAI 兼容 Chat/Responses、Anthropic 兼容 Messages 以及原生 DashScope 协议。开发者可根据现有技术栈和功能需求选择合适接口，所有协议均支持多模态输入（文本、图像、音频、视频）与结构化输出能力。

## 支持的模型/功能

Qwen 系列模型通过不同协议提供统一的能力层，但**模型支持范围因协议而异**：

- **OpenAI 兼容 Chat 接口**（`/chat/completions`）支持 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*`、`qwen-vl`、`qwen-coder`、`qwen-omni`、`qwen-math` 等主流商业版与开源版模型；但明确指出 [Qwen-Audio不支持OpenAI兼容协议，仅支持DashScope协议](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
- **OpenAI 兼容 Responses 接口**（`/responses`）聚焦 Agent 场景，内置联网搜索、代码解释器、知识库检索等工具链，当前仅支持 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 及部分第三方模型（如 `deepseek-v4.*`、`glm-5.*`、`kimi-k3.*`），[详见其支持的模型列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
- **Anthropic 兼容 Messages 接口**（`/v1/messages`）支持 `qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus`、`qwen3.5-plus`、`qwen3-vl-plus`、`qwen3-coder-flash` 及多个开源与第三方模型，但**不支持 `qwen-omni` 或 `qwen-audio`**。
- **DashScope 原生协议**（`/text-generation/generation` 或 `/multimodal-generation/generation`）覆盖最全，明确包含 [Qwen-Audio、Qwen-VL、Qwen-Coder、数学模型等全量模型](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)，是使用非文本模态（尤其是音频）的唯一途径。

> **注意**：文档 1 与文档 7 对 `qwen-vl` 的支持描述存在隐含矛盾——文档 1 在 Chat 接口中列出 `Qwen-VL` 为支持模型，但未说明是否支持视频文件输入；而文档 7 的 Anthropic Messages 接口明确支持 `qwen3-vl-plus` 并允许 `video` 类型内容块。结合文档 1 中“Qwen-VL仅部分模型可输入视频文件”的说明，实际支持需以具体模型 ID（如 `qwen3-vl-plus`）为准，而非泛称 `Qwen-VL`。

## 关键参数

各协议核心参数设计保持语义一致，但细节有差异：

- **`model`**：必填字符串，值需严格匹配控制台可用模型 ID（如 `qwen3.8-max`），不同协议支持列表不同（见上节）。
- **`messages` / `input` / `content`**：
  - Chat 接口要求标准 OpenAI 消息数组（`role` + `content`），`content` 支持 `string` 或含 `type` 字段的 `array`（`text`/`image_url`/`input_audio`/`video_url` 等）；
  - Responses 接口支持更灵活的 `input`：纯 `string` 或扩展的 `EasyInputMessage` 数组，其中 `input_image`、`input_file`、`input_audio`、`input_video` 各自独立字段，且 `input_file` 仅限 `qwen4-max`、`qwen3.8-flash` 等少数模型；
  - Anthropic 接口采用 `content` 数组，`type` 为 `text`/`image`/`video`，`image` 和 `video` 的 `source` 必须显式声明 `url` 或 `base64` 及 `media_type`。
- **多模态精度控制**：
  - Chat 接口在 `image_url` 内或同级支持 `detail`（`high`/`low`/`auto`）和 `max_pixels`；
  - Anthropic 接口无 `detail`，但 `image`/`video` 的 `source` 中 `data`（Base64）需自行压缩；
  - DashScope 接口在 `image` 同级支持 `detail` 和 `max_pixels`，与 Chat 行为一致。
- **思考强度**：
  - Responses 接口使用 `reasoning.effort`（`none`/`low`/`medium`/`high`）；
  - Anthropic 接口使用 `output_config.effort`（同枚举）或已废弃的 `thinking.budget_tokens`；
  - Chat 接口不直接暴露思考强度参数，依赖模型自身行为。

## 使用方式

### 终端地址与认证
所有协议均使用业务空间专属域名（推荐）：`https://{WorkspaceId}.{region}.maas.aliyuncs.com`，其中 `{WorkspaceId}` 需替换为真实业务空间 ID，`{region}` 如 `cn-beijing`、`ap-southeast-1` 等。旧域名（如 `dashscope.aliyuncs.com`）仍可用但不推荐。  
认证统一使用百炼 API Key，通过 `Authorization: Bearer <API_KEY>` 或 `x-api-key` 请求头传递。

### 协议选择指南
- 若已使用 OpenAI SDK 且仅需基础对话，优先选用 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)；
- 若需构建 Agent（自动调用搜索、代码执行、知识库等工具），必须使用 [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)，其提供 `previous_response_id` 简化多轮上下文管理及 `store=true` 持久化响应；
- 若已集成 Anthropic SDK，可快速迁移至 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)，注意 `temperature` 范围为 `[0, 2)`（非 `[0.0, 1.0]`）；
- 若需调用 `qwen-audio`、精细控制缓存 TTL（Qwen4）、或使用 DashScope 特有功能（如流式分块响应），应选用 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

### 响应管理（Responses 专属）
Responses 接口提供完整的生命周期管理：
- 创建响应后，若请求中 `store=true`，可获 `response_id`（格式 `resp_xxx`）；
- 用该 ID 调用 `GET /responses/{response_id}` 获取完整结果（含 `message`/`reasoning`/`function_call` 等多类型输出）；
- 用 `GET /responses/{response_id}/input_items` 查询历史输入项（支持翻页）；
- 用 `DELETE /responses/{response_id}` 清理已存储响应。

## 限制和注意事项

- **地域与模型可用性**：三方直供模型（如 SiliconFlow DeepSeek、MiniMax）**仅在中国站华北2（北京）地域可用**，且需在控制台单独开通服务 [原文标题](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
- **上下文长度**：Responses 接口为预留工具调用空间，最大输入上下文约为模型窗口的 80%，超出部分自动截断（不报错）；Chat 与 Anthropic 接口则严格遵循模型原生窗口限制。
- **缓存机制**：
  - Chat 与 Anthropic 接口支持显式缓存断点（`cache_control`），Qwen4 模型额外支持 `ttl`（`5m`/`1h`）；
  - Responses 接口默认关闭 Session 缓存，需手动添加请求头 `x-dashscope-session-cache: enable` 才启用。
- **视频处理**：`fps` 参数在 Chat 接口同时用于抽帧与时间动态建模；在 Responses 接口仅适用于 `qwen3.8-omni-flash` 的 `input_video`；在 Anthropic 接口 `video` 类型不支持 `fps`，需由客户端预处理。
- **错误处理**：Responses 的 `retrieve`/`delete`/`list-input-items` 接口在 `response_id` 不存在时返回 `InvalidParameter` 错误，需捕获并降级处理 [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)。

## 来源文档

- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)


