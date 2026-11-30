# coding plan guide

Coding Plan 是面向开发者的一站式 AI 编程订阅服务，通过固定月费模式提供确定性成本与额度保障，专为交互式编程工具（如 Claude Code、OpenCode、Qwen Code 等）设计。它不支持 API 直接调用，所有请求必须经由兼容的客户端工具发起，并严格绑定专用 API Key 与 Base URL。额度按“5 小时滚动 + 每周 + 每月”三级机制管理，兼顾突发需求与长期稳定性。

## 支持的模型/功能

Coding Plan Pro 套餐**仅支持以下精确模型版本**（区分大小写，不可混用别名或旧版 ID）：

- **推荐模型（均支持图片理解）**：`qwen3.7-plus`、`qwen3.6-plus`、`kimi-k2.5`、`glm-5`、`MiniMax-M2.5`  
- **额外支持**：`qwen3.5-plus`（支持图片理解）

> **注意**：文档 1 中称 Lite 套餐“支持所有套餐模型”，但该套餐已于 2026 年 3 月 20 日起停止新购、4 月 13 日起停止续费与升级，当前仅 Pro 套餐有效。详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

所有模型默认支持思考模式（Reasoning Mode），但需在对应工具中显式启用：
- **Claude Code**：执行 `/config` → 切换 `Thinking mode` 为 `true`，快捷键 `Ctrl+O` 查看过程  
- **OpenCode**：在 `opencode.json` 中配置 `"thinking": {"type": "enabled", "budgetTokens": N}`  
- **Qwen Code**：在 `~/.qwen/settings.json` 的 `generationConfig.extra_body` 中设 `"enable_thinking": true`  
- **OpenClaw**：需 v2026.03.02+，配置模型项 `"reasoning": true` 且 `"compat": {"thinkingFormat": "qwen"}`  

详细开启方式见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 中“Coding Plan 模型支持开启思考模式吗？”章节。

## 关键参数

| 参数类型 | 说明 | 值 |
|----------|------|----|
| **API Key 格式** | 专用密钥，**不可与百炼通用 Key（`sk-xxx`）混用** | `sk-sp-xxxxx`（在 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取） |
| **Base URL（OpenAI 兼容）** | 必须使用此地址，否则触发按量计费 | `https://coding.dashscope.aliyuncs.com/v1` |
| **Base URL（Anthropic 兼容）** | 用于 Claude Code 等 Anthropic 协议工具 | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| **额度限制（Pro 套餐）** | 三级独立限额，互不影响 | • 每 5 小时：6,000 次<br>• 每周（周一 00:00:00 UTC+8 重置）：45,000 次<br>• 每月（订阅日 00:00:00 UTC+8 重置）：90,000 次 |
| **额度消耗规则** | 按实际模型调用次数扣除，非按 token 计 | 简单任务约 5–10 次，复杂任务约 10–30+ 次；受任务难度、上下文长度及工具调用影响 |

## 使用方式

1. **订阅服务**  
   主账号直接访问 [Coding Plan 购买页](https://common-buy.aliyun.com/coding-plan) 下单；RAM 子账号需由主账号在 [权限管理](https://bailian.console.aliyun.com/cn-beijing/model/settings/permission) 中授予**管理员权限**后方可订阅。

2. **获取凭证**  
   订阅成功后，在 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取 `sk-sp-xxx` Key 及对应 Base URL。

3. **配置工具**  
   在所选编程工具中填入上述 Key 和 Base URL。支持工具包括：[Claude Code](../use-chat-client-or-development-tool/claude-code.md)、[OpenCode](../use-chat-client-or-development-tool/opencode.md)、[Qwen Code](../use-chat-client-or-development-tool/qwen-code.md)、[OpenClaw](../use-chat-client-or-development-tool/openclaw.md)、[Cursor](../use-chat-client-or-development-tool/more-tools-guide/cursor.md) 等（完整列表见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)）。

4. **验证与调试**  
   若遇报错（如 `model 'xxx' is not supported`、`401 invalid access token`、`hour allocated quota exceeded`），请优先对照 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 中的「常见报错及解决方案」表格排查。

## 限制和注意事项

- **严禁 API 直接调用**：仅限交互式编程工具使用。禁止用于自动化脚本、自定义后端或批量非交互场景。违规将导致订阅暂停或 Key 封禁。  
- **不支持退款**：订阅前请确认需求，服务一经开通概不退费。  
- **数据授权**：输入与输出内容将用于服务优化，终止使用后不再新增授权，但已授权数据不受影响（详见 [阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html) 第 5.2 条）。  
- **账号专属**：套餐权益仅限订阅人使用，禁止共享。  
- **地域无限制**：海外用户可正常使用，网络延迟问题可尝试 [Model Studio Coding Plan](coding-plan.md)（原文标题链接见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)）。  
- **并发与限流**：平台动态分配并发上限（报错 `concurrency allocated quota exceeded`）；高频/高资源请求可能触发 `429 usage allocated quota exceeded`，建议拆分任务、降低频率。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)


