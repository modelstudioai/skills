# coding plan guide

Coding Plan 是面向开发者的一站式 AI 编程订阅服务，通过固定月费提供确定性成本与额度保障，专为交互式编程工具（如 Claude Code、OpenCode、Qwen Code 等）设计。它不支持 API 直接调用，所有请求必须经由兼容的客户端工具发起，并严格使用专属 API Key 与 Base URL 才能正确抵扣套餐额度。该服务已停止 Lite 套餐新购与续费，当前仅提供 Pro 套餐。

## 支持的模型/功能

- **支持模型（Pro 套餐）**：仅限以下精确版本（区分大小写，不可混用别名或旧版 ID）：
  - `qwen3.7-plus`（支持图片理解）
  - `qwen3.6-plus`（支持图片理解）
  - `qwen3.5-plus`（支持图片理解）
  - `kimi-k2.5`（支持图片理解）
  - `glm-5`
  - `MiniMax-M2.5`

> **注意**：文档 1 中称“Lite 套餐支持所有套餐模型”，但 Lite 套餐已于 2026 年 3 月 20 日起停止新购、4 月 13 日起停止续费 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。因此该描述已失效，当前实际可用模型仅限 Pro 套餐所列。

- **核心功能**：
  - 多模型统一接入（OpenAI / Anthropic 兼容协议）
  - 深度思考模式（Thinking Mode）：所有上述模型均默认支持，需在对应工具中显式启用（如 `/config` 切换、配置 `enable_thinking: true` 或 `reasoning: true`）[Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)
  - 图片理解能力：仅 `qwen3.7-plus`、`qwen3.6-plus`、`kimi-k2.5` 支持，需工具端传入 base64 图片数据

## 关键参数

| 参数 | 说明 | 取值/范围 |
|------|------|-----------|
| **API Key** | Coding Plan 专用密钥，格式为 `sk-sp-xxxxx` | 必须从 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取；与百炼通用 `sk-xxxxx` 不互通 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) |
| **Base URL** | 协议兼容入口，决定请求路由与认证方式 | OpenAI 兼容：`https://coding.dashscope.aliyuncs.com/v1`<br>Anthropic 兼容：`https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| **额度周期** | 三重滚动/重置机制，独立计费 | - 每 5 小时：6,000 次（滚动恢复，每分钟释放 5 小时前用量）<br>- 每周：45,000 次（每周一 00:00:00 UTC+8 重置）<br>- 每月：90,000 次（订阅日次月同时刻重置） |
| **并发限制** | 动态分配，非固定值 | 触发 `concurrency allocated quota exceeded` 时需等待后重试 |

## 使用方式

1. **订阅**：访问 [Coding Plan 购买页](https://common-buy.aliyun.com/coding-plan)，主账号可直接购买；RAM 子账号需先由主账号在 [权限管理](https://bailian.console.aliyun.com/cn-beijing/model/settings/permission) 中授予管理员权限。
2. **获取凭证**：在 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取 `sk-sp-xxxxx` API Key 与对应 Base URL。
3. **配置工具**：根据所选工具文档配置：
   - OpenAI 兼容工具（如 Qwen Code、OpenCode）→ 使用 `/v1` Base URL + `enable_thinking: true`（如需思考模式）
   - Anthropic 兼容工具（如 Claude Code）→ 使用 `/apps/anthropic` Base URL + `/config` 启用 Thinking mode
   - 注意：各工具对思考参数字段名、配置位置不同（如 OpenClaw 需设 `reasoning: true` + `compat.thinkingFormat: "qwen"`），详见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)
4. **开始使用**：启动工具后直接对话，系统自动按任务复杂度扣除额度（简单任务约 5–10 次，复杂任务 10–30+ 次）。

## 限制和注意事项

- **严禁 API 直接调用**：禁止用于自动化脚本、自定义后端服务或任何非交互式批量场景。违规将导致订阅暂停或 API Key 封禁 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。
- **地域无限制，但网络需直连**：海外用户可正常使用，但若遇连接中断（如 `Connection closed mid-response`），需排查本地代理或网络稳定性，确保可稳定访问 `coding.dashscope.aliyuncs.com`。
- **额度超限响应**：
  - `hour/week/month allocated quota exceeded` → 等待对应周期恢复
  - `429 usage allocated quota exceeded` → 降低请求频率，避免短时高 Token 消耗；大型任务建议拆分提交
- **模型与参数强校验**：
  - 报错 `model 'xxx' is not supported`：确认模型 ID 完全匹配且无空格/大小写错误
  - 报错 `InternalError.Algo.InvalidParameter: Range of max_tokens should be [1, xxxx]`：检查 `opencode.json` 中 `limit.output` 是否超出模型 `max_tokens` 上限（如 `glm-5` 为 32768）
- **数据授权**：输入与输出内容将用于服务优化，停止使用即终止后续授权，但已授权数据不溯及既往。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)


