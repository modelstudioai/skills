# token plan team edition

Token Plan 团队版是百炼面向多人团队的 Credits 订阅方案，以「坐席（席位）」为最小订阅单位，每个坐席绑定一名成员并自动生成独立 API Key，跨坐席的超额用量由共享用量包补充。团队所有者/管理员在控制台完成订阅、席位分配与用量监控，成员只需使用分配到的 API Key 与 Base URL 调用模型。本文汇总套餐档位、支持模型、关键参数、接入流程与限制，细节以 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) 和 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) 为准。

## 适用范围与前置条件

- **地域**：目前仅支持 **华北2（北京）**。海外调用需自行确认符合当地法律法规。
- **订阅账号**：阿里云主账号和 RAM 账号均可订阅；RAM 子账号使用前需主账号完成授权。
- **订阅周期**：按月购买、连续包月。
- 团队版与个人版可同时持有，各自独立计费。

## 套餐与计费单位

### 坐席档位

| 坐席类型 | 价格 | 额度 | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 Credits/坐席/月 | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 Credits/坐席/月 | 高频 AI 编程/办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 Credits/坐席/月 | 重度依赖 AI 的核心开发者 |

- 一个席位 = 一个成员 = 一个 API Key，**不可共享**。
- 各坐席月度 Credits 独立计量，**不跨坐席共享**。

### 共享用量包

| 档位 | 价格 | 额度 | 有效期 |
| --- | --- | --- | --- |
| 团队版 - 共享用量包 | ¥5,000/个 | 625,000 Credits/个 | 1 个月，到期未用清零 |

坐席额度耗尽后从共享用量包抵扣。所有者/管理员可按成员设置共享用量包额度上限，实际可用额度取「成员上限」与「组织共享包余量」的较小值，按当前订阅周期重置。

## 支持的模型与内置工具

### 模型（按 Model ID 调用）

| 系列 | 代表 Model ID | 能力 |
| --- | --- | --- |
| 千问 | `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-plus`、`qwen3.6-flash` | 推理、文本生成，多数支持视觉理解 |
| 千问多模态 | `qwen-image-2.0`、`qwen-image-2.0-pro`、`qwen-image-3.0-pro`、`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-asr-flash` | 图片生成、语音合成/实时对话/识别 |
| 万相 | `wan2.7-image`、`wan2.7-image-pro`、`wan3.0-video` | 图片/视频生成 |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` | 推理、文本生成（v4.1 系列含视觉理解） |
| 月之暗面 | `kimi-k3.1-pro`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5` | 推理、视觉理解、文本生成 |
| 智谱 AI | `glm-5.4`、`glm-5.3`、`glm-5.2`、`glm-5.1`、`glm-5` | 推理、文本生成（5.4 含视觉理解） |
| MiniMax | `MiniMax-M2.5` | 推理、文本生成 |
| HappyHorse / HappyWan | `happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v`、`happywan` | 视频生成 |
| 领域模型 | `decision-model` | 文本生成、视觉理解，调用消耗 Credits |

`auto` 为平台智能路由模型，按请求内容自动匹配底层模型。

> **注意**：`qwen4-max-preview` 已下线。原模型 ID 仍可调用，但请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算，**预览期限时折扣不再适用**，费用可能高于预览期。建议将配置中的模型 ID 直接改为 `qwen4-max`。

