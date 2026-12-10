# token plan team edition

Token Plan 团队版是百炼平台面向多人协作场景的订阅方案，以坐席（席位）为最小订阅单位，每个席位绑定一名成员并自动生成独立 API Key。团队管理员可统一管理成员、分配席位、监控用量，并通过共享用量包实现跨坐席的弹性额度补充。目前仅支持**华北2（北京）**地域。

## 套餐与定价

团队版提供三个坐席档位，详见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)：

| 坐席类型 | 价格 | 月度 Credits | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 | 日常高频 AI 编程或办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 | 重度依赖 AI 的核心开发者 |

- 每个坐席的 Credits **独立计量，不跨坐席共享**。
- 订阅周期支持按月购买和连续包月，主账号和 RAM 账号均可订阅。

### 共享用量包

当个别坐席超出套餐额度时，可从共享用量包抵扣：

| 档位 | 价格 | 额度 | 有效期 |
| --- | --- | --- | --- |
| 共享用量包 | ¥5,000/个 | 625,000 Credits | 1 个月（到期未用自动清零） |

所有者和管理员可按成员设置共享用量包的额度上限，控制单人消耗。

## 支持的模型

团队版覆盖多个模型系列，完整列表见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。主要类别如下：

| 系列 | 代表模型 ID | 能力 |
| --- | --- | --- |
| 千问 | `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash` 等 | 推理、文本生成、视觉理解 |
| 千问多模态 | `qwen-image-2.0`/`3.0-pro`、`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-asr-flash` | 图片生成、语音合成/识别 |
| 万相 | `wan2.7-image`、`wan3.0-video` | 图片/视频生成 |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4-pro` 等 | 推理、文本生成、视觉理解 |
| 月之暗面 | `kimi-k3.1-pro`、`kimi-k2.7-code` 等 | 推理、文本生成、视觉理解 |
| 智谱 AI | `glm-5.4` ~ `glm-5` | 推理、文本生成 |
| MiniMax | `MiniMax-M2.5` | 推理、文本生成 |
| HappyHorse / HappyWan | `happyhorse-1.1-i2v`/`t2v`/`r2v`、`happywan` | 视频生成 |
| 领域模型 | `decision-model` | 文本生成、视觉理解 |

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 仍可调用但会自动路由至 `qwen4-max`，按标准价格计费（预览期折扣不再适用）。建议将配置中的模型 ID 更新为 `qwen4-max`。

### 关键参数限制

- `auto` 模型**不支持** `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。
- `decision-model` 调用消耗 Credits，需单独接入。

### 内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣：

| 工具名称 | 能力 |
| --- | --- |
| `web_search` | 联网搜索 |
| `web_search_image` | 文搜图 |
| `image_search` | 图搜图 |
| `web_extractor` | 网页抓取 |
| `code_interpreter` | 代码解释器 |

### 限时优惠

每晚 22:00 – 次日 08:00 调用 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`，Credits 消耗享五折。活动内容和有效期以页面最新内容为准。

## 团队管理与使用方式

团队管理的完整操作指南见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 角色与权限

| 角色 | 权限范围 |
| --- | --- |
| 所有者 | 添加/移除成员、分配/回收席位、修改角色、设置共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同，由所有者授予，可被移除或降级 |
| 成员 | 使用分配的 API Key 和 Base URL 调用模型；无法查看团队订阅和额度信息 |

### 成员接入方式

1. **手动添加**：管理员在成员管理页面添加用户名（英文字母、数字、下划线），分配席位后系统自动生成 API Key，将 API Key + Base URL 发给成员即可调用。此方式成员不能登录管理平台。
2. **SSO（SAML 2.0）登录**：配置企业 IdP 后，成员通过 SSO 入口登录管理平台即自动加入组织，可自管席位和 API Key。
3. **钉钉登录**：创建钉钉企业内部应用并配置回调域名和通讯录读权限后，成员通过钉钉入口登录即自动加入。

> **注意**：RAM 子账号使用 Token Plan 前，需由主账号完成授权。SAML 配置要求组织内无成员时才可编辑，需先全部移出再配置。

### 席位生命周期

- **分配**：选择成员 → 分配席位版本 → 系统自动生成 API Key。
- **回收**：回收后席位转为未分配，原成员无法使用 Credits；重新分配后原 API Key 仍可用。
- **重置 API Key**：重置后原 Key 立即失效，需将新 Key 发给成员。
- **移出成员**：API Key 立即失效。**若成员已消耗 Credits，席位不会回到资源池，无法再分配给其他成员**；未消耗则席位可回收复用。

### 共享用量包额度控制

默认不限制成员使用共享用量包。可为单个成员启用额度上限（单位 Credits），实际可用额度取设置上限与组织余量的较小值，按订阅周期重置。每 24 小时仅可设置一次，且仅已分配席位的成员可设置。

## 订阅管理

| 操作 | 说明 |
| --- | --- |
| 加购坐席 | 新坐席与现有订阅统一到期，费用和 Credits 按剩余时长折算 |
| 升级坐席 | 按剩余时长补缴差价，新增 Credits 同步折算发放，已用 Credits 不清零；支持批量升级 |
| 续费 | 续费周期与订阅一致；可开启自动续费（到期前 3 天自动扣款） |
| 退订坐席 | 按坐席维度退订，已消耗 Credits 的坐席不可退订；退款原路退回，1-3 个工作日到账 |
| 加购共享用量包 | 在控制台共享用量包区域购买 |

## 限制与注意事项

- **地域限制**：仅支持华北2（北京），海外调用需确认符合当地法规。
- **不支持降配**：如需更低坐席类型，须当前订阅到期后重新订阅。
- **续费不增额度**：续费不增加当前周期的 Credits，额度按周期重置规则执行。
- **退订后 API Key 行为**：退订后 Key 不可用；重新购买后原 Key 恢复，无需重新配置。
- **团队版与个人版可同时持有**，各自独立计费。
- **席位不可共享**：每个席位绑定一个成员、对应一个 API Key。
- **共享用量包到期清零**：有效期 1 个月，未使用额度不累积。

## 来源文档

- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)


