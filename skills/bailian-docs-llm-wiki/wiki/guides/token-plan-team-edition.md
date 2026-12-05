# token plan team edition

Token Plan 团队版是百炼平台面向多人协作场景的订阅方案，以"坐席"为最小订阅单位，每个坐席绑定一名成员并对应独立 API Key。团队版提供三档坐席和跨坐席共享用量包，支持通过 SSO/钉钉统一管理成员身份与席位分配。本文汇总团队版的套餐定价、支持模型、团队管理操作及关键限制。

## 套餐与定价

团队版目前仅支持**华北2（北京）**地域。主账号和 RAM 账号均可订阅，支持按月购买或连续包月。详细权益说明见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

### 坐席档位

| 坐席类型 | 价格 | 月度额度 | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 Credits | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 Credits | 日常高频 AI 编程/办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 Credits | 重度依赖 AI 的核心开发者 |

每个坐席的 Credits **独立计量，不跨坐席共享**。超出部分从共享用量包抵扣。

### 共享用量包

| 档位 | 价格 | 额度 | 有效期 |
| --- | --- | --- | --- |
| 共享用量包 | ¥5,000/个 | 625,000 Credits | 1 个月，到期未用清零 |

管理员可按成员设置共享用量包额度上限，控制单人消耗。

## 支持的模型

团队版覆盖多个模型系列，完整列表见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。主要模型如下：

**千问系列**：`auto`（智能路由）、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-plus`、`qwen3.6-flash`，以及图片生成（`qwen-image-2.0` / `qwen-image-2.0-pro` / `qwen-image-3.0-pro`）、语音合成（`qwen-audio-3.0-tts-plus`）、实时语音对话（`qwen-audio-3.0-realtime-plus`）、语音识别（`qwen-audio-3.0-asr-flash`）。

**DeepSeek**：`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`。

**其他**：万相（`wan2.7-image` / `wan2.7-image-pro` / `wan3.0-video`）、月之暗面（`kimi-k2.7-code` / `kimi-k2.6` / `kimi-k2.5`）、智谱 AI（`glm-5.4` ~ `glm-5`）、MiniMax（`MiniMax-M2.5`）、HappyHorse（视频生成）、领域模型（`decision-model`）。

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 仍可调用但自动路由至 `qwen4-max`，按 qwen4-max 标准价格计费，预览期限时折扣不再适用。建议将配置中的模型 ID 更新为 `qwen4-max`。

### 内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣：

| 工具能力 | 工具名称 |
| --- | --- |
| 联网搜索 | `web_search` |
| 文搜图 | `web_search_image` |
| 图搜图 | `image_search` |
| 网页抓取 | `web_extractor` |
| 代码解释器 | `code_interpreter` |

### 限时优惠

每晚 22:00 – 次日 08:00 调用 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`，Credits 消耗享五折。活动内容和有效期以页面最新内容为准。

## 团队管理与使用方式

团队管理的完整操作指南见[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 角色与权限

| 角色 | 权限范围 |
| --- | --- |
| 所有者 | 添加/移除成员、分配/回收席位、修改角色、设置共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同，由所有者授予，可被移除或降级 |
| 成员 | 使用分配的 API Key 和 Base URL 调用模型 |

成员无法自行查看团队订阅和额度信息，需联系管理员。

### 添加成员

- **手动添加**：在成员管理页面填写用户名（英文字母、数字、下划线）和角色，可同时分配席位。分配后系统自动生成 API Key，连同 Base URL 发给成员即可调用。此方式成员不能登录管理平台。
- **SSO / 钉钉登录**：完成 SAML 或钉钉接入配置后，成员从管理平台登录页对应入口登录即自动加入组织，可自管席位和 API Key。

### 席位操作

- **分配席位**：在成员管理页面选择目标成员 → 分配席位 → 选择档位，系统自动生成 API Key。
- **回收席位**：回收后原成员无法使用该席位 Credits；重新分配给新成员后，原 API Key 仍可使用（如需更换可重置）。
- **重置 API Key**：重置后原 Key 立即失效，需将新 Key 发给成员。

### SSO 接入

支持标准 SAML 2.0 和钉钉两种方式：

- **SAML**：在控制台 SSO 配置区域填入企业 IdP 信息（Entity ID、SSO URL、Certificate），保存后获取 ACS URL 和 SP Entity ID 回填到企业 IdP。前提条件：组织内有成员时需先全部移出才能编辑 SSO 配置。
- **钉钉**：创建钉钉企业内部应用，获取 Client ID / Client Secret，配置回调域名 `https://account-enterprise.bailian.aliyunportal.com/api/v1/auth/dingtalk/callback`，开通通讯录读权限并发布，最后在控制台填入凭证。

### 用量监控

管理员可在控制台**团队用量分析**页面查看各坐席总额度、已用 Credits、消耗趋势及成员明细。

## 订阅管理

- **加购坐席**：新坐席与现有订阅统一到期，费用和额度按剩余时长折算。
- **升级坐席**：支持单个或批量升级至更高档位，按剩余时长补缴差价，新增额度同步折算发放，已用 Credits 不清零。
- **续费**：支持手动续费和自动续费（到期前 3 天自动扣款）。续费不增加当前周期额度。
- **退订**：按坐席维度退订，已有用量消耗的坐席不可退订。退款原路退回，预计 1–3 个工作日到账。

## 限制与注意事项

- **地域限制**：仅支持华北2（北京）。海外调用需确认符合当地法律法规。
- **不支持降配**：如需更低坐席类型，须等当前订阅到期后重新订阅。
- **API Key 生命周期**：退订后 Key 不可用，重新购买后原 Key 恢复；移出成员后 Key 立即失效。
- **席位回收规则**：成员已使用 Credits 的情况下，移出后席位**不会**回到资源池，无法再分配。未使用 Credits 的成员移出后席位可重新分配。
- **共享用量包额度设置**：每 24 小时仅可设置一次，且仅限已分配席位的成员。
- **`auto` 模型参数限制**：不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。
- **RAM 子账号**：使用前需由主账号完成授权。
- **团队版与个人版**可同时持有，各自独立计费。

## 来源文档

- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)



