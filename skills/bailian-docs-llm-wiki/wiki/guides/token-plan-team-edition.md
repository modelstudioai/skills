# token plan team edition

Token Plan 团队版是百炼面向多人团队的 Credits 订阅方案，以「席位（坐席）」为最小订阅单位，每个席位绑定一名成员并自动生成独立 API Key。管理员在 Token Plan 控制台或管理平台完成成员管理、席位分配与用量监控，成员使用分配到的 API Key 和 Base URL 调用模型。团队版目前仅支持**华北2（北京）**地域，可与个人版同时持有、各自独立计费。

## 套餐与席位

席位代表一个团队成员的使用名额，**一个席位绑定一个成员、对应一个 API Key，不可共享**。每个席位的月度 Credits 独立计量，不跨席位共享。

| 坐席类型 | 价格 | 额度 | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 Credits/坐席/月 | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 Credits/坐席/月 | 日常高频 AI 编程/办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 Credits/坐席/月 | 重度依赖 AI 的核心开发者 |

跨席位的弹性额度由**共享用量包**补充：¥5,000/个，625,000 Credits/个，有效期 1 个月，到期未使用额度自动清零。当某个席位超出套餐额度时从共享用量包抵扣。完整定价与订阅规则见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

订阅周期支持按月购买与连续包月，阿里云主账号和 RAM 账号均可订阅。

## 支持的模型与功能

### 模型列表

| 系列 | 模型 ID |
| --- | --- |
| 千问 | `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-plus`、`qwen3.6-flash` |
| 千问多模态 | `qwen-image-2.0`、`qwen-image-2.0-pro`、`qwen-image-3.0-pro`（图片生成）；`qwen-audio-3.0-tts-plus`（语音合成）、`qwen-audio-3.0-realtime-plus`（实时语音对话）、`qwen-audio-3.0-asr-flash`（语音识别） |
| 万相 | `wan2.7-image`、`wan2.7-image-pro`（图片生成）、`wan3.0-video`（视频生成） |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` |
| 月之暗面 | `kimi-k3.1-pro`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5` |
| 智谱 AI | `glm-5.4`、`glm-5.3`、`glm-5.2`、`glm-5.1`、`glm-5` |
| MiniMax | `MiniMax-M2.5` |
| HappyHorse / HappyWan | `happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v`、`happywan`（视频生成） |
| 领域模型 | `decision-model`（文本生成、视觉理解，调用消耗 Credits） |

`auto` 为平台智能路由模型，按请求内容自动匹配底层模型。

> **注意**：`qwen4-max-preview` 已下线。原模型 ID 仍可调用，但请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计均按 `qwen4-max` 计算，预览期限时折扣不再适用，费用可能高于预览期。建议直接把配置中的模型 ID 改为 `qwen4-max`。

> **注意**：限时夜间五折（每晚 22:00 - 次日 08:00）仅适用于 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`。活动内容与有效期可能被调整，以控制台页面或阿里云通知为准。

### 模型内置工具

模型自带能力，通过 **Responses API** 调用时自动触发，按 Credits 抵扣，无需单独接入：

| 工具能力 | 工具名称 |
| --- | --- |
| 联网搜索 | `web_search` |
| 文搜图 | `web_search_image` |
| 图搜图 | `image_search` |
| 网页抓取 | `web_extractor` |
| 代码解释器 | `code_interpreter` |

## 关键参数

### 调用侧

- **API Key**：分配席位后由系统自动生成，一席位一 Key。
- **Base URL**：与 API Key 一并下发给成员。
- `auto` 模型**不支持** `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）。

### 成员额度控制

| 参数 | 说明 |
| --- | --- |
| 启用上限 | `启用` / `不启用`，默认不限制成员使用共享用量包 |
| 额度上限 | 单位 Credits；实际可用额度 = min(设置上限, 组织共享用量包余量)，按当前订阅周期重置 |

约束：仅**已分配席位**的成员可设置；共享用量包额度**每 24 小时仅可设置一次**。

### SAML 2.0 接入参数

| 侧 | 参数 | 说明 |
| --- | --- | --- |
| SP（百炼） | SP Entity ID | 自定义填写，需同步到企业 IdP 应用配置 |
| SP（百炼） | ACS URL | 保存 SSO 配置后自动生成，需填入企业 IdP |
| SP（百炼） | SP Certificate | 保存后自动生成，用于 IdP 验证百炼侧响应签名 |
| IdP（企业） | IdP Entity ID | 企业身份提供商唯一标识 |
| IdP（企业） | IdP SSO URL | 企业 IdP 登录入口地址 |
| IdP（企业） | IdP Certificate | 企业 IdP 签名证书 |

### 钉钉接入参数

- 重定向 URL（回调域名）：`https://account-enterprise.bailian.aliyunportal.com/api/v1/auth/dingtalk/callback`
- 需开通权限：**通讯录个人信息读权限**
- 应用需创建版本并**发布**后生效

