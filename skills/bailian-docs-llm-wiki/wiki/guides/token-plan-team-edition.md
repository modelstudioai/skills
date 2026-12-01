# token plan team edition

[Token](../concepts/token.md) Plan Team Edition 是面向企业团队的 AI 资源订阅服务，通过席位（Seat）+ 共享用量包（Shared Quota Pack）双层额度模型，实现成员级资源分配、用量隔离与弹性补充。所有成员在组织内共享统一 API 接入点（Base URL），但拥有独立 API Key 和可配置的用量策略。该方案适用于需集中管控、分权使用、按需扩容的开发团队。

## 支持的模型/功能

- **支持模型**：覆盖千问（Qwen）、万相（WanXiang）、DeepSeek、月之暗面（Kimi）、智谱 AI（GLM）、MiniMax、HappyHorse 等多厂商模型，包括文本生成、视觉理解、图片/视频生成、语音合成与识别等能力。完整列表见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md#tpto-h-models)。
- **`auto` 模型**：平台智能路由模型，自动匹配最优底层模型以平衡效果与成本；但不支持 `tool_choice`、`thinking.budget_tokens` 或 `thinking_budget` 参数。
- **内置工具**：`web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter` 等能力由模型原生支持，调用即生效，按 Credits 抵扣，无需额外接入 —— 详见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md#tpt01-h-builtin)。
- **限时优惠**：`deepseek-v4-pro-0813` 等指定模型在每日 22:00–08:00 调用享 5 折 Credits 抵扣；`qwen4-max-preview` 已下线，请求自动路由至 `qwen4-max` 并按其标准计费，预览期折扣不再适用 —— 此变更说明见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md#tpto-h-models)。

> **注意**：文档 2 明确指出“[Token](../concepts/token.md) Plan 团队版目前仅支持**华北2（北京）**地域”，而文档 1 未提及地域限制。开发者在部署前必须确认调用方网络可访问 `cn-beijing` 地域 endpoint，否则将触发鉴权或路由失败。

## 关键参数

| 参数 | 说明 | 来源 |
|------|------|------|
| `Base URL` | 统一 API 入口地址，由管理员在控制台「设置」→「基本信息」中获取并分发给成员；所有成员共用同一 Base URL | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md#tpt03-h-enter) |
| `API Key` | 成员级密钥，由系统在分配席位或手动添加成员时自动生成；支持重置（重置后原 Key 立即失效） | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md#tpt03-h-reset-key) |
| `shared_usage_quota_limit` | 单成员共享用量包额度上限（单位：Credits），启用后实际可用额度 = `min(设置上限, 组织剩余共享包)`；每 24 小时仅可设置一次 | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md#tpt03-h-share-limit) |
| `seat_type` | 席位类型（`standard`/`advanced`/`premium`），决定每月基础 Credits 额度（25k/100k/250k）及价格 | [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md#tpt01-h-seat-plans) |

## 使用方式

1. **管理员初始化**  
   - 主账号或已授权 RAM 用户登录 [Token](../concepts/token.md) Plan 控制台 → 「我的订阅」→ 「团队版」卡片点击「设置」，完成组织名称、SSO/钉钉配置及获取管理平台地址。
   - 加购席位（标准/高级/尊享）或共享用量包，操作入口为「加购坐席」或「共享用量包」区域。

2. **成员接入**  
   - **手动添加成员**：管理员在「成员管理」→「添加成员」填写用户名（仅限 `[a-zA-Z0-9_]`），分配席位后系统自动生成 API Key 与 Base URL，需管理员主动分发。
   - **SSO/钉钉接入**：成员通过管理员提供的管理平台地址，选择对应登录方式（SAML 或钉钉）自动加入，无需人工添加；API Key 可在管理平台内自助查看/重置。

3. **API 调用**  
   - 所有请求均使用统一 Base URL（如 `https://dashscope.aliyuncs.com/api/v1`），并在 `Authorization: Bearer <API_KEY>` 中携带成员专属 Key。
   - 模型调用路径与标准 DashScope API 一致（如 `/chat/completions`），无需额外 header 或 path 修饰。

## 限制和注意事项

- **地域限制**：仅支持 `cn-beijing`（华北2）地域调用，海外用户需自行确保合规性与网络可达性。
- **席位不可转让**：席位绑定成员后，若该成员已消耗 Credits，则移出组织后席位**不会回归资源池**，无法重新分配（见[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md#tpt03-h-remove-member)）。
- **共享用量包规则**：每个包有效期为 1 个月，到期未用额度清零；抵扣顺序为「坐席额度 → 共享用量包」，具体逻辑见[用量与额度·抵扣顺序](../token-plan-guide/token-plan-usage-quota.md#tpuq-h-order)（原文档未提供该路径，此处引用为占位说明，实际链接由系统生成）。
- **权限隔离**：所有者/管理员权限严格限定于本组织内，**不涉及跨阿里云账号授权**；成员无法查看团队订阅、坐席总量或共享包余量，仅能使用分配的 API Key 调用模型。
- **退订与续费**：已有用量的坐席不可退订；续费不增加当期额度，新额度从下一周期起生效；团队版不支持降配（如需低档席位，须等待当前订阅到期后重新购买）。

## 来源文档

- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)


