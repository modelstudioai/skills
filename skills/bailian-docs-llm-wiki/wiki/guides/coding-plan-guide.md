# coding plan guide

Coding Plan 是百炼平台面向 AI 编程场景的固定月费订阅服务，整合千问、GLM、Kimi、MiniMax 等模型，兼容主流 AI 编程工具。开发者通过专用 API Key 和 Base URL 接入 Claude Code、OpenCode、Qwen Code 等工具，即可在可控成本下使用多模型能力进行交互式编程。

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

> **注意**：Lite 套餐已于 2026 年 3 月 20 日停止新购，4 月 13 日停止续费与升级。已购用户可用至到期，后续需迁移至 Pro 套餐。详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

## 关键参数与额度限制

### 请求额度（Pro 套餐）

| 维度 | 上限 | 恢复机制 |
|------|------|---------|
| 每 5 小时 | 6,000 次 | 滚动恢复，每分钟释放 5 小时前的用量 |
| 每周 | 45,000 次 | 每周一 00:00:00 (UTC+8) 重置 |
| 每月 | 90,000 次 | 下一订阅日 00:00:00 (UTC+8) 重置 |

单次提问按实际模型调用次数扣额度：简单任务约 5–10 次，复杂任务约 10–30+ 次。

### API Key 与 Base URL

- **API Key 格式**：`sk-sp-xxxxx`（在 [Coding Plan 控制台页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取）
- **Base URL**（二选一，取决于工具协议）：
  - OpenAI 兼容：`https://coding.dashscope.aliyuncs.com/v1`
  - Anthropic 兼容：`https://coding.dashscope.aliyuncs.com/apps/anthropic`

> **注意**：Coding Plan 的 API Key / Base URL 与百炼按量计费的 `sk-xxxxx` / `dashscope.aliyuncs.com` **不互通**。混用会导致额外扣费或报错，这是最常见的配置问题。详见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 使用方式

### 快速接入流程

1. **订阅套餐**：访问购买页选购 Pro 套餐。RAM 子账号需主账号先在权限管理中添加用户并授予管理员权限。
2. **获取凭证**：在控制台复制 `sk-sp-` 开头的 API Key，确认对应协议的 Base URL。
3. **配置工具**：在所用 AI 编程工具中填入 API Key 和 Base URL。
4. **开始对话**：配置完成后即可在工具中使用。

### 支持的编程工具

Claude Code、OpenCode、Qwen Code、OpenClaw、Hermes Agent、Grok Build、Codex、Cline、Qoder、Kilo CLI、Cherry Studio、Chatbox、WorkBuddy、QwenPaw 等。各工具的具体配置方式参见其对应文档。

### 思考模式配置示例

多数支持深度思考的模型默认启用思考模式，各工具开启方式不同：

- **Claude Code**：`/config` → Thinking mode → `true`；`Ctrl+O` 查看思考过程
- **OpenCode**：在 `opencode.json` 中设置 `"thinking": {"type": "enabled", "budgetTokens": 1024}`
- **Qwen Code**：在 `~/.qwen/settings.json` 的 `generationConfig.extra_body` 中设置 `"enable_thinking": true`
- **OpenClaw**：需 v2026.03.02+，TUI 中执行 `/think high`，并在模型配置中添加 `"reasoning": true` 和 `"compat": {"thinkingFormat": "qwen"}`，然后 `openclaw gateway restart`

## 常见报错速查

| 报错 | 原因 | 解决 |
|------|------|------|
| `401 invalid access token` | 误用通用 Key / 订阅过期 / Key 不完整 | 确认使用 `sk-sp-` Key，检查订阅状态 |
| `403 invalid api-key` | 误用通用 Base URL | 改用 `coding.dashscope.aliyuncs.com` 端点 |
| `404 status code (no body)` | Base URL 路径错误（如 Claude Code 用了 `/v1`） | Claude Code 应使用 `/apps/anthropic` |
| `model 'xxx' is not supported` | 模型名拼写错误或不在支持列表 | 严格匹配上表中的模型 ID，区分大小写 |
| `hour/week/month allocated quota exceeded` | 对应时段额度耗尽 | 等待额度自动恢复 |
| `429 usage allocated quota exceeded` | 短时请求过密或 Token 峰值过高 | 降低频率，拆分大任务，等待约 1 小时 |
| `Connection closed mid-response` | 网络波动或本地代理不稳定 | 排查 VPN/Proxy，客户端通常自动重试 |

更多排障细节参见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 限制与注意事项

1. **禁止 API 直接调用**：仅限在编程工具中交互使用，禁止用于自动化脚本、应用后端或批量调用。违规可能导致订阅暂停或 Key 封禁。
2. **不支持退款**：订阅前请充分了解服务条款。
3. **数据授权**：使用期间模型输入输出将用于服务改进与模型优化（详见服务协议第 5.2 条）。停用可终止后续授权，但不追溯已使用数据。
4. **禁止账号共享**：套餐为订阅人专享，共享可能导致权益受限。
5. **并发限制**：平台根据负载动态调整并发上限，高峰时段可能触发 `concurrency allocated quota exceeded`，稍后重试即可。
6. **海外可用**：不限使用地域，但需注意网络稳定性。

完整的产品说明与订阅须知参见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)，入口索引见 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md)。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)
- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)


