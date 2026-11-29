# get started with agents

Agent 是百炼平台提供的可编排、可扩展的智能体运行时，支持将大模型能力与工具调用、记忆、多步推理等能力结合，构建面向具体任务的自动化工作流。本文档指导开发者快速初始化、配置并调用 Agent，适用于基于 API 或 SDK 的集成场景。所有基础能力均依托于百炼统一的模型服务底座，需确保已开通对应模型权限。

## 支持的模型与功能

当前 Agent 运行时支持以下模型（以 `model` 参数指定）：
- `qwen-max`、`qwen-plus`、`qwen-turbo`（推荐用于高复杂度/长上下文 Agent 场景）
- `qwen2.5-72b-instruct` 等开源模型（需在控制台申请白名单）

核心功能包括：工具调用（function calling）、结构化输出（JSON mode）、会话状态管理（stateful session）、内置记忆（memory）及自定义插件接入。详细能力说明见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。

## 关键参数

调用 Agent 时必需的参数如下：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 模型 ID，必须为已授权的 Agent 兼容模型，详见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) |
| `input` | object | 是 | 用户输入，格式为 `{ "query": "..." }`；若启用工具调用，可额外传入 `tools` 数组 |
| `parameters` | object | 否 | 包含 `temperature`（默认 0.5）、`top_p`（默认 0.8）、`max_output_tokens`（默认 2048）等标准采样参数 |

> **注意**：`tools` 参数在 v3.2+ API 中已从 `input` 移至顶层 `tools` 字段，旧版文档中混用方式已过时，请以 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 中最新接口定义为准。

## 使用方式

1. **API 调用示例（curl）**：
   ```bash
   curl -X POST https://dashscope.aliyuncs.com/api/v1/agents \
     -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
           "model": "qwen-plus",
           "input": {"query": "今天北京天气如何？"},
           "tools": [{"type": "plugin", "name_for_model": "weather"}]
         }'
   ```

2. **Python SDK（dashscope 1.20.0+）**：
   ```python
   from dashscope import Agents
   response = Agents.call(model='qwen-plus',
                          input={'query': '查一下上海地铁运营状态'},
                          tools=[{'type': 'plugin', 'name_for_model': 'subway'}])
   ```

完整代码与错误码说明参见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。

## 限制和注意事项

- 单次请求最大 `input` 长度为 32768 tokens（含工具描述），超出将返回 `400 Bad Request`
- Agent 会话默认无状态（stateless），如需持久化上下文，必须显式传入 `session_id` 并启用 `enable_session` 参数
- 工具调用失败时，Agent 不会自动重试或降级，需由上层应用捕获 `tool_calls` 错误并处理
- 免费额度仅覆盖 `qwen-turbo` 的基础 Agent 调用，`qwen-plus` 及以上模型按 token 计费，详情见控制台配额页

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md)