> **注意**：限时夜间五折（每晚 22:00 – 次日 08:00）仅适用于 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`。活动内容和有效期可能被调整，以控制台页面与阿里云通知为准，不要在成本模型中硬编码该折扣。

### 模型内置工具

通过 **Responses API** 调用时自动触发，按 Credits 抵扣，无需单独接入：

| 能力 | 工具名称 |
| --- | --- |
| 联网搜索 | `web_search` |
| 文搜图 | `web_search_image` |
| 图搜图 | `image_search` |
| 网页抓取 | `web_extractor` |
| 代码解释器 | `code_interpreter` |

## 关键参数与约束

| 项 | 约束 |
| --- | --- |
| `auto` 模型参数 | 不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）、`thinking_budget`（OpenAI 兼容） |
| 用户名 | 手动添加成员时仅支持英文字母、数字、下划线 |
| 共享用量包额度上限 | 单位为 Credits；**每 24 小时仅可设置一次**；仅已分配席位的成员可设置；默认「不限制」 |
| 席位与 API Key | 一席位一 Key，不可共享；重置后原 Key 立即失效 |
| SSO 配置编辑 | 组织内有成员时无法编辑，需先全部移出 |
| 降配 | 团队版不支持降配，需到期后重新订阅 |

## 使用方式

### 1. 订阅并分配席位

1. 在 Token Plan 团队版购买页选择坐席类型、数量、订阅周期完成订阅。
2. 控制台 **我的订阅** → **订阅明细** → **分配座席** 进入成员管理。
3. 在 **成员管理** 添加成员（用户名 + 角色），点击 **分配席位** 选择席位版本。
4. 系统自动生成 API Key，将 **API Key + Base URL** 发给成员即可调用模型。

### 2. 角色与权限

| 角色 | 权限 |
| --- | --- |
| 所有者 | 增删成员、分配/回收席位、修改角色、设置成员共享包额度、查看全部用量 |
| 管理员 | 与所有者相同，由所有者授予，可被移除或降级 |
| 成员 | 仅使用分配到的 API Key 和 Base URL 调用模型 |

权限范围限于本团队组织，不涉及跨阿里云账号管理。成员无法在自己账号下查看团队订阅、坐席额度与共享包余量，需联系管理员。

### 3. 成员登录方式

- **手动添加**：成员不能登录管理平台，仅供 API 调用。
- **SAML 2.0（SSO 入口）**：在 **设置 → SSO 配置** 填入自定义 SP Entity ID 与企业 IdP Entity ID / SSO URL / Certificate；保存后系统生成 ACS URL 与 SP Certificate，回填至企业 IdP；将 **管理平台地址** 分享给成员，登录即自动加入。阿里云 IDaaS EIAM 可作为 IdP（创建标准 SAML 2.0 应用 → 互换 SP/IdP 信息 → 创建账户并授权）。
- **钉钉**：创建钉钉企业内部应用 → 获取应用凭证 → 在安全设置中配置重定向 URL `https://account-enterprise.bailian.aliyunportal.com/api/v1/auth/dingtalk/callback` → 开通「通讯录个人信息读权限」→ 发布应用 → 在百炼 SSO 配置的「钉钉」选项卡填入配置名称与应用凭证。

> **注意**：[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) 中钉钉步骤 2 要求记录 **Client ID / Client Secret**，步骤 6 却要求填入 **AppKey / AppSecret**，两处命名不一致。以钉钉开发者后台「凭证与基础信息」页面实际展示的字段为准（新版应用为 Client ID/Client Secret，对应旧版 AppKey/AppSecret）。

### 4. 席位回收与成员移出

- **回收席位**：席位转为未分配，原成员无法再使用该席位 Credits；重新分配后**原 API Key 仍可继续使用**，如需更换需执行「重置」。
- **移出组织**：API Key 立即失效。席位是否回到资源池取决于该成员是否已消耗 Credits——**未消耗则回池可再分配；已消耗则不回池，无法再分配给其他成员**。
- **重置 API Key**：原 Key 立即失效，需重新分发新 Key。

### 5. 用量观测

管理员在控制台 **团队用量分析** 查看各坐席总额度、已用 Credits 及百分比、消耗趋势与成员/模型明细。

## 订阅生命周期操作

| 操作 | 入口 | 规则 |
| --- | --- | --- |
| 加购坐席 | 我的订阅 → 加购坐席 | 与现有订阅统一到期，费用与 Credits 按剩余时长折算 |
| 升级坐席 | 订阅明细 → 升级 / 批量升级 | 按剩余时长补差价，新增 Credits 按剩余时长折算发放，已用 Credits 不清零 |
| 续费 | 我的订阅 → 续费 / 开启自动续费 | 周期与订阅时一致；自动续费次日生效，到期前 3 天扣款 |
| 退订坐席 | 订阅明细 → 退订 / 批量退订 | 按坐席维度；**已有用量消耗的坐席不可退订**；退款原路退回，1–3 个工作日 |
| 加购共享用量包 | 共享用量包 → 前往购买 | ¥5,000 / 625,000 Credits，有效期 1 个月 |

## 限制与注意事项

- **续费不增加当前订阅周期的额度**，额度按周期重置规则处理，不要预期续费即刻补额度。
- 退订后 API Key 变为不可用；**重新购买成功后原 API Key 恢复可用**，无需在工具中重新配置。需要换 Key 时走「重置 API Key」。
- 共享用量包到期未使用额度自动清零，不结转。
- 团队版不支持降配；如需更低档位，等到期后重新订阅。
- 实际可用额度、补差金额与折算结果以控制台展示为准。

> **注意**：[团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) 目前仅为目录索引页，只列出「订阅与权益」「团队管理」两个子文档链接，不含独立技术内容。集成时请直接参考 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)（套餐、模型、订阅规则）与 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)（成员、席位、SSO、用量），避免以索引页作为参数依据。

## 来源文档

- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)
- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)


