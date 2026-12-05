# model experience text generation model

百炼平台的文本生成模型以千问（Qwen）系列为核心，支持纯文本、图像和视频输入并以文本回答，覆盖内容创作、对话、代码生成、信息抽取等场景。开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)、DashScope SDK、Responses API 或 Anthropic 兼容接口调用，并按需启用深度思考、工具调用、结构化输出、上下文缓存等能力。本文汇总模型选型、关键参数与使用限制，便于快速接入。

## 支持的模型

### 通用模型选型

根据 [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md)，Plus、Max、Flash 三个档位均可接收文本、图像和视频输入：

| 定位 | 推荐模型 | 说明 |
| --- | --- | --- |
| 效果优先 | `qwen4-max` | 推理和理解能力最强，适合复杂任务 |
| 均衡之选 | `qwen3.7-plus` | 兼顾能力与成本 |
| 成本优先 | `qwen3.8-flash` | 使用前先验证效果满足需求 |

第三方模型可选 `kimi-k3`（长程编程）、`glm-5.3`（编程与智能体任务），具体模态和地域可用性以对应模型文档为准。

> **注意**：早期文档中"包含图片/视频必须改用 VL 模型"的说法已过时。当前 Plus、Max、Flash 原生支持多模态输入，无需仅因输入含图片或视频而切换到 Qwen-VL 系列。

### 专项模型

针对特定任务优化的模型（详见各专项文档）：

- **翻译**：[翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md)，支持 92 个语种互译，提供术语干预、领域提示、记忆库；通过 `translation_options` 设置 `source_lang` / `target_lang`（可设 `auto`）。
- **长文档**：Qwen-Long 提供 1000 万 Token 上下文，通过文件上传获取 `file-id` 后在 `system` 消息中引用；仅限北京地域。
- **角色扮演**：Qwen-Character（`qwen-plus-character`、`qwen-flash-character` 等），面向虚拟社交、游戏 NPC 等拟人化对话。
- **数据挖掘**：Qwen-Doc-Turbo，面向信息抽取、分类打标、摘要生成，支持文件 URL（最多 10 个）、文件 ID、纯文本三种输入方式，另支持 PPT 生成；仅限北京地域。
- **深入研究**：Qwen-Deep-Research，两步工作流（先确认研究方向，再多轮联网搜索生成报告），仅支持 DashScope Python SDK 流式调用。
- **对话分析**：通义晓蜜（`tongyi-xiaomi-analysis-flash` / `-pro`），面向对话抽取、质检、满意度分析，仅支持中文和北京地域。
- **文字提取**：Qwen-OCR（推荐 `qwen3.5-ocr`），支持文档解析、表格、公式、卡证识别。
- **界面交互**：GUI-Plus，将截图 + 指令转换为 GUI 操作，推荐 `gui-plus-2026-02-26`（支持思考模式），仅限北京地域。

> **注意**：[代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) 文档已明确建议用最新通用模型替代 Qwen-Coder 系列，新项目不建议再选用专用 Coder 模型。

## 核心概念与调用方式

### 消息结构

输入为 `messages` 数组，每条消息含 `role` 和 `content`：

- `system`：设定角色与行为准则（可选但建议设置，默认为 "You are a helpful assistant"）
- `user`：用户输入
- `assistant`：模型回复，多轮对话时需回传历史

API 是**无状态**的，不保存对话历史。多轮对话需在每次请求中显式传入完整 `messages`，可结合截断、摘要等策略控制 Token 消耗；也可使用 Responses API 简化会话管理。

