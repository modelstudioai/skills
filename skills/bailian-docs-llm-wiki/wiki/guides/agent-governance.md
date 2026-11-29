# agent governance

agent governance 是百炼平台用于管控 Agent 行为、保障执行安全与结果可控的核心机制，涵盖权限控制、调用链路审计、响应合规性校验及迭代演进支持。它并非独立 API，而是深度集成于 `create_agent` 和 `invoke_agent` 的运行时策略层。开发者需通过配置参数显式启用治理能力，并遵循平台定义的约束边界。

## 支持的模型与功能

- 当前仅 **Qwen3、Qwen2.5（≥14B）及 Qwen-VL-Chat** 支持完整的 agent governance 功能（含工具调用沙箱、意图重写拦截、多轮会话策略注入）；Qwen1.5 系列及所有蒸馏小模型**不支持**该机制 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)。
- 支持的功能包括：  
  - 工具调用白名单控制（需在 `tools` 配置中声明 `governance: { enabled: true }`）  
  - 敏感操作实时阻断（如文件系统写入、未授权网络请求）  
  - 响应内容合规性重写（基于内置 LLM Guard 规则集）  
  - 会话级策略继承（如 `max_steps=8` 限制单次 invoke 最大推理步数）

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `governance.enabled` | boolean | 否 | 默认 `false`；设为 `true` 启用全链路治理（含安全校验与进化评估）[Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) |
| `governance.policy_id` | string | 否 | 指定预置策略 ID（如 `"finance-v2"`），需提前在控制台创建；未指定则使用默认策略 |
| `governance.max_retries` | integer | 否 | 单次 tool call 失败后最大重试次数，范围 `[0, 3]`；超出将触发 fallback 流程 |

> **注意**：文档 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 中提到的 `governance.timeout_ms` 参数已在 v3.2.0 版本移除，实际生效的是 `timeout`（全局请求超时）与 `tool_timeout`（单工具超时）两个独立字段，请以 [Evolution](../../raw/agent-governance/agenteval.md) 中的参数定义为准。

## 使用方式

1. 在 `create_agent` 请求体中声明治理配置：
   ```json
   {
     "model": "qwen3",
     "governance": {
       "enabled": true,
       "policy_id": "default-safe"
     },
     "tools": [{
       "type": "function",
       "function": { "name": "search_web" },
       "governance": { "enabled": true }
     }]
   }
   ```
2. 调用 `invoke_agent` 时，治理策略自动生效；若需覆盖会话级策略，可在请求头添加 `X-Bailian-Governance-Policy-ID: custom-policy`。
3. 审计日志可通过 `/v1/agents/{agent_id}/invocations/{invocation_id}/governance-log` 获取，包含拦截原因、重写前后文本及策略匹配详情。

## 限制和注意事项

- 单次 `invoke_agent` 请求中，**最多启用 5 个带 `governance.enabled: true` 的工具**；超出部分将被静默忽略（不报错，但不参与校验）。
- 所有治理规则均在服务端执行，**客户端无法绕过或禁用**；本地 mock 测试时需启用 `--enable-governance-mock` 标志模拟行为。
- 若 agent 配置了 `stream: true`，治理模块仅对最终聚合响应做合规重写，中间流式 chunk **不经过内容校验**，请勿依赖其安全性。  
- 演进评估（如自动 A/B 测试、效果回滚）需额外配置 [Evolution](../../raw/agent-governance/agenteval.md)，不属于基础 governance 范畴。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)


