# MU 模型单元部署

沿用选中 checkpoint 的模型 ID、原空间，以及用户已指定的规格、副本数和保留窗口。要用已有 MU9 试跑时，[查找与核对原服务](overview.md#查找可复用服务)，按 `model_unit_spec`、来源模型和生效容量匹配，多页列表继续翻页。找到匹配服务即可按原授权试用。需要新建时，从[精确产物的目录](overview.md#查精确产物和模板)取全候选。用户只给了业务目标时，由 Agent 比较模板。

## 多份后付模板都可用时怎么选

1. **先筛硬条件。** 固定同一产物、地域、后付方式和业务负载（如输入输出长度、并发、吞吐下限和延迟上限）。有性能门槛时，按每个模板在相同工况下的实测记录，取满足要求的副本数。排除不达标、已知额度不足或无法按所需配置创建的方案。用户已定副本数且只问报价时，直接按该配置核价。模板名称、MU 数和限流上限都不能代替压测结果。
2. **按整个保留窗口比价。** 对每份候选列出模板 ID、规格、副本数、费率及单位、窗口总价和已知性能余量。需新报价时按[部署前询价](costs.md#部署前询价)将计费规格和总单元数传入 `bl deploy price --plan mu`。按 MU·小时报价，费用为每实例 MU 数 × 副本数 × MU 小时单价 × 保留小时数。按整实例小时报价，直接用实例小时价 × 副本数 × 保留小时数。两者使用同一币种，计入空闲保留时间。副本数分时变化就逐段相加。超出已定预算上限的方案列明差额并排除。缺报价或缺少验证硬性性能门槛的证据时，标明该候选待核，限定最低价结论的范围。[MU 估价口径](costs.md#mu-按规格和运行时间估价)
3. **根据用户已经给的优先级作决定。** 用户明确成本优先，直接推荐达标且窗口总价最低的模板，说明节省多少，无需再问是否愿意加钱。优先级未定时，若一个方案更便宜且各项性能都不差，也直接推荐。若更贵的方案确有更大余量，列出各自总价、相对同一门槛的余量及差额，只请用户确认这笔额外费用是否值得。询价或推荐止于比较，正式创建沿用[提交前交付](overview.md#提交前交付)的授权步骤。

例如，以下均为演示数据。相同请求长度和延迟上限下，目标为 100 请求/秒，保留 4 小时。模板 A 用 2 个副本达标，每副本 2 MU，每 MU 每小时 3 元，合计 48 元，实测 115 请求/秒。模板 B 用 1 个副本达标，整实例每小时 15 元，合计 60 元，实测 145 请求/秒。成本优先直接推荐 A，节省 12 元。若尚未定优先级，只问“这 4 小时是否愿意多付 12 元，把吞吐余量从 15 提到 45 请求/秒？”

## 核对规格、容量并预演

1. 在 `plans[plan=mu].templates` 核对后付费模板的 `template_id`、`charge_type`、`model_unit_spec` 及 `capacity_unit_per_instance`。沿用用户已选规格和实例数。目录用于核实模型与模板；[账号 MU 额度](#查询账号的-mu-额度)和目标地域库存分别核对。[独占部署与额度](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
2. 合并部署的总容量等于每实例单位数乘实例数。例如一实例要 4 个单位，申请一个实例应传 `4`。官方创建接口推荐用 `template_id` 指定模板。运行本机 `bl deploy text create --help` 核对模板参数，再用 `--dry-run` 检查请求体。若 `--deploy-spec` 写入 `deploy_spec`，按下述目录值填写。在精确产物的后付模板中，取该模板的 `deploy_spec`，缺省时取 `template_id`。用 `model_unit_spec` 查单价和额度。例如后付模板 ID 为 `dps-example`、计费规格为 MU5 时，命令传 `--deploy-spec dps-example`，按 MU5 估价。目录缺少两个模板标识时，保留容量和原始回执，等待核实。需要分别设定 Prefill、Decode 容量的模板或预付费 MU 时，当前创建参数无法表达，交付缺项。[平台创建字段](https://help.aliyun.com/zh/model-studio/create-deployment-api)
3. 将已知的规格和容量显式带入同一次预演，核对请求体的模型、展示名、方案、规格、总容量及 `billing_method=POST_PAY`，再按[MU 费率和保留窗口](costs.md#mu-按规格和运行时间估价)给出预计金额。 保存本次命令独立的标准输出和标准错误，从完整标准输出 JSON 读取 `body`。截取最后一行可能只得到右花括号；需要再核对时读取已保存的预演。

`bl deploy text create` 通过原 profile 的模型端点和空间 Key 定位目标。`--workspace-id`、`--console-site` 和 `--console-region` 属于此处询价使用的管理面参数，创建命令只传它自身帮助列出的参数。

```bash
bl deploy text create --config "$profile" --model-name "$model_name" \
  --display-name "$display_name" --plan mu --deploy-spec "$deploy_spec" \
  --capacity "$capacity" --billing-method POST_PAY --dry-run --output json
```

省略规格时，预演会跳过目录，正式创建才按源模型名在基模目录首页自动选模板。若只有预付模板，CLI 可能采用首个预付模板的规格，仍发送 `billing_method=POST_PAY`。用户要求后付时，先找到明确支持后付的模板及对应规格，再显式预演；找不到就[停止并提示联系部署支持人员](overview.md#查精确产物和模板)。已传规格却省略容量时，CLI 会填 `1`。找不到模板时回查精确产物，容量不合法时按模板的每实例单位数修正并重新预演、估价。权限、额度或库存报错按[创建失败后的判断](#创建失败后如何接续)处理。CLI 预演只在本地构造请求体。即使其他付费值被原样回显，也须以该模板的付费方式和已验收的创建入口判断。

若最大上下文长度、思考模式或量化精度是硬性条件，逐项查所选规格的完整模板，核对长度范围是否包含端点，以及思考模式和量化精度的允许值。只有 `bl deploy models` 的目录摘要时，这三项保留待核；取得完整模板后才能判断某项是否开放。当前文本 MU 创建命令无法传入这三个值，也没有 RPM/TPM 限流参数。已有服务需要限流时，按支持范围用 `bl deploy update --help` 核对 RPM/TPM 限流。要求自动伸缩时，还需核对是否支持、上下限、阈值或定时生效窗口。该创建命令的固定容量不能交付自动伸缩策略。限流值本身不能证明实测吞吐。无法在创建时满足的条件须在确认单中明示。

预演后按[提交前交付](overview.md#提交前交付)核对费用与授权。受理后回查所返回的 ModelCode，按[原模板的实际容量](lifecycle.md#已受理的操作怎样验收)判断是否就绪。需要停用时，按原服务的付费方式[核对暂停时点和订单](lifecycle.md#停止调用停用服务与解除订阅)。

## 查询账号的 MU 额度

额度按账号、MU 规格和付费方式核算，同一账号在其他工作空间已占用的同规格、同付费方式容量也可能计入。已有近期、范围一致的配额回执可直接复用。需要补查时，按原站点、地域和空间取得唯一有效的 `tenantId`，用作下方的 `switch_agent`。只有 `workspace list` 的空间摘要时，先读取原始分页列表。[取得原空间的管理面身份](../setup/authentication.md#取得原空间的管理面身份)

以下只读方法来自北京站控制台。使用原空间已获授权的 Console 身份；方法名、请求体和回执随控制台版本变化。

```bash
bl console call --config "$profile" --console-site "$console_site" --console-region "$console_region" \
  --workspace-id "$workspace_id" --console-switch-agent "$switch_agent" \
  --api zeldaEasy.broadscope-platform.modelInstance.listDeploymentQuota.m_efm \
  --data '{"input":{"origin":true}}' --output json
```

先核对网关及内层业务成功状态。北京站实测的业务对象在 `data.DataV2.data`，其中 `data` 是额度行数组；使用另一回执中的 `result` 时也先确认它是同一接口返回的额度行。精确匹配 `spec`、`chargeType`（此处为 `post_paid`）。有数值型 `quota` 和 `used` 才算账号剩余量 `quota - used`。例如本次要 8 MU，目标行返回 `quota=10`、`used=4`，则剩 6，至少还差 2 MU。缺行、缺字段、登录失效、权限拒绝或站点不支持该方法时，报告“账号额度待核”，保留已取得的证据。该查询不提供实时库存，空间服务列表也不含全账号的占用。[MU 额度与使用要求](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)

## 创建失败后如何接续

**训练已成功但部署目录找不到该产物。** 逐页查完 `custom` 并核对原地域、空间和已发布权重。确认无匹配模板就[停止并提示联系百炼模型部署支持人员](overview.md#查精确产物和模板)，不借用其他权重的模板，不试建。仅在用户要求排查时解释已证实的技术原因。举例来说，同一基模的两份权重可能对多 Token 预测（MTP）有不同要求。平台确认某份权重没有 MTP 而模板要求启用 MTP 时，应由平台核实兼容模板或训练产物元数据。不要仅凭 403 推断 MTP 不匹配，也不要拿其他权重的模板重试。对外报告使用公开回执和已确认的信息。

先按下表查清拒绝原因。需要平台处理提额、库存或模型准入时，把已核对的数量和原请求号带入[资源申请与工单](support.md#准备工单)。已有工单回复时按[原对象复验](support.md#根据工单回复复验)。

从 `--output json` 的标准错误回执读取实际返回的 `error.http_status`、`error.api_code`、`error.message`、`error.request_id`。保留请求时间、原空间、模型、规格、付费方式及申请的 MU 数。下表的英文片段用于辨认回执；文案不明确时先查证据。

| 观察到的回执 | Agent 核对并修正 | 复验与停止点 |
| --- | --- | --- |
| `AccessDenied`，消息提到 `Sub user has no write privilege` 或 `Workspace access denied` | 核实当前调用身份和原工作空间。由空间管理员补齐该子账号在此空间的部署写权限。 | 用获授权的原空间身份重新核对目标。能列出模型或服务只说明有读取权限。 |
| `AccessDenied`，消息提到 `does not have deployment privilege for model`、`No permission for this model`、`No access to model` 或 `No deployment plan found` | 回查选中 checkpoint 发布的模型 ID、原空间和模型目录。核对该模型的部署授权；若报 `under plan 'mu'`，还要核对产物的 MU 方案及选定规格是否在可用模板中。 | 由管理员核实该模型或方案的准入，或纠正版本和模板。只有笼统的 403 时保留原消息和请求号，分别核实空间写权限、模型与规格。 |
| `AccessDenied` 且消息为 `Commodity not opened`，或返回 `Arrearage` | 分别核实账号是否已开通后付费模型单元、账号是否欠费。提交开通或结算交由有权的账号负责人处理。 | 确认商品已生效或欠费状态已解除，再按原方案预演。 |
| `InvalidParameter`，消息提到容量或整倍数 | 对照每实例单位数和实例数重新算 `capacity`，检查规格及旧规格映射。 | 在本地预演中读回修正后的规格与总容量，按新容量核算预算。 |
| `StockLimit`（常见 HTTP 429，`Deployments insufficient resource`），或明确报告额度不足 | 查上节同规格、同付费方式的额度。申请量大于可用量时给出确切差额，可申请增加额度，或复用已就绪的同产物服务。额度释放或调整后重新读取 `quota` 和 `used`。 | 账号额度足够时，再核同地域、同模板能否一次分配所需实例；不同位置的零散余量不能相加作保证。仅有这条错误时，额度和实际库存都可能受限。当前命令没有已验证的实时库存查询入口，带原请求号、规格、数量与时间核实可分配性。有确切缺货回执时，等待原规格恢复；替换规格或地域须重新核对适用性、报价和用户授权。 |

创建明确拒绝且未返回 ModelCode 时，用[原空间的部署列表](overview.md#查找可复用服务)按展示名、源产物、方案和时段逐页核对。列表首页即使 `items` 为空，也要按 `page_no`、`page_size` 和 `total` 核完后页。匹配行的 `deployed_model` 才能用于 `deploy get`；把展示名或源模型传给详情得到的 404 不能证明没有服务。全页无匹配时，交付原拒绝请求号和匹配数 0。

已返回 ModelCode 时，直接查同一服务。若状态为 `FAILED`，保留其失败详情和请求号，按上表排查；仍在部署时继续查原服务。连接断开或仅有请求号时先[在原空间对账](overview.md#创建后核对原服务)，找到匹配服务后接续该服务。明确拒收、阻塞原因已经解除，且仍需新建时，才在原授权覆盖的方式、容量和费用内提交一次。仅问诊断时交付原因、缺项及复验方法。[部署权限排查](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start/) · [部署错误和状态](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
