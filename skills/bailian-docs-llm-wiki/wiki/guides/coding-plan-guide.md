# coding plan guide

Coding Plan 是面向开发者的一站式 AI 编程订阅服务，通过固定月费提供稳定、可控的模型调用额度，专为交互式编程工具设计。它不支持 API 直接调用，仅限在兼容的客户端（如 Claude Code、OpenCode、Qwen Code 等）中使用，以保障资源合理分配与服务稳定性。详细背景请参见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

## 支持的模型/功能

Coding Plan Pro 套餐当前**仅支持以下精确模型版本**（区分大小写，不支持别名或泛型名称）：

- **推荐模型（均支持图片理解）**：  
  `qwen3.7-plus`、`qwen3.6-plus`、`kimi-k2.5`、`glm-5`、`MiniMax-M2.5`  
- **其他支持模型**：  
  `qwen3.5-plus`（支持图片理解）

> **注意**：文档 1 中称“Lite 套餐支持所有套餐模型”，但 Lite 套餐已于 **2026 年 3 月 20 日起停止新购**，且自 4 月 13 日起停止续费与升级（详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)#lite-版为什么停止新购）。当前实际可用模型仅限 Pro 套餐所列，Lite 已无新增支持意义。

所有模型默认支持**思考模式（reasoning / thinking mode）**，但需客户端显式启用（如 `/config` 切换、配置 `enable_thinking: true` 或 `reasoning: true`）。具体开启方式因工具而异，详见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)#coding-plan-模型支持开启思考模式吗。

## 关键参数

| 参数 | 说明 | 值/范围 |
|------|------|---------|
| **API Key** | Coding Plan 专用密钥，**必须以 `sk-sp-` 开头** | 示例：`sk-sp-abc123...`（在 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取） |
| **Base URL** | **必须使用专属域名**，与百炼通用接口不互通 | OpenAI 兼容：`https://coding.dashscope.aliyuncs.com/v1`<br>Anthropic 兼容：`https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| **额度周期** | 三级滚动+重置机制 | • 每 5 小时：滚动恢复（每分钟释放 5 小时前用量）<br>• 每周：周一 00:00:00（UTC+08:00）重置<br>• 每月：订阅日 00:00:00（UTC+08:00）重置 |
| **额度总量** | Pro 套餐配额（不可叠加） | • 每 5 小时：6,000 次请求<br>• 每周：45,000 次请求<br>• 每月：90,000 次请求 |
| **并发限制** | 动态分配，非固定值 | 触发 `concurrency allocated quota exceeded` 时需等待重试 |

> **注意**：额度按“模型调用次数”扣除，非按 token 计费；简单任务约 5–10 次，复杂任务可达 30+ 次，受上下文长度、工具调用及思考深度影响（[Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)#额度消耗）。

## 使用方式

1. **订阅服务**  
   主账号直接访问 [Coding Plan 购买页](https://common-buy.aliyun.com/coding-plan) 订购 Pro 套餐；RAM 子账号需由主账号在 [权限管理](https://bailian.console.aliyun.com/cn-beijing/model/settings/permission) 中授予**管理员权限**后方可订阅。

2. **获取凭证**  
   在 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取 `sk-sp-xxx` 格式 API Key 及对应 Base URL。

3. **配置客户端**  
   在支持的编程工具中配置：
   - API Key（环境变量或设置项，如 `BAILIAN_CODING_PLAN_API_KEY`）
   - Base URL（严格匹配协议类型：OpenAI 工具用 `/v1`，Anthropic 工具用 `/apps/anthropic`）
   - 模型 ID（必须从支持列表中精确选择，如 `qwen3.6-plus`）

4. **启用高级功能（可选）**  
   - 思考模式：按 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 中各工具指南配置 `thinking.budgetTokens`、`enable_thinking` 或 `/think` 命令。
   - 上下文管理：对 `Request Entity Too Large` 等报错，优先执行 `/new` 或 `/compact`（OpenCode），或调整 `limit.output`（见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)#opencode-报错internalerror-algo-invalidparameter-range-of-max-tokens-should-be-1-xxxx-怎么办）。

## 限制和注意事项

- **严禁 API 自动化调用**：仅限交互式编程工具（如 Claude Code、Qoder、OpenClaw）中人工触发使用；禁止用于脚本、后端服务、批量任务等非交互场景。违规将导致订阅暂停或 API Key 封禁（[Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)#订阅前须知）。
- **凭证隔离**：Coding Plan 的 `sk-sp-xxx` API Key 与百炼通用 `sk-xxx` Key **完全不互通**；混用 Base URL（如将 `coding.dashscope.aliyuncs.com` 与 `dashscope.aliyuncs.com` 混搭）将导致 `401 invalid access token` 或 `403 invalid api-key` 报错（[Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)#常见报错及解决方案）。
- **地域与网络**：服务全球可用，但需确保客户端能稳定直连 `coding.dashscope.aliyuncs.com`；代理/VPN 不稳定易引发 `Connection closed mid-response`，建议关闭后重试。
- **数据授权**：输入与生成内容将用于服务优化；停用后终止后续授权，但已授权数据不可撤回（[Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)#数据使用授权）。
- **无退款政策**：订阅后不支持退款，请确认需求后再购买。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)


