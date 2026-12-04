# 函数调用与工具集成

函数调用（Function Calling）是指大语言模型根据用户意图，自动选择并生成结构化的工具调用请求，由开发者执行后将结果回传模型完成最终回复的能力。百炼平台在 API 层、Agent 应用层和插件生态中均提供了工具集成支持，使模型能够与外部系统交互，实现超越纯文本生成的任务执行能力。

---

## 在不同场景中的使用方式

### 1. API 直接调用（Chat Completions / DashScope）

通过 OpenAI 兼容的 Chat Completions 接口或 DashScope 原生接口，开发者在请求体中传入 `tools` 参数声明可用函数列表。模型判断需要调用工具时，返回包含函数名和参数的结构化响应（而非直接生成文本），开发者执行函数后将结果以 `role: tool` 消息回传，模型据此生成最终回答。

**典型流程：**

```text
用户消息 → 模型返回 tool_calls（函数名 + 参数 JSON）
→ 开发者执行函数 → 将结果作为 tool message 回传
→ 模型生成最终回复
```

适用模型：Qwen 商业版/开源版、DeepSeek、Kimi、GLM、MiniMax 等支持 Function Calling 的模型。

### 2. Responses 接口（内置工具）

Responses 接口提供平台托管的内置工具（联网搜索、代码解释器、网页提取），无需开发者自行编排工具链。平台自动管理对话历史和工具调用循环，适合需要快速集成搜索或代码执行能力的场景。

> **注意**：内置工具仅在 Responses 接口中可用，Chat Completions 接口不支持直接使用这些内置工具。Responses 接口对模型有特定要求，非列表内的模型仅有基础兼容能力。

### 3. Agent 应用（Managed Agent / Flow Agent）

在百炼控制台创建 Agent 时，通过配置 `tools` 列表声明可调用的函数及其参数 Schema。Agent 运行时自动进行多步推理，根据用户意图选择工具、执行调用、处理结果，支持多轮工具调用链路。

- **Managed Agent**：平台托管生命周期，工具调用由平台调度执行。
- **Flow Agent**：基于 LLM 的流程编排，适用于多步骤任务流中的工具串联。
- **Harness Agent**：沙箱环境执行，提供隔离的工具运行空间。

### 4. 官方插件与自定义插件

百炼应用中心提供六款官方插件：

| 插件 | 能力 |
|------|------|
| Python 代码解释器 | 执行 Python 代码 |
| 计算器 | 数学运算 |
| 图片生成 | 文生图 |
| 夸克搜索 | 联网信息检索 |
| 生成二维码 | 二维码生成 |
| GitHub 搜索 | 代码仓库检索 |

自定义插件遵循协议将函数定义传给模型，模型学习参数后返回完整调用结果。**限制**：自定义插件调用时仅支持 `authorization` Header 透传，不支持其他自定义 Header。

### 5. Agent Store（MCP 与 Skill）

Agent Store 提供两类可复用的工具资源：

- **MCP（Model Context Protocol）**：标准化 Agent 与外部工具/数据源的交互协议，用于接入符合 MCP 规范的外部服务。
- **Skill**：可插拔的技能组件，为 Agent 提供即插即用的能力扩展。

开发者可在控制台 Store 模块中浏览并集成到 Agent 应用。

### 6. 意图理解模型的轻量级工具选择

`tongyi-intent-detect-v3` 模型提供百毫秒级的意图解析与函数选择能力。在 INTENT_MODE 下，模型返回结构化标签：

```text
<tags>[function call, json response]</tags>
<tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call>
<content></content>
```

适用于需要在极低延迟下完成工具路由的场景（如前置意图分发层），需自行用正则解析返回内容。上下文限制 8,192 Token，最大输出 1,024 Token。

---

## 关键参数与配置

### tools 参数结构（OpenAI 兼容格式）

```json
{
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "get_current_weather",
        "description": "获取指定城市的当前天气",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {
              "type": "string",
              "description": "城市名称"
            }
          },
          "required": ["location"]
        }
      }
    }
  ]
}
```

### 核心配置项

| 参数 | 说明 |
|------|------|
| `tools` | 工具/函数定义列表，每个工具包含 name、description 和 parameters（JSON Schema） |
| `tool_choice` | 控制模型是否必须调用工具（`auto` / `none` / 指定函数名） |
| `messages` 中的 `role: tool` | 回传工具执行结果时使用，需携带对应的 `tool_call_id` |
| `stream` | [流式输出](streaming-output.md)时工具调用的增量返回需按 SSE 协议拼接 |
| `model` | 需选择支持 Function Calling 的模型版本 |

### DashScope 原生接口差异

DashScope 接口使用 `input.messages` 而非顶层 `messages`，工具相关参数的命名和嵌套结构与 [OpenAI 兼容接口](openai-compatible-api.md)存在差异，具体以各接口文档为准。

---

## 注意事项与最佳实践

1. **Schema 严格性**：工具的输入输出必须严格遵循 JSON Schema 定义，字段类型不匹配或缺少必填字段会导致调用失败。
2. **模型能力差异**：不同模型版本的 Function Calling 表现存在差异，复杂工具链建议使用 `qwen-max` 等高能力模型。
3. **安全边界**：生产环境需防范提示词注入攻击，避免模型被诱导调用非预期工具；对工具执行结果做校验后再回传。
4. **上下文管理**：多轮工具调用会快速消耗 context window，需设计历史截断策略，避免超出模型上下文限制。
5. **接口功能不对等**：Chat Completions 支持自定义 function calling；Responses 支持内置工具；两者不可混用。选择接口时需明确工具集成需求。
6. **第三方框架集成**：通过 LangChain（Python / JavaScript / Java）等框架接入时，工具定义格式需适配框架的 Tool 抽象层，底层仍走百炼 [OpenAI 兼容接口](openai-compatible-api.md)。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [agent development](../guides/agent-development.md)
- [agent store](../guides/agent-store.md)
- [more models](../api/more-models.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [application support](../guides/application-support.md)


