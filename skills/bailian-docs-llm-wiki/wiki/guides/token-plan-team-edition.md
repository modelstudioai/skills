# token plan team edition

Token Plan 团队版是百炼平台面向多人协作场景的订阅方案，以坐席（席位）为最小订阅单位，每个席位绑定一名成员并自动生成独立 API Key。团队版提供标准、高级、尊享三档坐席及跨坐席共享用量包，支持千问、DeepSeek、万相等多家模型系列的统一 Credits 抵扣调用。目前仅支持**华北2（北京）**地域。

## 套餐与定价

团队版按坐席类型和数量订阅，支持按月购买或连续包月，主账号和 RAM 账号均可操作。详细定价见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

| 坐席类型 | 价格 | 月度额度 | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 Credits | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 Credits | 日常高频 AI 编程/办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 Credits | 重度依赖 AI 的核心开发者 |

每个坐席的 Credits **独立计量，不跨坐席共享**。超出套餐额度时，可从共享用量包抵扣：

| 资源 | 价格 | 额度 | 有效期 |
| --- | --- | --- | --- |
| 共享用量包 | ¥5,000/个 | 625,000 Credits | 1 个月，到期未用清零 |

管理员可为单个成员设置共享用量包的额度上限，控制个人消耗。

## 支持的模型

团队版覆盖文本生成、推理、视觉理解、图片生成、视频生成、语音合成/识别等能力。完整模型列表见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)，主要系列如下：

- **千问**：`auto`（智能路由）、`qwen4-max`、`qwen3.8-max`/`flash`、`qwen3.7-max`/`plus`、`qwen3.6-plus`/`flash`；图片生成 `qwen-image-2.0`/`pro`/`3.0-pro`；语音 `qwen-audio-3.0-tts-plus`/`realtime-plus`/`asr-flash`
- **万相**：`wan2.7-image`/`image-pro`（图片）、`wan3.0-video`（视频）
- **DeepSeek**：`deepseek-v4.1-flash`/`flash-1017`、`deepseek-v4-pro`/`pro-0813`、`deepseek-v4-flash-0731`
- **月之暗面**：`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5`
- **智谱 AI**：`glm-5.4` ~ `glm-5`
- **MiniMax**：`MiniMax-M2.5`
- **HappyHorse**：`happyhorse-1.1-i2v`/`t2v`/`r2v`（视频）
- **领域模型**：`decision-model`（决策模型，调用消耗 Credits）

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 仍可调用但自动路由至 `qwen4-max`，预览期限时折扣不再适用，费用可能高于预览期。建议将配置中的模型 ID 更新为 `qwen4-max`。

### 内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣，无需单独接入：

| 工具名称 | 能力 |
| --- | --- |
| `web_search` | 联网搜索 |
| `web_search_image` | 文搜图 |
| `image_search` | 图搜图 |
| `web_extractor` | 网页抓取 |
| `code_interpreter` | 代码解释器 |

### 关键参数限制

`auto` 模型**不支持**以下参数：
- `tool_choice`
- `thinking.budget_tokens`（Anthropic 兼容接口）
- `thinking_budget`（[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)）

### 限时优惠

每晚 22:00 – 次日 08:00 调用 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`，Credits 消耗享 **5 折**。活动内容和有效期以页面最新公告为准。

## 团队管理

团队管理的完整操作说明见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 角色与权限

| 角色 | 权限范围 |
| --- | --- |
| 所有者 | 添加/移除成员、分配/回收席位、修改角色、设置共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同，由所有者授予，可被移除或降级 |
| 成员 | 使用分配的 API Key 和 Base URL 调用模型 |

成员无法自行查看团队订阅和额度信息，需联系管理员。

### 成员接入方式

1. **手动添加**：管理员在成员管理页面创建用户（用户名仅支持英文字母、数字、下划线），分配席位后系统自动生成 API Key，将 API Key + Base URL 发给成员即可调用。此方式成员不能登录管理平台。
2. **SSO（SAML 2.0）**：对接企业 IdP，成员通过 SSO 登录管理平台自动加入组织。需配置 SP Entity ID、ACS URL 及 IdP 信息。
3. **钉钉**：创建钉钉企业内部应用，配置回调域名和通讯录读权限，在 Token Plan 控制台填入 AppKey/AppSecret，成员通过钉钉登录即自动加入。

### 席位生命周期

- **分配**：选择成员 → 分配席位版本 → 系统自动生成 API Key。
- **回收**：回收后席位转为未分配，原成员无法使用 Credits；重新分配后原 API Key 仍可用。
- **移出成员**：API Key 立即失效。**若成员已消耗 Credits，席位不会回到资源池，无法再分配给他人**；未消耗则席位可回收复用。
- **重置 API Key**：原 Key 立即失效，新 Key 需重新分发。

### 共享用量包额度控制

默认不限制成员使用共享用量包。管理员可在成员管理页面为已分配席位的成员启用额度上限（单位 Credits），实际可用额度取设置上限与组织余量的较小值，按订阅周期重置。每 24 小时仅可设置一次。

## 订阅管理

操作入口均在 Token Plan 控制台的**我的订阅**页面，详见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

| 操作 | 说明 |
| --- | --- |
| 加购坐席 | 新坐席与现有订阅统一到期，费用和额度按剩余时长折算 |
| 升级坐席 | 按剩余时长补缴差价，新增额度同步折算发放，已用 Credits 不清零；支持批量升级 |
| 续费 | 续费周期与订阅一致；可开启自动续费（到期前 3 天自动扣款） |
| 退订坐席 | 按坐席维度退订，已有消耗的坐席不可退订；退款原路退回，1-3 个工作日到账；支持批量退订 |
| 加购共享用量包 | 在共享用量包区域点击前往购买 |

## 限制与注意事项

- **地域限制**：仅支持华北2（北京），海外调用需确认符合当地法规。
- **不支持降配**：如需更低坐席类型，须等当前订阅到期后重新订阅。
- **续费不增加当期额度**：续费仅延长服务周期，当前周期的 Credits 额度不变。
- **退订后 API Key 失效**：重新购买后原 API Key 自动恢复，无需重新配置工具。
- **团队版与个人版可同时持有**，各自独立计费。
- **RAM 子账号**使用前需主账号完成授权。
- **SSO 配置前提**：组织内有成员时无法编辑 SSO 配置，需先全部移出。

## 来源文档

- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)



