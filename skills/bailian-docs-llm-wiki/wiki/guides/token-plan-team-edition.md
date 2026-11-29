# token plan team edition

Token Plan 团队版是面向企业团队的 API 调用配额订阅服务，以“坐席”为最小计费与权限单元，提供独立 API Key、分成员额度管理及跨坐席共享用量包能力。该服务仅支持华北2（北京）地域，适用于需统一管控 AI 资源消耗、成员权限与用量分析的开发团队。详细权益与运营规则参见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 支持的模型与内置工具

- **支持的模型**：覆盖千问（`qwen4-max`、`qwen3.8-flash` 等）、万相（`wan2.7-image-pro`、`wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash`、`deepseek-v4-pro-0813`）、月之暗面（`kimi-k2.7-code`）、智谱 AI（`glm-5.3`）、MiniMax（`MiniMax-M2.5`）、HappyHorse（`happyhorse-1.1-t2v`）等多厂商模型；`auto` 模型支持自动路由，但不支持 `tool_choice`、`thinking.budget_tokens` 和 `thinking_budget` 参数。  
- **限时活动**：`deepseek-v4-pro-0813` 等 4 款 DeepSeek 模型在每日 22:00–次日 08:00 调用享 Credits 5 折优惠；`qwen4-max-preview` 已下线，所有请求自动路由至 `qwen4-max` 并按其标准价格计费，预览期折扣不再适用 —— 详见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) 中的“支持的模型”章节。  
- **内置工具**：`web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter` 等能力通过 Responses API 自动触发，按实际调用消耗 Credits，无需额外接入。

> **注意**：文档 1 明确指出 `qwen4-max-preview` 已下线且请求自动路由至 `qwen4-max`，而文档 2 未涉及模型变更说明。开发者应以 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) 的声明为准，及时更新客户端配置中的 model ID。

## 关键参数

- **坐席（Seat）**：最小订阅单位，每个坐席绑定一名成员、生成一个独立 API Key，不可共享；坐席类型决定月度 Credits 额度（标准/高级/尊享：25K/100K/250K Credits/坐席/月）。  
- **共享用量包**：按个购买（¥5,000/个，625,000 Credits/个），有效期 1 个月，到期未用清零；用于抵扣单个坐席超额消耗，抵扣顺序遵循 [用量与额度·抵扣顺序](../../raw/token-plan-guide/token-plan-usage-quota.md#tpuq-h-order)。  
- **成员级用量控制**：管理员可为已分配坐席的成员单独设置共享用量包额度上限（每 24 小时限设一次），实际可用额度取“设置上限”与“组织剩余共享包余量”的较小值 —— 具体操作见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

## 使用方式

1. **订阅与坐席分配**：主账号或 RAM 账号在 Token Plan 控制台「我的订阅」页面完成坐席加购/升级/续费；坐席分配需进入「成员管理」→「分配席位」，系统自动生成 API Key 与 Base URL。  
2. **成员接入**：支持手动添加（仅 API 调用）、SSO（SAML 2.0）或钉钉登录（成员可自主访问管理平台）；SSO 配置需先移出全部成员，且 SP Entity ID 与 ACS URL 必须同步填入企业 IdP —— 配置细节参见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。  
3. **API 调用**：成员使用分配的 API Key 及对应 Base URL（如 `https://dashscope.aliyuncs.com/api/v1`）发起请求，模型选择、参数传递与响应解析方式与标准百炼 API 一致。

## 限制和注意事项

- **地域限制**：仅支持华北2（北京）地域，海外调用需自行确保符合当地法律法规要求 —— 此限制在 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) 开篇即明确说明。  
- **坐席生命周期**：  
  - 已使用 Credits 的坐席不可退订；退订后 API Key 立即失效，重新购买后原 Key 恢复可用；  
  - 移出成员时：若该成员未消耗 Credits，席位回归资源池；若已消耗，则席位永久释放，不可再分配；  
  - 团队版不支持降配（如从尊享降为标准），需等待当前订阅到期后重新购买。  
- **权限隔离**：所有者与管理员可查看全部用量与管理成员，成员仅能使用自身 API Key，无法查看团队订阅详情或他人用量 —— 权限模型详见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。  
- **额度规则**：续费不增加当期额度；坐席升级/加购的新增 Credits 按剩余订阅时长折算发放；各坐席额度独立计量，不跨坐席共享（共享用量包除外）。

## 来源文档

- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)


