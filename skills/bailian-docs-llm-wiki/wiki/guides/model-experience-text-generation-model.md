# model experience text generation model

百炼文本生成模型以提示词（Prompt）为输入，输出连贯的上下文相关文本，覆盖内容创作、客服问答、翻译、摘要、代码生成等场景。千问 Plus / Max / Flash 已统一支持文本、图像与视频输入，无需仅因输入含图片就切换到 VL 模型。本页汇总模型选型、关键参数、调用方式与功能限制，便于开发者快速接入。

## 模型选型

### 通用模型

按 [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) 的建议：

| 取向 | 模型 | 说明 |
| --- | --- | --- |
| 效果优先 | `qwen4-max` | 推理与理解能力最强，支持思维链摘要与加密、PDF 理解 |
| 均衡 | `qwen3.7-plus` | 兼顾能力与成本 |
| 成本优先 | `qwen3.8-flash` | 上线前需验证效果 |
| 第三方 | `kimi-k3`、`glm-5.3` | 长程编程 / 编程与智能体任务 |

图像与视频理解调用方式见 [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md)，`content` 使用数组形式，元素类型为 `image_url` / `text`。

### 专项模型

| 场景 | 模型 | 关键约束 |
| --- | --- | --- |
| 超长文档 | Qwen-Long | 1000 万 Token 上下文，先上传文件取 `file-id`，在 `system` 中引用；仅北京地域 |
| 翻译 | Qwen-MT（`qwen-mt-flash` 等） | 92 语种，`messages` 有且仅有一条 user 消息 |
| 角色扮演 | `qwen-plus-character`、`qwen-flash-character` | 上下文与价格随地域不同 |
| 数据挖掘 | `qwen-doc-turbo` | 信息抽取/打标/摘要，支持 PPT 生成；仅北京地域 |
| 深入研究 | `qwen-deep-research` | 两步工作流（澄清 → 研究），仅 DashScope Python SDK + 流式 |
| 对话分析 | `tongyi-xiaomi-analysis-flash/pro` | 仅中文、仅北京地域 |
| 界面交互 | `gui-plus-2026-02-26`（推荐）、`gui-plus` | 仅北京地域，两者 System Prompt 不可共用 |
| 文字提取 | `qwen3.5-ocr`、`qwen-vl-ocr` | `qwen-vl-ocr` 的 `max_tokens` 默认 4096，调高需申请 |

详见 [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md)。

> **注意**：[代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) 已明确"推荐使用最新的通用模型替代 Qwen-Coder"，新项目建议直接使用 `qwen4-max` / `qwen3.7-plus` 等通用模型，Qwen-Coder 文档主要用于存量迁移参考。

## 核心概念与调用方式

### messages 结构

输入为由消息对象组成的数组，每条消息含 `role` 与 `content`：

- `system`：角色定位与行为约束，可选，缺省为 "You are a helpful assistant"，建议显式设置；
- `user`：用户输入；
- `assistant`：模型回复，多轮对话时回传以维持上下文。

```json
[
  {"role": "system", "content": "你是一个有帮助的助手。"},
  {"role": "user", "content": "你是谁？"}
]
```

完整说明见 [概述](../../raw/model-user-guide/model-experience/text-generation-model/text-generation.md)。

### 接入地址与鉴权

- 先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；API Key 与地域强绑定。
- OpenAI 兼容 base_url 形如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`，`{WorkspaceId}` 为业务空间 ID，各地域域名不同。
- Anthropic 兼容路径为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/apps/anthropic/v1/messages`，鉴权头为 `x-api-key`。
- 子业务空间成员需由超级管理员完成模型授权。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你是谁？"}],
)
print(completion.choices[0].message.content)
```

> **注意**：[长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) 的示例仍使用旧域名 `https://dashscope.aliyuncs.com/compatible-mode/v1`，与其他文档的 `{WorkspaceId}.{region}.maas.aliyuncs.com` 形式不一致。新接入请统一使用带业务空间 ID 的地域域名。

## 关键参数速查

非 OpenAI 标准参数在 Python SDK 中通过 `extra_body` 传入，Node.js SDK 作为顶层参数传入；DashScope 通常放入 `parameters`。

