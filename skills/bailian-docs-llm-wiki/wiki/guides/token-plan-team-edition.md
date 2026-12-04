# token plan team edition

Token Plan 团队版是百炼平台面向多人协作场景的订阅方案，以席位（坐席）为最小订阅单位，每个席位绑定一名成员并自动生成独立 API Key。团队管理员可统一管理成员、分配席位、监控 Credits 用量，并通过共享用量包实现跨席位的弹性额度补充。本文汇总团队版的套餐定价、支持模型、团队管理操作及关键限制，供开发者快速接入参考。

---

## 套餐与定价

团队版提供三个坐席档位，按月订阅，支持连续包月。仅支持**华北2（北京）**地域。详细定价与权益说明见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

| 坐席类型 | 价格 | 月度 Credits | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 | 日常高频 AI 编程或办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 | 重度依赖 AI 的核心开发者 |

每个坐席的月度 Credits **独立计量，不跨坐席共享**。超出部分通过共享用量包抵扣：

| 资源 | 价格 | 额度 | 有效期 |
| --- | --- | --- | --- |
| 共享用量包 | ¥5,000/个 | 625,000 Credits | 1 个月，到期未用自动清零 |

管理员可按成员设置共享用量包的额度上限，实际可用额度取「设置上限」与「组织剩余共享用量包余量」的较小值，按当前订阅周期重置。

---

## 支持的模型

团队版覆盖千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 等多个模型系列，完整列表见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。以下列出主要模型：

### 文本生成 / 推理

| 模型 ID | 能力 |
| --- | --- |
| `auto` | 智能路由，按请求内容自动匹配底层模型 |
| `qwen4-max` | 推理、视觉理解、文本生成 |
| `qwen3.8-max` / `qwen3.8-flash` | 推理、视觉理解、文本生成 |
| `deepseek-v4-pro` / `deepseek-v4.1-flash` | 推理、文本生成（部分支持视觉理解） |
| `kimi-k2.7-code` / `kimi-k2.6` / `kimi-k2.5` | 推理、视觉理解、文本生成 |
| `glm-5.4` / `glm-5.3` 等 | 推理、文本生成（glm-5.4 支持视觉理解） |
| `MiniMax-M2.5` | 推理、文本生成 |
| `decision-model` | 文本生成、视觉理解（领域决策模型） |

### 多模态生成

| 模型 ID | 能力 |
| --- | --- |
| `qwen-image-2.0` / `qwen-image-3.0-pro` | 图片生成 |
| `wan2.7-image` / `wan2.7-image-pro` | 图片生成 |
| `wan3.0-video` | 视频生成 |
| `happyhorse-1.1-i2v` / `t2v` / `r2v` | 视频生成 |

### 语音

| 模型 ID | 能力 |
| --- | --- |
| `qwen-audio-3.0-tts-plus` | 语音合成 |
| `qwen-audio-3.0-realtime-plus` | 实时语音对话 |
| `qwen-audio-3.0-asr-flash` | 语音识别 |

### 内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣，无需单独接入：

- `web_search`（联网搜索）
- `web_search_image`（文搜图）
- `image_search`（图搜图）
- `web_extractor`（网页抓取）
- `code_interpreter`（代码解释器）

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 仍可调用但会自动路由至 `qwen4-max`，预览期限时折扣不再适用，费用可能高于预览期。建议将配置中的模型 ID 更新为 `qwen4-max`。

> **注意**：`auto` 模型不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。

