# qwen api reference

阿里云百炼平台提供多种 API 协议兼容的 Qwen 模型调用方式，包括 OpenAI 兼容 Chat/Responses、Anthropic 兼容 Messages 以及原生 DashScope 协议。所有接口均基于业务空间（Workspace）隔离，需配置专属域名与 API Key，支持文本、多模态及 Agent 增强能力。

## 支持的模型/功能

Qwen 系列模型覆盖全场景需求：  
- **通用大语言模型**：`qwen4-max`、`qwen3.8-max`、`qwen3.7-plus`、`qwen3.5-flash` 等主流商业版与开源版；  
- **多模态模型**：`qwen3-vl-plus`、`qwen3.8-omni-flash`（支持图像、视频、音频输入）；  
- **专用模型**：`qwen3-coder-flash`（代码）、`qwen3.5-ocr`（文档解析）、`qwen3.8-2.4t-a95b`（长上下文）；  
- **第三方直供模型**：DeepSeek（`deepseek-v4.1-flash`）、Kimi（`kimi-k3.1-pro`）、GLM（`glm-5.3`）、MiniMax（`MiniMax-M2.5`）等，但仅限华北2（北京）地域且需在控制台开通服务 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。  

> **注意**：Qwen-Audio 仅支持 DashScope 协议，不兼容 OpenAI Chat Completions；QwQ 模型不建议设置 `system` 消息，QVQ 模型的 `system` 消息无效 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

核心功能差异：  
- **OpenAI Chat**：标准对话流，兼容 `messages` 数组，适用于简单问答与多轮对话；  
- **OpenAI Responses**：增强型接口，内置工具链（联网搜索、代码解释器、知识库检索等），支持 `previous_response_id` 简化上下文管理，并提供 `store=true` 后的响应持久化与查询能力 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)；  
- **Anthropic Messages**：兼容 `system` 字段与结构化 `content` 数组，支持 `thinking` 块与显式缓存（`cache_control`），`temperature` 取值范围为 `[0, 2)`，与 Anthropic 官方 `[0.0, 1.0]` 不同；  
- **DashScope 原生协议**：最底层调用方式，区分 `text-generation` 与 `multimodal-generation` 服务端点，对多模态输入（如 `image`、`audio`）支持更细粒度控制。

## 关键参数

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `model` | `string` | ✅ | 模型 ID，如 `qwen3.7-plus`；不同协议支持列表有差异（见上节），三方模型需单独开通。 |
| `messages` / `input` | `array` / `string or array` | ✅ | OpenAI Chat/Anthropic 使用 `messages`；OpenAI Responses 支持字符串或消息数组；DashScope 需嵌套于 `input.messages`。 |
| `max_tokens` | `integer` | ⚠️ | Anthropic 协议下语义因模型而异：`qwen4-max`/`deepseek-v4.*` 表示输出+思考总长度；`glm-5.2` 传 `thinking.budget_tokens` 时仅限制输出；其他模型仅限制输出。 |
| `temperature` | `number` | ❌ | OpenAI/Anthropic 协议均支持，但 Anthropic 兼容接口取值范围为 `[0, 2)`，需适配。 |
| `reasoning.effort` | `string` | ❌ | OpenAI Responses 特有，控制思考强度（`none`/`low`/`medium`/`high`），影响 `output_tokens_details.reasoning_tokens` 计费。 |
| `detail` / `min_pixels` / `fps` | `string` / `integer` / `float` | ❌ | 多模态参数：`detail` 控制图像处理精度（`high`/`low`/`auto`）；`min_pixels` 设定最小像素阈值；`fps` 控制视频抽帧频率（仅 `qwen3.7+`、`Qwen-VL`、`Qwen-Omni` 支持）。 |

> **注意**：`detail` 参数在 Chat Completions 中可置于 `image_url` 内或同级，而 DashScope 中需与 `image` 同级；`max_pixels` 显式传入时优先于 `detail`，最大值为 `16777216` [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

## 使用方式

### 1. 域名与认证
所有接口均需替换 `{WorkspaceId}` 为真实业务空间 ID，并使用百炼 API Key（非 DashScope 公共 Key）：
- **推荐域名**（高性能 & 高稳定性）：`https://{WorkspaceId}.{region}.maas.aliyuncs.com`  
- **地域映射**：`cn-beijing`（华北2）、`ap-southeast-1`（新加坡）、`cn-hongkong`（中国香港）等；  
- **协议路径**：  
  - OpenAI Chat：`/compatible-mode/v1/chat/completions`  
  - OpenAI Responses：`/compatible-mode/v1/responses`（旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停用）  
  - Anthropic Messages：`/apps/anthropic/v1/messages`  
  - DashScope：`/api/v1/services/aigc/{text-generation|multimodal-generation}/generation`  

### 2. SDK 配置示例（Python）
```python
# OpenAI Responses（推荐用于Agent场景）
from openai import OpenAI
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

# Anthropic Messages
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic"
)

# DashScope 原生（需安装 dashscope SDK）
import dashscope
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing"
)
```

### 3. 多模态输入格式
- **图像**：`{"type": "image_url", "image_url": {"url": "https://...", "detail": "high"}}`（Chat）或 `{"type": "image", "source": {"type": "url", "url": "https://..."}}`（Anthropic）；  
- **视频**：`{"type": "video_url", "video_url": {"url": "https://...", "fps": 2.0}}`（Chat）或 `{"type": "video", "source": {"type": "url", "url": "https://..."}}`（Anthropic）；  
- **文件（PDF）**：仅 OpenAI Responses 支持 `input_file` 类型，`file_url` 最大 100 MB，页数上限取决于 `ocr_options.task`。

## 限制和注意事项

- **上下文截断**：OpenAI Responses API 为预留工具调用空间，最大输入上下文约为模型窗口的 80%，超出部分自动截断（不报错）；  
- **缓存行为**：  
  - Session 缓存需在请求头添加 `x-dashscope-session-cache: enable`（默认 `disable`）；  
  - 显式缓存（`cache_control`）仅 `qwen4-max` 支持 `ttl`（`5m`/`1h`），其他模型仅支持 `ephemeral`；  
- **地域限制**：第三方直供模型（如 DeepSeek、Kimi）仅在中国站华北2（北京）地域可用；  
- **计费差异**：`reasoning_tokens`（OpenAI Responses）、`cached_tokens`（所有协议）均计入用量统计，需关注 `usage.output_tokens_details.reasoning_tokens` 字段；  
- **错误处理**：`GET /responses/{id}` 和 `DELETE /responses/{id}` 仅对 `store=true` 创建的响应有效，否则返回 `InvalidParameter` 错误 [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)。

## 来源文档

- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)