| 参数 | 作用 | 备注 |
| --- | --- | --- |
| `model` / `messages` | 模型与消息数组 | 必填 |
| `stream` | 开启 SSE 流式 | 部分模型仅支持流式 |
| `stream_options={"include_usage": true}` | 末包返回 Token 用量 | OpenAI 协议默认不返回用量 |
| `enable_thinking` | 开/关思考（混合思考模型） | 仅思考模式模型无法关闭 |
| `thinking_display="summarized"` | 思维链改为摘要 + 密文 | 仅 `qwen4-max` |
| `preserve_thinking=true` | 回传密文续推历史思考 | 配合上一项 |
| `response_format` | `json_object` / `json_schema` | Responses API 改用 `text.format` |
| `partial: true` | 前缀续写，置于末条 assistant 消息 | Partial Mode |
| `enable_search` + `search_options` | 联网搜索及策略 | turbo / max / agent / agent_max |
| `enable_code_interpreter` | 内置 Python 沙箱 | 需思考模式 + 流式 |
| `translation_options` | `source_lang` / `target_lang` 等 | Qwen-MT 专用 |
| `prompt_cache_breakpoint` / `cache_control` | 显式缓存断点 | 二者不可混用 |
| `include_tool_usage` | 返回 `x_tools` 工具用量 | 如 PDF 解析页数 |
| `max_tokens` | 最大输出长度 | 部分模型默认 4096 |

## 主要功能

### 多轮对话

API 无状态，不保存历史。需自行维护 `messages`，每轮追加 user 提问与 assistant 回复，并结合截断、摘要、召回策略控制 Token 消耗。参见 [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md)。Responses API 可更便捷地维护会话。

### 流式输出

基于 SSE，正文位于 `choices[0].delta.content`（非流式为 `choices[0].message.content`），需客户端拼接，以 `data: [DONE]` 结束。计费与非流式一致；请求中断时只计已生成部分。详见 [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md)。

### 深度思考与思维链

- 混合思考模式：用 `enable_thinking` 按请求开关；仅思考模式：始终思考，不可关闭。
- 思考内容在 `reasoning_content`，最终回答在 `content`。
- `qwen4-max` 可开启思维链摘要与加密：摘要用于展示，密文用于恢复历史思考，每轮都需开启并原样回传历史密文；密文只保存思维链，图片/视频等历史输入仍需保留。参见 [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md) 与 [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md)。

各协议字段对照：

| 接口 | 开启参数 | 摘要字段 | 密文字段 |
| --- | --- | --- | --- |
| Chat Completions | `thinking_display="summarized"` | `message.reasoning_content` | `message.encrypted_content` |
| Responses | `reasoning.summary="auto"` | `summary[].text` | `encrypted_content` |
| Anthropic Messages | `thinking.display="summarized"` | `thinking` | `signature` |
| DashScope | `parameters.thinking_display="summarized"` | `output.choices[i].message.reasoning_content` | `output.choices[i].message.encrypted_content` |

> **注意**：深度思考文档中的 DashScope 示例使用 `client.multimodal.chat.create`，对 Qwen3.5 系列会报 `url error`（该系列 DashScope 走多模态接口），需按视觉理解文档的方式调用，不要直接照搬示例。

### 结构化输出

两种模式（见 [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md)）：

- **JSON Object**：`response_format={"type":"json_object"}`，保证是合法 JSON，但提示词中必须出现 "json" 关键词，否则报错。
- **JSON Schema**：`response_format={"type":"json_schema","json_schema":{..., "strict":true}}`，严格遵循结构，提示词无需含关键词，仅部分模型支持。

多数标注"非思考模式"的模型只在关闭思考时支持结构化输出。

### 指定前缀续写（Partial Mode）

末条消息 `role="assistant"`、`content` 为前缀并带 `"partial": true`，模型从该前缀继续生成，适合代码补全。暂不支持 DashScope Java SDK。参见 [指定前缀续写（Partial Mode）](../../raw/model-user-guide/model-experience/text-generation-model/partial-mode.md)。

### 上下文缓存

- **隐式缓存**：自动识别公共前缀，无法关闭，命中不确定；命中部分通常按输入单价 20% 计费。
- **显式缓存**：主动标记断点，命中确定；最小 1024 Token，默认 TTL 5 分钟（命中后重置），`kimi-k3.1-pro` / `kimi-k3` 可选 1 小时。
- 单请求最多 4 个缓存标记，回溯最多 20 个 content 块；两种模式互斥。

Qwen4 系列与 kimi 新接入推荐 `prompt_cache_breakpoint: {"mode":"explicit"}`，旧 `cache_control: {"type":"ephemeral"}` 继续兼容。参见 [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) 与 [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md)。

> **注意**：计费口径两篇文档不同——上下文缓存文档给出"创建缓存约 125%、命中约 10%"的通用值，显式缓存文档明确 `kimi-k3.1-pro` / `kimi-k3` 创建（5m）为 100%、命中 10%，且 `kimi-k3` 不返回按 TTL 统计的创建明细。实际以对应模型页面为准；同一请求中不要混用两种缓存标记。

