# token plan team edition

Token Plan 团队版是百炼平台面向团队的订阅制 AI 模型调用方案，以坐席（席位）为最小订阅单位，每个坐席绑定一个成员并自动生成独立 API Key。团队版提供标准、高级、尊享三档坐席及跨坐席共享用量包，支持千问、DeepSeek、万相等多家模型，适用于需要统一管理成员用量和权限的开发团队。

## 套餐与定价

团队版目前仅支持**华北2（北京）**地域。主账号和 RAM 账号均可订阅，支持按月购买和连续包月。详细定价与权益说明参见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

### 坐席档位

| 坐席类型 | 价格 | 月度额度 | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 Credits | 轻度使用 AI 辅助的团队成员 |
| 高级坐席 | ¥550/坐席/月 | 100,000 Credits | 日常高频使用 AI 编程或办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 Credits | 重度依赖 AI 的核心开发者 |

每个坐席的月度 Credits **独立计量，不跨坐席共享**。超出坐席额度的部分可通过共享用量包抵扣。

### 共享用量包

| 档位 | 价格 | 额度 | 有效期 |
| --- | --- | --- | --- |
| 共享用量包 | ¥5,000/个 | 625,000 Credits | 1 个月（到期未用自动清零） |

所有者和管理员可按成员设置共享用量包的额度上限，控制单个成员的消耗。实际可用额度取设置上限与组织可用余量的较小值，按当前订阅周期重置。**每 24 小时仅可设置一次**。

## 支持的模型

完整模型列表及能力说明参见[团队版订阅与权益·支持的模型](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。以下为主要模型分类：

### 千问系列

| 模型 ID | 能力 |
| --- | --- |
| `auto` | 智能路由，按请求内容自动匹配底层模型 |
| `qwen4-max` | 推理、视觉理解、文本生成 |
| `qwen3.8-max` / `qwen3.8-flash` | 推理、视觉理解、文本生成 |
| `qwen3.7-max` / `qwen3.7-plus` | 推理、文本生成（plus 含视觉理解） |
| `qwen-image-2.0` / `qwen-image-2.0-pro` / `qwen-image-3.0-pro` | 图片生成 |
| `qwen-audio-3.0-tts-plus` | 语音合成 |
| `qwen-audio-3.0-realtime-plus` | 实时语音对话 |
| `qwen-audio-3.0-asr-flash` | 语音识别 |

> **注意**：`auto` 模型不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。

### DeepSeek 系列

| 模型 ID | 能力 |
| --- | --- |
| `deepseek-v4.1-flash` / `deepseek-v4.1-flash-1017` | 推理、视觉理解、文本生成 |
| `deepseek-v4-pro` / `deepseek-v4-pro-0813` | 推理、文本生成 |
| `deepseek-v4-flash-0731` | 推理、文本生成 |

### 其他模型

- **万相**：`wan2.7-image`、`wan2.7-image-pro`（图片生成）、`wan3.0-video`（视频生成）
- **月之暗面**：`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5`（推理、视觉理解、文本生成）
- **智谱 AI**：`glm-5.3`、`glm-5.2`、`glm-5.1`、`glm-5`（推理、文本生成）
- **MiniMax**：`MiniMax-M2.5`（推理、文本生成）
- **HappyHorse**：`happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v`（视频生成）
- **领域模型**：`decision-model`（文本生成、视觉理解，调用消耗 Credits）

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 仍可调用但会自动路由至 `qwen4-max`，按 `qwen4-max` 标准价格计费，预览期限时折扣不再适用。建议将配置中的模型 ID 更新为 `qwen4-max`。

### 限时优惠

每晚 22:00 - 次日 08:00 调用 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`，Credits 消耗享 **5 折**优惠。活动内容和有效期以页面最新内容为准。

### 内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣，无需单独接入：

| 工具名称 | 能力 |
| --- | --- |
| `web_search` | 联网搜索 |
| `web_search_image` | 文搜图 |
| `image_search` | 图搜图 |
| `web_extractor` | 网页抓取 |
| `code_interpreter` | 代码解释器 |

## 团队管理与使用方式

团队管理的完整操作指南参见[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 角色与权限

| 角色 | 权限范围 |
| --- | --- |
| 所有者 | 添加/移除成员、分配/回收席位、修改角色、设置共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同，由所有者授予，可被移除或降级 |
| 成员 | 使用分配的 API Key 和 Base URL 调用模型 |

成员无法查看团队订阅、坐席额度和共享用量包余量，需联系管理员确认。

### 添加成员与分配席位

1. **手动添加**：在成员管理页面添加成员（用户名仅支持英文字母、数字、下划线），分配席位后系统自动生成 API Key，连同 Base URL 发给成员即可调用。此方式成员不能登录管理平台。
2. **SSO / 钉钉登录**：完成 SAML 或钉钉接入配置后，成员从管理平台登录页对应入口登录即自动加入组织，可自管席位和 API Key。

### 席位生命周期

- **分配**：选择席位版本后确定，系统自动生成 API Key。
- **回收**：回收后席位转为未分配，原成员无法使用该席位 Credits；重新分配后原 API Key 仍可使用。
- **移出成员**：API Key 立即失效。若成员**尚未使用 Credits**，席位回到资源池可重新分配；若**已使用 Credits**，席位不会回到资源池，无法再分配。

### SSO 接入

支持标准 SAML 2.0 和钉钉两种方式：

- **SAML**：在控制台设置页填入 SP Entity ID 和企业 IdP 信息（Entity ID、SSO URL、Certificate），保存后获取 ACS URL 回填到企业 IdP。组织内有成员时无法编辑 SSO 配置，需先全部移出。
- **钉钉**：创建企业内部应用，获取 Client ID / Client Secret，配置回调域名 `https://account-enterprise.bailian.aliyunportal.com/api/v1/auth/dingtalk/callback`，开通通讯录读权限并发布，最后在控制台填入凭证。

## 订阅管理

### 加购与升级

- **加购坐席**：在我的订阅页面点击加购坐席，新坐席与现有订阅统一到期，费用和 Credits 按剩余时长折算。
- **升级坐席**：支持单个或批量升级到更高档位，按剩余时长补缴差价，新增 Credits 按剩余时长折算发放，已用 Credits 不清零。
- **不支持降配**，如需更低档位须等当前订阅到期后重新订阅。

### 续费与退订

- **续费**：续费周期与订阅时一致。可开启自动续费（次日生效，到期前 3 天自动扣款）。续费不增加当前周期的额度。
- **退订**：按坐席维度退订，已有用量消耗的坐席不可退订。退款原路退回，预计 1-3 个工作日到账。退订后 API Key 不可用；重新购买后原 API Key 恢复可用。

## 限制与注意事项

- **地域限制**：仅支持华北2（北京）地域。海外调用需确认符合当地法律法规。
- **坐席不可共享**：每个席位绑定一个成员、对应一个 API Key。
- **Credits 独立计量**：各坐席月度额度不跨坐席共享，弹性补充依赖共享用量包。
- **共享用量包有效期**：1 个月，到期未用自动清零。
- **RAM 子账号授权**：使用前需由主账号完成授权。
- **团队版与个人版可同时持有**，各自独立计费。
- **重置 API Key**：重置后原 Key 立即失效，需重新分发给成员。

## 来源文档

- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)


