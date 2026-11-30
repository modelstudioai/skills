# agent governance

agent governance 是百炼平台用于管控 Agent 行为、保障执行安全与结果可控的核心机制，涵盖权限控制、调用链路审计、响应合规性校验及迭代演进支持。它并非独立 API，而是深度集成于 `create_agent` 和 `invoke_agent` 的运行时策略层。开发者需通过配置参数显式启用治理能力，并遵循平台定义的约束边界。

## 支持的模型与功能

- 当前仅 **Qwen3** 和 **Qwen2.5-72B-Instruct** 模型支持完整的 agent governance 功能（含工具调用白名单、响应重写拦截、敏感操作熔断）；其他模型调用 `agent_mode: true` 时将静默降级为普通 chat 模式，不触发治理逻辑。  
- 支持的功能包括：工具调用权限分级（`tool_whitelist`）、输出内容安全过滤（基于内置规则集）、执行超时熔断（`max_execution_time`）、以及基于 [Evolution](agent-governance/agenteval.md) 的自动评估反馈闭环。该演进能力依赖 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 中定义的评估协议。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `governance_enabled` | boolean | 否 | 默认 `false`；设为 `true` 才激活治理策略引擎。未启用时，所有治理相关参数被忽略。 |
| `tool_whitelist` | string[] | 否 | 显式声明允许调用的工具 ID 列表，如 `["search_web", "get_weather"]`；空数组或未设置表示禁止所有工具调用。详见 [Security](agent-governance/security-guide.md) 中的最小权限原则说明。 |
| `max_execution_time` | integer | 否 | 单次 invoke 最大执行时间（秒），范围 1–300；超时后强制终止并返回 `governance_error: "execution_timeout"`。 |

> **注意**：原始文档 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 中提及的 `enable_safety_guard` 参数已在 v2.3.0 版本废弃，实际应使用 `governance_enabled` 统一控制；旧参数仍可解析但无效果。

## 使用方式

1. 在 `create_agent` 请求体中添加 `governance` 对象：
   ```json
   {
     "governance": {
       "governance_enabled": true,
       "tool_whitelist": ["search_web"],
       "max_execution_time": 60
     }
   }
   ```
2. 调用 `invoke_agent` 时，治理策略自动生效；无需额外 header 或 query 参数。  
3. 响应中若触发治理干预（如工具调用被拒、内容被重写），会在 `x-bailian-governance-info` header 中返回结构化原因，例如 `{"blocked_tool": "send_email", "policy": "email_disabled"}`。

## 限制和注意事项

- 单个 Agent 实例最多配置 20 个白名单工具；超出部分在 `create_agent` 时返回 `400 Bad Request`。  
- `tool_whitelist` 仅校验工具 ID 字符串匹配，**不校验工具入参合法性**；参数安全需由工具自身实现（参考 [Security](agent-governance/security-guide.md)）。  
- 治理策略不支持动态热更新：修改 `governance` 配置必须重建 Agent 实例，无法通过 `update_agent` 接口变更。  
- 所有治理日志默认保留 7 天，可通过控制台「Agent 监控 → 治理事件」查看；长期审计需自行对接 SLS 日志服务——该能力在 [Evolution](agent-governance/agenteval.md) 文档中明确要求，但当前平台暂未开放 API 导出接口。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)


