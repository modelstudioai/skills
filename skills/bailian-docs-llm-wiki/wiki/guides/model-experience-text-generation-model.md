# model experience text generation model

百炼文本生成模型以 `messages` 数组作为输入、以文本作为输出，覆盖内容创作、对话、摘要、代码生成、信息抽取等场景。当前主力模型（Qwen4-Max、Qwen3.7-Plus、Qwen3.8-Flash）已统一支持文本、图像、视频输入，无需仅因输入含图片就切换到 VL 模型。本文汇总模型选型、关键参数、API 调用方式以及各类功能的地域与协议限制。

## 模型选择

### 通用模型

据[文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md)，Plus / Max / Flash 三条产品线均可接收文本、图像和视频并以文本回答：

| 取向 | 模型 | 说明 |
| --- | --- | --- |
| 效果优先 | `qwen4-max` | 推理与理解能力最强，支持思维链摘要与加密、显式缓存、PDF 理解 |
| 均衡 | `qwen3.7-plus` | 能力与成本兼顾，支持 agent 联网搜索策略 |
| 成本优先 | `qwen3.8-flash` | 上线前需验证效果是否满足需求 |
| 第三方（长程编程） | `kimi-k3`、`kimi-k3.1-pro` | 支持显式缓存（TTL 可选 1h） |
| 第三方（编程/Agent） | `glm-5.3` | 联网搜索仅通过 Responses / Anthropic 协议 |

### 专项模型

针对特定任务优化的模型见[专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md)：

| 任务 | 模型 | 关键特性 |
| --- | --- | --- |
| 长文档 | `qwen-long` | 1000 万 Token 上下文，先上传文件取 `file-id`，再在 `system` 消息中引用 |
| 翻译 | `qwen-mt-flash` 等 | 92 语种互译，`translation_options` 配置源/目标语种、术语干预 |
| 角色扮演 | `qwen-plus-character`、`qwen-flash-character` | 人设还原、话题推进；支持 session 缓存 |
| 数据挖掘 | `qwen-doc-turbo` | 结构化抽取、分类打标、摘要，支持 PPT 生成 |
| 深入研究 | `qwen-deep-research` | 两步工作流：先澄清研究范围，再多轮搜索生成报告 |
| 对话分析 | `tongyi-xiaomi-analysis-flash/pro` | 质检、场景分类、满意度判定，仅中文 |
| 界面交互 | `gui-plus-2026-02-26` | 截图 + 指令 → GUI 操作，需使用官方推荐 System Prompt |
| 文字提取 | `qwen3.5-ocr`、`qwen-vl-ocr` | 文档解析、文字定位、表格/公式识别 |
| 代码 | Qwen-Coder 系列 | 见下方注意事项 |

> **注意**：[代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md)已明确"推荐使用最新的通用模型替代 Qwen-Coder"，新项目应优先选择 `qwen4-max` / `qwen3.7-plus`；Qwen-Coder 文档中的 `qwen3-coder-flash` 示例属于存量用法。

## 请求结构与关键参数

### messages

输入由消息对象数组构成（详见[概述](../../raw/model-user-guide/model-experience/text-generation-model/text-generation.md)）：

- `system`：角色定位与行为约束，可选，缺省为 `You are a helpful assistant`，建议显式设定。
- `user`：用户输入。多模态时 `content` 为数组，元素类型包括 `text`、`image_url`、`file`（PDF）等。
- `assistant`：模型回复；多轮对话中需回传历史 assistant 消息。

### 常用参数速查

