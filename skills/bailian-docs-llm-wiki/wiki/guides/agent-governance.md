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
| `governance.max_retries` | integer | 否 | 单次 tool call 失败后自动重试次数，范围 `[0, 3]`；超过将触发 fallback 流程 |

> **注意**：文档 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 中提到的 `governance.timeout_ms` 参数已在 v3.2.0 版本移除，实际超时由 `invoke_agent` 的 `timeout` 全局参数统一控制，请勿再配置该字段。

## 使用方式

1. 在创建 Agent 时，于 `model_config` 或 `runtime_config` 中声明治理配置：
   ```json
   {
     "governance": {
       "enabled": true,
       "policy_id": "default",
       "max_retries": 2
     }
   }
   ```
2. 调用 `invoke_agent` 时，确保请求 header 包含 `X-Bailian-Governance: enabled`（SDK 已自动注入）；
3. 若需动态覆盖策略，可在 invoke 请求 body 中传入 `governance_override` 对象（仅限白名单内字段）。

## 限制和注意事项

- 单次 `invoke_agent` 调用最多触发 **5 次工具调用**，超出后强制终止并返回 `403 Forbidden` 错误；
- 所有治理规则（含自定义策略）均在服务端执行，**客户端无法绕过或禁用**；
- 日志审计数据保留 7 天，可通过 `GET /v1/agents/{id}/governance/logs` 查询（需 `agent:read:logs` 权限）；
- 当前不支持跨 Agent 的联合治理策略编排，如需多 Agent 协作场景，请参考 [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) 中的分阶段编排模式。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)


