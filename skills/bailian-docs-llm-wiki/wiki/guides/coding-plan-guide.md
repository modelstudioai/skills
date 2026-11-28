# coding plan guide

Coding Plan 是面向开发者的一站式 AI 编程订阅服务，通过固定月费模式提供稳定、可控的模型调用额度，专用于主流开源编程工具（如 Claude Code、OpenCode、Qwen Code 等），不支持直接 API 调用。其核心设计聚焦于交互式编码场景，兼顾成本确定性与模型能力覆盖。

## 支持的模型/功能

Coding Plan 当前仅提供 **Pro 高级套餐**（Lite 套餐已于 2026 年 3 月 20 日起停止新购，4 月 13 日起停止续费与升级，详见[原文标题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)）。支持以下精确版本模型（区分大小写，严格匹配）：

- **推荐模型（均支持图片理解）**：`qwen3.7-plus`、`qwen3.6-plus`、`kimi-k2.5`、`glm-5`、`MiniMax-M2.5`
- **更多模型（支持图片理解）**：`qwen3.5-plus`

> **注意**：文档 1 中“Lite 套餐支持所有套餐模型”已失效，因 Lite 套餐已全面下线；当前仅 Pro 套餐有效，且模型列表以文档 1 的 `套餐详情` 表格为准。文档 2 中未新增模型，仅复述相同列表。

所有支持模型默认启用深度思考（Thinking Mode），但需在对应工具中显式开启（如 Claude Code 的 `/config`、OpenCode 的 `thinking.budgetTokens`、Qwen Code 的 `extra_body.enable_thinking` 等），具体配置方式见各工具文档 [原文标题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 关键参数

| 参数类型 | 说明 | 值 |
|----------|------|----|
| **API Key 格式** | Coding Plan 专用密钥，与百炼通用 Key 不互通 | `sk-sp-xxxxx`（必须以此开头） |
| **Base URL（OpenAI 兼容）** | 用于 OpenAI 协议工具（如 Qwen Code、OpenCode） | `https://coding.dashscope.aliyuncs.com/v1` |
| **Base URL（Anthropic 兼容）** | 用于 Anthropic 协议工具（如 Claude Code） | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| **额度周期** | 三重滚动限制，独立计算 | • 每 5 小时：6,000 次<br>• 每周（周一 00:00:00 UTC+08）：45,000 次<br>• 每月（订阅日 00:00:00 UTC+08）：90,000 次 |
| **额度消耗** | 按“模型调用次数”扣除，非按 token 计费 | 简单任务约 5–10 次，复杂任务约 10–30+ 次，受任务难度、上下文长度及工具使用影响 |

## 使用方式

1. **订阅**：访问 [Coding Plan 购买页](https://common-buy.aliyun.com/coding-plan) 完成 Pro 套餐购买；RAM 子账号需由主账号在 [权限管理](https://bailian.console.aliyun.com/cn-beijing/model/settings/permission) 中授予管理员权限后方可订阅。
2. **获取凭证**：在 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取 `sk-sp-xxxxx` 格式 API Key 及对应 Base URL。
3. **配置工具**：将 Key 和 Base URL 填入所选编程工具（如 [Claude Code](../use-chat-client-or-development-tool/claude-code.md)、[OpenCode](../use-chat-client-or-development-tool/opencode.md)、[Qwen Code](../use-chat-client-or-development-tool/qwen-code.md) 等），**严禁混用百炼通用 Key（`sk-xxxxx`）或通用 Base URL（`dashscope.aliyuncs.com`）**，否则将触发按量扣费 [原文标题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。
4. **启用高级功能**：如需思考模式，须按工具要求配置（例如 OpenCode 需设置 `options.thinking.budgetTokens`，Qwen Code 需在 `generationConfig.extra_body` 中设 `"enable_thinking": true`）。

## 限制和注意事项

- **使用范围严格限定**：仅限在官方支持的交互式编程工具中使用（见文档 1 中的工具矩阵），**禁止用于 API 调用、自动化脚本、自定义后端服务或任何非交互式批量场景**。违规将导致订阅暂停或 API Key 封禁。
- **额度不可跨周期叠加**：5 小时/周/月额度各自独立重置，不累计；5 小时额度为滚动恢复（每分钟释放 5 小时前的已用额度）。
- **并发与限流**：平台动态分配并发上限，超限返回 `concurrency allocated quota exceeded`；高频/高资源请求可能触发 `429 usage allocated quota exceeded`，建议拆分任务、降低频率。
- **地域与网络**：全球可用，但需确保客户端可稳定访问 `coding.dashscope.aliyuncs.com`；海外用户若遇延迟，可尝试 [Model Studio Coding Plan](coding-plan.md)。
- **数据授权**：输入与输出内容将用于服务优化，停止使用后终止后续授权，但已授权数据不溯及既往（详见阿里云百炼服务协议第 5.2 条）。
- **无退款政策**：Coding Plan 服务不支持退款，请订阅前确认需求。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)