| 参数 | 作用 | 备注 |
| --- | --- | --- |
| `model` | 模型名 | 与地域、协议支持范围强相关 |
| `stream` / `stream_options` | 流式输出 / 返回用量 | `stream_options={"include_usage": true}` 时最后一个数据块含 Token 统计 |
| `enable_thinking` | 开关混合思考模式 | 非 OpenAI 标准参数，Python SDK 需放入 `extra_body` |
| `thinking_display` / `preserve_thinking` | 思维链摘要+加密 / 回传密文续推 | 仅 `qwen4-max` |
| `response_format` | 结构化输出 | `{"type":"json_object"}` 或 `{"type":"json_schema","json_schema":{...,"strict":true}}`；Responses API 改用 `text.format` |
| `partial` | 前缀续写 | 置于最后一条 `assistant` 消息上 |
| `enable_search` / `search_options` | 联网搜索及策略 | 策略：turbo / max / agent / agent_max |
| `enable_code_interpreter` | 代码解释器 | Chat Completions / DashScope 用法，需思考模式 + 流式 |
| `tools` | 内置工具与 MCP | Responses / Anthropic 协议 |
| `cache_control` / `prompt_cache_breakpoint` | 显式缓存断点 | 二者不可混用 |
| `translation_options` | 翻译配置 | Qwen-MT 专用 |
| `include_tool_usage` | 返回工具用量明细 | 如 PDF 解析页数 `x_tools.pdf_page_parser.count` |
| `max_tokens` | 最大输出长度 | 部分模型默认 4096，需显式调高 |

## 使用方式

### 接入地址与鉴权

1. 获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；API Key 与地域强绑定。
2. 安装 OpenAI 或 DashScope SDK（或直接用 HTTP）。
3. `base_url` 形如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`，`{WorkspaceId}` 为业务空间 ID，各地域域名不同。
4. Anthropic 兼容路径为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/apps/anthropic/v1/messages`。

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

> **注意**：[长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md)的文件上传示例仍使用旧域名 `https://dashscope.aliyuncs.com/compatible-mode/v1`，与其他文档统一使用的 `{WorkspaceId}.{region}.maas.aliyuncs.com` 形式不一致。新接入请按业务空间域名编写 `base_url`。

### 流式输出

基于 SSE：设置 `stream=true`，正文位于 `choices[0].delta.content`，需客户端拼接，以 `data: [DONE]` 结束；非流式则一次性返回 `choices[0].message.content`。计费规则与非流式一致，请求中断时只计算已生成部分的输出 Token。参见[流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md)。

> **注意**：Qwen3 开源版、Qwen3.5-Omni、Qwen3-Omni-Flash **仅支持流式**调用；`qwen-deep-research` 同样仅支持流式。

### 多轮对话

API 无状态，不保存历史。每轮需把用户新提问与模型回复追加进 `messages` 再发起请求，并结合截断、摘要、召回控制 Token 消耗。Responses API 提供更便捷的多轮机制（Session）。多模态历史的 `content` 数组结构需原样保留。

### 深度思考与思维链

- **混合思考模式**：`enable_thinking=true/false` 按请求切换；**仅思考模式**无法关闭。
- 思考内容在 `reasoning_content`，回答在 `content`。
- `qwen4-max` 可开启思维链摘要与加密：Chat Completions 用 `thinking_display="summarized"`，摘要在 `message.reasoning_content`、密文在 `message.encrypted_content`；续推时设 `preserve_thinking=true` 并原样回传历史密文。Responses 用 `reasoning.summary="auto"`，Anthropic 用 `thinking.display="summarized"`（密文字段为 `signature`）。
- 每轮请求都需开启该功能；密文只保存思维链，图片/视频等历史输入仍需自行保留；多段思考或工具调用时，每段密文随所属 assistant 消息分别保存。

> **注意**：[深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md)指出 Qwen3.5 系列的 DashScope API 采用多模态接口，直接用文本接口示例会报 `url error`，需改用 `client.multimodal.chat.create`。

### 结构化输出

两种模式（详见[结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md)）：

| 特性 | JSON Object | JSON Schema |
| --- | --- | --- |
| 输出有效 JSON | 是 | 是 |
| 严格遵循 Schema | 否 | 是（`strict: true`） |
| 提示词要求 | **必须**包含 "JSON"（不区分大小写） | 无需，但建议说明 |
| 模型覆盖 | Qwen 大部分模型、Kimi、GLM、DeepSeek、Stepfun | 仅部分模型 |

JSON Object 模式缺少 "JSON" 关键词会报错：`'messages' must contain the word 'json' in some form...`；Responses API 下同样返回 400。多数模型标注"非思考模式"，即开启思考后不支持结构化输出。

### 前缀续写（Partial Mode）

将 `messages` 最后一条消息设为 `role: "assistant"`，`content` 填入前缀并加 `"partial": true`，模型从该前缀继续生成，适用于代码补全、文本续写。支持 Qwen4-Max、千问 Max/Plus/Flash/Turbo（非思考模式）、Coder、Math、部分开源系列及 Qwen3-VL、Kimi 等；**暂不支持 DashScope Java SDK**。

