# model experience text generation model

百炼文本生成模型以 `messages`（system / user / assistant）为输入，输出文本，覆盖内容创作、对话、摘要、代码生成等场景。千问 Plus / Max / Flash 已统一支持文本、图像、视频输入，无需仅因输入含图片就切换到 VL 模型。本页汇总模型选型、关键参数、调用方式与常见限制。

## 模型选择

参见 [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md)：

| 取向 | 模型 | 说明 |
| --- | --- | --- |
| 效果优先 | `qwen4-max` | 推理与理解能力最强，支持思维链摘要/加密、Partial Mode、PDF 理解 |
| 均衡 | `qwen3.7-plus` | 能力与成本兼顾 |
| 成本优先 | `qwen3.8-flash` | 上线前需验证效果 |
| 第三方 | `kimi-k3`（长程编程）、`glm-5.3`（编程/Agent） | 输入模态、功能、地域以各自模型文档为准 |

专项模型（详见 [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md)）：Qwen-MT（翻译）、Qwen-Long（长文档）、Qwen-Character（角色扮演）、Qwen-Doc-Turbo（数据挖掘）、Qwen-Deep-Research（研究报告）、Tongyi-Xiaomi-Analysis（对话分析）、GUI-Plus（界面交互）、Qwen-OCR（文字提取）。

> **注意**：[代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) 已建议改用最新通用模型（如 `qwen4-max`），新项目不建议再选 Qwen-Coder 系列。

## 核心能力与关键参数

| 能力 | 关键参数 | 要点 |
| --- | --- | --- |
| 深度思考 | `enable_thinking`（true/false） | 混合思考模式可按请求开关；部分模型为"仅思考模式"，无法关闭。思考内容在 `reasoning_content` |
| 思维链摘要与加密 | `thinking_display="summarized"`、`preserve_thinking=true` | 仅 `qwen4-max`；返回摘要 + 密文（`encrypted_content`），多轮需原样回传密文 |
| 流式输出 | `stream=true`、`stream_options={"include_usage": true}` | SSE，正文在 `choices[0].delta.content`，以 `data: [DONE]` 结束 |
| 结构化输出 | `response_format={"type":"json_object"}` 或 `{"type":"json_schema","json_schema":{...,"strict":true}}` | JSON Object 模式提示词必须含 "JSON"；Schema 模式严格约束结构，支持模型较少 |
| 前缀续写 | 末条消息 `role="assistant"` + `"partial": true` | 代码补全场景；多数模型仅非思考模式支持 |
| 上下文缓存 | `prompt_cache_breakpoint={"mode":"explicit"}`（旧写法 `cache_control={"type":"ephemeral"}`） | 显式缓存命中确定；不设置参数则走隐式缓存 |
| 工具调用 | `tools`（Responses）/ `enable_search`、`enable_code_interpreter`（Chat Completions） | 见下节 |
| 翻译 | `translation_options={"source_lang":..., "target_lang":...}` | Qwen-MT 专用，`source_lang` 可设 `auto` |

非 OpenAI 标准参数（`enable_thinking`、`enable_search`、`translation_options` 等）在 Python SDK 中通过 `extra_body` 传入，Node.js SDK 作为顶层参数，DashScope 通过 `parameters` 传入。

### 深度思考与思维链

[深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md) 中，Chat Completions 与 DashScope 需 `enable_thinking=true`；Responses / Anthropic Messages 使用各自的 reasoning / thinking 参数。开启 [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md) 后不再返回明文思维链，各协议字段对应关系：

| 接口 | 开启参数 | 摘要字段 | 密文字段 |
| --- | --- | --- | --- |
| Chat Completions | `thinking_display="summarized"` | `message.reasoning_content` | `message.encrypted_content` |
| Responses | `reasoning.summary="auto"` | `summary[].text` | `encrypted_content` |
| Anthropic Messages | `thinking.display="summarized"` | `thinking` | `signature` |
| DashScope | `parameters.thinking_display="summarized"` | `output.choices[i].message.reasoning_content` | 同层级 `encrypted_content` |

密文只保存思维链，图片/视频等历史输入仍需自行保留；多段思考或工具调用时，每段密文随所属 assistant 消息分别保存。

