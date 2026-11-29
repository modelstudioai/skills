# token plan guide

Token Plan 是阿里云百炼面向开发者提供的 AI 模型订阅服务，以 Credits 为统一计量单位，支持在兼容的编程与智能体工具中交互式调用模型。其核心设计是将模型调用成本与额度管理解耦，通过专属 API Key（`sk-sp-`）实现额度隔离、自动抵扣和细粒度用量控制。本文档面向开发者，聚焦关键配置、消耗逻辑与避坑要点。

## 支持的模型/功能

Token Plan 支持千问（Qwen）、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 等主流模型，但**个人版与团队版支持的模型范围不同**，具体清单需查阅对应版本文档：[个人版支持的模型](../token-plan-personal/token-plan-personal-overview.md#tppo-h-models) 和 [团队版支持的模型](../token-plan-team-edition/token-plan-team-overview.md#tpto-h-models)。  
支持的功能包括：

- **模型内置工具**：联网搜索、文搜图、图搜图、网页抓取、代码解释器等，通过 Responses API 自动触发，按 Credits 抵扣；
- **多模态能力**：图像生成、视频生成、语音合成/识别、实时语音对话等，需通过独立接口或工具扩展机制（Skill/Slash Command/Agent）接入，**不可直接通过文本模型 Base URL 调用**；
- **Harness 权益**：个人版 Standard/Pro 套餐附赠，提供 AgentStudio 工具免费额度（如 RAG、Memory、Managed Agent），使用 `sk-` 开头的百炼通用 API Key，**不占用 Credits**，详见 [Harness 权益](../token-plan-personal/token-plan-harness-benefits.md)。

> **注意**：文档 3 中称“模型内置工具”与 Harness 同名工具功能一致，但计费逻辑完全不同——前者走 `sk-sp-` Key + Token Plan Base URL，消耗 Credits；后者走 `sk-` Key + 百炼通用 Base URL，消耗 Harness 权益额度。二者不可混用，否则将导致误计费或调用失败。

## 关键参数

- **API Key**：必须使用 `sk-sp-` 开头的 Token Plan 专属 API Key；`sk-`（百炼通用）或 Coding Plan Key 均无效；
- **Base URL**：必须配套使用 Token Plan 的 Base URL（非 `dashscope.aliyuncs.com` 或 `coding.dashscope.aliyuncs.com`），具体见 [接入AI工具·通用配置](../use-chat-client-or-development-tool.md#tpa-h-config)；
- **Credits 消耗公式**：单次请求 Credits = 输入 Token × 单价 + 缓存 Token × 缓存单价 + 输出 Token × 单价。单价因模型而异（如 `qwen3.8-max` 高于 `qwen3.8-flash`），缓存命中单价通常更低；
- **夜间折扣**：个人版与团队版在每日 22:00–08:00 对部分模型提供 Credits 折扣，具体模型与折扣率见 [个人版支持的模型](../token-plan-personal/token-plan-personal-overview.md#tppo-h-models) 和 [团队版支持的模型](../token-plan-team-edition/token-plan-team-overview.md#tpto-h-models)。

## 使用方式

1. **获取凭证**：在百炼控制台购买套餐后，获取 `sk-sp-` 开头的 API Key；
2. **配置工具**：按所用工具（如 Claude Code、Qwen Code、OpenClaw、Hermes Agent 等）的指南配置 Key 与 Base URL，示例见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)；
3. **接入 Harness（可选）**：Standard/Pro 用户可额外配置 Harness 服务，使用 `sk-` Key 调用 AgentStudio 工具，不消耗 Credits，配置方法见 [接入 Harness](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md#接入-harness)；
4. **监控用量**：
   - 个人版：访问 [个人版用量详情](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal/usage-detail)；
   - 团队版：管理员访问 [团队用量分析](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/usage)。

## 限制和注意事项

- **额度独立性**：Token Plan 套餐额度、用量包、共享用量包三者相互独立，且与免费额度、资源包、节省计划、账户余额**完全隔离**，详见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)；
- **抵扣顺序严格**：优先抵扣当月套餐额度 → 套餐用尽后抵扣用量包（个人版）或共享用量包（团队版）→ 用尽后调用被阻断，**不会自动转为按量计费**；
- **禁止生产自动化**：Token Plan 仅限交互式开发（如 Cursor、Claude Code 等工具内手动发起），**严禁用于后台脚本、定时任务、API 服务后端等非交互场景**，违规可能导致订阅暂停或 Key 封禁；
- **并发与限流**：个人版档位决定建议并发数（Lite：1–2；Pro：6–8），超限将触发 `429 Requests rate limit exceeded`；团队版虽无明确档位限制，但仍受平台动态并发上限约束；
- **RAM 子账号授权**：需主账号授予 `AliyunTokenPlanFullAccess` + `AliyunBSSFullAccess` + 百炼控制台权限，否则“我的订阅”页面可能为空，详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)；
- **升级与降配**：支持升配（按剩余天数折算补差与新增 Credits），**不支持降配**；个人版与团队版为独立产品，不可互相转换或合并额度。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)