### 上下文缓存

| 项目 | 显式缓存 | 隐式缓存 |
| --- | --- | --- |
| 开启方式 | 主动标记断点 | 自动，无法关闭 |
| 命中确定性 | 前缀完全相同且在有效期内即命中 | 不保证 |
| 创建计费 | 通常输入单价 125% | 100% |
| 命中计费 | 通常输入单价 10% | 通常输入单价 20% |
| 最小 Token | 1024 | 1024（仅具备命中条件） |
| 有效期 | 默认 5 分钟（命中重置）；kimi-k3/k3.1-pro 可选 1 小时 | 系统定期清理 |

- 两者互斥，单请求只能用一种；最少 1024 Token；单请求最多 4 个缓存标记；系统从断点向前回溯最多 20 个 `content` 块寻找最长匹配前缀。
- 缓存创建发生在模型响应之后，建议首个请求完成后再尝试命中。
- 把固定内容（系统提示词、工具说明、参考文档）放前面、变化内容放断点之后可提高命中率；缓存仅在同一用户请求间复用。
- Qwen4 系列与 kimi-k3/k3.1-pro 支持自动缓存与 TTL（`5m`/`1h`），新接入推荐 `prompt_cache_breakpoint: {"mode":"explicit"}`（`content` 需为数组形式），旧 `cache_control: {"type":"ephemeral"}` 继续兼容。

> **注意**：同一请求中只能使用 `prompt_cache_breakpoint` 与 `cache_control` 之一。另外计费比例并非统一：[显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md)说明 kimi-k3.1-pro / kimi-k3 创建缓存（5m）为输入单价 **100%**，而[上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md)概述中的 125% 是 Qwen 系列的口径；kimi-k3 还不返回按 TTL 统计的创建缓存明细。

### 工具调用

工具清单见[工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md)。

| 工具 | 启用方式 | 协议限制 |
| --- | --- | --- |
| Function Calling | `tools` 中声明函数，应用端执行后回传结果再二次调用 | Chat Completions / DashScope / Responses 等，覆盖模型最广 |
| 联网搜索 | `enable_search: true` + `search_options`；或 `tools` 加 `web_search` | 前者用于 DashScope/Chat Completions，后者用于 Responses/Anthropic |
| 网页抓取 | `tools` 同时加 `web_search` + `web_extractor`（Anthropic 为 `web_fetch`） | 仅 Responses / Anthropic |
| 代码解释器 | `tools` 加 `code_interpreter`；或 `enable_code_interpreter: true` | 见下方说明 |
| 文搜图 / 图搜图 | `tools` 加 `web_search_image` / `image_search` | 仅 Responses；图搜图 `input` 必须含 `input_image` |
| 知识检索 | `tools` 加 `file_search` + `vector_store_ids` | 仅 Responses，当前只支持 1 个知识库 ID |
| MCP | `tools` 加 `type: "mcp"` 及 server 信息 | 仅 Responses；Streamable HTTP / SSE，最多 10 个 Server |
| PDF 理解 | `content` 中传 `type: "file"` + `file_url` | Chat Completions / Responses / DashScope / Anthropic |

要点：

- **Function Calling 流程**：发送问题+工具清单 → 模型返回函数名与入参 JSON → 应用端执行 → 将结果加入 `messages` 二次调用 → 得到自然语言回复。
- **联网搜索策略差异**：Qwen4、Qwen3.8 系列支持 `turbo/max`，**不支持** `agent/agent_max`；Qwen3.7、Qwen3.6 系列两者皆支持；GLM、Kimi 在 Chat Completions 下不支持联网搜索，只能通过 Responses/Anthropic 的 `web_search`（glm-5.2/5.3、kimi-k3/k3.1-pro）。
- **网页抓取**必须与联网搜索同时开启，否则报 `InvalidParameter: The web_extractor tool must be executed with web_search tool.`；建议同时开 `code_interpreter` 并开启思考模式。通过 Anthropic SDK/HTTP 直调时，需在 `system` 传入 `x-anthropic-billing-header: cc_entrypoint=cli;`，否则不生效；工具 `type` 的日期后缀由客户端版本决定，百炼按类别识别、不校验后缀。
- **知识检索**：传入空数组或无效知识库 ID 时工具静默失效，模型直接用自身知识回答且不报错，需自行校验。
- **Responses 内置工具的模型范围**：文搜图、图搜图、知识检索、MCP 均为 Qwen3.5 及后续版本的 Max/Plus/Flash 与开源模型，`qwen3.6-27b` 除外。
- **PDF 理解**支持 `qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-max(-0902)`、`qwen3.8-flash`、`qwen3.8-27b`、`kimi-k3.1-pro`；`qwen3.8-27b` 仅北京地域、仅 Chat Completions/DashScope。需 `include_tool_usage: true` 才返回解析页数。

