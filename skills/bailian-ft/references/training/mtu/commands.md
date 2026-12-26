# 用 bl 完成 MTU 训练

从当前任务所在步骤开始。沿用原地域、`profile`、`workspace_id`；模型、文件、规格和任务 ID 均来自本次已确认的输入或回执。只做方案或查账时执行只读命令和预演。只想查看账号资源的，按[账号库存与用量概览](../mtu.md#浏览账号资源和汇总用量)查询。要购买、续费、扩缩容或退订预付实例的，进入[预付实例预演](prepaid.md)。

## 申请与服务状态

首次申请由客户[联系商务经理](../mtu.md#申请与复核)。获批后按本轮方式执行一条只读检查：`bl finetune rl authorize --yes --config "$profile" --workspace-id "$workspace_id" --output json` 或 `bl finetune opd authorize --yes --config "$profile" --workspace-id "$workspace_id" --output json`。遇到 `REQUIRES_USER_ACTION` 交付具体缺少的服务角色；`UNKNOWN` 先核对身份与空间，处理后复查。非交互确认 `--yes` 只允许执行这里的只读探测。新增 `--authorize` 会改变业务开通状态，须另取得授权。

管理面查询先[取得原空间的管理面身份](../../setup/authentication.md#取得原空间的管理面身份)，得到 `console_site`、`console_region`、`switch_agent`。以下 Bash 函数供本页示例共用，第二个参数是 JSON 对象。它检查 CLI 退出状态和业务成功标志，只输出业务数据。网关失败时保留请求 ID。

```bash
mtu_console() {
  local response
  response=$(bl console call --config "${profile:?}" --console-site "${console_site:?}" \
    --console-region "${console_region:?}" --workspace-id "${workspace_id:?}" \
    --console-switch-agent "${switch_agent:?}" --api "$1" --data "$2" --output json) || return
  jq -ces 'def ok: type=="object" and .success!=false and .successResponse!=false and .failed!=true
    and (.errorCode | IN(null,"",0,"0",200,"200"))
    and ((.ret // []) | type=="array" and all(.[]; type=="string" and startswith("SUCCESS::")));
    select(length==1) | .[0] | [., .data, .data.DataV2, .data.DataV2.data]
    | select(all(.[]; ok)) | last | select(.success==true and (.code | IN(null,"",0,"0",200,"200","SUCCESS"))
      and (.codeEnum | IN(null,"","SUCCESS"))) | .data' <<<"$response"
}
mtu_read() {
  mtu_console "zeldaHttp.dashscopeFinetune./zelda/api/v1/finetune/$1.m_efm" "$2"
}
mtu_scoped_read() {
  if [[ -n ${mtu_key_scope_file:-} ]]; then set -- --key-scope "$mtu_key_scope_file" "$@"; fi
  if [[ -n ${switch_agent:-} ]]; then set -- --switch-agent "$switch_agent" "$@"; fi
  python3 -B "${skill_dir:?}/scripts/read_mtu.py" --config "${profile:?}" --site "${console_site:?}" \
    --region "${console_region:?}" --workspace-id "${workspace_id:?}" \
    "$@"
}
```

**先核实模型 Key 的原空间。** 先核对本机 `mtu instances get` 和 `mtu usage records` 是否发送工作空间请求头。已实测的 2.18.2 均不发送该头。按[认证与工作空间](../../setup/authentication.md#为训练配置模型-api-key)核对实际生效的模型 Key 来源、端点和所属空间。有可信证据证明当前具名 profile 的配置 Key 属于原空间时，可记录本次绑定；下面的命令只记录非密配置元数据，归属取自刚核过的凭据记录。客户指定的目标、`BAILIAN_WORKSPACE_ID` 或可见空间列表均不足以证明归属。环境注入的 Key 在 2.18.2 没有可查询的不可变版本；这类来源或缺少凭据归属证据时，省略 `mtu_key_scope_file`，直接用原 Console。把 `skill_dir` 指向已加载的 `SKILL.md` 所在目录。

```bash
# 已独立核实该配置 Key 的所属空间后，在私有运行目录记录当前文件版本。
python3 -B "${skill_dir:?}/scripts/read_mtu.py" --record-binding --config "${profile:?}" \
  --site "${console_site:?}" --region "${console_region:?}" --workspace-id "${workspace_id:?}" > mtu-key-scope.json &&
mtu_key_scope_file="$PWD/mtu-key-scope.json"
```

下文的 `mtu_scoped_read` 检查本机命令目录，仅在绑定匹配且有原生入口时使用它。旧版本或作用域待核时，按已验证的原空间 Console 身份查询。原生调用报错（含 401/403）时停止并检查原身份。每次原生调用前后核对同一配置版本。读取期间版本有变，或成功返回的数据无法证明归属或完整性，则丢弃这次结果，通过原空间 Console 重新查询。原生命令有完整证据时无需 Console 权限；需要转 Console 才取得 `switch_agent`。Console 也缺证据时交付待核项。

查后付服务时执行下面一条，在返回的数组里按本站训练商品精确匹配 `commodityCode`（北京为 `sfm_training_public_cn`）。该项 `status` 为 10 或 11 才记录已开通。此结果只覆盖商品，继续核对模型、训练方式和容量。

```bash
mtu_console zeldaEasy.bailian-commerce.bill.postpaidCommodityOrderInfo '{}'
```

## 查规格、预付实例和报价

`base_model` 取精确模型名；`charge_type` 取原方案的 `mtu_prepaid` 或 `mtu_postpaid`。从匹配模型的结果取 `specCode` 作为 `mtu_spec`，核实步长、适配性和 `stock`。当前 `bl` 没有单独枚举全部训练策略的命令。查不到匹配项时保留原模型与方式，核实准入；已知一个规格名不能单独证明该组合可开训。[训练单元规格与使用条件](https://help.aliyun.com/zh/model-studio/model-training-unit)

```bash
mtu_read mtu/specs "$(jq -cn --arg m "${base_model:?}" --arg c "${charge_type:?}" '{input:{model:$m,chargeType:$c}}')"
```

仅预付方案查原订单。首次 `page_no=1`，以后逐页递增直至读完 `total`。在 `instances` 中匹配所属空间、规格、原订单及状态，将唯一匹配的 `instanceId` 赋给 `instance_id` 再查详情。余量取详情的 `availableCapacity`，同时核对 `expireTime`。实例列表可能把总容量当余量返回。后付直接继续查参数。

```bash
mtu_read mtu/instances/list "$(jq -cn --arg m "${base_model:?}" --arg s "${mtu_spec:?}" --argjson p "${page_no:?}" \
  '{input:{model:$m,specCode:$s,pageNo:$p,pageSize:20}}')"
```

```bash
mtu_scoped_read --instance-id "${instance_id:?}"
```

原生入口为 `bl finetune mtu instances get --instance-id`，兼容查询为 `mtu/instances/detail`。两者均核对回包的 `instanceId`、`workspaceId`、状态、有效期和可用容量；再按原规格和计划容量判断能否复用。

**后付 MTU 先用原生命令。** `bl finetune price --help` 列出 `--mtu-spec-code` 时，使用原 profile、空间和上一步核实的模型、规格。填写此轮计划的单元数和预计计费小时数；有区间时分别代入两端。CLI 要求小时数至少为 1；不足 1 小时可按 1 小时取单价，再按真实预计计费分钟估算。只查单价时显式用 1 个单元、1 小时，并将结果标为单位参考。

```bash
bl finetune price --config "$profile" --workspace-id "$workspace_id" \
  --base-model "$base_model" --mtu-spec-code "$mtu_spec" \
  --unit-count "$unit_count" --duration-hours "$duration_hours" --output json
```

核对 `billing_mode=mtu_postpaid`、`spec_code`、`unit_count`、`duration_hours`；总额应与 `unit_price_yuan_per_hour × unit_count × duration_hours` 一致。CLI 按所选站点询价，但金额字段固定标记为元；跨币种预算须先核本站商品报价的币种。规格询价仅匹配后付规格码，模型适配和库存仍看上面的模型规格查询。缺价或规格无匹配时交付原因，费用待核。预付续用核原订单，新购查同站点的预付订单报价。[官方训练询价](https://github.com/modelstudioai/cli/blob/main/skills/bailian-finetune/reference/finetune.md)

旧版 CLI 缺少后付 MTU 报价参数，或需要核对原始商业回执时，可沿用历史 Console 询价。以下示例只用于**中国内地北京、后付、单份一小时**。组件中的规格取上一步回执；`duration=1`、数量字符串 `"1"` 和周期 `Hour` 共同确定报价单位。业务数据中取 `tradeAmount` 和 `currency`。预付或其他站点沿用该站商品和订单报价，缺少已核实的商品、组件或币种时按[官方价格与单位](https://help.aliyun.com/zh/model-studio/model-training-unit-billing)给出带来源的估算，不能用北京的小时报价代替包月订单金额。已有费用 OpenAPI 调用环境时见[按商品询价](../mtu.md#估算本轮费用与时间)。

```bash
mtu_console zeldaEasy.bailian-commerce.bill.queryOrderPrice "$(jq -cn --arg s "${mtu_spec:?}" \
  '{cssOrderReq:{commodityCode:"sfm_training_public_cn",orderType:"BUY",chargeType:"POSTPAY",pricingCycle:"Hour",duration:1,
    components:[[{code:"training_units_type",name:"训练单元类型",value:$s},{code:"training_units_num",name:"训练单元数量",value:"1"},
                 {code:"service_site",name:"服务地域",value:"asia-pacific-china"}]]}}')"
```

## 查两组参数并确定覆盖值

仅运行本次方式。每种方式都查 `hyper`（学习率、轮数、采样、长度等训练设置）和 `resource`（所选规格的布局约束），两次使用同一模型、规格和空间。

**RL** 使用管理面 `model/listHyperParameter`。请求对象为 `input`，模型字段名为 `inputModel`，训练方式显式为 `reinforcement`。普通 `bl finetune params --training-type reinforcement` 会在本地拒绝该值。

```bash
(
for group in hyper resource; do
  mtu_read model/listHyperParameter "$(jq -cn --arg m "${base_model:?}" --arg s "${mtu_spec:?}" --arg g "$group" \
    '{input:{inputModel:$m,trainingType:"reinforcement",mtuSpecCode:$s,paramType:$g}}')" || exit $?
done
)
```

**纯模型 OPD 高效训练**用[LoRA 蒸馏预检](../methods/opd-preflight.md#lora-蒸馏)读取 `pg_opd_lora` 的两组约束。下方 CLI 示例仅供**全参 OPD** 使用。模型传学生，CLI 会发送 `training_type=pg_opd`。教师在创建时另传，参数查询不能验证师生兼容性。

```bash
(
for group in hyper resource; do
  bl finetune opd params --config "${profile:?}" --workspace-id "${workspace_id:?}" \
    --base-model "${student_model:?}" --mtu-spec-code "${mtu_spec:?}" --param-type "$group" --output json || exit $?
done
)
```

1. RL 从业务对象 `hyperParams[]`、OPD 从 `output.hyper_params[]` 按 `name` 取每项。核对类型、可编辑性、枚举、范围和步长；区分默认值与推荐值（如 `defaultValue`、`recommendValue` 或 `recommend_value`）。记录原配置、显式覆盖及其依据。任何一组调用失败，先修正原错误，避免把缺失的一组当成已验证。
2. 返回空数组表示本次查询没有给出该组约束。保留原组合，按官方方式页核对该精确模型的布局与已公布的超参。只有示例或仍无法验证的必需覆盖项，交付预演并标明缺项，暂停付费提交。RL 重点核对批大小、每题采样数、学习率、轮数、输入及生成长度；加长输出或增加采样时重新估时。OPD 另查教师最大长度、师生布局和保存快照所需参数。[RL 参数和约束](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring) · [OPD 参数和约束](https://help.aliyun.com/zh/model-studio/opd-training-config)
3. 复跑 RL 旧任务时按[原任务回显](../methods/rl-replay.md)核对参数类型。新选的标量覆盖确认类型后，再将已选覆盖逐个传入 `--hp "参数名=值"`。例如本轮选定两轮训练和学习率，分别传 `--hp "n_epochs=$n_epochs" --hp "learning_rate=$learning_rate"`。需指定 RL 布局时，训练节点数 × 每节点训练卡数，加上采样节点数 × 每节点采样卡数，须等于 `--mtu-count`。布局的四个参数名为 `nnodes_training`、`n_gpus_training`、`nnodes_rollout`、`n_gpus_rollout`。显式选中的每项都应出现在预演中。纯模型 OPD 可用 `--hyper-parameters-file` 读取本地 JSON 对象，同名 `--hp` 优先；`--resource-config-file` 是独立的资源对象。[训练单元容量](https://help.aliyun.com/zh/model-studio/rl-training-overview/)

## 预演、提交与回读

| 本轮方式 | 完整调用与输入 | 核对预演的交付条件 |
| --- | --- | --- |
| RL，可用预付或后付 | 使用[RL 完整预演命令](../methods/rl.md#预演与提交-rl-训练)。沿用原空间认证的 profile，传原训练和验证 Files ID、函数目录与入口、已核实类型的参数、计费方式、规格和数量。预付还要传 `--instance-id "$instance_id"`。 | `spec.training.hyper_parameters` 与原覆盖逐项核对，`spec.training.resources` 核对类型、数量、规格和预付实例 ID。漏传实例 ID 时 CLI 预演仍可成功，停在预演直到能核实原订单。 |
| 纯模型 OPD，后付 | 使用[OPD 完整预演命令](../methods/opd.md#预演与提交纯模型蒸馏)。传学生、教师、原空间、数据集、验证集、超参与后付资源。带自定义 Reward 或 Rollout 的需求见该页的组件分支。 | `body.hyper_parameters` 和 `body.resource_config` 均须与确认单一致，同时核对 `model`、`teacher_model`、文件角色及教师长度约束。 |

下面两份预演使用**本轮已选且已核实**的覆盖值。共同变量 `train_file_id`、`validation_file_id` 分别来自两份已验证的文件回执。`n_epochs`、`batch_size`、`learning_rate`、`n_rollouts` 取本轮方案。`mtu_count` 是本轮使用的 MTU 数量。尚未选择的可选覆盖项从命令中省略，保留服务端默认；若使用配置文件，逐项比对文件与预演。以下均停在预演。

RL 示例显式设置训练和采样布局。四个布局变量来自目标模型与规格；`code_dir` 是已核实的函数目录，`requirements.txt` 在该目录内，`rollout_class` 是类路径，`reward_spec` 格式为 `名称=类路径`。profile 的训练身份须已核实属于原空间。

```bash
(
  case "${charge_type:?}" in
    mtu_postpaid) billing_args=(--charge-type mtu_postpaid) ;;
    mtu_prepaid) billing_args=(--charge-type mtu_prepaid --instance-id "${instance_id:?缺少已核实的预付实例 ID}") ;;
    *) exit 2 ;;
  esac
  bl finetune rl run --config "${profile:?}" --model "${base_model:?}" \
    --train-file-id "${train_file_id:?}" --validation-file-id "${validation_file_id:?}" \
    --code-dir "${code_dir:?}" --requirements requirements.txt --rollout "${rollout_class:?}" --reward "${reward_spec:?}" \
    --hp "n_epochs=${n_epochs:?}" --hp "batch_size=${batch_size:?}" --hp "learning_rate=${learning_rate:?}" --hp "n_rollouts=${n_rollouts:?}" \
    --hp "nnodes_training=${nnodes_training:?}" --hp "n_gpus_training=${n_gpus_training:?}" \
    --hp "nnodes_rollout=${nnodes_rollout:?}" --hp "n_gpus_rollout=${n_gpus_rollout:?}" \
    "${billing_args[@]}" --mtu-spec "${mtu_spec:?}" --mtu-count "${mtu_count:?}" --dry-run --output json
)
```

全参 OPD 示例使用已有文件、平台登记的 `student_model` 和 `teacher_model`，并显式配置单副本独立教师。分别按学生训练、学生采样和教师的节点数与每节点 GPU 数核算容量。例如三个部分各占 8 卡，共 24 MTU。教师张量并行数 `opd_teacher_infer_tp` 应与教师每节点卡数相等。沿用对应师生组合的取值，其他布局重新核算。已确定教师长度或保存间隔时，也将已核实的覆盖带入同一次预演。[OPD 师生设置和快照](../methods/opd.md#按师生差距选参)

```bash
bl finetune opd run --config "${profile:?}" --workspace-id "${workspace_id:?}" \
  --base-model "${student_model:?}" --teacher-model "${teacher_model:?}" \
  --datasets "${train_file_id:?}" --validations "${validation_file_id:?}" \
  --hp "n_epochs=${n_epochs:?}" --hp "batch_size=${batch_size:?}" --hp "learning_rate=${learning_rate:?}" --hp "n_rollouts=${n_rollouts:?}" \
  --hp "nnodes_training=${nnodes_training:?}" --hp "n_gpus_training=${n_gpus_training:?}" \
  --hp "nnodes_rollout=${nnodes_rollout:?}" --hp "n_gpus_rollout=${n_gpus_rollout:?}" \
  --hp opd_teacher_num_replicas=1 --hp "opd_teacher_nnodes=${teacher_nodes:?}" \
  --hp "opd_teacher_n_gpus_per_node=${teacher_gpus_per_node:?}" --hp "opd_teacher_infer_tp=${teacher_gpus_per_node:?}" \
  --charge-type mtu_postpaid --mtu-spec "${mtu_spec:?}" --mtu-count "${mtu_count:?}" --dry-run --output json
```

读取预演时注意学习率的回显类型。同一个数值 `1e-6` 在 RL 的 `spec.training.hyper_parameters.learning_rate` 为 JSON 数值，在全参 OPD CLI 的 `body.hyper_parameters.learning_rate` 为字符串 `"0.000001"`。LoRA 脚本的 `--hp learning_rate=1e-6` 则会在 `body_preview.hyper_parameters` 中保留为 JSON 数值。按本次方式核对数值和字段类型，保留原请求。

复核预算上界和用户对本轮数据、配置、计费及任务数的授权后，RL 在相同命令中将 `--dry-run` 换成 `--yes`，仅提交一次；纯模型 OPD 用[七阶段预检和已批准报告](../methods/opd-preflight.md)提交。取得作业 ID 后用原 profile 回读，比较平台返回的模型、计费和实收参数；缺字段标明“未回显”。网络中断或已受理但响应未知，先[对账原提交](../jobs.md#创建请求超时后核对原任务)。

| 状态与意图 | 实际命令或下一步 |
| --- | --- |
| 原 RL 任务或日志 | `bl finetune rl get --config "$profile" --job-id "$job_id" --output json`；日志用 `bl finetune rl logs --config "$profile" --job-id "$job_id" --offset 0 --lines 100 --output json`。所需 SDK 运行时缺失时，先用 `bl finetune rl watch --config "$profile" --job-id "$job_id" --output json` 取一次状态。 |
| 原 OPD 任务或日志 | `bl finetune opd get --config "$profile" --workspace-id "$workspace_id" --job-id "$job_id" --output json`；日志用 `bl finetune opd logs --config "$profile" --workspace-id "$workspace_id" --job-id "$job_id" --page 1 --page-size 100 --output json`。 |
| 运行中、失败或结束 | 运行中在原任务查增量日志和对应方式的指标。失败时保留第一处业务错误、作业 ID 和可恢复快照；需重跑时重核预算与授权。成功后从原任务[取已发布模型或选快照导出](../export.md)，再按同一留出集评测。任务终态和账单结算分别回读。[任务管理 API](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api) |

需要按 MTU 计费类型筛查任务时，用 `mtu/list` 的 `chargeType` 和分页按原空间查询；已知目标任务则附 `jobIds` 并在结果中精确匹配。业务结果读 `items`、`total_pages`。只需单任务事件时执行第二条，空数组只说明暂无可见事件。

```bash
mtu_read mtu/list "$(jq -cn --arg c "${charge_type:?}" --arg id "${job_id:?}" --argjson p "${page_no:?}" \
  '{input:{chargeType:$c,jobIds:[$id],pageNo:$p,pageSize:20}}')"
```

```bash
mtu_read fine-tunes/event "$(jq -cn --arg id "${job_id:?}" '{input:{jobId:$id}}')"
```

## 核对计量和账单

```bash
mtu_read job/getTrainingBillingUsage "$(jq -cn --arg id "${job_id:?}" '{input:{jobId:$id}}')"
```

核对原 `jobId`、`chargeType`、`usageStatus`、`billable`、`isFinal`。后付看 `resourceUsage.durationSeconds`（计量秒数）和 `resourceUsage.resourceSeconds`（MTU·秒）。仅在 `FINAL` 且 `isFinal=true` 时报告最终用量。MTU·秒除以 3600 得 MTU·小时，按每 MTU·小时单价估价。运行中或字段缺失时保留未知量；预付 `NOT_APPLICABLE` 回原订单核费。

```bash
mtu_scoped_read --job-id "${job_id:?}"
```

原生 `bl finetune mtu usage records` 的行位于 `items`；兼容路径 `mtu/usage-query` 使用 `records`。工具从第一页读完原始总数，核对页码、页长、跨页重复和每行归属。原生结果含其他空间或无法确认原任务时，按原空间从第一页重查。交付对象中的 `queriedTotal` 为该次查询的行数，`records`、`total` 仅计精确匹配 `jobId`、`workspaceId`、`chargeType` 的行。总数是零不代表实付为零。取匹配行的 `billingInstanceId` 并去重；`amountType=mtu` 时 `amount` 是秒。当前 `bl` 没有现金账单命令。有独立费用只读权限时，用费用 OpenAPI `DescribeInstanceBill`，传 `BillingCycle`（YYYY-MM）和 `InstanceID`（匹配记录中的账单实例），有 `NextToken` 则原条件续页。跨账期分别查。按同一币种分别记录应付 `PretaxAmount`、现金支付 `CashAmount` 和含信用额度退款抵扣的 `PaymentAmount`。用量行缺 `billingInstanceId` 时保留该行并标记账单关联待核。某字段缺失时该项留空，保留金额为 0 的字段。日、月汇总覆盖的同一笔费用只登记一次。仅有 `bl` 时交付计量、账单实例及待核金额，或读取用户已有账单。在授权不足、账单未出或查询返回空行时保留实付未知。[实例账单完整参数及返回字段](https://help.aliyun.com/zh/user-center/developer-reference/api-bssopenapi-2017-12-14-describeinstancebill)
