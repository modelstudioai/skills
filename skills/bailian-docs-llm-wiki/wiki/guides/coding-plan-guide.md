# coding plan guide

Coding Plan 是百炼平台面向 AI 编程场景的固定月费订阅服务，整合千问、GLM、Kimi、MiniMax 等模型，兼容主流 AI 编程工具。开发者通过专用 API Key 和 Base URL 接入 Claude Code、OpenCode、Qwen Code 等工具，以可控成本使用多模型能力，避免按量计费的欠费风险。

## 支持的模型与套餐

当前仅提供 **Pro 高级套餐**（¥200/月），支持以下精确版本模型：

| 模型 | 图片理解 | 最大思维链长度 |
|------|---------|--------------|
| qwen3.7-plus | ✅ | 262,144 |
| qwen3.6-plus | ✅ | 81,920 |
| kimi-k2.5 | ✅ | 81,920 |
| glm-5 | ❌ | 32,768 |
| MiniMax-M2.5 | ❌ | 默认启用，无需配置 |
| qwen3.5-plus | ✅ | 81,920 |

> **注意**：Lite 套餐已于 2026 年 3 月 20 日停止新购，4 月 13 日停止续费与升级。已购用户可使用至到期，后续需迁移至 Pro 套餐。详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

## 用量限制与额度恢复

Pro 套餐的请求配额：

- **每 5 小时**：6,000 次请求（滚动恢复，每分钟释放 5 小时前的额度）
- **每周**：45,000 次请求（每周一 00:00 UTC+8 重置）
- **每月**：90,000 次请求（下一个订阅日 00:00 UTC+8 重置）

单次提问按实际模型调用次数扣除额度：简单任务约 5–10 次，复杂任务约 10–30+ 次。可在控制台 Coding Plan 页面查看实时用量。

## 关键参数与接入方式

### API Key 与 Base URL

Coding Plan 使用独立的凭证体系，**不可与百炼按量计费混用**：

| 参数 | Coding Plan | 百炼按量计费 |
|------|------------|-------------|
| API Key 格式 | `sk-sp-xxxxx` | `sk-xxxxx` |
| OpenAI 兼容端点 | `https://coding.dashscope.aliyuncs.com/v1` | `https://dashscope.aliyuncs.com/...` |
| Anthropic 兼容端点 | `https://coding.dashscope.aliyuncs.com/apps/anthropic` | — |

在控制台 Coding Plan 页面获取 API Key。根据工具协议选择对应 Base URL——例如 Claude Code 使用 Anthropic 端点，Qwen Code / OpenCode 使用 OpenAI 端点。

### 快速接入步骤

1. **订阅套餐**：访问购买页完成订阅（RAM 子账号需主账号先授权管理员权限）。
2. **获取凭证**：在控制台复制 `sk-sp-` 开头的 API Key。
3. **配置工具**：在所选 AI 编程工具中填入 API Key 和对应 Base URL。
4. **开始使用**：在工具中发起对话即可。

支持的工具包括：Claude Code、OpenCode、Qwen Code、OpenClaw、Hermes Agent、Codex、Cline、Cherry Studio、Chatbox、Kilo CLI、Qoder、WorkBuddy 等。具体配置方法参见各工具文档及 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) 中的接入指引。

### 思考模式配置

多数模型默认支持深度思考，各工具开启方式不同：

- **Claude Code**：`/config` → Thinking mode → `true`；`Ctrl+O` 查看思考过程。
- **OpenCode**：配置 `options.thinking.budgetTokens`（不超过模型上限）。
- **Qwen Code**：在 `settings.json` 的 `generationConfig.extra_body` 中设置 `"enable_thinking": true`。
- **OpenClaw**：需 v2026.03.02+，使用 `/think high` 命令并在模型配置中添加 `"reasoning": true` 和 `"compat": {"thinkingFormat": "qwen"}`。

详细配置示例见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 常见报错速查

| 报错 | 原因 | 解决方案 |
|------|------|---------|
| `401 invalid access token` | 误用通用 API Key / 订阅过期 / Key 不完整 | 确认使用 `sk-sp-` 开头的 Key，检查订阅状态 |
| `403 invalid api-key` | 误用通用 Base URL | 改用 `coding.dashscope.aliyuncs.com` 域名 |
| `model 'xxx' is not supported` | 模型名拼写错误或不在支持列表 | 严格匹配模型 ID，区分大小写 |
| `hour/week/month allocated quota exceeded` | 对应时段额度耗尽 | 等待额度自动恢复 |
| `429 usage allocated quota exceeded` | 短时间请求过密或资源消耗过高 | 降低频率，拆分大任务，等待约 1 小时 |
| `Connection closed mid-response` | 网络波动或本地代理不稳定 | 排查 VPN/Proxy，确保长连接稳定 |

更多报错场景及解决方案参见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 限制与注意事项

1. **禁止 API 直接调用**：仅限在编程工具中交互式使用，禁止用于自动化脚本、应用后端或批量调用。违规将导致订阅暂停或 Key 封禁。
2. **不支持退款**：订阅前请充分了解服务条款。
3. **数据授权**：使用期间的输入输出将用于服务改进与模型优化（详见服务协议第 5.2 条）。
4. **禁止共享账号**：套餐为订阅人专享，共享可能导致权益受限。
5. **海外可用**：不限制使用地域，但需注意网络连通性。
6. **并发限制**：平台根据负载动态调整并发上限，高峰时段可能触发 `concurrency allocated quota exceeded`，稍后重试即可。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)
- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)