> **注意**：代码解释器的协议支持不一致——[代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md)中 Chat Completions 与 DashScope **仅支持 `qwen3.5-plus` 和 `qwen3-max`（思考模式）**，而 Responses API 示例使用 `qwen4-max`。若需在 `qwen4-max` 上使用代码解释器或获取执行的代码内容，请走 Responses API（Chat Completions 无法获取代码信息，DashScope 通过 `tool_info` 返回）。该功能仅支持思考模式 + 流式输出。

## 限制与注意事项

**地域限制**

- 仅华北 2（北京）：`qwen-long`、`qwen-doc-turbo`、`qwen-deep-research`、`gui-plus` 系列、通义晓蜜对话分析。需使用北京地域 API Key。
- 各地域 API Key 不通用，`base_url` 必须与 API Key 地域一致；模型可用性、上下文长度与价格分地域差异较大（如 `qwen-plus-character` 北京 32K 上下文、新加坡 131K）。

**协议与 SDK 限制**

- `qwen-deep-research` 仅支持 DashScope SDK（Python），不支持 Java 版 DashScope SDK，也不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。
- Partial Mode 暂不支持 DashScope Java SDK。
- `qwen-doc-turbo` 的文件 URL 输入方式仅支持 DashScope 协议；文件 ID 方式上传用 OpenAI 接口、调用可用 OpenAI 或 DashScope。
- 非 OpenAI 标准参数（`enable_thinking`、`enable_search`、`translation_options` 等）在 Python SDK 中需通过 `extra_body` 传入，Node.js SDK 作为顶层参数；DashScope 通常放入 `parameters`。

**输入输出限制**

- `qwen-doc-turbo`：文件 URL 最多 10 个文件、文件 ID 仅 1 个，最大输入 253K Token；纯文本方式限 9,000 Token；PPT 创意模式仅支持 1 个文件。
- `qwen-vl-ocr` 的 `max_tokens` 默认 4096，调高至 4097~8192 需联系商务申请。
- `qwen-mt` 的 `messages` 有且仅有一条 `user` 消息，内容为待翻译文本；显式指定 `source_lang` 优于 `auto`。
- GUI-Plus 单图最大 16384 Token；`gui-plus` 与 `gui-plus-2026-02-26` 的 System Prompt 不可共用，推荐优先使用后者。

**计费注意**

- `qwen-long` 文件上传、存储与解析免费，但**每次调用**都会把引用文件的 Token 计入该次请求输入。
- 流式与非流式计费规则相同；缓存命中部分按折扣计费，PTU 部署命中缓存时额度按折扣系数折算。
- 结构化输出、深度思考会显著增加输出 Token（思维链），评估成本时需计入。

**工程实践建议**

- 显式设定 `system` 消息以获得更稳定的输出；对话分析场景建议将对话组织为 `[轮次] 角色：内容` 格式，并给出可执行、有优先级、含正反例的规则。
- 流式场景用列表暂存片段最后 `join`，比逐次字符串 `+=` 更高效。
- 长上下文优先评估"缓存 + 截断/摘要"组合，再考虑 Qwen-Long 的文件引用机制。

## 来源文档

- [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-model)
- [概述](../../raw/model-user-guide/model-experience/text-generation-model/text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation)
- [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-round-conversation)
- [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/vision)
- [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md) · [官网](https://help.aliyun.com/zh/model-studio/stream)
- [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/cot-summary)
- [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-thinking)
- [指定前缀续写（Partial Mode）](../../raw/model-user-guide/model-experience/text-generation-model/partial-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/partial-mode)
- [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-structured-output)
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
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)


