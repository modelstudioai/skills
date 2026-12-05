# model experience text generation model

百炼平台的文本生成模型以自然语言提示词（Prompt）为输入，输出连贯、上下文相关的文本，覆盖内容创作、客服问答、摘要提炼、代码生成等场景。千问 Plus、Max、Flash 系列同时支持文本、图像和视频输入并以文本回答，无需仅因输入包含图片或视频就切换到 VL 模型。本页汇总模型选型、关键参数、调用方式与限制，便于开发者快速接入。

## 支持的模型与能力

### 通用模型选型

根据 [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) 的建议：

| 取向 | 模型 | 说明 |
| --- | --- | --- |
| 效果优先 | `qwen4-max` | 推理与理解能力要求更高的任务 |
| 均衡之选 | `qwen3.7-plus` | 兼顾能力与成本 |
| 成本优先 | `qwen3.8-flash` | 使用前确认效果满足需求 |

第三方模型：长程编程可选 `kimi-k3`，编程与智能体任务可选 `glm-5.3`。具体输入模态、功能与地域可用性以对应模型文档为准。

### 核心功能一览

- **多轮对话**：API 无状态，需自行维护 `messages` 数组，详见下文。
- **流式输出**：基于 SSE，逐块返回生成内容。
- **深度思考**：回复前先推理，提升逻辑/数学类任务准确性；分混合思考模式（可开关）与仅思考模式。参见 [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md)。
- **结构化输出**：保证输出有效 JSON，JSON Schema 模式可精确约束结构。
- **工具调用**：Function Calling、联网搜索、网页抓取、代码解释器、文搜图、图搜图、知识检索、MCP、PDF 理解。
- **上下文缓存**：显式/隐式两种模式，降低重复前缀的计算成本。
- **前缀续写（Partial Mode）**：从指定文本片段继续生成，适合代码补全。
- **批量推理**：大量非实时请求可降低成本。

### 专项模型

针对特定任务优化的模型（见 [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md)）：

| 模型 | 用途 | 要点 |
| --- | --- | --- |
| Qwen-Long | 超长文档 | 1000 万 Token 上下文，文件上传 + `file-id` 引用；仅北京地域 |
| Qwen-MT | 翻译 | 92 语种互译，`translation_options` 配置源/目标语种，支持术语干预 |
| Qwen-Character | 角色扮演 | 人设还原、话题推进；北京与新加坡地域规格不同 |
| Qwen-Doc-Turbo | 数据挖掘 | 信息抽取、分类打标、摘要、PPT 生成；仅北京地域 |
| Qwen-Deep-Research | 深入研究 | 两步工作流（澄清问题 → 多轮搜索生成报告）；仅 DashScope Python SDK + 流式 |
| Tongyi-Xiaomi-Analysis | 对话分析 | 质检、满意度、场景分类；仅北京地域、仅中文 |
| Qwen-OCR | 文字提取 | 推荐 `qwen3.5-ocr`；`max_tokens` 默认 4096，调高需申请 |
| GUI-Plus | 界面交互 | 截图 + 指令 → GUI 操作；推荐 `gui-plus-2026-02-26`；仅北京地域 |

> **注意**：[代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) 文档已明确"推荐使用最新的通用模型替代 Qwen-Coder 模型"，新项目建议直接选用通用 Max/Plus/Flash 系列。

## 关键参数

### 消息结构

输入为 `messages` 数组，每条消息含 `role` 与 `content`：

- `system`：角色定位与行为约束，可选但建议设置（默认 "You are a helpful assistant"）。
- `user`：用户输入。多模态输入时 `content` 为数组，元素类型包括 `text`、`image_url`、`file` 等。
- `assistant`：模型回复；多轮对话中回传历史 assistant 消息以维持上下文。

### 常用参数速查

| 参数 | 作用 | 备注 |
| --- | --- | --- |
| `stream` | 开启流式输出 | 流式正文在 `choices[0].delta.content`，以 `data: [DONE]` 结束 |
| `stream_options={"include_usage": true}` | 流式最后一个数据块返回 Token 用量 | OpenAI 协议默认不返回用量 |
| `enable_thinking` | 开/关深度思考 | 非 OpenAI 标准参数，Python SDK 经 `extra_body` 传入 |
| `thinking_display="summarized"` | 思维链摘要 + 密文（仅 `qwen4-max`） | 配合 `preserve_thinking=true` 回传密文续推 |
| `response_format` | 结构化输出 | `{"type":"json_object"}` 或 `{"type":"json_schema", ...,"strict":true}` |
| `partial: true` | 前缀续写 | 置于最后一条 `assistant` 消息中 |
| `enable_search` / `search_options` | 联网搜索（Chat Completions/DashScope） | Responses/Anthropic 改用 `tools` 中的 `web_search` |
| `enable_code_interpreter` | 代码解释器 | 仅思考模式 + 流式调用 |
| `cache_control` / `prompt_cache_breakpoint` | 显式缓存断点 | 二者不可混用；新接入推荐 `prompt_cache_breakpoint` |
| `max_tokens` | 最大输出长度 | 部分模型默认值较低（如 4096），需显式调整 |

### 结构化输出两种模式

据 [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md)：

- **JSON Object**：保证有效 JSON，但不保证结构；提示词必须包含 "JSON" 关键词，否则报错。支持 Qwen 大部分模型及 Kimi、GLM、DeepSeek 等。
- **JSON Schema**：严格遵循指定 Schema，仅部分模型支持；提示词无需包含 "JSON"。Responses API 改设 `text.format`。