### 工具调用

入口见 [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md)。

- **Function Calling**：应用侧执行函数，两次模型调用完成闭环（工具清单 → 工具指令 → 执行 → 回传结果 → 最终回复）。
- **联网搜索**：Chat Completions/DashScope 用 `enable_search=true` + `search_options`（turbo / max / agent / agent_max）；Responses/Anthropic 用 `web_search` 工具。
- **代码解释器**：Responses 用 `tools=[{"type":"code_interpreter"}]`；Chat Completions/DashScope 用 `enable_code_interpreter=true`，且必须思考模式 + 流式。
- **网页抓取**：必须与联网搜索同时开启，否则报 `The web_extractor tool must be executed with web_search tool.`
- **文搜图 / 图搜图 / 知识检索 / MCP**：仅 Responses API，工具类型分别为 `web_search_image`、`image_search`、`file_search`、`mcp`。

> **注意**：[联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) 中 Qwen4、Qwen3.8 系列**不支持** `enable_search` 的 agent / agent_max 策略（Qwen3.7 及更早支持）；GLM、Kimi 系列只能通过 Responses / Anthropic 的 `web_search` 工具使用搜索。

> **注意**：[代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) 明确 Chat Completions 与 DashScope 仅支持 `qwen3.5-plus` 和 `qwen3-max`（思考模式），而 Responses API 示例使用 `qwen4-max`。在 Chat Completions 上对 `qwen4-max` 开启该参数前请先验证；此外 Chat Completions 无法获取执行的代码内容，需用 Responses 或 DashScope（`tool_info`）。

### 上下文缓存

[上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) 与 [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md)：

| 项目 | 显式缓存 | 隐式缓存 |
| --- | --- | --- |
| 命中确定性 | 前缀完全相同且在有效期内即命中 | 不保证命中，无法关闭 |
| 创建计费 | 约输入单价 125%（Qwen4，5m） | 100% |
| 命中计费 | 约输入单价 10% | 约输入单价 20% |
| 最小 Token | 1024 | 1024（仅具备命中条件） |
| 有效期 | 默认 5 分钟，命中重置；可选 1 小时 | 系统定期清理 |

用法要点：断点标记所在消息的 `content` 必须为数组形式；单次请求最多 4 个断点，系统从断点向前回溯最多 20 个 content 块；缓存创建发生在模型响应之后，建议首个请求完成后再命中；把固定内容放前面、变化内容放断点之后。显式与隐式互斥，单请求只能用一种。

> **注意**：新接入推荐 `prompt_cache_breakpoint`，`cache_control` 仅为兼容保留，**同一请求中不要混用两者**。另计费比例按模型不同：`kimi-k3.1-pro`、`kimi-k3` 创建缓存（5m）为输入单价 100%、命中 10%，与 Qwen4 的 125% 不同；`kimi-k3` 不返回按 TTL 统计的创建明细。

## 使用方式

### 前提

1. 获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`（各地域 API Key 不同，与 `base_url` 地域必须一致）。
2. 安装 OpenAI SDK 或 DashScope SDK。
3. 子业务空间成员需由超级管理员完成模型授权。

### 接入地址

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

`{WorkspaceId}` 为业务空间 ID，各地域域名不同。Anthropic 兼容路径为 `/apps/anthropic/v1/messages`，DashScope 为 `/api/v1`。

> **注意**：[长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) 的示例仍使用旧域名 `https://dashscope.aliyuncs.com/compatible-mode/v1`，与其他文档的 `{WorkspaceId}.{region}.maas.aliyuncs.com` 形式不一致，新代码请统一使用后者。

