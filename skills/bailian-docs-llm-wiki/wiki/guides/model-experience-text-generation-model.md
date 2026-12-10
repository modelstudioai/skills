# model experience text generation model

百炼平台的文本生成模型以自然语言提示词（Prompt）为输入，输出连贯、上下文相关的文本，覆盖内容创作、对话、摘要、代码生成等场景。当前主力模型 Qwen Plus / Max / Flash 已统一支持文本、图像和视频输入并以文本回答，无需仅因输入含图片或视频就切换到 VL 模型。本页汇总模型选型、关键参数、调用方式与常见限制，便于开发者快速接入。

## 支持的模型与能力

### 通用模型选型

按效果与成本权衡选择（详见 [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md)）：

| 取向 | 模型 | 说明 |
| --- | --- | --- |
| 效果优先 | `qwen4-max` | 推理与理解能力最强，支持思维链摘要与加密 |
| 均衡之选 | `qwen3.7-plus` | 兼顾能力与成本 |
| 成本优先 | `qwen3.8-flash` | 上线前需验证效果是否满足需求 |
| 第三方（长程编程） | `kimi-k3` | 月之暗面系列 |
| 第三方（编程/智能体） | `glm-5.3` | 智谱系列 |

具体输入模态、功能开关和地域可用性以各模型文档为准。

### 核心功能矩阵

| 功能 | 关键参数 / 工具 | 主要接口 |
| --- | --- | --- |
| 多轮对话 | 自行维护 `messages` 数组 | Chat Completions / DashScope / Responses |
| 流式输出 | `stream=true`、`stream_options.include_usage` | 全部 |
| 深度思考 | `enable_thinking` | Chat Completions / DashScope / Responses |
| 思维链摘要与加密 | `thinking_display="summarized"`、`preserve_thinking` | 仅 `qwen4-max` |
| 结构化输出 | `response_format`（`json_object` / `json_schema`） | Chat Completions；Responses 用 `text.format` |
| 前缀续写 | 末条 assistant 消息加 `"partial": true` | Chat Completions / DashScope |
| 上下文缓存 | `prompt_cache_breakpoint` / `cache_control` | Chat Completions / DashScope / Anthropic |
| Function Calling | `tools` + `tool_choice` | 广泛支持 |
| 联网搜索 | `enable_search` + `search_options`，或 `web_search` 工具 | 见下文差异 |
| 网页抓取 | `web_extractor` / `web_fetch` | Responses / Anthropic |
| 代码解释器 | `code_interpreter` / `enable_code_interpreter` | Responses / Chat Completions / DashScope |
| 文搜图 / 图搜图 | `web_search_image` / `image_search` | 仅 Responses |
| 知识检索 | `file_search` + `vector_store_ids` | 仅 Responses |
| MCP | `type: "mcp"` | 仅 Responses |
| PDF 理解 | content 中 `type: "file"` | Chat Completions / Responses / DashScope / Anthropic |

工具清单入口见 [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md)。

### 专项模型

针对特定任务优化的模型（完整列表见 [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md)）：

- **Qwen-Long**：1000 万 Token 上下文，先上传文件获取 `file-id`，再在 `system` 消息中引用。仅北京地域。
- **Qwen-MT**：92 语种互译，通过 `translation_options` 设置 `source_lang` / `target_lang`，支持术语干预、领域提示、记忆库。`messages` 中有且仅有一条 user 消息。
- **Qwen-Doc-Turbo**：信息抽取、分类打标、摘要，支持文件 URL（最多 10 个）、`file-id`（1 个）、纯文本（≤9,000 Token）三种输入；可基于文档生成 PPT。仅北京地域。
- **Qwen-Character**：拟人化对话，`qwen-plus-character` / `qwen-flash-character` 等，北京与新加坡规格不同。
- **Qwen-Deep-Research**：两步工作流（先确认研究方向，再多轮搜索生成报告），仅 DashScope Python SDK + 流式，仅北京地域。
- **通义晓蜜对话分析**：`tongyi-xiaomi-analysis-flash` / `-pro`，仅中文、仅北京地域。
- **GUI-Plus**：截图 + 指令 → GUI 操作，推荐 `gui-plus-2026-02-26`（支持思考模式），仅北京地域。
- **Qwen-OCR**：`qwen3.5-ocr`（推荐）、`qwen-vl-ocr`，支持表格解析、公式识别、文字定位。
- **Qwen-Coder**：官方已建议改用最新通用模型替代。

> **注意**：[代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) 明确推荐使用最新通用模型替代 Qwen-Coder，但 [指定前缀续写（Partial Mode）](../../raw/model-user-guide/model-experience/text-generation-model/partial-mode.md) 与 Function Calling 的支持列表仍将 Qwen-Coder 系列作为独立选项列出。新项目建议直接选用 `qwen4-max` / `qwen3.7-plus`。