> **注意**：多个模型系列标注"非思考模式"才支持结构化输出与前缀续写（如 Qwen3.6/3.5 开源系列、Qwen-Turbo 等），开启思考模式时这些功能不可用，接入前请核对模型支持列表。

### 上下文缓存

[上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) 提供两种互斥模式（单请求只能用一种）：

| 项目 | 显式缓存 | 隐式缓存 |
| --- | --- | --- |
| 开启方式 | 主动标记断点 | 自动，无法关闭 |
| 命中确定性 | 前缀相同且在有效期内即命中 | 不保证 |
| 创建计费 | 约输入单价 125% | 100% |
| 命中计费 | 约输入单价 10% | 约输入单价 20% |
| 最少 Token | 1024 | 1024（仅具备命中条件） |
| 有效期 | 默认 5 分钟，命中重置；kimi-k3/k3.1-pro 可选 1 小时 | 系统定期清理 |

`qwen4-max`、`kimi-k3.1-pro`、`kimi-k3` 另支持自动缓存与 TTL（`5m`/`1h`）进阶用法，见 [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md)。单次请求最多 4 个缓存标记，每个断点向前回溯最多 20 个 content 块。

> **注意**：kimi-k3.1-pro / kimi-k3 的显式缓存创建计费为输入单价 100%（非 125%），且 kimi-k3 不返回按 TTL 统计的创建缓存明细，与 Qwen4 系列存在差异。

## 使用方式

### 前提条件

1. 获取并配置 API Key（建议存入环境变量 `DASHSCOPE_API_KEY`，避免硬编码）。API Key 与地域强绑定。
2. 安装 OpenAI SDK 或 DashScope SDK。
3. 确认接入域名：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`，将 `{WorkspaceId}` 替换为业务空间 ID。子业务空间成员需管理员完成模型授权。

### 基本调用（OpenAI 兼容）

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
)
print(completion.choices[0].message.content)
```

图像输入时将 `content` 改为数组，加入 `{"type": "image_url", "image_url": {"url": ...}}` 元素即可，模型无需更换。

### 多轮对话

API 无状态，每轮需将上一轮的 assistant 回复与新的 user 提问追加到 `messages` 后再请求。长对话可结合截断、摘要、召回策略控制 Token 消耗；Responses API 可更便捷地管理会话历史。

### 流式输出

设置 `stream=True`，逐块读取 `chunk.choices[0].delta.content` 并拼接。计费与非流式完全相同；请求中断时仅计已生成部分的输出 Token。

> **注意**：据 [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md)，Qwen3 开源版、QwQ（商业版与开源版）、QVQ、Qwen3.5-Omni、Qwen3-Omni-Flash **仅支持流式调用**，非流式请求会失败。

### 工具调用协议差异

不同工具支持的接口不同，选型时需注意：

- **Function Calling**：Chat Completions / DashScope / Responses 均可，应用端执行工具后回传结果二次调用。
- **联网搜索**：Chat Completions/DashScope 用 `enable_search`；Responses/Anthropic 用 `web_search` 工具。Qwen4/Qwen3.8 系列不支持 agent/agent_max 策略。
- **网页抓取**：仅 Responses / Anthropic，且必须同时开启联网搜索，否则报 `InvalidParameter`；Anthropic 直连需在 `system` 传入客户端标识。
- **代码解释器**：Chat Completions 下仅思考模式 + 流式，且拿不到执行的代码；需要代码详情用 Responses 或 DashScope（`tool_info` 字段）。
- **文搜图 / 图搜图 / 知识检索 / MCP**：仅 Responses API。知识检索 `vector_store_ids` 当前仅支持 1 个知识库 ID；MCP 仅支持 SSE 协议、最多 10 个 Server。
- **PDF 理解**：Chat Completions / Responses / DashScope / Anthropic，`content` 中以 `type: "file"` 传入 `file_url`；`include_tool_usage: true` 可返回解析页数。

> **注意**：知识检索传入空数组或无效知识库 ID 时**不会报错**，模型会静默改用自身知识回答，务必校验 ID 有效性。

## 限制和注意事项

- **地域限制**：Qwen-Long、Qwen-Doc-Turbo、Qwen-Deep-Research、通义晓蜜对话分析、GUI-Plus 仅支持华北2（北京）地域；Qwen-MT 示例使用新加坡地域。跨地域调用需使用对应地域的 API Key 与域名。
- **SDK 限制**：Qwen-Deep-Research 仅支持 DashScope Python SDK（不支持 Java 版与 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)）且仅流式；Partial Mode 暂不支持 DashScope Java SDK；Qwen3.5 系列的 DashScope 调用需使用多模态接口，用文本接口会报 `url error`。
- **思维链密文**：`qwen4-max` 开启摘要加密后，每轮请求都需开启该功能并原样回传历史密文；密文只保存思维链，图片/视频等历史输入仍需保留。未产生思考或加密失败时密文可能缺失。
- **Qwen-Long 计费**：文件上传/存储/解析免费，但每次调用都会把引用文件的 Token 计入输入 Token。
- **Qwen-Doc-Turbo 输入方式**：文件 URL 方式仅 DashScope 协议、最多 10 个文件；文件 ID 方式仅 1 个文件；纯文本限 9,000 Token。
- **OCR 输出长度**：`qwen-vl-ocr` 的 `max_tokens` 默认 4096，调高至 4097~8192 需联系商务申请。
- **GUI-Plus System Prompt**：`gui-plus` 与 `gui-plus-2026-02-26` 的系统提示词不可共用，未按推荐使用会影响输出。
- **缓存标记混用**：同一请求中 `prompt_cache_breakpoint` 与 `cache_control` 只能选一种；缓存创建发生在模型响应之后，建议首个请求完成后再尝试命中。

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


