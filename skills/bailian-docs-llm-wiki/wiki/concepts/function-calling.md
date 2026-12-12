# 函数调用（Function Calling）

函数调用是让模型在对话过程中输出结构化的工具调用请求（函数名 + JSON 参数），由应用侧执行后把结果回传给模型继续生成的一种能力。它是百炼平台上连接「模型推理」与「业务系统 / 外部数据」的标准机制，也是 Agent、视觉 Agent、实时语音助手等场景的执行基础。

## 基本工作流

1. **声明工具**：请求中通过 `tools` 传入函数定义（名称、描述、JSON Schema 参数）。
2. **模型决策**：模型判断需要调用工具时，不返回自然语言答案，而返回 `tool_calls`（函数名 + `arguments` JSON 字符串）。
3. **应用执行**：开发者在自己的服务里执行函数，模型本身不执行任何代码。
4. **回传结果**：把执行结果作为工具消息追加到 `messages`，再次请求模型。
5. **生成回复**：模型基于工具结果输出最终答案；必要时可多轮循环。

> 例外：Responses 接口的内置工具（联网搜索、代码解释器、网页抽取）以及 Managed Agents 的内置工具由**服务端执行**，无需应用侧回传结果。

## 在百炼各场景中的使用

### 文本生成接口

四套接口（OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages、DashScope）共享同一套 API Key 与模型名，均支持工具调用，差异在参数命名与内置工具能力：

| 接口 | 工具声明位置 | 特点 |
| --- | --- | --- |
| Chat Completions | `tools` | 覆盖面最广，可直接复用 OpenAI SDK 与第三方工具生态 |
| Responses | `tools` | 自定义函数 + 平台内置工具；服务端管理上下文，减少手工回传 |
| Anthropic Messages | `tools` | 迁移 Anthropic 应用，支持思考与工具调用 |
| DashScope | `parameters.tools` | 参数与功能集最完整 |

### 视觉理解

- 仅 `qwen3-vl-plus`（**华北2·北京**）与 `gui-plus-2026-02-26` 快照支持 Function Calling，可用于视觉 Agent（看图 → 调工具 → 执行）。
- `qwen-vl-ocr`、`qwen3.5-ocr`、`gui-plus` 稳定版在所有地域**均不支持**函数调用。
- 同一模型跨地域能力不一致：`qwen3-vl-plus` 在新加坡、法兰克福、弗吉尼亚、中国香港均不支持 Function Calling，但结构化输出全地域可用。**只需固定 JSON 时用结构化输出替代函数调用**，可避免地域限制。

### 实时语音对话（Qwen-Audio）

- Qwen-Audio Realtime 系列（3.1 / 3.0 的 plus 与 flash）均支持 Function Calling，3.1 realtime 可与 `enable_search` 联网搜索同时启用。
- `qwen-audio-3.1-live` 通过 `session.tools` 声明前台函数，并区分两种任务委派模式：
  - **Client 模式**：应用侧执行任务，模型负责对话与进度播报；
  - **Responses 模式**：由百炼调用 `session.delegation.responses.model` 指定的后台模型（如 `qwen4-max`），后台模型 Token 另行计费。
- 注意区分连接 URL 的 `model=qwen-audio-3.1-live`（服务入口）与 `session.model`（实际对话模型）。

### Agents API 与 Managed Agents

- **Agents API**：Agent 对象的 `tools` 数组支持 `function`、`mcp`、`web_search`、`automations` 等类型。Agent 接口只保存配置，实际调用在 Session 侧发生。
- **Managed Agents**：函数调用被平台化为内置工具（`bash`、`read`/`write`/`edit`、`glob`/`grep`、`web_search`/`web_fetch`、`todo_write` 等）与 MCP 工具，在托管沙箱中执行，事件持久化并通过 SSE 推送。多智能体编排工具（`create_agent`、`wait_for_agents`、`submit_result` 等）由平台自动注入，**不需要在 `tools` 中声明**。
- 纯 LLM、无工具调用的 Session 可不绑定 `environment_id`；需要 bash / 文件读写时才需要沙箱。