## 关键参数

### 消息结构

请求由 `messages` 数组构成，每条消息含 `role` 与 `content`：

- `system`：角色定位与行为约束，可选但建议设置；缺省为 "You are a helpful assistant"。
- `user`：用户输入，多模态时 `content` 为数组，元素类型包括 `text`、`image_url`、`file`。
- `assistant`：模型回复；多轮对话需回传历史 assistant 消息。

API 无状态，不保存历史。上下文管理策略（截断、摘要、召回）参见 [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md)。

### 思考控制

- **混合思考模式**：`enable_thinking=true/false` 按请求切换。非 OpenAI 标准参数，Python SDK 需通过 `extra_body` 传入，Node.js SDK 作为顶层参数。
- **仅思考模式**：始终思考，无法关闭。
- **思维链摘要与加密**（仅 `qwen4-max`）：开启后原始思维链不再明文返回，改为摘要 + 密文；每轮都需开启并原样回传历史密文才能恢复历史思考。各接口字段映射见 [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md)。

| 接口 | 开启参数 | 摘要字段 | 密文字段 |
| --- | --- | --- | --- |
| Chat Completions | `thinking_display="summarized"` | `message.reasoning_content` | `message.encrypted_content` |
| Responses | `reasoning.summary="auto"` | `summary[].text` | `encrypted_content` |
| Anthropic Messages | `thinking.display="summarized"` | `thinking` | `signature` |
| DashScope | `parameters.thinking_display="summarized"` | `output.choices[i].message.reasoning_content` | 同名 `encrypted_content` |

### 输出控制

- `stream` / `stream_options={"include_usage": true}`：流式返回，正文位于 `choices[0].delta.content`，以 `data: [DONE]` 结束；用量在最后一个数据块。
- `response_format`：`{"type":"json_object"}` 要求提示词中出现 "JSON" 字样，否则报错；`{"type":"json_schema","json_schema":{...,"strict":true}}` 严格遵循 Schema，仅部分模型支持。
- `partial: true`：置于最后一条 assistant 消息，模型从其 `content` 前缀继续生成。暂不支持 DashScope Java SDK。
- `max_tokens`：控制最大输出长度，部分模型有默认值（如 `qwen-vl-ocr` 默认 4096，调高至 4097~8192 需商务申请）。

### 缓存与成本

上下文缓存分显式与隐式两种，**单个请求只能用其中一种**：

| 项目 | 显式缓存 | 隐式缓存 |
| --- | --- | --- |
| 开启方式 | 主动标记断点 | 自动，无法关闭 |
| 命中确定性 | 前缀相同且在有效期内即命中 | 不保证 |
| 创建缓存计费 | 约输入单价 125% | 输入单价 100% |
| 命中计费 | 约输入单价 10% | 约输入单价 20% |
| 最小 Token | 1024 | 1024（仅代表具备命中条件） |
| 有效期 | 默认 5 分钟，命中重置；kimi-k3/k3.1-pro 可选 1 小时 | 系统定期清理 |

单次请求最多 4 个缓存标记，每个断点向前回溯最多 20 个 content 块。新接入推荐 `prompt_cache_breakpoint: {"mode":"explicit"}`，旧的 `cache_control: {"type":"ephemeral"}` 继续兼容，**同一请求中不要混用两者**。细节见 [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) 与 [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md)。

> **注意**：两篇缓存文档的计费口径存在差异——上下文缓存页给出显式缓存创建 125% / 命中 10% 的通用比例，而显式缓存页说明 kimi-k3.1-pro、kimi-k3 创建（5m）为 100%、命中 10%，且 kimi-k3 不返回按 TTL 统计的创建明细。按实际模型核对账单。

流式与非流式计费规则相同，均按输入/输出 Token 计费；请求中断时只计算终止前已生成的输出 Token。

## 使用方式

### 前置准备

1. 获取对应地域的 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`（避免硬编码）。
2. 安装 OpenAI SDK 或 DashScope SDK。
3. 确认业务空间 ID（`WorkspaceId`）；子业务空间成员需超级管理员完成模型授权。

### 接入地址

各地域 URL 不同，API Key 与地域强绑定。华北 2（北京）示例：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

Anthropic 兼容路径为 `/apps/anthropic/v1/messages`，鉴权头为 `x-api-key`。

### 最小可用示例（OpenAI 兼容）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[
        {"role": "system", "content": "你是一个有帮助的助手。"},
        {"role": "user", "content": "你是谁？"},
    ],
    stream=True,
    stream_options={"include_usage": True},
    extra_body={"enable_thinking": False},
)

parts = []
for chunk in completion:
    if chunk.choices:
        parts.append(chunk.choices[0].delta.content or "")
    elif chunk.usage:
        print(chunk.usage.total_tokens)
print("".join(parts))
```

