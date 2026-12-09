# token plan team edition

Token Plan 团队版是百炼平台面向多人协作场景的订阅方案，以**席位（坐席）**为最小订阅单位，每个席位绑定一名成员并自动生成独立 API Key。团队版提供标准、高级、尊享三档坐席，配合跨坐席共享用量包实现弹性额度管理，支持千问、DeepSeek、Kimi 等主流模型及图片/视频生成能力。本文汇总套餐定价、模型列表、团队管理与接入配置的核心信息，供开发者快速上手。

---

## 套餐与定价

> 详细权益说明参见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

### 坐席档位

| 坐席类型 | 价格 | 月度 Credits | 适用场景 |
|---------|------|-------------|---------|
| 标准坐席 | ¥150/坐席/月 | 25,000 | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 | 日常高频 AI 编程/办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 | 重度依赖 AI 的核心开发者 |

- 每个坐席的 Credits **独立计量，不跨坐席共享**。
- 订阅周期支持按月购买和连续包月；主账号和 RAM 账号均可订阅。

### 共享用量包

当个别坐席超出套餐额度时，可从共享用量包抵扣：

| 档位 | 价格 | 额度 | 有效期 |
|-----|------|------|-------|
| 共享用量包 | ¥5,000/个 | 625,000 Credits | 1 个月（到期未用自动清零） |

管理员可按成员设置共享用量包的额度上限，控制单人消耗。

---

## 支持的模型

### 文本 / 推理 / 视觉理解

| 厂商 | 代表模型 ID |
|-----|-----------|
| 千问 | `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-plus`、`qwen3.6-flash` |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` |
| 月之暗面 | `kimi-k3.1-pro`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5` |
| 智谱 AI | `glm-5.4`、`glm-5.3`、`glm-5.2`、`glm-5.1`、`glm-5` |
| MiniMax | `MiniMax-M2.5` |
| 领域模型 | `decision-model`（调用消耗 Credits） |

### 图片 / 视频 / 语音

| 能力 | 模型 ID |
|-----|--------|
| 图片生成 | `qwen-image-2.0`、`qwen-image-2.0-pro`、`qwen-image-3.0-pro`、`wan2.7-image`、`wan2.7-image-pro` |
| 视频生成 | `wan3.0-video`、`happyhorse-1.1-i2v/t2v/r2v`、`happywan` |
| 语音合成 | `qwen-audio-3.0-tts-plus` |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` |
| 语音识别 | `qwen-audio-3.0-asr-flash` |

### 内置工具（Responses API 自动触发）

`web_search`（联网搜索）、`web_search_image`（文搜图）、`image_search`（图搜图）、`web_extractor`（网页抓取）、`code_interpreter`（代码解释器），均按 Credits 抵扣。

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 仍可调用但会自动路由至 `qwen4-max`，预览期限时折扣不再适用，费用可能高于预览期。建议将配置中的模型 ID 更新为 `qwen4-max`。详见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) 中的模型升级说明。

> **注意**：`auto` 模型不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。

### 限时优惠

每晚 22:00–次日 08:00 调用 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`，Credits 消耗享 **5 折**。活动内容和有效期以页面最新公告为准。

---

## 团队管理

> 完整操作流程参见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 角色与权限

| 角色 | 核心权限 |
|-----|---------|
| 所有者 | 添加/移除成员、分配/回收席位、修改角色、设置共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同（由所有者授予，可被移除或降级） |
| 成员 | 使用分配的 API Key + Base URL 调用模型；无法查看团队订阅和额度余量 |

### 成员接入方式

1. **手动添加**：管理员在控制台填写用户名和角色，分配席位后系统生成 API Key，发给成员即可调用（成员不能登录管理平台）。
2. **SSO（SAML 2.0）**：对接企业 IdP，成员通过 SSO 登录管理平台自动加入组织。需配置 SP Entity ID、ACS URL 及 IdP 信息。
3. **钉钉登录**：创建钉钉企业内部应用，配置回调域名和通讯录读权限后，成员通过钉钉登录自动加入。

### 席位生命周期

- **分配**：选择成员 → 分配席位版本 → 系统自动生成 API Key。
- **回收**：回收后席位转为未分配，原成员无法使用该席位 Credits；重新分配后原 API Key 仍可用。
- **移出成员**：若成员**未消耗** Credits，席位回到资源池可再分配；若**已消耗**，席位不回池，不可再分配。

### 共享用量包额度控制

默认不限制。启用上限后，实际可用额度 = min(设置上限, 组织共享用量包余量)，按订阅周期重置。**每 24 小时仅可设置一次**，且仅已分配席位的成员可设置。

---

## 订阅管理

| 操作 | 要点 |
|-----|------|
| 加购坐席 | 新坐席与现有订阅统一到期，费用和 Credits 按剩余时长折算 |
| 升级坐席 | 补缴差价，新增 Credits 按剩余时长折算发放，已用 Credits 不清零；支持批量升级 |
| 续费 | 支持手动续费和自动续费（到期前 3 天扣款）；续费不增加当前周期额度 |
| 退订坐席 | 按坐席维度退订，已有用量消耗的坐席不可退订；退款 1–3 个工作日到账 |

> **注意**：退订后 API Key 立即不可用；重新购买后原 API Key 恢复可用，无需重新配置工具。团队版**不支持降配**，如需更低档位须等到期后重新订阅。团队版与个人版可同时持有，各自独立计费。

---

## 限制与注意事项

1. **地域限制**：团队版目前仅支持**华北2（北京）**地域。海外调用需确认符合当地法律法规。
2. **RAM 授权**：RAM 子账号使用前需主账号完成授权，具体策略见权限与使用规范文档。
3. **席位不可共享**：每个席位绑定一个成员、对应一个 API Key，不可多人共用。
4. **SSO 配置前提**：组织内有成员时无法编辑 SSO 配置，需先全部移出。
5. **API Key 重置**：重置后原 Key 立即失效，需重新分发给成员。
6. **Credits 不跨坐席**：各坐席月度额度独立，超额部分走共享用量包抵扣。

更多入口和导航信息参见 [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md)。

## 来源文档

- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)


