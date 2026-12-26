---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-faq
---

# Token Plan 常见问题

Token Plan 的版本选择、购买订阅、退订退款、使用限制和接入问题。

<a id="产品与版本"></a>

<a id="tpf-h-product"></a>

## 产品与版本

<a id="个人版和团队版有什么区别"></a>

<a id="tpf-h-diff"></a>

### 个人版和团队版有什么区别？

个人版面向个人开发者，按套餐档位订阅；团队版面向团队和企业，按坐席订阅，提供坐席管理、成员用量分析和 SSO 接入。两者在额度机制、数据安全和高峰期性能上也有差异，完整对比见[个人版订阅与权益](../token-plan-personal/token-plan-personal-overview.md)和[团队版订阅与权益](../token-plan-team-edition/token-plan-team-overview.md)。

<a id="个人版和团队版能同时买吗-额度是分开算的还是共享的"></a>

<a id="tpf-h-coexist"></a>

### 个人版和团队版能同时买吗？额度是分开算的还是共享的？

可以同时购买。同一阿里云账号可以同时持有个人版和团队版，各自独立计费，额度不共享。

<a id="个人版可以升级或更换为团队版坐席吗"></a>

<a id="tpf-h-switch"></a>

### 个人版可以升级或更换为团队版坐席吗？

不可以。个人版和团队版是独立产品，额度不共享，不支持将个人版直接升级或更换为团队版坐席。如需使用团队版，请单独订阅团队版。个人版暂不支持退订，可在订阅到期后不再续费。

<a id="团队版的-api-key-能用在个人版上吗"></a>

<a id="tpf-h-apikey-compat"></a>

### 团队版的 API Key 能用在个人版上吗？

不能。个人版和团队版各自生成独立的 API Key，不可混用。系统会根据 API Key 自动识别对应的套餐。

<a id="已有个人版-再买团队版会冲突吗"></a>

<a id="tpf-h-team-conflict"></a>

### 已有个人版，再买团队版会冲突吗？

不冲突。两者可以同时持有，各自独立计费。使用时根据 API Key 自动匹配对应套餐。

<a id="token-plan-支持哪些模型"></a>

<a id="tpf-h-models"></a>

### Token Plan 支持哪些模型？

Token Plan 个人版支持的模型系列有：千问、万相、DeepSeek、智谱 AI、HappyHorse 等模型。