### 工具调用

[工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) 包含 Function Calling 与内置工具：

| 工具 | 启用方式 | 支持协议 |
| --- | --- | --- |
| Function Calling | `tools` 中声明函数，应用端执行后回传结果 | Chat Completions / DashScope 等 |
| 联网搜索 | `enable_search: true` + `search_options`；或 `tools` 加 `web_search` | Chat Completions / DashScope；Responses / Anthropic |
| 网页抓取 | `web_extractor`（Responses）/ `web_fetch`（Anthropic），必须同时开启联网搜索 | Responses / Anthropic |
| 代码解释器 | `code_interpreter`（Responses）或 `enable_code_interpreter` | Responses / Chat Completions / DashScope |
| 文搜图 / 图搜图 | `web_search_image` / `image_search` | 仅 Responses |
| 知识检索 | `file_search` + `vector_store_ids` | 仅 Responses |
| MCP | `tools` 中配置 `type:"mcp"` 及 server 信息 | 仅 Responses |
| PDF 理解 | `content` 中传 `type:"file"` + `file_url` | Chat Completions / Responses / DashScope / Anthropic |

Function Calling 为五步交互：发送问题+工具清单 → 模型返回函数名与入参 → 应用端执行 → 回传结果再次调用 → 模型生成最终回复，详见 [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md)。

## 限制与注意事项

- **仅流式**：Qwen3 开源版、Qwen3.5-Omni、Qwen3-Omni-Flash 只支持流式调用；`qwen-deep-research` 同样仅支持流式。
- **代码解释器**：Chat Completions / DashScope 仅支持 `qwen3.5-plus` 与 `qwen3-max`（思考模式），且必须开启思考 + 流式；Chat Completions 无法获取执行的代码，需要代码内容请用 Responses 或 DashScope（`tool_info`）。
- **仅 Responses 的工具**：文搜图、图搜图、知识检索、MCP 支持 Qwen3.5 及以后版本的 Max/Plus/Flash 与开源模型（`qwen3.6-27b` 除外）。MCP 最多 10 个 Server，支持 Streamable HTTP / SSE。
- **知识检索静默失效**：`vector_store_ids` 当前仅支持一个知识库 ID；传空数组或无效 ID 时工具不生效且不报错，模型直接用自身知识回答。
- **网页抓取**：未同时开启联网搜索会返回 `InvalidParameter`；用 Anthropic SDK/HTTP 直调时需在 `system` 传入 `x-anthropic-billing-header: cc_entrypoint=cli;`，否则不生效。
- **联网搜索策略差异**：Qwen4、Qwen3.8 系列不支持 `agent` / `agent_max` 策略；GLM、Kimi 在 Chat Completions 下不支持 `enable_search`，需走 Responses / Anthropic 的 `web_search`。
- **地域限制**：Qwen-Long、Qwen-Doc-Turbo、Qwen-Deep-Research、通义晓蜜对话分析、GUI-Plus 仅支持华北 2（北京）；`qwen3.8-27b` 的 PDF 理解仅北京地域且限 Chat Completions / DashScope。
- **Qwen-Long 计费**：文件上传、存储与解析免费，但每次调用都会把引用文件的 Token 计入输入。
- **Qwen-Doc-Turbo 输入方式**：文件 URL 最多 10 个文件且仅 DashScope 协议；文件 ID 仅 1 个；纯文本 9,000 Token 以内。
- **长文本拼接**：流式响应建议用列表暂存片段后 `join`，避免逐次字符串累加。

## 来源文档

- [概述](../../raw/model-user-guide/model-experience/text-generation-model/text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation)
- [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/vision)
- [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-round-conversation)
- [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md) · [官网](https://help.aliyun.com/zh/model-studio/stream)
- [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-thinking)
- [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/cot-summary)
- [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-structured-output)
- [指定前缀续写（Partial Mode）](../../raw/model-user-guide/model-experience/text-generation-model/partial-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/partial-mode)
- [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) · [官网](https://help.aliyun.com/zh/model-studio/context-cache)
- [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-qwen4)
- [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/tool-calls)
- [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-function-calling)
- [联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search)
- [网页抓取](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) · [官网](https://help.aliyun.com/zh/model-studio/web-extractor)
- [代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code-interpreter)
- [文搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-image)
- [图搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) · [官网](https://help.aliyun.com/zh/model-studio/image-search)
- [知识检索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) · [官网](https://help.aliyun.com/zh/model-studio/file-search)
- [MCP](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)
- [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-model)


