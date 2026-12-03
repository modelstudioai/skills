# token plan team edition

Token Plan Team Edition 是面向企业团队的 AI 资源订阅服务，通过席位（seat）制管理成员访问权限与用量配额，支持 SSO/钉钉统一身份接入、细粒度用量控制及跨坐席弹性共享用量包。所有 API 调用均按 Credits 计费，额度按月重置，适用于需集中管控、审计和成本分摊的开发团队。核心能力覆盖成员生命周期管理、模型调用、用量分析与订阅运维。

## 支持的模型与功能

- **支持的模型**：涵盖千问（`qwen4-max`、`qwen3.8-flash`、`qwen-image-3.0-pro`、`qwen-audio-3.0-realtime-plus` 等）、万相（`wan2.7-image-pro`、`wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash`、`deepseek-v4-pro-0813`）、月之暗面（`kimi-k2.7-code`）、智谱 AI（`glm-5.3`）、MiniMax（`MiniMax-M2.5`）、HappyHorse（`happyhorse-1.1-t2v`）及领域模型 `decision-model`。  
- **内置工具**：`web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter` 等工具能力随模型响应自动触发，按 Credits 抵扣，无需单独接入。  
- **特殊规则**：`auto` 模型不支持 `tool_choice`、`thinking.budget_tokens` 和 `thinking_budget` 参数；`qwen4-max-preview` 已下线，请求自动路由至 `qwen4-max` 并按其标准计费 —— 详见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 关键参数

| 参数 | 说明 | 来源 |
|------|------|------|
| `Base URL` | 成员调用模型时必需的 endpoint，格式为 `https://dashscope.aliyuncs.com/api/v1/` 或百炼专属地址，由管理员在分配席位后提供 | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) |
| `API Key` | 每个席位独立生成，绑定成员身份，用于鉴权；可随时重置，原 Key 立即失效 | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) |
| `Credits` | 计费与用量计量单位，不同模型/操作消耗不同；标准坐席含 25,000 Credits/月，高级/尊享坐席分别为 100,000 / 250,000 Credits/月 | [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) |
| `共享用量包额度` | 管理员可为单个成员设置上限（单位：Credits），启用后实际可用额度 = min(设置上限, 组织共享用量包余量)；每 24 小时仅可设置一次 | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) |

> **注意**：文档 2 中明确“每个坐席的月度 Credits 独立计量，不跨坐席共享”，但文档 1 的“设置共享用量包额度”说明中称“实际可用额度取设置上限与组织可用共享用量包余量的较小值”。二者逻辑一致，但文档 1 未强调“坐席额度优先于共享包抵扣”，易引发误解。完整抵扣顺序请参考 [用量与额度·抵扣顺序](../token-plan-guide/token-plan-usage-quota.md#tpuq-h-order)（该链接原文存在，但不在本次提供的原始文档中）。

## 使用方式

1. **开通与配置**：主账号或 RAM 子账号登录 Token Plan 控制台 → 进入**我的订阅** → 订购团队版 → 在**团队版卡片**点击**设置**完成组织基本信息、SSO 或钉钉接入配置（[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)）。
2. **添加成员与分配席位**：
   - 手动添加：填写用户名（英文字母/数字/下划线），选择角色，勾选“同时分配席位” → 系统自动生成 API Key 与 Base URL；
   - SSO/钉钉加入：成员通过管理平台地址（见设置页“基本信息”）登录即自动入组。
3. **调用模型**：成员使用分配的 API Key 和 Base URL，按标准 OpenAI/Anthropic 兼容接口发起请求（如 `/v1/chat/completions`），模型 ID 直接传入 `model` 字段（如 `"model": "qwen4-max"`）。
4. **用量监控**：所有者/管理员访问 [团队用量分析](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/usage) 查看坐席额度、消耗趋势及成员明细。

## 限制和注意事项

- **地域限制**：团队版目前仅支持 **华北2（北京）** 地域；海外调用需自行确保合规性 —— 见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。
- **席位回收规则**：移出成员时，若其**尚未使用 Credits**，席位立即回归资源池；若**已使用 Credits**，席位不可回收再分配 —— 此规则直接影响资源复用效率，需提前规划。
- **API Key 生命周期**：退订坐席后 Key 不可用；续费成功后原 Key 自动恢复有效；如需更换，必须主动执行[重置 API Key](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md#tpt03-h-reset-key)。
- **升级与退订**：团队版**不支持降配**（如从尊享降为标准），仅能到期后重新订阅；已有用量的坐席不可退订。
- **SAML 配置约束**：组织内存在成员时**无法编辑 SSO 配置**，须先清空成员 —— 此限制在 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) 中明确标注，生产环境变更前务必评估影响。

## 来源文档

- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)