多模态输入将 `content` 改为数组，混合 `image_url` 与 `text` 元素即可，模型名不变（参见 [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md)）。

### 内置工具启用差异

- **联网搜索**：Chat Completions / DashScope 用 `enable_search: true` + `search_options`（turbo / max / agent / agent_max）；Responses / Anthropic 在 `tools` 中加 `web_search`。Qwen4、Qwen3.8 系列不支持 agent / agent_max 策略；GLM、Kimi 仅在 Responses / Anthropic 下支持。
- **网页抓取**：必须同时开启联网搜索，否则返回 `InvalidParameter`。Responses 用 `web_extractor`，Anthropic 用 `web_fetch`；建议一并开启 `code_interpreter` 并设置 `enable_thinking=True`。通过 Anthropic SDK/HTTP 直调时需在 `system` 传入 `x-anthropic-billing-header: cc_entrypoint=cli;`。
- **代码解释器**：Responses 用 `tools:[{"type":"code_interpreter"}]`；Chat Completions / DashScope 用 `enable_code_interpreter: true`，且**仅支持 `qwen3.5-plus` 与 `qwen3-max`、仅思考模式、仅流式**。Chat Completions 无法获取执行的代码内容，需要代码明细请用 Responses 或 DashScope（`tool_info` 字段）。
- **MCP**：仅 Responses，支持 Streamable HTTP / SSE，单请求最多 10 个 Server。
- **知识检索**：仅 Responses，`vector_store_ids` 当前只接受一个知识库 ID。传入空数组或无效 ID 时工具静默失效，模型直接用自身知识回答且不报错。
- **PDF 理解**：content 中使用 `{"type":"file","file":{"file_url": ...}}`；设置 `include_tool_usage: True` 才会在 usage 中返回 `x_tools.pdf_page_parser.count`。

### 批量与异步

大量非实时请求可使用批量推理降低成本；Responses API 提供更便捷的多轮对话与 Session 缓存管理。

## 限制与注意事项

- **仅支持流式的模型**：Qwen3 开源版、Qwen3.5-Omni、Qwen3-Omni-Flash 只能以流式方式调用；Qwen-Deep-Research 同样仅支持流式。
- **地域限制**：Qwen-Long、Qwen-Doc-Turbo、Qwen-Deep-Research、通义晓蜜、GUI-Plus 仅北京地域可用，需使用北京地域 API Key。`qwen3.8-27b` 的 PDF 理解也仅限北京地域的 Chat Completions / DashScope。
- **SDK 限制**：Partial Mode 暂不支持 DashScope Java SDK；Qwen-Deep-Research 仅支持 DashScope Python SDK，不支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)；Qwen-Doc-Turbo 的文件 URL 输入方式仅支持 DashScope 协议。
- **DashScope 多模态接口**：Qwen3.5 系列的 DashScope API 采用多模态接口，若沿用文本接口示例会报 `url error`，需改用 `client.multimodal.chat.create`。
- **结构化输出与思考模式冲突**：多数模型标注"非思考模式"才支持结构化输出，开启思考时需确认模型是否在支持列表内。
- **缓存前缀必须完全一致**：把固定内容（system prompt、工具说明、参考文档）放在前面，变化内容放在断点之后；缓存仅在同一用户的请求间复用。缓存创建发生在模型响应之后，建议首个请求完成后再尝试命中。
- **思维链密文可能缺失**：未产生思考或加密失败时密文可能缺失，摘要也可能不完整，但接口仍不会返回原始思维链；多段思考或工具调用时每段密文需随所属 assistant 消息分别保存。图片、视频等历史输入仍需保留，密文只保存思维链。
- **长文档计费**：Qwen-Long 的文件上传、存储与解析免费，但**每次**调用都会把引用文件的 Token 计入该次请求的输入 Token。
- **GUI-Plus 提示词不可共用**：`gui-plus` 与 `gui-plus-2026-02-26` 的 System Prompt 不同，混用会影响输出结果。

> **注意**：模型名称在各文档中存在新旧混用（如流式输出示例仍使用 `qwen-plus`，而选型页推荐 `qwen3.7-plus`；代码解释器的 Chat Completions 路径仍限定 `qwen3.5-plus` / `qwen3-max`）。接入前请以对应功能页的"支持的模型"章节为准，不要直接照搬示例中的模型名。

## 来源文档

- [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-model)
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
- [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-function-calling)
- [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/tool-calls)
- [联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search)
- [网页抓取](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) · [官网](https://help.aliyun.com/zh/model-studio/web-extractor)
- [代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code-interpreter)
- [文搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-image)
- [MCP](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp)
- [图搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) · [官网](https://help.aliyun.com/zh/model-studio/image-search)
- [知识检索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) · [官网](https://help.aliyun.com/zh/model-studio/file-search)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)


