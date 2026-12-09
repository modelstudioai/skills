# token plan team edition

Token Plan 团队版是百炼平台面向多人协作场景的订阅方案，以**席位（坐席）**为最小订阅单位，每个席位绑定一名成员并自动生成独立 API Key。团队版提供三档坐席套餐和跨坐席共享用量包，支持通过 SSO/钉钉统一身份接入，管理员可集中管理成员、分配席位并监控 Credits 消耗。

> **注意**：团队版目前仅支持**华北2（北京）**地域。如需从海外调用，请确认符合当地法律法规要求。

---

## 套餐与定价

团队版提供三个坐席档位，按月订阅（支持连续包月），主账号和 RAM 账号均可购买。详见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

| 坐席类型 | 价格 | 月度额度 | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 Credits | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 Credits | 日常高频 AI 编程/办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 Credits | 重度依赖 AI 的核心开发者 |

**关键规则：**
- 每个坐席的 Credits **独立计量，不跨坐席共享**。
- 每个席位对应一个 API Key，不可共享。
- 跨坐席弹性额度通过**共享用量包**补充：¥5,000/个，625,000 Credits/个，有效期 1 个月，到期未用自动清零。
- 管理员可按成员设置共享用量包的额度上限（每 24 小时仅可设置一次）。

---

## 支持的模型

团队版覆盖多个模型系列，完整列表见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) 中的"支持的模型"章节。以下按类别列出主要模型 ID：

### 千问系列

| 模型 ID | 能力 |
| --- | --- |
| `auto` | 智能路由，按请求内容自动匹配底层模型 |
| `qwen4-max` | 推理、视觉理解、文本生成 |
| `qwen3.8-max` / `qwen3.8-flash` | 推理、视觉理解、文本生成 |
| `qwen3.7-max` / `qwen3.7-plus` | 推理、文本生成（plus 含视觉理解） |
| `qwen3.6-plus` / `qwen3.6-flash` | 推理、视觉理解、文本生成 |
| `qwen-image-2.0` / `qwen-image-2.0-pro` / `qwen-image-3.0-pro` | 图片生成 |
| `qwen-audio-3.0-tts-plus` | 语音合成 |
| `qwen-audio-3.0-realtime-plus` | 实时语音对话 |
| `qwen-audio-3.0-asr-flash` | 语音识别 |

### DeepSeek 系列

`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`

### 其他系列

- **万相**：`wan2.7-image`、`wan2.7-image-pro`（图片生成）、`wan3.0-video`（视频生成）
- **月之暗面**：`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5`
- **智谱 AI**：`glm-5.4` ~ `glm-5`
- **MiniMax**：`MiniMax-M2.5`
- **HappyHorse**：`happyhorse-1.1-i2v` / `t2v` / `r2v`（视频生成）
- **HappyWan**：`happywan`（视频生成）
- **领域模型**：`decision-model`（文本生成、视觉理解，调用消耗 Credits）

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 仍可调用但会自动路由至 `qwen4-max`，预览期限时折扣不再适用，费用可能高于预览期。建议将配置中的模型 ID 更新为 `qwen4-max`。

> **注意**：`auto` 模型不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。

### 限时优惠

每晚 22:00 – 次日 08:00 调用 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`，Credits 消耗享 **5 折**。活动内容和有效期以页面最新公告为准。

### 内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣：

| 工具名称 | 能力 |
| --- | --- |
| `web_search` | 联网搜索 |
| `web_search_image` | 文搜图 |
| `image_search` | 图搜图 |
| `web_extractor` | 网页抓取 |
| `code_interpreter` | 代码解释器 |

---

## 团队管理与使用方式

详细的成员管理、席位操作和企业身份接入流程见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 角色与权限

| 角色 | 权限范围 |
| --- | --- |
| 所有者 | 添加/移除成员、分配/回收席位、修改角色、设置共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同，由所有者授予，可被移除或降级 |
| 成员 | 使用分配的 API Key 和 Base URL 调用模型；无法查看团队订阅和额度信息 |

### 添加成员的两种方式

1. **手动添加**：在成员管理页面填写用户名（英文字母、数字、下划线）和角色，可同时分配席位。分配后系统自动生成 API Key，连同 Base URL 发给成员即可调用。此方式成员不能登录管理平台。
2. **SSO / 钉钉登录**：完成 SAML 或钉钉接入配置后，成员从管理平台登录页对应入口登录即自动加入组织，可自管席位和 API Key。

### 席位生命周期

```
购买坐席 → 分配给成员（自动生成 API Key）→ 成员使用 → 回收席位 / 移出成员
```

- **分配席位**：选择席位版本后确定，系统自动生成 API Key。
- **回收席位**：席位转为未分配，原成员无法继续使用 Credits；重新分配后原 API Key 仍可用。
- **移出成员**：API Key 立即失效。**若成员尚未使用 Credits**，席位回到资源池可重新分配；**若已使用 Credits**，席位不回池，无法再分配。

### 企业身份接入

- **SAML 2.0**：在控制台设置页填入 IdP Entity ID、IdP SSO URL、IdP Certificate，保存后获取 ACS URL 和 SP Entity ID 回填到企业 IdP。前提：组织内有成员时需先全部移出才能编辑 SSO 配置。
- **钉钉**：创建企业内部应用，获取 Client ID / Client Secret，配置回调域名 `https://account-enterprise.bailian.aliyunportal.com/api/v1/auth/dingtalk/callback`，开通通讯录读权限并发布，最后在控制台填入凭证。

---

## 订阅管理

| 操作 | 说明 |
| --- | --- |
| **加购坐席** | 新坐席与现有订阅统一到期，费用和 Credits 按剩余时长折算 |
| **升级坐席** | 按剩余时长补缴差价，新增 Credits 同步折算发放，已用 Credits 不清零；支持批量升级 |
| **续费** | 续费周期与订阅时一致；可开启自动续费（到期前 3 天自动扣款） |
| **退订坐席** | 按坐席维度退订，已有用量消耗的坐席不可退订；退款原路退回，1-3 个工作日到账 |
| **加购共享用量包** | 在共享用量包区域点击前往购买 |

---

## 限制与注意事项

- **不支持降配**：如需更低坐席类型，须等当前订阅到期后重新订阅。
- **续费不增加当期额度**：续费仅延长订阅周期，不会叠加当前周期的 Credits。
- **退订后 API Key 失效**：重新购买后原 API Key 恢复可用，无需重新配置工具。如需更换 Key，可在成员管理中重置。
- **团队版与个人版可同时持有**，各自独立计费。
- **RAM 子账号**使用前需由主账号完成授权，具体步骤参见权限与使用规范文档。
- **共享用量包额度上限**每 24 小时仅可设置一次，仅已分配席位的成员可设置。
- **SSO 配置编辑**要求组织内无成员，需先全部移出后才能修改。

## 来源文档

- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)


