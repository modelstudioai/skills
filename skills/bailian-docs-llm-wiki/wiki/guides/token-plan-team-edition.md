# token plan team edition

Token Plan 团队版是百炼面向多人团队的 Credits 订阅方案，以「坐席（席位）」为最小订阅单位，每个席位绑定一名成员并对应一个独立 API Key，不可共享。管理员在控制台完成订阅、分配席位、管控成员用量，成员只需拿到 API Key 与 Base URL 即可调用模型。本页汇总套餐与计费、支持的模型与内置工具、接入与管理流程，以及开发中需要注意的限制，详见 [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) 及其子文档。

## 适用范围与前提

- **地域**：目前仅支持**华北2（北京）**。海外调用需自行确认符合当地法律法规。
- **订阅账号**：阿里云主账号和 RAM 账号均可订阅；RAM 子账号使用前需由主账号完成授权。
- **与个人版关系**：团队版与个人版可同时持有，各自独立计费。

## 套餐与计费

### 坐席档位

| 坐席类型 | 价格 | 月度额度 | 适用场景 |
| --- | --- | --- | --- |
| 标准坐席 | ¥150/坐席/月 | 25,000 Credits | 轻度 AI 辅助 |
| 高级坐席 | ¥550/坐席/月 | 100,000 Credits | 日常高频 AI 编程/办公 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 Credits | 重度依赖 AI 的核心开发者 |

- 订阅周期支持按月购买、连续包月。
- 每个坐席的 Credits **独立计量，不跨坐席共享**；跨坐席的弹性用量通过共享用量包补充。

### 共享用量包

| 项目 | 值 |
| --- | --- |
| 价格 | ¥5,000/个 |
| 额度 | 625,000 Credits/个 |
| 有效期 | 1 个月，到期未使用额度自动清零 |

当某个坐席用量超出套餐额度时，可从共享用量包抵扣。所有者/管理员可按成员设置共享用量包上限。完整定价与抵扣规则见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 支持的模型

覆盖文本生成/推理、视觉理解、图片生成、视频生成、语音等能力。常用模型 ID：

| 系列 | 模型 ID |
| --- | --- |
| 千问（文本/推理/视觉） | `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-plus`、`qwen3.6-flash` |
| 千问（图片） | `qwen-image-2.0`、`qwen-image-2.0-pro`、`qwen-image-3.0-pro` |
| 千问（语音） | `qwen-audio-3.0-tts-plus`（合成）、`qwen-audio-3.0-realtime-plus`（实时对话）、`qwen-audio-3.0-asr-flash`（识别） |
| 万相 | `wan2.7-image`、`wan2.7-image-pro`、`wan3.0-video` |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` |
| 月之暗面 | `kimi-k3.1-pro`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5` |
| 智谱 AI | `glm-5.4`、`glm-5.3`、`glm-5.2`、`glm-5.1`、`glm-5` |
| MiniMax | `MiniMax-M2.5` |
| 视频生成 | `happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v`、`happywan` |
| 领域模型 | `decision-model`（文本生成、视觉理解，调用消耗 Credits） |

`auto` 为平台智能路由模型，按请求内容自动匹配底层模型，兼顾效果与成本。

> **注意**：`qwen4-max-preview` 已下线。原模型 ID 仍可调用，但请求会自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算，**预览期限时折扣不再适用**，实际费用可能高于预览期。建议尽快将配置中的模型 ID 改为 `qwen4-max`。

> **注意**：「限时夜间五折」（每晚 22:00 – 次日 08:00 调用 `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 享 5 折）属于运营活动，内容与有效期可能被调整，不要在成本模型中硬编码该折扣，以控制台页面或阿里云通知为准。

## 模型内置工具

模型自带能力，通过 **Responses API** 调用模型时自动触发，按 Credits 抵扣，无需单独接入：

| 能力 | 工具名称 |
| --- | --- |
| 联网搜索 | `web_search` |
| 文搜图 | `web_search_image` |
| 图搜图 | `image_search` |
| 网页抓取 | `web_extractor` |
| 代码解释器 | `code_interpreter` |

## 关键参数与调用限制

- `auto` 模型**不支持**以下参数：`tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）、`thinking_budget`（OpenAI 兼容）。需要显式控制工具选择或思考预算时，请指定具体模型 ID。
- 每个席位对应一个 API Key，**不可多人共享**；成员使用管理员分发的 API Key + Base URL 调用。
- 成员账号下看不到团队订阅、坐席额度与共享用量包余量，需向所有者/管理员确认。

## 使用方式

### 1. 订阅与分配席位

1. 在 Token Plan 团队版购买页选择坐席类型、数量、订阅周期完成订阅。
2. 控制台 **我的订阅** → **订阅明细** → **分配座席** 进入成员管理。
3. 在 **成员管理** 中为目标成员 **分配席位**，选择席位版本后确定，系统自动生成 API Key。
4. 将 API Key 与 Base URL 发给成员即可开始调用。

### 2. 添加成员的两种方式

| 方式 | 能否登录管理平台 | 说明 |
| --- | --- | --- |
| 手动添加 | 否，仅供 API 调用 | 用户名仅支持英文字母、数字、下划线；可同时分配席位 |
| SSO / 钉钉登录 | 是，可自管席位与 API Key | 完成 SAML 或钉钉接入后，成员从登录页对应入口登录即自动加入 |

管理平台地址在控制台 **设置** → **基本信息** 中获取，由管理员分发给成员。

