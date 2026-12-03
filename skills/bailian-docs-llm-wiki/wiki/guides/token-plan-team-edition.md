# token plan team edition

Token Plan 团队版是面向企业团队的 API 调用配额订阅服务，以“坐席”为最小计费与权限单元，提供分档额度、共享用量包、成员分级管理及 SSO/钉钉集成能力。所有坐席均绑定独立 API Key，额度按月独立计量且不可跨坐席共享；共享用量包用于弹性补充超限消耗。该服务当前仅支持华北2（北京）地域，详见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 支持的模型与内置工具

团队版支持调用百炼平台全部公开模型，包括千问（Qwen）、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 及领域模型 `decision-model`。其中：

- `auto` 模型自动路由至最优底层模型，但**不支持** `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数；
- `qwen4-max-preview` 已下线，请求将自动路由至 `qwen4-max`，Credits 按 `qwen4-max` 标准计费，预览期折扣不再适用 —— 建议及时更新客户端配置中的模型 ID；
- `deepseek-v4-pro-0813` 等 4 款 DeepSeek 模型在每日 22:00–08:00 享 Credits 5 折优惠。

> **注意**：文档 1 中列出 `qwen3.8-flash`、`qwen3.7-plus` 等模型，但未说明其是否已归入 `qwen4-max` 或其他新版本体系；实际调用前请以控制台模型列表或 [API 文档](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) 实时状态为准。

模型内置工具（如 `web_search`、`image_search`、`code_interpreter` 等）通过 Responses API 自动触发，按 Credits 抵扣，无需单独接入或额外授权，详情见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 关键参数

| 参数 | 说明 | 来源 |
|------|------|------|
| `seat_type` | 坐席类型：`standard`（标准）、`advanced`（高级）、`premium`（尊享），对应不同月度 Credits 额度（25k / 100k / 250k） | [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) |
| `shared_package_count` | 共享用量包购买数量，每包含 625,000 Credits，有效期 1 个月，到期清零 | [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) |
| `member_share_limit` | 单成员共享用量包使用上限（单位：Credits），由管理员在[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)中设置，每 24 小时最多修改一次 | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) |

## 使用方式

1. **开通与分配**：主账号或已授权 RAM 账号在 Token Plan 控制台 → **我的订阅** → **团队版**卡片点击**设置**完成组织初始化，再通过**分配座席**添加成员并分配坐席类型；
2. **成员接入**：
   - 手动添加成员后，系统自动生成 API Key 与 Base URL，需管理员手动分发；
   - 启用 SSO（SAML 2.0）或钉钉接入后，成员通过对应入口登录即自动加入，可自主管理 API Key；
3. **调用模型**：成员使用分配的 API Key 和 Base URL，按标准 OpenAI/Anthropic 兼容接口发起请求（如 `/v1/chat/completions`），无需额外鉴权；
4. **用量监控**：管理员通过[团队用量分析](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/usage)实时查看各坐席额度、消耗明细及趋势图。

## 限制和注意事项

- **地域限制**：仅支持华北2（北京）地域，海外调用需自行确保合规性；
- **坐席不可降配**：团队版不支持将已购坐席降级为低档位，需等待当前订阅到期后重新购买；
- **退订约束**：已产生 Credits 消耗的坐席不可退订；退订后 API Key 立即失效，但重新购买成功后原 Key 自动恢复可用；
- **共享用量包抵扣顺序**：优先使用坐席自有额度，超限部分按组织内共享用量包余量抵扣；若为成员设置了 `member_share_limit`，则实际可用额度取 `min(组织共享余量, 成员上限)`；
- **SSO 配置前提**：组织内存在成员时无法编辑 SAML 配置，须先移出全部成员；
- **角色隔离**：成员无法查看团队订阅、坐席额度或共享用量包余量，仅所有者与管理员拥有完整用量视图和管理权限，详见[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

## 来源文档

- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)