**限时优惠**：每晚 22:00–次日 08:00 调用 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`，Credits 消耗享五折。活动内容和有效期以页面最新公告为准。

---

## 团队管理

### 角色与权限

团队内有三种角色，权限均限于本组织内部，不涉及跨阿里云账号授权。详见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

| 角色 | 权限 |
| --- | --- |
| 所有者 | 添加/移除成员、分配/回收席位、修改角色、设置共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同，由所有者授予，可被移除或降级 |
| 成员 | 使用分配的 API Key 和 Base URL 调用模型 |

成员无法自行查看团队订阅、坐席额度和共享用量包余量，需联系管理员确认。

### 访问入口

- **主账号 / RAM 用户**：登录 Token Plan 控制台 → **我的订阅** → **团队版**卡片 → **设置**（组织配置）或 **分配座席**（成员管理）。RAM 子账号需主账号先完成授权。
- **SSO / 钉钉成员**：通过管理员分发的**管理平台地址**登录，地址在**设置** → **基本信息**区域获取。

### 添加成员

两种方式：

1. **手动添加**（仅 API 调用，不能登录管理平台）：在成员管理页面填写用户名（英文字母、数字、下划线）和角色，分配席位后系统自动生成 API Key，连同 Base URL 发给成员即可调用。
2. **SSO / 钉钉登录**（可登录管理平台，自管席位和 API Key）：完成 SAML 或钉钉接入配置后，成员从对应入口登录即自动加入。

### 席位操作

- **分配席位**：成员管理 → 目标成员 → **分配席位** → 选择版本 → 确定。分配后自动生成 API Key。
- **回收席位**：成员管理 → 目标成员 → **回收席位**。回收后原成员无法使用该席位的 Credits；重新分配给其他成员后，原 API Key 仍可继续使用，如需更换可重置。
- **移出成员**：成员管理 → **移出组织**。API Key 立即失效。**若该成员尚未使用 Credits，席位回到资源池可重新分配；若已使用 Credits，席位不会回到资源池，无法再分配。**

### 重置 API Key

成员管理 → 目标成员 → **重置**。原 API Key 立即失效，新 Key 需重新分发。

### 设置共享用量包额度

默认不限制。启用上限后填写额度（单位 Credits），每 24 小时仅可设置一次，且仅已分配席位的成员可设置。

---

## SSO 与钉钉接入

### SAML 2.0 接入

通过标准 SAML 2.0 对接企业 IdP。配置步骤见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

**前提**：组织内有成员时无法编辑 SSO 配置，需先全部移出。

关键参数：

| 侧 | 参数 | 说明 |
| --- | --- | --- |
| SP（百炼） | SP Entity ID | 自定义填写，需同步到企业 IdP |
| SP（百炼） | ACS URL | 保存配置后自动生成，填入企业 IdP |
| SP（百炼） | SP Certificate | 系统自动生成，用于 IdP 验证签名 |
| IdP（企业） | IdP Entity ID | 企业身份提供商唯一标识 |
| IdP（企业） | IdP SSO URL | 企业 IdP 登录入口地址 |
| IdP（企业） | IdP Certificate | 企业 IdP 签名证书 |

文档提供了阿里云 IDaaS EIAM 的完整配置示例，包括创建 SAML 应用、交换 SP/IdP 信息、创建账户并授权等步骤。

### 钉钉接入

适用于以钉钉为身份系统的企业。核心步骤：

1. 在钉钉开发者后台创建企业内部应用，获取 Client ID / Client Secret。
2. 配置回调域名：`https://account-enterprise.bailian.aliyunportal.com/api/v1/auth/dingtalk/callback`
3. 开通**通讯录个人信息读权限**，发布应用。
4. 在 Token Plan 控制台 → 设置 → SSO 配置 → 钉钉选项卡，填入 AppKey 和 AppSecret。
5. 将管理平台地址分享给成员，选择钉钉登录即可加入。

---

## 订阅管理

### 加购与升级

- **加购坐席**：我的订阅 → **加购坐席**，选择档位和数量。新坐席与现有订阅统一到期，费用和 Credits 按剩余时长折算。
- **升级坐席**：订阅明细 → 目标坐席 → **升级**（支持批量）。按剩余时长补缴差价，新增 Credits 按剩余时长折算发放，已用 Credits 不清零。

### 续费

- 手动续费周期与订阅时一致，到期前完成可避免中断。
- 自动续费开启后次日生效，到期前 3 天自动扣款。

### 退订

- 按坐席维度退订，**已有用量消耗的坐席不可退订**。支持批量退订。
- 退款原路退回，预计 1–3 个工作日到账。
- 退订后 API Key 不可用；重新购买后原 API Key 恢复可用，无需重新配置。

---

## 限制与注意事项

- **地域限制**：仅支持华北2（北京）。海外调用需确认符合当地法律法规。
- **不支持降配**：如需更低坐席类型，须等当前订阅到期后重新订阅。
- **续费不增加当期额度**：续费仅延长订阅周期，当前周期的 Credits 额度不变。
- **团队版与个人版可同时持有**，各自独立计费。
- **席位不可共享**：每个席位绑定一个成员、对应一个 API Key。
- **移出成员的席位回收规则**：已使用 Credits 的成员被移出后，席位永久消耗，不会回到资源池。操作前务必确认。
- **共享用量包额度设置频率**：每 24 小时仅可设置一次。
- **SSO 配置编辑前提**：组织内有成员时无法编辑，需先全部移出。

## 来源文档

- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)


