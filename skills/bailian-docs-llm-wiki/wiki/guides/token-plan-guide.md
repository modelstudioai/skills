# token plan guide

Token Plan 是阿里云百炼面向开发者提供的 AI 模型订阅服务，以 Credits 为统一计量单位，支持在兼容的编程与智能体工具中交互式调用模型。其核心设计聚焦于简化计费、明确权限边界和保障使用合规性，不适用于自动化脚本或生产环境后端调用。所有模型调用必须通过 `sk-sp-` 开头的专属 API Key 和配套 Base URL 完成，否则将无法抵扣套餐额度。

## 支持的模型与功能

Token Plan 支持千问（Qwen）、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 等主流模型，以及决策模型、图像生成、视频生成、语音合成/识别等多模态能力。**个人版与团队版支持的模型范围不同**，且部分高价模型（如 `qwen3.8-max`）支持细粒度控制参数（如 `enable_thinking`、`reasoning_effort`、`thinking_budget`），但 `auto` 模型不支持 `thinking_budget` [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。  
模型内置工具（如联网搜索、代码解释器）通过 Responses API 自动触发，按 Credits 计费；而 Harness 权益中的同名工具需使用 `sk-` 开头的百炼通用 API Key 调用，不占用 Credits [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。  
> **注意**：文档 2 中列出的接入工具（如 Claude Code、Qwen Code、OpenClaw 等）均属“交互式使用”范畴，但文档 3 明确禁止将 Token Plan API Key 用于“自动化脚本、自定义应用程序后端或任何非交互式批量调用场景”——二者逻辑一致，强调使用场景限制是刚性合规要求，而非仅推荐。

## 关键参数

- **API Key**：必须为 `sk-sp-` 开头的 Token Plan 专属密钥，不可与 `sk-`（百炼通用）或 Coding Plan 密钥混用。  
- **Base URL**：必须匹配 Token Plan 协议（非 `dashscope.aliyuncs.com`），具体地址见各工具接入指南。  
- **Credits 消耗因子**：单次调用消耗由三类 Token 共同决定：输入 Token（含历史消息、系统提示词、工具 Schema）、缓存 Token（命中时单价更低）、输出 Token（受思考模式开关及 `reasoning_effort` 影响）。视频等多模态任务按异步完成时间统一结算，消耗随分辨率、时长显著上升 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。  
- **并发与限流**：个人版档位对应建议并发数（Lite: 1–2，Pro: 6–8），超限将触发 `429 Requests rate limit exceeded`；团队版虽无固定上限，但存在平台级动态并发限制 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。

## 使用方式

1. **开通与配置**：在百炼控制台购买套餐 → 获取 `sk-sp-` API Key → 按所用工具（如 [Claude Code](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)、Qwen Code、Qoder 等）的 CLI 配置命令完成接入。  
2. **Harness 权益调用**：Standard/Pro 套餐附赠 Harness 工具（如 RAG、Memory、Managed Agent），需使用 `sk-` Key 和独立 MCP URL 或 CLI 命令调用，不消耗 Credits [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。  
3. **用量监控**：个人版用户访问 [个人版用量详情](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal/usage-detail)，团队管理员访问 [团队用量分析](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/usage)。  

## 限制和注意事项

- **权限隔离**：个人版与团队版额度完全独立，不可共享；同一账号可同时持有两者，但 API Key 不互通 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。  
- **使用范围限制**：仅限在官方指定的交互式工具（Cursor、Claude Code、Qoder 等）中使用；**禁止用于自动化脚本、定时任务、Web 后端等非交互场景**，违规可能导致订阅暂停或 Key 封禁 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。  
- **RAM 子账号**：需主账号授予 `AliyunTokenPlanFullAccess` + `AliyunBSSReadOnlyAccess`（个人版）或 `AliyunBSSFullAccess`（团队版），否则“我的订阅”页面可能为空 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。  
- **额度规则**：按订阅月重置（非每月 1 日），剩余额度不结转；升级套餐按剩余天数折算补差与新增 Credits，降配不支持 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。  
- **数据政策**：个人版对话数据用于服务优化；团队版明确承诺不用于模型训练 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)