### 基本调用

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
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "请介绍一下自己"},
    ],
    stream=True,
    stream_options={"include_usage": True},
    extra_body={"enable_thinking": False},
)
```

多模态输入把 `content` 改为数组，元素类型 `image_url` / `file`（PDF 用 `file.file_url`）/ `text`，参见 [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md)。

### 多轮对话

API 无状态，不保存历史。每轮需把用户提问与模型回复追加进 `messages` 并整体回传，配合截断、摘要、召回控制 Token 消耗；Responses API 可更便捷地维护会话。详见 [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md)。

### 流式输出

[流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md) 计费与非流式一致；请求中断时仅计算服务端收到终止前已生成的输出 Token。拼接片段建议用列表暂存后 `join`。

> **注意**：Qwen3 开源版、Qwen3.5-Omni、Qwen3-Omni-Flash **仅支持流式**调用；`qwen-deep-research` 同样仅支持流式。

## 专项模型的调用差异

| 模型 | 协议/地域限制 | 关键约束 |
| --- | --- | --- |
| Qwen-Long | 仅北京 | 先上传文件取 `file-id`，在 `system` 中引用；1000 万 Token 上下文；上传/解析免费，但**每次调用**引用文件的 Token 都计入输入 |
| Qwen-MT | — | `messages` 有且仅有一条 `user` 消息；支持 92 语种、术语干预、领域提示、记忆库 |
| Qwen-Doc-Turbo | 仅北京 | 文件 URL 最多 10 个、最大输入 253k Token，**仅 DashScope**；文件 ID 仅 1 个；纯文本 ≤ 9,000 Token |
| Qwen-Deep-Research | 仅北京 | 仅 DashScope SDK（不支持 Java 版、不支持 OpenAI 兼容）；两步工作流：先澄清研究方向，再执行搜索生成报告 |
| Qwen-Character | 北京 / 新加坡规格不同 | 支持 session 缓存，命中按隐式缓存计费 |
| Tongyi-Xiaomi-Analysis | 仅北京、仅中文 | flash 用于抽取/分类，pro 用于复杂质检与多轮深度分析；建议对话格式 `[轮次] 角色：内容` |
| GUI-Plus | 仅北京 | 推荐 `gui-plus-2026-02-26`；两代模型的 System Prompt **不可共用** |
| Qwen-OCR | — | 推荐 `qwen3.5-ocr`；`qwen-vl-ocr` 的 `max_tokens` 默认 4096，调至 4097~8192 需联系商务申请 |

## 限制与注意事项

- **地域强绑定**：API Key、`base_url`、模型可用性三者需一致；Qwen-Long、Qwen-Deep-Research、Qwen-Doc-Turbo、GUI-Plus、对话分析仅北京可用。
- **仅 Responses API 的工具**：文搜图、图搜图、知识检索、MCP 支持 Qwen3.5 及以后版本的 Max/Plus/Flash 与开源模型，**`qwen3.6-27b` 除外**。
- **知识检索**：`vector_store_ids` 当前仅支持 1 个知识库 ID；传入空数组或无效 ID 时工具静默失效，模型直接用自身知识回答且不报错。
- **MCP**：支持 Streamable HTTP / SSE，最多 10 个 Server。
- **网页抓取（Anthropic 兼容）**：用 SDK/HTTP 直调时须在 `system` 传入 `x-anthropic-billing-header: cc_entrypoint=cli;`，否则不生效；工具 `type` 的日期后缀无需固定。
- **PDF 理解**：支持 `qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-max(-0902)`、`qwen3.8-flash`、`qwen3.8-27b`、`kimi-k3.1-pro`；`qwen3.8-27b` 仅北京地域的 Chat Completions / DashScope。需 `include_tool_usage=true` 才返回解析页数。
- **结构化输出**：许多老模型仅在**非思考模式**下支持；JSON Object 模式缺少 "JSON" 关键词会报 400（Responses 的 `text.format` 同样如此）。
- **Partial Mode**：暂不支持 DashScope Java SDK；多数千问系列仅非思考模式支持。
- **DashScope 接口形态**：Qwen3.5 系列的 DashScope 调用走多模态接口（`client.multimodal.chat.create`），沿用文本接口示例会报 `url error`。
- **批量推理**：大批量、非实时请求可改用批量推理降低成本。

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
- [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/tool-calls)
- [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-function-calling)
- [联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search)
- [代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code-interpreter)
- [网页抓取](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) · [官网](https://help.aliyun.com/zh/model-studio/web-extractor)
- [图搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) · [官网](https://help.aliyun.com/zh/model-studio/image-search)
- [知识检索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) · [官网](https://help.aliyun.com/zh/model-studio/file-search)
- [文搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-image)
- [MCP](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp)
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)