### 3. 角色权限

| 角色 | 权限 |
| --- | --- |
| 所有者 | 增删成员、分配/回收席位、修改角色、设置成员共享用量包额度、查看全部用量 |
| 管理员 | 与所有者相同，由所有者授予，可被移除或降级 |
| 成员 | 使用分配的 API Key 与 Base URL 调用模型 |

权限仅限本团队组织内，不涉及跨阿里云账号授权。所有者角色不可修改。

### 4. 企业身份接入

**SAML 2.0（SSO 入口）**

- 前提：**组织内有成员时无法编辑 SSO 配置，需先全部移出**。
- 百炼侧（SP）：`SP Entity ID`（自定义）、`ACS URL`（保存配置后自动生成）、`SP Certificate`（自动生成，用于 IdP 验签）。
- 企业侧（IdP）：`IdP Entity ID`、`IdP SSO URL`、`IdP Certificate`，从企业 IdP 获取后填入百炼。
- 流程：填入 IdP 信息并保存 → 将 SP Entity ID 与 ACS URL 回填企业 IdP → 分发管理平台地址。阿里云 IDaaS EIAM 可直接用「标准 SAML 2.0」应用模板对接。

**钉钉**

1. 钉钉开发者后台创建企业内部应用，记录 Client ID / Client Secret。
2. 安全设置中配置重定向 URL：`https://account-enterprise.bailian.aliyunportal.com/api/v1/auth/dingtalk/callback`。
3. 开通「通讯录个人信息读权限」，创建版本并发布应用。
4. 在控制台 **设置** → **SSO 配置** → **钉钉** 选项卡填入配置名称、AppKey、AppSecret。
5. 分发管理平台地址，成员选择钉钉登录即加入组织。

> **注意**：钉钉接入文档中「Client ID / Client Secret」与控制台填写项「AppKey / AppSecret」指同一组应用凭证，按控制台字段名对应填写即可。

完整操作步骤见 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

## 订阅管理

| 操作 | 入口 | 规则 |
| --- | --- | --- |
| 加购坐席 | 我的订阅 → 加购坐席 | 与现有订阅统一到期，费用与 Credits 按剩余时长折算 |
| 升级坐席 | 订阅明细 → 升级 / 批量升级 | 按剩余时长补差价，新增额度按剩余时长折算发放，已用 Credits 不清零 |
| 续费 | 续费 / 开启自动续费 | 周期与订阅时一致；自动续费次日生效，到期前 3 天扣款 |
| 退订坐席 | 订阅明细 → 退订 / 批量退订 | **已产生用量的坐席不可退订**；退款原路退回，约 1–3 个工作日 |
| 加购共享用量包 | 共享用量包 → 前往购买 | ¥5,000 / 625,000 Credits，有效期 1 个月 |

- **不支持降配**，如需更低档位，只能等当前订阅到期后重新订阅。
- **续费不增加当前订阅周期的额度**。

## 席位与 API Key 生命周期

不同操作对 API Key 和席位资源池的影响不同，接入前务必区分：

| 操作 | API Key | 席位是否回到资源池 |
| --- | --- | --- |
| 回收席位 | 保留，重新分配后原 Key 可继续使用 | 是，转为未分配 |
| 移出组织 | **立即失效** | 未消耗 Credits：回到资源池；已消耗 Credits：**不回到资源池，无法再分配** |
| 重置 API Key | 原 Key 立即失效，需重新分发新 Key | 不影响 |
| 退订坐席 | 变为不可用；重新购买成功后原 Key 恢复可用，无需改工具配置 | — |

> **注意**：SAML SSO 配置要求「先移出组织内全部成员」，而**已消耗 Credits 的成员被移出后席位不会回到资源池**。因此在已有用量的团队上启用/修改 SSO，会造成席位不可再分配的损耗。建议在团队正式投入使用前完成 SSO/钉钉配置，或改用「回收席位」等不影响资源池的操作前先确认成员用量状态。

## 用量与额度控制

- **团队用量分析**：所有者/管理员可查看各坐席总额度、已用 Credits 及百分比、消耗趋势与成员明细。
- **成员共享用量包上限**：默认「不限制」。在成员管理的「共享用量包额度」列点击 **设置** → 启用上限 → 填写 Credits 上限 → 保存。
  - 实际可用额度 = min(设置上限, 组织共享用量包余量)，按当前订阅周期重置。
  - **仅已分配席位的成员可设置**；**每 24 小时仅可设置一次**，批量调整脚本需考虑该频率限制。
  - 选择「不启用」即取消上限。
- 抵扣顺序、升级额度折算、额度重置规则参见 Token Plan 用量与额度文档；实际可用额度以控制台展示为准。

## 限制与注意事项速查

- 仅华北2（北京）地域可用。
- 一席位 = 一成员 = 一 API Key，禁止共享。
- 坐席额度不跨坐席共享，弹性用量依赖共享用量包（1 个月有效期，过期清零）。
- 不支持降配；已用量的坐席不可退订。
- `auto` 不支持 `tool_choice` 与思考预算类参数。
- 内置工具仅在 Responses API 调用路径下自动触发并计费。
- 共享用量包成员上限每 24 小时只能改一次。
- 移出已消耗 Credits 的成员会永久占用该席位资源。

> **注意**：原始文档中「坐席 / 席位 / 座席」为同一概念的不同写法（控制台按钮文案为「分配座席」「团队座席」），检索控制台入口时按实际界面文案匹配。

## 来源文档

- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)