> **注意**：钉钉开发者后台在「凭证与基础信息」中展示的是 **Client ID / Client Secret**，而 Token Plan 侧填写项标注为 **AppKey / AppSecret**，二者为同一组凭证的不同命名，按对应关系填入即可。

## 使用方式

### 1. 订阅与席位准备

1. 在团队版购买页选择坐席类型、数量、订阅周期完成订阅。
2. 控制台**我的订阅** → **团队座席**区域查看各档位已分配数/总数；**订阅明细**查看单个席位状态与到期时间。
3. 需要扩容时点击**加购坐席**（新席位与现有订阅统一到期，费用与 Credits 按剩余时长折算）或在订阅明细中**升级** / **批量升级**（补缴差价，新增额度按剩余时长折算，已用 Credits 不清零）。

### 2. 添加成员

- **手动添加**：成员管理页 → **添加成员**，填写用户名（仅英文字母、数字、下划线）和角色，可同时分配席位。此类成员**不能登录管理平台，仅供 API 调用**。
- **SSO / 钉钉登录**：完成接入配置后，成员从管理平台登录页对应入口登录即自动加入组织，可自管席位和 API Key。

管理平台地址在**设置** → **基本信息**区域获取，由管理员分发。

### 3. 分配席位并下发凭证

成员管理页 → 目标成员操作列 → **分配席位** → 选择席位版本 → 确定。系统自动生成 API Key，将 API Key + Base URL 发给成员即可调用模型。

### 4. 配置企业身份系统（可选）

**SAML**：控制台 **我的订阅** → 团队版卡片 **设置** → **SSO 配置** → 填入 SP Entity ID 与 IdP 三项信息 → 保存后获取自动生成的 ACS URL → 回填到企业 IdP → 分发管理平台地址。以阿里云 IDaaS EIAM 为例：创建标准 SAML 2.0 应用 → 复制 IdP 信息到百炼 → 回填 SP Entity ID/ACS URL → 在 IDaaS 创建账户并做应用授权 → 分发地址。

**钉钉**：创建企业内部应用 → 记录凭证 → 配置回调域名 → 开通通讯录读权限 → 发布应用 → 在 Token Plan **SSO 配置** → **钉钉**选项卡填入配置名称与凭证 → 分发管理平台地址。

详细步骤见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 5. 角色与日常运维

| 角色 | 权限 |
| --- | --- |
| 所有者 | 增删成员、分配/回收席位、修改角色、设置成员共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同；由所有者授予，可被移除或降级 |
| 成员 | 使用分配的 API Key 和 Base URL 调用模型 |

- **修改角色**：操作列 → **修改角色**（管理员/成员），所有者角色不可修改。
- **重置 API Key**：操作列 → **重置**，原 Key 立即失效，需重新下发。
- **回收席位**：操作列 → **回收席位**，席位转为未分配，原成员无法再使用该席位 Credits。
- **移出组织**：操作列 → **移出组织**，API Key 立即失效。
- **用量监控**：在[团队用量分析](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/usage)查看席位额度、消耗趋势与成员明细。

角色权限仅限本团队组织内的成员与席位，不涉及跨阿里云账号授权。

## 限制和注意事项

**地域与账号**

- 仅支持华北2（北京）地域；从海外调用需自行确认符合当地法律法规。
- RAM 子账号使用前需由主账号完成授权。
- 成员无法在自己账号下查看团队订阅、席位额度和共享用量包余量，需联系所有者或管理员。

**席位回收与成员移出（易混淆）**

> **注意**：**回收席位**后席位转为未分配，可重新分配给其他成员，且重新分配后**原 API Key 仍可继续使用**（如需更换须显式重置）；而**移出组织**会使 API Key 立即失效，且席位能否回到资源池取决于该成员是否已消耗 Credits——未消耗则回池可再分配，已消耗则**不回池、无法再分配**。若目的是换人复用席位，优先使用回收而非移出。

**SSO 配置**

- 组织内有成员时**无法编辑 SSO 配置**，需先将成员全部移出。这意味着 SSO/钉钉接入应在团队规模化拉人之前完成规划。

**订阅变更**

- 团队版**不支持降配**，如需更低档位只能等当前订阅到期后重新订阅。
- 已有用量消耗的席位**不可退订**；退订按席位维度，支持批量，退款原路退回，预计 1-3 个工作日到账。
- 退订后 API Key 不可用；重新购买成功后原 API Key 恢复可用，无需在工具中重新配置。
- 续费**不增加当前订阅周期的额度**；自动续费开启后次日生效，到期前 3 天自动扣款。
- 共享用量包有效期 1 个月，到期未使用额度清零。

**模型调用**

- 避免继续使用 `qwen4-max-preview` 模型 ID（见上文注意）。
- `auto` 不支持 `tool_choice` 与 thinking budget 类参数，需要显式控制思考预算或强制工具调用时应指定具体模型。
- 内置工具仅在 Responses API 调用路径下自动触发。

导航入口与子文档索引见 [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md)。

## 来源文档

- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)