### 接入示例（OpenAI 兼容）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # {WorkspaceId} 替换为业务空间 ID；各地域 URL 不同，API Key 与地域强绑定
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "你是谁？"},
    ],
)
print(completion.choices[0].message.content)
```

前提：已获取对应地域的 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；SDK 调用需安装 OpenAI 或 DashScope SDK。多模态输入时 `content` 使用数组形式，元素类型为 `image_url` / `text` 等。

### 流式输出

设置 `stream=True` 开启，基于 SSE 协议逐块返回：

- 非流式正文位于 `choices[0].message.content`；流式位于 `choices[0].delta.content`，需客户端拼接，以 `data: [DONE]` 结束。
- OpenAI 协议默认不返回用量，需设置 `stream_options={"include_usage": true}`，最后一个数据块携带 Token 消耗。
- 计费与非流式相同；请求中断时输出 Token 只计已生成部分。

> **注意**：Qwen3 开源版、QwQ（商业版与开源版）、QVQ、Qwen3.5-Omni、Qwen3-Omni-Flash **仅支持流式调用**，非流式请求会失败。

## 关键功能与参数

### 深度思考

模型在回复前先推理，提升逻辑、数学等复杂任务准确性。分两种模式：

- **混合思考模式**：通过 `enable_thinking`（`true`/`false`）按请求开关。OpenAI Python SDK 中该参数非标准参数，需经 `extra_body` 传入。
- **仅思考模式**：始终思考，无法关闭。

思考过程通过 `reasoning_content` 字段返回，回答位于 `content`。`qwen4-max` 还支持思维链摘要与加密（`thinking_display="summarized"`），返回可展示的摘要和用于恢复历史思考的密文（`encrypted_content`），多轮对话需每轮开启并原样回传历史密文（续推时设 `preserve_thinking=true`）。

> **注意**：Qwen3.5 系列的 DashScope API 采用多模态接口（`client.multimodal.chat.create`），沿用文本接口示例会报 `url error`。

### 结构化输出

通过 `response_format` 保证输出为有效 JSON，两种模式：

| 特性 | JSON Object | JSON Schema |
| --- | --- | --- |
| 参数 | `{"type": "json_object"}` | `{"type": "json_schema", "json_schema": {..., "strict": true}}` |
| 严格遵循指定结构 | 否 | 是 |
| 提示词要求 | 必须包含 "JSON" 关键词，否则报错 | 无强制要求 |
| 模型覆盖 | Qwen 大部分模型及 Kimi、GLM、DeepSeek 等 | 仅部分模型 |

Responses API 中改为设置 `text.format`，取值格式相同。部分模型仅在**非思考模式**下支持结构化输出，选型时需核对支持列表。

### 工具调用

- **Function Calling**：应用端定义工具清单 → 模型返回函数名与入参 → 应用执行后将结果加入 `messages` 二次调用 → 模型生成最终回复。Qwen 商业版/开源版及 DeepSeek、GLM、Kimi 等均支持。
- **联网搜索**：Chat Completions / DashScope 设 `enable_search: true` 并用 `search_options` 选择 turbo / max / agent / agent_max 策略；Responses / Anthropic 接口在 `tools` 中添加 `web_search`。不同模型系列支持的策略不同（如 Qwen4、Qwen3.8 系列不支持 agent 策略）。
- **代码解释器**：Chat Completions 设 `enable_code_interpreter: true`，**必须同时开启思考模式且仅支持流式调用**；Responses API 添加 `code_interpreter` 工具。Chat Completions 无法获取执行的代码内容，需要时用 Responses 或 DashScope（`tool_info` 字段）。
- **网页抓取**：仅 Responses / Anthropic 接口，且**必须与联网搜索同时开启**，否则返回 `InvalidParameter`。Anthropic SDK/HTTP 直调时需在 `system` 传入 `x-anthropic-billing-header: cc_entrypoint=cli;`。
- **文搜图 / 图搜图 / 知识检索 / MCP**：均仅支持 Responses API。知识检索通过 `file_search` + `vector_store_ids` 指定知识库（当前仅支持 1 个 ID，传入无效 ID 不报错而是静默失效）；MCP 支持 SSE 协议 Server，单请求最多 10 个。
- **PDF 理解**：`content` 中以 `type: "file"` 传入 `file_url`，支持 `qwen4-max`、`qwen3.8-max`、`kimi-k3.1-pro` 等；设 `include_tool_usage: true` 可在 usage 中返回 PDF 解析页数。

### 前缀续写（Partial Mode）

将 `messages` 最后一条消息设为 `role: "assistant"`，`content` 填入前缀并加 `"partial": true`，模型从该前缀继续生成，适用于代码补全、文本续写。多数千问系列在非思考模式下支持；暂不支持 DashScope Java SDK。

### 上下文缓存

缓存请求公共前缀以降低延迟和输入成本，两种模式互斥（单请求只能用一种）：

| 项目 | 显式缓存 | 隐式缓存 |
| --- | --- | --- |
| 开启方式 | 主动标记缓存断点 | 自动，无法关闭 |
| 命中确定性 | 前缀相同且在有效期内即命中 | 不保证 |
| 创建缓存计费 | 约输入单价 125%（Qwen4，5m TTL） | 100% |
| 命中计费 | 约输入单价 10% | 约输入单价 20% |
| 最少 Token | 1024 | 1024（仅具备命中条件） |
| 有效期 | 默认 5 分钟，命中重置；kimi-k3/k3.1-pro 可选 1 小时 | 系统定期清理 |

用法：在 `content` 数组的内容块上加 `"cache_control": {"type": "ephemeral"}`；Qwen4 系列与 kimi-k3/k3.1-pro 推荐使用新参数 `prompt_cache_breakpoint: {"mode": "explicit"}`，并支持自动缓存与 TTL（`5m`/`1h`）。单次请求最多 4 个缓存标记，每个断点向前回溯最多 20 个内容块。将固定内容放前面、变化内容放断点之后可提高命中率。

> **注意**：同一请求中 `prompt_cache_breakpoint` 与 `cache_control` 只能使用一种，不可混用。缓存创建发生在模型响应之后，建议在创建请求完成后再发起命中请求。

## 限制和注意事项

1. **地域绑定**：API Key 与地域强绑定，`base_url` 中的 `{WorkspaceId}` 需替换为真实业务空间 ID。Qwen-Long、Qwen-Doc-Turbo、Qwen-Deep-Research、通义晓蜜、GUI-Plus 等专项模型仅限华北2（北京）地域。
2. **调用协议差异**：同一功能在不同协议下参数不同（如结构化输出的 `response_format` vs `text.format`，联网搜索的 `enable_search` vs `web_search` 工具），迁移协议时需逐项核对。
3. **非标准参数传递**：`enable_thinking`、`enable_search`、`translation_options` 等非 OpenAI 标准参数，Python SDK 需经 `extra_body` 传入，Node.js SDK 作为顶层参数传入。
4. **强制流式的模型**：见上文流式输出章节的注意标注；深度思考、代码解释器等功能也常要求流式调用。
5. **子业务空间授权**：子业务空间成员调用前需确认超级管理员已完成模型授权。
6. **计费口径**：Qwen-Long 每次调用都会将引用文件的 Token 计入输入；缓存命中部分按折扣计费但不影响回复效果；批量推理可降低离线大批量请求的成本。

## 来源文档

- [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-model)
- [概述](../../raw/model-user-guide/model-experience/text-generation-model/text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation)
- [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/vision)
- [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-round-conversation)
- [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md) · [官网](https://help.aliyun.com/zh/model-studio/stream)
- [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/cot-summary)
- [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-thinking)
- [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-structured-output)
- [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) · [官网](https://help.aliyun.com/zh/model-studio/context-cache)
- [指定前缀续写（Partial Mode）](../../raw/model-user-guide/model-experience/text-generation-model/partial-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/partial-mode)
- [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/tool-calls)
- [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-qwen4)
- [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-function-calling)
- [联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search)
- [代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code-interpreter)
- [网页抓取](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) · [官网](https://help.aliyun.com/zh/model-studio/web-extractor)
- [文搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-image)
- [知识检索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) · [官网](https://help.aliyun.com/zh/model-studio/file-search)
- [图搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) · [官网](https://help.aliyun.com/zh/model-studio/image-search)
- [MCP](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp)
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)