### 框架集成

LangChain / LangChain4j 中通过 `ChatOpenAI`（改 `base_url`、`api_key`、`model` 三要素）或 `ChatTongyi` 使用百炼模型，工具绑定沿用框架自身的 tool / function 抽象，无需改写业务代码。

### 意图理解（非标准函数调用）

`tongyi-intent-detect-v3` 用于百毫秒级的前置路由，**不使用标准 `tools` 参数**：把工具 JSON 数组写进 System Message 并以 `Response in INTENT_MODE.` 结尾，返回的是带标签的纯文本：

```text
<tags>[function call, json response]</tags>
<tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call>
<content></content>
```

需正则提取三段后对 `tool_call` 做 `json.loads`，并对未命中标签的情况做兜底。它输出的是「调用意图」，不能直接当作 OpenAI `tool_calls` 结构消费。

## 关键参数与配置

### 函数定义（通用）

| 字段 | 说明 |
| --- | --- |
| `type` | 固定 `function`（Agents API 中为 `function` 工具项） |
| `name` | 函数名；同一 Agent 内不可重复 |
| `description` | 功能描述，直接影响模型选择工具的准确率；Agents API 中可为 `null` |
| `parameters` | JSON Schema，**必须声明 `type: object`**，逐字段写明类型、必填与取值范围 |

```python
tools = [{
    "type": "function",
    "function": {
        "name": "get_current_weather",
        "description": "查询指定城市的实时天气",
        "parameters": {
            "type": "object",
            "properties": {"location": {"type": "string", "description": "城市名"}},
            "required": ["location"],
        },
    },
}]
```

### 实时语音（session.update）

| 字段 | 说明 |
| --- | --- |
| `session.tools` | 前台函数数组，`type=function` + JSON Schema `parameters` |
| `session.delegation.type` | `client` 或 `responses` |
| `session.delegation.responses.model` | Responses 模式必填，指定后台任务模型 |
| `session.instructions` | 填写则**覆盖**内置提示词，影响工具触发行为 |

### 与结构化输出的关系

Agents API 中 `text.format.type = json_schema` **只约束最终输出，不影响 Function 调用**；两者可并存。若业务仅需固定 JSON 而不需要执行外部动作，优先用结构化输出，成本与地域限制都更低。

## 开发者注意事项

- **先查地域能力表**：函数调用是「按模型 × 地域」开关的能力，海外地域常缺失。跨境部署前务必核对目标地域是否支持，否则应改用结构化输出或做跨地域路由。
- **API Key 按地域绑定**，跨地域调用返回 401；接入地址推荐使用业务空间专属域名 `https://{WorkspaceId}.<region-id>.maas.aliyuncs.com`。
- **配置可保存 ≠ 执行时生效**：Agents API 的部分字段（如 `verbosity`）配置层接受多种取值，Session 执行侧却有限制。新增工具配置后建议小流量验证。
- **模型必须支持工具调用**：OCR 系列、GUI 稳定版、以及部分三方直供模型不具备该能力，传入 `tools` 不会得到预期结果。
- **工具描述即 Prompt**：`description` 与参数说明写得越明确，误调用和参数幻觉越少；参数尽量用枚举与 `required` 收紧。
- **执行侧安全**：模型只产出调用请求，实际执行、鉴权、幂等与超时控制全部由应用负责；MCP `http` 配置的 `headers` 中不要放密钥。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [get started with models model list visual understanding](../guides/get-started-with-models-model-list-visual-understanding.md)
- [get started with models model list speech to speech](../guides/get-started-with-models-model-list-speech-to-speech.md)
- [realtime api directory qwen audio live api directory](../api/realtime-api-directory-qwen-audio-live-api-directory.md)
- [openai compatible agents api openai compatible agents api agent](../api/openai-compatible-agents-api-openai-compatible-agents-api-agent.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [more models](../api/more-models.md)


