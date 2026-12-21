# 用训练单元（MTU）开训和核账

| 用户要解决什么 | Agent 的下一步 | 交付点 |
| --- | --- | --- |
| 第一次用 MTU、模型或规格不可见 | [申请与复核](#申请与复核)，沿用已知账号、地域、空间和训练方式 | 待申请项，或原空间可用的组合 |
| 准备购买、续费、扩缩容或退订预付实例 | [预演预付实例操作](mtu/prepaid.md)，核对规格或原实例、周期和目标容量 | 交付本地预演，订单数为 0 |
| 已有资源包，想知道能否开训 | [核对实例](#选资源并预演)，查原订单、有效期、可用容量，再做 RL 预演 | 可用实例和预演，或具体阻断字段 |
| 询价、估时或选预后付 | [估算本轮费用与时间](#估算本轮费用与时间)，核对规格、数量、使用周期和单价单位 | 新购金额或后付区间，以及估算依据 |
| 已有任务 ID，问“跑了多久、花了多少” | [直接查原任务用量](#直接查原任务用量)，要核金额时再[匹配账单](#按账单实例核费) | 已计量秒数、MTU·小时、结算状态及有凭据的金额 |

## 选择接口

**通过 Skill 办理时从 [MTU 的 bl 命令](mtu/commands.md)进入。** 优先用专用命令，注意后付询价通过 Console 身份办理。2.18.2 的实例详情和用量明细须先核实当前模型 Key 的原空间，再逐项核对返回记录。旧版或缺少归属证据时，沿用原空间已获授权的 `bl console call`。指定模型和计费方式的库存、按模型分页列实例、RL 资源参数、单任务最终计量也沿用 Console。用户明确要使用直接 OpenAPI 或已有该接口回执时，再按本页相应区段核对字段。401/403 先回原空间核身份和权限；提交受理不明先按原任务或订单对账。

| 要做什么 | 从哪里继续 |
| --- | --- |
| 申请邀测、查准入和后付商品状态 | [申请与服务状态](mtu/commands.md#申请与服务状态) |
| 查询规格、预付余量、订单报价 | [查规格、预付实例和报价](mtu/commands.md#查规格预付实例和报价) |
| 确定 RL 或纯模型 OPD 的训练超参和资源布局 | [按原模型和规格各查 hyper、resource](mtu/commands.md#查两组参数并确定覆盖值) |
| 生成完整草稿、开训、查日志、取产物 | [预演、提交与回读](mtu/commands.md#预演提交与回读) |
| 查已用时长、估算本轮费用、核账单 | [用 bl 核对原任务和账单实例](mtu/commands.md#核对计量和账单)。已有独立费用权限再[核现金实付](#按账单实例核费)。 |

## 浏览账号资源和汇总用量

用户只问当前账号库存、实例概览或汇总用量时，在已选站点和地域运行对应的一行。先用 `bl finetune mtu --help` 核对本机入口。指定工作空间、训练任务或账单实例时，按[原空间详情与明细](mtu/commands.md)核验归属。

- 规格库存和当前预付实例分别用前两条。要判断某模型能否开训，还需核对该模型、计费类型和规格的匹配结果。
- 某规格的累计时长用第三条，GPU 小时与作业数汇总用第四条。交付时注明查询范围和单位；结算状态和现金实付分别查原任务计量和账单。

```bash
bl finetune mtu specs --config "$profile" --output json
bl finetune mtu instances list --scope current --config "$profile" --output json
bl finetune mtu usage total --spec-code "$mtu_spec" --config "$profile" --output json
bl finetune mtu usage summary --config "$profile" --output json
```

## 申请与复核

1. 沿用用户已选账号、站点、地域和业务空间，按[认证页](../setup/authentication.md#首次访问与补配)验证本次动作所需的身份。单任务 DashScope 查询用有权访问原空间的百炼 API Key。通过 CLI 查控制台数据时，再核对该空间的管理面身份。
2. 首次使用 MTU，请客户联系阿里云商务经理申请邀测。可直接转交这段说明：“希望为账号〈账号标识〉、〈站点/地域/业务空间〉开通〈模型和训练方式〉的 MTU，计划〈预付/后付〉、〈规格和数量或目标负载〉、〈期望使用时间〉。请确认可用组合、额度和开通结果。”只补尚缺的选型信息。交接材料不包含 API Key、AK/SK 或登录凭据。[训练单元购买与使用](https://help.aliyun.com/zh/model-studio/model-training-unit)
3. 收到开通反馈后在**原空间**分别复查训练商品、训练方式权限和可用资源。后付服务可查下文的商品开通状态。RL 或 OPD 用 `bl finetune rl authorize --yes` 或 `bl finetune opd authorize --yes` 加 `--config "$profile" --workspace-id "$workspace_id" --output json` 只读检查方式准入。需要服务角色时向客户列出缺项，由有权用户完成授权后重查。商品已开通、角色就绪、MTU 规格有额度分别记录。
4. 对目标模型和训练方式查询策略及规格。资格仍未生效时，核对身份、地域、方式、计费类型和原申请，带请求 ID 联系原申请渠道。空结果仅说明本次查询未找到匹配项。申请获批后可以继续**只读核对和预演**；购包和提交付费作业分别追溯到用户对该方案的授权。

## 选资源并预演

通过 bl 查询时使用[规格、实例命令](mtu/commands.md#查规格预付实例和报价)。需要直接调用 API 时，以下为 DashScope OpenAPI 相对路径，前缀为原地域 API 的 `/api/v1/fine-tunes`。单任务示例中的 `Authorization` 和 `X-DashScope-Workspace` 同样用于这些请求；路径参数按一个路径段编码，GET 的筛选参数放在 URL query。筛选值取自实际模型与训练方式。

| 动作 | 请求 | 核对 |
| --- | --- | --- |
| 查模型和训练方式 | `GET /mtu/training-strategies?base_model=…&training_type=…` | 对照返回的 `mtu_strategy`、`mtu_specs`、规格和容量步长选择组合。 |
| 查账号规格和额度 | `GET /mtu/specs?charge_type=mtu_postpaid` 或 `mtu_prepaid` | 读取 `specCode`、`stock` 等。此处的余量属于账号与规格；实际分配以提交回执为准。 |
| 找回自己的预付实例 | `GET /mtu/instances`，可传 `spec_code`、`model`、`training_type` 等 | 从 `output` 精确匹配原订单、所属空间及模型。再用 `GET /mtu/instances/{instanceId}` 核对 `expireTime`、`status`、`availableCapacity`。 |

**查询超参和资源参数。** 按[训练方式的两个查询](mtu/commands.md#查两组参数并确定覆盖值)执行。直接 OpenAPI 为 `GET /fine-tunes-params`，query 传精确 `input_model`、服务端方式 `training_type`、所选 `mtu_spec_code`，分别传 `param_type=hyper` 和 `param_type=resource`，结果均从 `output.hyper_params` 读取。普通文本 `bl finetune params` 仅接受它列出的文本方式。RL 使用原空间的管理面参数查询，纯模型 OPD 使用 `bl finetune opd params`。[官方 CLI 参数说明](https://help.aliyun.com/zh/model-studio/cli/finetune)

**预付 RL。** 先在原空间核实已有实例。需要新购、调整容量、续费或退订时，按[预付实例预演](mtu/prepaid.md)生成计划；报价另查本站商品、计费周期和币种。用户仅要求预演时，交付计划即结束。有效期内同规格重复购买受限；找不到实例 ID 时，带原订单联系商务经理。有效期应覆盖预计训练时长，多个并发任务合计占用须在已购容量内；本轮容量还要满足规格步长。列表中显示的总容量不能代替实例详情的实时余量。[预付资源购买和使用](https://help.aliyun.com/zh/model-studio/model-training-unit)

**后付 RL 和纯模型 OPD。** 无需预购实例。按[RL](methods/rl.md)核对训练与 rollout 的卡数之和，按[纯模型 OPD](methods/opd.md)核对师生组合及其布局。纯模型 OPD 的 CLI 入口接受后付费；用户指定预付时保留该约束。普通文本 SFT、DPO、CPT 创建命令没有 MTU 资源参数，即使能查出规格，也要核实该方式是否有可表达原配置的提交入口。

沿用方式页的完整命令做 `--dry-run`。RL 核对 `spec.training.resources`，纯模型 OPD 核对 `body.resource_config`，逐项比对 `charge_type`、`mtu_spec_code`、`mtu_capacity`。**预付 RL 必须同时带原实例的 `--instance-id`，并核对回显的 `instance_id`。漏填时预演仍可能成功；缺原 ID、有效期或可用容量证据时停在预演。** 用户批准同一配置、预算和任务数后，才按对应方式页提交一次，记录任务 ID。使用直接受理该方式的训练 OpenAPI 时，对照预演的原始请求体。`POST /api/v1/fine-tunes` 的 `resource_config` 使用 `charge_type`、`mtu_spec_code`、`mtu_capacity` 和预付时的 `instance_id`；RL 按其专用 SDK 的 `resources` 配置提交，各自沿用该方式的其他必需输入。普通文本 CLI 无法表达 MTU 时，同样需要该组合的开放依据。受理不明时[先查原任务](jobs.md#创建请求超时后核对原任务)。额度或库存不足时交付所缺规格和数量；改规格、缩容或换计费方式前重算预算并确认。

已有一笔作业时按原 ID 回读。按收费方式查列表时，`POST /mtu/list` 是只读查询，正文示例为 `{"charge_type":"mtu_postpaid","job_ids":["<原任务 ID>"],"page_no":1,"page_size":20}`。分页看 `output.items` 和 `total_pages`。事件查 `/{job_id}/event`，RL 日志优先按[原任务从零偏移读取](methods/rl.md#查训练日志)。空事件列表或暂无日志时，保留原任务状态。

## 估算本轮费用与时间

后付训练费按“每 MTU·小时单价 × MTU 数量 × 预计计费小时”估算。时长优先用同模型、布局、数据长度与采样设置的历史计量，说明本轮步数与采样量的差异。缺少参照时保留预计时长和总价待核，只报已知单价。预付新购按本站商品报价中的单元数、计费周期和周期数核算订单金额；复用足额有效实例时，本轮新增购买额为零，原订单费用单列。[训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing)

后付 MTU 优先按[原生询价命令](mtu/commands.md#查规格预付实例和报价)取得同站点规格、每单元小时单价及总额。预付订单、旧版 CLI 或需复核报价币种时，再取同站点的商业报价。用户已有费用 OpenAPI 环境时，先通过 `QueryPriceEntityList` 取本站商品计价因子，再用 `QuerySkuPriceList` 查匹配 SKU 的目录价。下单报价按 `DescribePricingModule` 实际提供的模块请求后付 `GetPayAsYouGoPrice` 或预付 `GetSubscriptionPrice`。缺少适用模块时使用已授权的商业 Zelda 报价。按接口文档填写对应的商品、模块、价格类型和区域。[费用接口目录](https://help.aliyun.com/zh/cli/bssopenapi-cli-reference) · [SKU 参数](https://help.aliyun.com/zh/user-center/developer-reference/api-bssopenapi-2017-12-14-queryskupricelist) · [后付询价参数](https://help.aliyun.com/zh/user-center/developer-reference/api-bssopenapi-2017-12-14-getpayasyougoprice) · [预付询价参数](https://help.aliyun.com/zh/user-center/developer-reference/api-bssopenapi-2017-12-14-getsubscriptionprice)

## 直接查原任务用量

仅通过 bl 办理时，使用[原任务计量命令](mtu/commands.md#核对计量和账单)。使用直接 OpenAPI 客户端时，以原任务 ID 和原空间 API Key 查询单任务只读接口。中国内地示例（其他地域沿用原端点）：

```http
GET https://dashscope.aliyuncs.com/api/v1/fine-tunes/{job_id}/billing-usage
Authorization: Bearer <由本机凭据管理器注入的百炼 API Key>
X-DashScope-Workspace: <原任务所属 workspace_id>
```

已有安全注入 API Key 的本地环境时，可直接执行下面的只读请求（curl 8.3+）。把 `job_id`、`workspace_id` 设为原回执的值。凭据由 curl 从环境读取；命令和回执均无需显示 Key。

```bash
curl --silent --show-error --fail-with-body --variable '%DASHSCOPE_API_KEY' \
  --expand-header 'Authorization: Bearer {{DASHSCOPE_API_KEY}}' \
  --header "X-DashScope-Workspace: ${workspace_id:?}" \
  "https://dashscope.aliyuncs.com/api/v1/fine-tunes/${job_id:?}/billing-usage"
```

从 `output` 检查 `job_id`、`charge_type`、`usage_type`、`usage_status`、`billable`、`is_final`。后付 `RESOURCE_TIME` 的 `resource_usage` 包含 `spec_code`、`capacity`、`duration_seconds`（计量秒数）和 `resource_seconds`（累计 MTU·秒）。例如 24 MTU 计量 900 秒，累计 21,600 MTU·秒，即 6 MTU·小时；假设单价 2 元，则估算 12 元。用 `resource_seconds / 3600` 后不要再乘容量。询问从提交到结束经过多久，另从原任务时间戳算端到端时长。排队、预处理、产物保存与实际计费训练时长按官方规则区分。[训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing)

- `FINAL` 且 `is_final=true` 才交付最终用量；尚在累计、部分可见或缺失时，写明当前状态和复查时间，保留未知量。任务终态不会自动形成实付账单。
- 预付返回 `NOT_APPLICABLE` 时按原资源包核账。按 Token 的任务查看相应 Token 用量。遇到 401/403 回原空间核身份和权限，404 回查原地域、空间和任务 ID；保留请求 ID，请勿为查账另建训练。

## 按账单实例核费

仅通过 bl 办理时，使用[后付用量明细命令](mtu/commands.md#核对计量和账单)。直接调用 DashScope 时，按原任务取后付用量记录。以下仍沿用上文安全注入的 API Key，从 `page_no=1` 起分页。

```bash
curl --silent --show-error --fail-with-body --variable '%DASHSCOPE_API_KEY' \
  --expand-header 'Authorization: Bearer {{DASHSCOPE_API_KEY}}' \
  --header "X-DashScope-Workspace: ${workspace_id:?}" \
  --json "$(jq -cen --arg ws "$workspace_id" --arg id "${job_id:?}" --argjson page "${page_no:?}" \
    '{query_type:"records",workspace_id:$ws,job_id:$id,charge_type:"mtu_postpaid",page_no:$page,page_size:20}')" \
  https://dashscope.aliyuncs.com/api/v1/fine-tunes/mtu/usage-query
```

1. 读 `output.total` 和 `output.records` 至完整，在每条记录上精确匹配 `jobId`、`workspaceId`、`chargeType`。请求用下划线字段，实测记录行使用驼峰字段。查询支持模糊命中，相似名称、其他空间的记录不能计入。**当 `amountType=mtu` 时，`amount` 是计量秒数。** 取真正匹配的 `billingInstanceId` 并去重。
2. 优先调用费用 OpenAPI `DescribeInstanceBill`，传 `BillingCycle=YYYY-MM` 和该 `InstanceID`，逐页核对原实例、商品、账期和币种。`PretaxAmount` 是应付金额，`CashAmount` 是现金支付（不含信用额度退款抵扣），`PaymentAmount` 包含该抵扣。跨账期按原使用区间分别核对。同一实例的日汇总和月汇总可能覆盖同一笔用量，按一个粒度记账。查到应付但响应缺少现金支付字段时，只交付应付，现金支付留空；只有对应支付字段明确返回 0 才登记该项为 0。精确查询返回空行时记录用量和账期，应付、现金支付均留空。[查询实例账单](https://help.aliyun.com/zh/user-center/developer-reference/api-bssopenapi-2017-12-14-describeinstancebill)
3. 若用户仅能访问已授权的费用中心，可按同一账单实例和账期核账。控制台资源页另走费用 POP 的 `BssOpenAPI-V3 / ListConsumeDetails`（`instanceId`、`commodityCode`、`billingMonth`），回执的 `RequireAmount` 用于核对应付；现金实付取对应账单列。训练 Zelda 查询只负责定位用量和账单实例。[账单查询与成本管理](https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management)

## 控制台备选查询

阿里云公开的[CLI 参考](https://help.aliyun.com/zh/model-studio/cli/finetune)和[训练单元说明](https://help.aliyun.com/zh/model-studio/model-training-unit)可核对命令和产品规则。个别管理面查询未查到独立的公开 API 参数页，完整的 `bl console call` 调用、管理面身份、请求体和回执字段见[训练单元命令](mtu/commands.md)。只运行用户当前请求所需的步骤。