Token Plan 团队版支持的模型系列有：千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 等模型。完整列表见[个人版](../token-plan-personal/token-plan-personal-overview.md#tppo-h-models)和[团队版](../token-plan-team-edition/token-plan-team-overview.md#tpto-h-models)支持的模型。

<a id="支持-grok-build-claude-code-cline-等第三方工具吗"></a>

<a id="tpf-h-third-party-tools"></a>

### 支持 Grok Build、Claude Code、Cline 等第三方工具吗？

支持。Token Plan 兼容 OpenAI 和 Anthropic 协议，任何支持自定义 Base URL 和 API Key 的工具均可接入。配置方法见[快速开始](token-plan-overview.md)。

<a id="token-plan-个人版使用的模型可以设置推理等级或思考等级吗"></a>

<a id="tpf-h-thinking-effort"></a>

### Token Plan 个人版使用的模型可以设置推理等级或思考等级吗

Token Plan 个人版本身不提供统一的"推理等级"开关，是否可设置取决于具体模型和客户端。

**1\. 支持思考模式的模型** qwen4-max、qwen3.8-max、qwen3.8-flash、qwen3.7-max、qwen3.7-plus 等属于混合思考模型，可通过 API 参数控制：

-   `enable_thinking`：开启或关闭思考。
-   `reasoning_effort`：调整推理力度。以 qwen4-max 为例：`minimal`/`low` 对应 `low`，`medium`/`high` 对应 `high`，`xhigh`/`max` 对应 `xhigh`，`none` 关闭思考。
-   `thinking_budget`：限制思考长度，范围 1–262144。

注意：qwen4-max 不能同时设置 `reasoning_effort` 和 `thinking_budget`。

**2\. auto 模型** `auto` 不支持 `thinking_budget`（OpenAI 兼容）和 `thinking.budget_tokens`（Anthropic 兼容）；需要固定到具体推理模型后再设置。

**3\. 客户端限制** 在 Token Plan 指定的编程或智能体工具中使用时，工具是否暴露"思考等级/推理等级"设置由工具决定；工具没有该选项时，无法从 Token Plan 侧额外开启或调整。

<a id="模型内置工具是什么"></a>

<a id="tpf-h-builtin-tools"></a>

### 模型内置工具是什么？

模型内置工具是模型自带的扩展能力，包括联网搜索、文搜图、图搜图、网页抓取和代码解释器。通过 Responses API 调用模型时自动触发，按 Credits 抵扣。个人版和团队版均支持。

Harness 权益中的同名工具通过 `sk-` 开头的百炼 API Key 调用，计入 Harness 权益额度，不占用 Credits。详见 [Harness 权益](../token-plan-personal/token-plan-harness-benefits.md)。

<a id="harness-权益会占用-credits-吗"></a>

<a id="tpf-h-harness"></a>

### Harness 权益会占用 Credits 吗？

不会。Harness 权益是个人版 Standard、Pro 套餐附赠的 AgentStudio 工具免费额度与折扣，独立计量，不占用套餐 Credits 或用量包。Harness 服务使用百炼 API Key（`sk-` 开头），Token Plan 专属 API Key（`sk-sp-` 开头）仅用于模型调用。详见[Harness 权益](../token-plan-personal/token-plan-harness-benefits.md)。

<a id="token-plan-是否提供免费试用额度或赠送-token"></a>

<a id="tpf-h-free-trial"></a>

### Token Plan 是否提供免费试用额度或赠送 Token？

Token Plan 套餐本身不提供试用额度，也不包含免费赠送的 Token 额度。百炼平台针对部分模型提供独立的免费额度，可以在控制台查询可用免费额度的模型列表。

<a id="购买与订阅"></a>

<a id="tpf-h-purchase"></a>

## 购买与订阅

<a id="ram-子账号可以使用-token-plan-吗"></a>

<a id="tpf-h-ram"></a>

### RAM 子账号可以使用 Token Plan 吗？

可以。RAM 子账号需要主账号授予 Token Plan 权限和费用中心权限：个人版费用中心策略为 `AliyunBSSReadOnlyAccess`，团队版为 `AliyunBSSFullAccess`。完整授权步骤和权限对照见[权限与使用规范·账号与权限](token-plan-permissions-and-usage.md#tppu-h-access)。

> **说明**
>
> RAM 授权与坐席分配是两个独立概念：RAM 授权决定谁可以管理订阅；坐席分配决定谁可以使用模型。团队版成员仍需在团队管理中分配坐席后才能获得 API Key。

<a id="可以升配吗-升配后额度怎么算"></a>

<a id="tpf-h-upgrade"></a>

### 可以升配吗？升配后额度怎么算？

支持从低档位升级到更高档位。升级不重置当前订阅周期，已用 Credits 不清零：

-   升级后当前订阅周期总额度 = 升级前实际有效额度 + 按剩余时间折算的新增额度。
-   新增额度 = 剩余秒数 ÷ 30 天总秒数 × (新档月额度 − 旧档月额度)，结果向上取整。
-   剩余秒数从订单创建时间起算，与支付时间无关。

完整公式、长短月和多次升级规则见[用量与额度·升级额度计算](token-plan-usage-quota.md#tpuq-h-upgrade)。

<a id="升级后总额度为什么不是新档位的满额"></a>

<a id="tpf-h-upgrade-total"></a>

### 升级后总额度为什么不是新档位的满额？

升级只补当前订阅周期剩余时间的额度差，不会按新档位重新发放整月额度。新档位的满额从下一个订阅周期开始生效。升级后已用 Credits 不清零，控制台的总额度为升级前实际有效额度与新增额度之和。

<a id="为什么-31-天月份升级后额度会比标准月多-28-天会少"></a>

<a id="tpf-h-upgrade-month"></a>

### 为什么 31 天月份升级后额度会比标准月多，28 天会少？

额度折算固定以 30 天（2,592,000 秒）为分母。31 天的订阅周期在刚开始时升级，折算比例可能超过 100%，新增额度和补差金额都会略高；28 天的订阅周期则略低。额度和收费始终按同一比例折算，多出的额度不结转到下一订阅周期。

<a id="升级差价怎么收-活动优惠价购买的套餐怎么折算"></a>

<a id="tpf-h-upgrade-price"></a>

### 升级差价怎么收？活动优惠价购买的套餐怎么折算？

未使用活动优惠时，升级补差金额与新增额度按同一比例折算，实际金额以支付页面为准。若订单使用了活动优惠，升级补差或退订退款均以当时实际成交的订单金额为基准折算，不以目录价为准。具体优惠规则以活动页面和支付页面为准。

<a id="升级按下单时间还是支付时间计算额度"></a>

<a id="tpf-h-upgrade-time"></a>

### 升级按下单时间还是支付时间计算额度？

按订单创建时间计算，与支付完成时间无关。延迟支付不会减少发放的额度，但新额度在支付完成后才生效，支付越晚，高额度可用时间越短。

<a id="同一订阅周期内多次升级-额度怎么叠加"></a>

<a id="tpf-h-upgrade-multiple"></a>

### 同一订阅周期内多次升级，额度怎么叠加？

每次升级都以上一次升级后的实际有效额度为基数，加上本次按剩余时间折算的新增额度，逐次叠加。已用 Credits 始终累计，不清零。新档位的满额从下一个订阅周期开始生效。

<a id="包季或包年升级后-后面几个周期怎么算"></a>

<a id="tpf-h-upgrade-period"></a>

### 包季或包年升级后，后面几个周期怎么算？

已过去的周期不补差；当前周期按剩余时间补差；未开始的未来周期按新档位满额发放。

<a id="升级后已用百分比为什么变小了"></a>

<a id="tpf-h-upgrade-percent"></a>

### 升级后已用百分比为什么变小了？

已用 Credits 不变，升级后当前订阅周期总额度变大。已用百分比 = 已用 Credits ÷ 当前订阅周期总额度，所以百分比会下降。详见[用量与额度·查看额度与用量](token-plan-usage-quota.md#tpuq-h-view)。

<a id="可以降配吗"></a>

<a id="tpf-h-downgrade"></a>

### 可以降配吗？

不支持降配。如需更换为更低档位或坐席类型，可在订阅到期后重新购买或重新订阅。详见[个人版·其他](../token-plan-personal/token-plan-personal-overview.md#tpp01-h-notice)和[团队版·注意事项](../token-plan-team-edition/token-plan-team-overview.md#tpt01-h-sub-notice)。

<a id="自动续费怎么取消"></a>

<a id="tpf-h-autorenewal"></a>

### 自动续费怎么取消？

-   个人版：登录[百炼控制台 Token Plan](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan) 页面，在订阅管理中关闭自动续费。
-   团队版：登录[费用中心 > 续费管理](https://usercenter2.aliyun.com/finance/renew-manage)，找到 Token Plan 团队版订单，关闭自动续费。

<a id="token-plan-续费后-为什么月额度没有立即恢复"></a>

<a id="tpf-h-renew-quota"></a>

### Token Plan 续费后，为什么月额度没有立即恢复？

如果当前订阅月还没结束，手动续费或自动续费只会延长订阅有效期，月额度不会立即重置。即使本月额度已经用完，也要等到下一个订阅月开始时，套餐月额度才会恢复。

重置日期取决于订阅日期。您可以[查看套餐生效时间](#tpf-h-effect-time)，确认下一个订阅月何时开始。

<a id="续费后需要重新配置-api-key-吗"></a>

<a id="tpf-h-renew-apikey"></a>

### 续费后需要重新配置 API Key 吗？

不需要。续费、订阅到期后重新购买、退订坐席后重新购买均不会变更已创建的 API Key；订阅到期或退订期间全部 API Key 暂时不可用，续费或重新购买成功后即恢复可用。

<a id="如何查看套餐的生效时间和剩余天数"></a>

<a id="tpf-h-effect-time"></a>

### 如何查看套餐的生效时间和剩余天数？

-   **生效时间**：登录[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan)的 **Token Plan** 页面查看。
-   **剩余天数**：控制台显示的剩余天数为向下取整后的完整 24 小时周期数。例如剩余 22 天 20 小时会显示为 22 天，实际有效期以结束时间为准。

<a id="是否支持学生代金券购买"></a>

<a id="tpf-h-student-voucher"></a>

### 是否支持学生代金券购买？

不支持。学生代金券仅适用于活动界面指定的产品，不能用于购买 Token Plan。

<a id="从未购买过-token-plan-个人版-为什么无法享受新用户限时价"></a>

<a id="tpf-h-new-user-promo"></a>

### 从未购买过 Token Plan 个人版，为什么无法享受新用户限时价？

新用户限时价按同一用户判定，不按单个阿里云账号判定。同一用户拥有的多个阿里云账号互为关联账号（同人账号）；阿里云根据注册、登录、使用中的关联信息（如手机号、邮箱、证件）判断多个账号是否属于同一用户。同一用户下任一关联账号购买过 Token Plan 个人版后，其他账号不能再享受该优惠；同一用户仅可享受一次。

<a id="限时优惠的计费规则是什么"></a>

<a id="tpf-h-promo-calc"></a>

### 限时优惠的计费规则是什么？

限时优惠适用于新购、续费、自动续费、加购坐席和升级坐席。

加购坐席或升级坐席时，按剩余时长折算费用，实际收费取折算金额与限时价中的较低值。

**示例**：标准坐席原价 ¥198/月，限时价 ¥150/月。

-   加购时按剩余时长折算为 ¥99，低于限时价，实际收取 ¥99。
-   加购时按剩余时长折算为 ¥165，高于限时价，实际收取 ¥150。

<a id="退订与退款"></a>

<a id="tpf-h-refund"></a>

## 退订与退款

<a id="个人版可以退订吗"></a>

<a id="tpf-h-personal-refund"></a>

### 个人版可以退订吗？

个人版暂不支持退订。可在订阅到期后不再续费。

<a id="团队版可以退订坐席吗"></a>

<a id="tpf-h-team-refund"></a>

### 团队版可以退订坐席吗？

可以按坐席维度退订，已有用量消耗的坐席不可退订。退款原路退回支付账户，预计 1-3 个工作日到账。操作见[团队版·退订坐席](../token-plan-team-edition/token-plan-team-overview.md#tpt01-h-refund)。

<a id="使用限制"></a>

<a id="tpf-h-limits"></a>

## 使用限制

<a id="禁止-api-生产自动化调用-具体是什么意思"></a>

<a id="tpf-h-no-prod-api"></a>

### "禁止 API 生产自动化调用"具体是什么意思？

Token Plan 仅限在编程工具和智能体工具（如 Claude Code、Grok Build、Qwen Code、Qoder、OpenClaw 等）中交互式使用，不可用于自动化脚本、自定义应用程序后端或任何非交互式批量调用场景。

<a id="团队成员能查看团队用量吗"></a>

<a id="tpf-h-team-usage"></a>

### 团队成员能查看团队用量吗？

不能。团队成员无法查看团队订阅、席位额度和共享用量包余量，需由所有者或管理员查看。详见[团队管理·角色与权限](../token-plan-team-edition/token-plan-team-management.md#tpt03-h-roles)。

<a id="数据会用于训练模型吗"></a>

<a id="tpf-h-data-training"></a>

### 数据会用于训练模型吗？

个人版在使用期间会将模型输入和生成内容用于服务改进与模型优化；团队版不会使用对话数据训练模型。详见[权限与使用规范·数据使用政策](token-plan-permissions-and-usage.md#tppu-h-data)。

<a id="多人共用一个账号可以吗"></a>

<a id="tpf-h-share-account"></a>

### 多人共用一个账号可以吗？

不可以。Token Plan 个人版限单人使用，不允许多人共用同一账号或 API Key。如需多人协作，请使用 Token Plan 团队版。

<a id="个人版和团队版最多可以创建多少个-api-key"></a>

<a id="tpf-h-multi-key-limit"></a>

### 个人版和团队版最多可以创建多少个 API Key？

个人版每个阿里云账号最多创建 5 个 API Key，团队版每个席位最多创建 5 个 API Key。第一个 API Key 为主 API Key，后续创建的为副 API Key。

<a id="主-api-key-和副-api-key-有什么区别"></a>

<a id="tpf-h-main-derived-key"></a>

### 主 API Key 和副 API Key 有什么区别？

全部 API Key 共享同一订阅或席位的 Credits 额度，调用模型时功能相同。主 API Key 支持编辑名称、修改描述和重置，不可删除；副 API Key 支持编辑名称、修改描述、重置和删除。

<a id="重置主-api-key-会影响副-api-key-吗"></a>

<a id="tpf-h-reset-main-key"></a>

### 重置主 API Key 会影响副 API Key 吗？

不会。每个 API Key 可以单独重置，重置后仅当前 API Key 的旧值立即失效，不影响同一订阅或席位下的其他 API Key。新 API Key 只在重置后完整显示一次。

<a id="在哪里管理多个-api-key"></a>

<a id="tpf-h-manage-multi-key"></a>

### 在哪里管理多个 API Key？

个人版在控制台**我的订阅**页面的**套餐专属 API Key**区域点击**全部API Key**，进入[API Key 管理页](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。团队版在**成员管理**页面的**API Key**列点击**更多**，进入同一页面的团队版页签。创建按钮显示当前已创建数量，达到 5 个后置灰并提示 `最多可创建5个Key`。

<a id="删除-api-key-后有什么影响"></a>

<a id="tpf-h-delete-key"></a>

### 删除 API Key 后有什么影响？

主 API Key 不可删除。副 API Key 删除后立即失效且无法找回，使用该 API Key 的应用将无法访问；同一订阅或席位下的其他 API Key 不受影响。

<a id="可以在多台设备上使用同一个-api-key-吗"></a>

<a id="tpf-h-multi-device"></a>

### 可以在多台设备上使用同一个 API Key 吗？

可以。同一个 API Key 可以配置到本人的多台设备上使用，但仅限本人使用。重置 API Key 会使该 Key 的旧值立即失效，届时需在全部设备上更新为新 Key；同一订阅或席位下的其他 API Key 不受影响。也可以为不同设备或工具创建不同的 API Key，单独重置或删除。

<a id="最多支持多少个-agent-并发"></a>

<a id="tpf-h-concurrency"></a>

### 最多支持多少个 Agent 并发？

个人版并发能力与套餐档位相关：

| 档位 | 建议并发 |
| --- | --- |
| Lite | 1-2 个 Agent |
| Essential | 2-3 个 Agent |
| Standard | 3-4 个 Agent |
| Pro | 6-8 个 Agent |

<a id="高峰期响应会变慢吗"></a>

<a id="tpf-h-peak"></a>

### 高峰期响应会变慢吗？

个人版高峰期可能出现排队等待。如需更稳定的吞吐，可升级到更高档位或使用团队版。团队版基于多租户隔离架构，调用高峰期间不排队。

<a id="限流阈值-tpm-rpm-是多少-能否提升"></a>

<a id="tpf-h-rate-limit"></a>

### 限流阈值（TPM/RPM）是多少？能否提升？

限流阈值会根据整体负载动态调整，以保障服务稳定性。套餐限流额度不支持提升。遇到限流时可精简上下文、降低任务复杂度，稍后重试。

<a id="团队版有并发限制吗"></a>

<a id="tpf-h-team-concurrency"></a>

### 团队版有并发限制吗？

团队版存在并发限制。平台会根据整体资源负载动态调整并发上限，触发并发限制时，等待片刻后重试即可。

<a id="接入与报错"></a>

<a id="tpf-h-errors"></a>

## 接入与报错

<a id="先区分四种情况"></a>

<a id="tpt-h-scenarios"></a>

### 先区分四种情况

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| 429 insufficient\_quota | 套餐额度或用量包额度用尽 | 等待重置、升级、购买用量包或共享用量包 |
| 429 Requests rate limit exceeded | 短时间请求过于密集 | 稍后重试，降低请求频率 |
| 并发限制 | 同时运行的 Agent 数量超过档位建议值 | 减少同时运行的 Agent，或升级到更高档位 |
| 401、403、404 | API Key、Base URL 或模型配置错误 | 检查 Key 前缀、Base URL 和模型 ID |

<a id="排查顺序"></a>

<a id="tpt-h-order"></a>

### 排查顺序

1.  确认 API Key 以 `sk-sp-` 开头，且与 Token Plan 的 Base URL 配套使用。
2.  确认模型 ID 在[个人版](../token-plan-personal/token-plan-personal-overview.md#tppo-h-models)和[团队版](../token-plan-team-edition/token-plan-team-overview.md#tpto-h-models)支持的模型中，且适用于当前版本。
3.  在控制台**我的订阅**和**用量分析**页面确认额度是否用尽。
4.  查看报错信息是 `insufficient_quota`、`Requests rate limit exceeded` 还是鉴权错误。

<a id="常见报错"></a>

<a id="tpt-h-errors"></a>

### 常见报错

| 报错信息 | 可能原因 | 解决方案 |
| --- | --- | --- |
| `401 InvalidApiKey: No API-key provided.` | 请求头中未携带 API Key | 生成 API Key 并在工具中完成配置 |
| `401 InvalidApiKey: Invalid API-key provided.` | 误用了按量计费的 API Key 或 Coding Plan 的 Key；订阅过期；Key 复制不完整 | 确认使用 Token Plan 套餐 API Key，确保完整且无空格 |
| `404 model_not_found: Model not exist.` | 模型名称拼写错误或不在支持列表 | 确认模型名称区分大小写，与套餐支持的模型 ID 一致 |
| `404 model 'xxx' not found or not supported` | 模型名称拼写错误或不在支持列表 | 确认模型名称区分大小写，与套餐支持的模型 ID 一致 |
| `403 AccessDenied.Unpurchased: Access to model denied.` | 调用的模型仅团队版支持，个人版不支持 | 改用个人版支持的模型，或使用 Token Plan 团队版 |
| `401 invalid access token or token expired` | 误用了 Coding Plan 或其他计费模式的 Base URL | 使用 Token Plan 的 Base URL |
| `401 Incorrect API key provided` | 误用了百炼通用 Base URL（`dashscope.aliyuncs.com`） | 使用 Token Plan 的 Base URL |
| `400 Range of input length should be [1, xxx]` | 输入内容超出模型最大上下文长度 | 新建会话清空历史，或使用工具的上下文压缩命令 |
| `400 invalid_parameter_error: Unexpected item type in content.` | 向纯文本模型传入了图像等非文本内容 | 改用支持该模态的模型，或确认请求内容与模型能力匹配 |
| `400` 调用图像或视频生成模型报错 | 图像、视频生成模型使用独立接口，无法通过文本模型的 Base URL 直接调用 | 通过工具的 Skill、Slash Command 或 Agent 扩展机制接入 |
| `429 Requests rate limit exceeded` | 短时间内请求过于密集；多个 Agent 并行时也可能触发并发上限 | 稍后重试，降低请求频率和并发数 |
| `429 insufficient_quota: Your token-plan quota has been exhausted.` | 套餐额度或用量包额度用尽 | 购买用量包、升级套餐，或等待下一个订阅月额度重置 |
| `502 Bad Gateway` | 服务端偶发异常 | 稍后重试 |

<a id="额度用尽"></a>

<a id="tpt-h-quota"></a>

### 额度用尽

返回 `429 insufficient_quota` 表示额度已用尽。此时调用被阻断，不会自动转为按量计费。抵扣顺序和恢复方式见[用量与额度·额度用完了怎么办](token-plan-usage-quota.md#tpuq-h-exhausted)。

<a id="限流与并发"></a>

<a id="tpt-h-rate-limit"></a>

### 限流与并发

返回 `429 Requests rate limit exceeded` 表示触发限流，不是额度用尽。限流阈值会根据整体负载动态调整，套餐限流额度不支持提升。稍后重试，并精简上下文、减少并发或降低请求频率；团队版同样存在并发限制。

<a id="鉴权与配置"></a>

<a id="tpt-h-auth"></a>

### 鉴权与配置

Token Plan、Coding Plan 和按量付费的 API Key 与 Base URL 相互隔离，必须配套使用：

-   **Token Plan**：`sk-sp-` 开头的 API Key + Token Plan Base URL。
-   **Coding Plan**：Coding Plan API Key + `https://coding.dashscope.aliyuncs.com/v1`。
-   **按量付费**：百炼 API Key（`sk-` 开头）+ `https://dashscope.aliyuncs.com/compatible-mode/v1`。

Base URL 见[接入AI工具·通用配置](../use-chat-client-or-development-tool.md#tpa-h-config)，支持的模型见[个人版](../token-plan-personal/token-plan-personal-overview.md#tppo-h-models)和[团队版](../token-plan-team-edition/token-plan-team-overview.md#tpto-h-models)。

<a id="用量问题"></a>

<a id="tpf-h-usage"></a>

## 用量问题

额度怎么计算、何时重置、用完了怎么办、在哪里查看、为什么消耗异常，统一见：

-   [用量与额度](token-plan-usage-quota.md)
-   个人版用户可查看[**个人版用量详情**](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal/usage-detail)。
-   团队管理员可查看[**团队用量分析**](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/usage)。
