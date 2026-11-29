# 智能体治理

智能体治理（Agent Governance）是百炼平台内嵌的核心安全与可控性机制，用于在运行时对 Agent 的行为链路实施策略化管控，确保工具调用安全、响应内容合规、执行步数可控，并支持策略继承与审计追溯。它不是独立服务，而是深度集成于 `create_agent` 和 `invoke_agent` 的策略执行层，需显式启用并配置。

## 在百炼平台的不同场景中，这个概念如何使用

- **Agent 创建阶段**：在 `create_agent` 请求中通过 `governance` 配置块声明治理开关、策略 ID 与重试规则；工具级治理需在 `tools` 数组中为指定工具单独开启 `governance.enabled: true`。  
- **Agent 调用阶段**：`invoke_agent` 自动加载已配置的治理策略；如需临时覆盖会话策略，可通过请求头 `X-Bailian-Governance-Policy-ID` 指定新策略 ID。  
- **安全运营场景**：治理产生的拦截、重写、阻断等事件，统一归入 Security API 的告警体系（`asset_type: "agent"` 或 `"tool"`），支持通过 `/api/v1/agentstudio/security/agent_logs` 查询、导出与分析。  
- **开发调试阶段**：治理日志可通过 `/v1/agents/{agent_id}/invocations/{invocation_id}/governance-log` 获取，包含原始响应、重写后文本、拦截原因及匹配的策略规则详情，便于快速定位合规问题。  
- **沙箱与托管模式适配**：仅 Qwen3、Qwen2.5（≥14B）及 Qwen-VL-Chat 支持完整治理能力（含意图重写、多轮策略注入）；Managed Agent 默认启用基础治理，Flow/Sandbox Agent 需手动配置 `governance.enabled: true` 才生效。

## 关键参数和配置

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `governance.enabled` | boolean | 否 | 默认 `false`；设为 `true` 启用全链路治理（含安全校验、响应重写与进化评估入口）。 |
| `governance.policy_id` | string | 否 | 指定预置策略 ID（如 `"finance-v2"`），需提前在控制台创建；未指定则使用默认策略 `"default-safe"`。 |
| `governance.max_retries` | integer | 否 | 单次 tool call 失败后最大重试次数，范围 `[0, 3]`；超出将触发 fallback 流程。 |
| `tools[].governance.enabled` | boolean | 否 | 工具粒度开关，仅当该工具声明 `enabled: true` 时参与沙箱校验与敏感操作拦截。 |

> ⚠️ 注意：  
> - `governance.timeout_ms` 已废弃，请使用全局 `timeout`（单位：秒）与工具级 `tool_timeout`（单位：毫秒）替代；  
> - 单次 invoke 最多启用 **5 个带 `governance.enabled: true` 的工具**，超出部分静默忽略；  
> - 流式响应（`stream: true`）仅对最终聚合结果做合规重写，中间 chunk 不校验，请勿依赖其安全性。

## 面向开发者：简洁实用提示

- ✅ **必做**：生产环境 Agent 建议始终启用 `governance.enabled: true`，并绑定业务适配的 `policy_id`（如 `"hr-privacy"` 或 `"gov-public"`）；  
- ✅ **调试技巧**：本地 mock 测试需加 `--enable-governance-mock` 标志模拟拦截逻辑；线上问题优先查 `/governance-log` 接口；  
- ✅ **安全兜底**：所有治理规则强制在服务端执行，客户端无法绕过——无需额外鉴权代码，但需确保 API Key 具备对应工作空间权限；  
- ❌ **避坑提醒**：Qwen1.5 系列、蒸馏小模型及非 Qwen-VL-Chat 的多模态模型**不支持**治理功能；Sandbox Agent 若未显式配置 `governance.enabled`，即使模型支持也无治理效果。

## 关联主题页

- [agent governance](../guides/agent-governance.md)
- [security api guide](../api/security-api-guide.md)
- [security and compliance](../guides/security-and-compliance.md)
- [agent development](../guides/agent-development.md)


