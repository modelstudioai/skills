# coding plan guide

Coding Plan 是面向开发者的一站式 AI 编程订阅服务，通过固定月费提供确定性额度与模型访问能力，适用于各类开源 AI 编程工具（如 Claude Code、OpenCode、Qwen Code 等）。它不支持 API 直接调用，仅限交互式编程工具场景使用，且需严格使用专属 API Key 与 Base URL 才能正确抵扣额度。详细设计目标与适用边界请参见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

## 支持的模型/功能

Coding Plan Pro 套餐当前**仅支持以下精确模型版本**（大小写敏感、不可拼写错误）：

- **推荐模型（均支持图片理解）**：  
  `qwen3.7-plus`、`qwen3.6-plus`、`kimi-k2.5`、`glm-5`、`MiniMax-M2.5`
- **其他支持模型**：  
  `qwen3.5-plus`（支持图片理解）

> **注意**：文档 1 中称“Lite 套餐支持所有套餐模型”，但 Lite 套餐已于 2026 年 3 月 20 日起停止新购、4 月 13 日起停止续费与升级，**当前仅 Pro 套餐有效**，Lite 相关描述已过时，实际可用模型以 Pro 套餐列表为准。详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

所有支持模型默认启用思考模式（reasoning），但需在对应工具中显式开启（如 `/config` 切换、配置 `enable_thinking: true` 或 `reasoning: true`）。具体开启方式因工具而异，例如：
- **Claude Code**：输入 `/config` → `Thinking mode` → 按 `Enter` 切换为 `true`；
- **OpenCode**：在 `opencode.json` 中配置 `thinking.type: "enabled"`；
- **Qwen Code**：在 `~/.qwen/settings.json` 的 `generationConfig.extra_body` 中设置 `"enable_thinking": true`；
- **OpenClaw**：需同时配置 `reasoning: true` 和 `compat.thinkingFormat: "qwen"`，并重启 gateway。

## 关键参数

| 参数类型 | 说明 | 值/范围 |
|----------|------|---------|
| **API Key** | Coding Plan 专用密钥，格式为 `sk-sp-xxxxx` | 必须从 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取，**不可复用百炼通用 Key（`sk-xxxxx`）** |
| **Base URL** | 必须匹配所选协议：<br>• OpenAI 兼容：`https://coding.dashscope.aliyuncs.com/v1`<br>• Anthropic 兼容：`https://coding.dashscope.aliyuncs.com/apps/anthropic` | 错误使用百炼通用 Base URL（如 `dashscope.aliyuncs.com`）将导致 403/404 报错，详见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) |
| **额度周期** | 三重滚动/重置机制：<br>• 每 5 小时：滚动恢复（每分钟释放 5 小时前用量）<br>• 每周：周一 00:00:00（UTC+08:00）重置<br>• 每月：订阅日当日 00:00:00（UTC+08:00）重置 | 总量限制：5 小时 ≤ 6,000 次、每周 ≤ 45,000 次、每月 ≤ 90,000 次 |
| **并发与限流** | 平台动态分配并发上限；短时高密度请求或高 Token 消耗会触发限流 | 触发 `concurrency allocated quota exceeded` 或 `429 usage allocated quota exceeded` 时，需等待或拆分任务 |

## 使用方式

1. **订阅服务**：访问 [Coding Plan 购买页](https://common-buy.aliyun.com/coding-plan)，主账号可直接购买；RAM 子账号需由主账号在 [权限管理](https://bailian.console.aliyun.com/cn-beijing/model/settings/permission) 中授予**管理员权限**后方可订阅。
2. **获取凭证**：在 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取 `sk-sp-xxxxx` API Key 及对应 Base URL。
3. **配置工具**：根据所用工具选择兼容协议（OpenAI / Anthropic），填入 Key 与 Base URL。常见工具支持列表见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。
4. **验证与调试**：首次使用建议通过 [阿里云 AI 助理](https://www.aliyun.com/ai-assistant/) 提问排查（如 `model 'xxx' is not supported`），或参考报错对照表快速定位，详见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 限制和注意事项

- **严禁 API 自动化调用**：仅限交互式编程工具（如 CLI、桌面客户端）中人工触发的对话场景。禁止用于脚本、后端服务、批量任务等非交互用途。违规将导致订阅暂停或 Key 封禁。
- **额度消耗规则**：单次提问按“模型调用次数”扣除，简单任务约 5–10 次，复杂任务可达 10–30+ 次，受上下文长度、工具调用、思考模式启用状态影响。
- **数据授权**：输入与生成内容将用于服务优化，终止使用后不再新增授权，但已授权数据不溯及既往（参见[服务协议第 5.2 条](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html)）。
- **账号与共享**：套餐为订阅人专享，禁止共享账号或 Key；共享可能导致额度异常、服务受限。
- **地域与网络**：全球可用，但海外用户若遇延迟，可优先尝试 [Model Studio Coding Plan](coding-plan.md)；连接中断类报错（如 `Connection closed mid-response`）多因本地代理或网络不稳定，建议关闭 VPN/Proxy 后重试。
- **不支持退款**：订阅前请务必确认需求，服务开通后不支持退订或费用返还。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)


