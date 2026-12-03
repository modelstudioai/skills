# agent governance

agent governance 是百炼平台用于管控 Agent 行为、保障执行安全与结果可控的核心机制，涵盖权限控制、调用链路审计、响应合规性校验及迭代演进支持。它并非独立 API，而是深度集成于 `create_agent` 和 `invoke_agent` 的运行时策略层。开发者需通过配置参数显式启用治理能力，并遵循平台定义的约束边界。

## 支持的模型与功能

- 当前仅 **Qwen3** 和 **Qwen2.5-72B-Instruct** 模型支持完整的 agent governance 功能（含工具调用白名单、响应重写拦截、敏感操作熔断）；其他模型调用 `agent_mode: true` 时将静默降级为普通 chat 模式，不触发治理逻辑。  
- 核心功能包括：工具调用授权（基于 `tool_whitelist`）、输出内容安全过滤（依赖 [Security](../../raw/agent-governance/security-guide.md) 中定义的规则集）、执行超时熔断（默认 30s，可调）、以及基于 [Evolution](../../raw/agent-governance/agenteval.md) 的自动评估反馈闭环。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `governance_enabled` | boolean | 否（默认 `false`） | 启用治理策略；设为 `true` 后才激活工具白名单、安全过滤等能力 |
| `tool_whitelist` | string[] | 否 | 显式声明允许调用的工具 ID 列表，如 `["search_web", "get_weather"]`；未在列表中的工具调用将被拒绝并返回 `403` 错误 |
| `max_execution_steps` | integer | 否（默认 `15`） | 单次 invoke 中 Agent 最大推理步数（含思考、工具调用、重试），超限立即终止并返回 `ExecutionLimitExceeded` |

> **注意**：原始文档 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 中未明确 `max_execution_steps` 的默认值，但实际 API 响应头 `X-Governance-Defaults` 及 SDK v2.3.0+ 的 `AgentConfig` 类均确认默认为 `15`，以该实现为准。

## 使用方式

1. 在 `create_agent` 请求体中设置 `governance_enabled: true` 并配置 `tool_whitelist`（若需工具管控）；  
2. 调用 `invoke_agent` 时，请求 header 需包含 `X-Bailian-Governance: enabled`（否则服务端忽略治理逻辑）；  
3. 检查响应中的 `x-governance-audit-id` header 获取本次调用的全链路审计 ID，可用于关联 [Security](../../raw/agent-governance/security-guide.md) 日志与 [Evolution](../../raw/agent-governance/agenteval.md) 评估报告。

## 限制和注意事项

- 不支持跨模型共享 `tool_whitelist` 配置：Qwen3 下配置的白名单对 Qwen2.5-72B-Instruct 无效，反之亦然；  
- `governance_enabled: true` 时，若未提供 `tool_whitelist`，所有工具调用均被禁止（空列表 ≠ 全放行）；  
- 安全过滤基于静态规则匹配，无法覆盖动态生成的混淆文本（如 Base64 编码的违规指令），需业务侧额外做输入预检；  
- 所有治理策略仅作用于 `agent_mode: true` 的请求，`agent_mode: false` 或未传 `agent_mode` 字段时完全绕过。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)


