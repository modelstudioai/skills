# 估算文本模型部署费用

先沿用原训练产物的 `model_name`、基模版本、地域和业务空间。本页只核算所选部署方案的支出。用户指定方案时按原方案核算；只说用途时，按下表筛出在目标模型上可用、且符合负载的方案。先用已有流量或评测计划估用量，只在缺项会改变结论时追问。仅询价时交付金额、假设和缺项，到此为止。

| 用户要解决的问题 | 先核对 | 据此给出的结果 |
| --- | --- | --- |
| “先跑几百条看看效果” | SFT LoRA 产物是否支持 `lora`，所在地域、试调用次数、每次输入和输出 Token | 按实际调用量估费用，可给上下限 |
| “这段时间独占运行” | 产物是否支持 `mu`，对应模板、副本数、运行与空闲保留时长 | 给出每小时费用及整个窗口的费用 |
| “峰值要扛住这些请求，打算包月” | 产物是否支持 `dtu`，档位、双向峰值、等倍容量、配额、月数与续费 | 给出容量和订单参考价，标明当前 CLI 能完成的步骤 |

## 部署前询价

国际站先[核对站点与地域](../setup/site-routing.md)。服务部署范围和账号站点分别取证。核实[共享部署计价](https://www.alibabacloud.com/help/en/model-studio/model-deployment-token)和报价原始币种，缺价或仅有默认 CNY 不代表免费或本单使用人民币。

先在[原空间的模型目录](overview.md#查精确产物和模板)确认发布产物、方案和模板。需要新报价时，用 `bl deploy price --help` 核对本机支持的方案和参数，再用该命令查控制台价格。沿用[已认证的控制台 profile](../setup/authentication.md)、站点、地域和工作空间。计价目录未找到原产物时，先核对该空间中两个目录的模型 ID 对应关系。同名模型、另一个地域或另一个模板的金额只适用于其原对象。

以下 Bash 数组供同一终端复用，`model_name` 是已经核实的目标模型 ID。

```bash
quote=(bl deploy price --config "$profile" --console-site "$console_site"
       --console-region "$console_region" --workspace-id "$workspace_id"
       --model "$model_name" --output json)
```

按已选方案执行一行。给同一命令加 `--dry-run` 只看查询计划，去掉才取得在线报价。[部署询价命令](https://github.com/modelstudioai/cli/blob/main/skills/bailian-finetune/reference/deploy.md#bl-deploy-price)

| 方案 | 命令 | 怎么读报价 |
| --- | --- | --- |
| 共享 LoRA | `"${quote[@]}" --plan lora --billing post` | `amounts` 的 `input` 和 `output` 分别给每侧价格、单位。缺侧或只有 `docUrl` 时，该侧待核。 |
| CU | `"${quote[@]}" --plan cu --billing post --capacity "$instances"` | 目录单价乘 `unit.quantity`（实例数 × 容量步长），再按所报时间单位换算。 |
| PTU v1 | `"${quote[@]}" --plan ptu --billing post --capacity "$capacity"` | 按目录容量单价与数量计算。准备使用创建命令的 `--plan ptu` 时，应查下一行的 v2 预留订单。 |
| PTU v2 预付示例 | `"${quote[@]}" --plan ptu-v2 --billing pre --input-tpm "$input_ktpm" --output-tpm "$output_ktpm" --service-tier ptu_fast --pricing-cycle day --duration "$days"` | 两侧输入均为 kTPM。预付按所选天数报整单价；8 小时闲时档须核对模型、`ptu_default`、`--pricing-cycle hour` 及 `--duration 8`。后付改 `post` 并移除预付周期参数。 |
| MU 后付示例 | `"${quote[@]}" --plan mu --billing post --spec "$mu_spec" --units "$total_units"` | 用模板的计费规格 `model_unit_spec` 和**总单元数**询价。回执是这组单元的小时价，按保留时长计算。预付改 `pre` 并加 `--duration-months` 和购买月数。 |
| TPM-MU 文本预付示例 | `"${quote[@]}" --plan tpm-mu --billing pre --input-tpm "$input_ktpm" --output-tpm "$output_ktpm" --duration-months "$months"` | 两侧传 kTPM（1 kTPM = 1000 TPM），成交参考额覆盖所报月数。视频并发型模板改用 `--video --concurrency` 及并发数替代双向 TPM。 |

核对 `model`、`plan`、`billing`、`params`、`currency` 和查询时间。`amounts` 中的 `kind=unit` 行含 `price`、`priceUnit`、`quantity`；`kind=trade` 是已计入数量的报价，按 `billingCycle` 区分后付小时费率与预付订单额。预付金额已含所选周期，不再乘月数或天数。检查 `warnings` 和必要的 `quotaPrices` 明细。有报价但库存、配额或订购校验存在警告时，只报告参考价与阻塞。归一化金额为零且缺少原始价格依据时，保留为待核；已有明确零价凭据时按其有效范围报告。实际扣款取订单或账单。[部署计费规则](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

用户只要求核算已有回执时，直接按其币种、模型、规格、时段和完整性计算。本机未提供询价命令时，使用同空间控制台的对应询价或原始报价回执。只有公开价表时，注明适用条件和估算范围。

## LoRA 共享部署按调用量估价

官方按量价目明确覆盖部分基模的 SFT 高效微调产物。若其他训练方式的精确产物目录明确返回 `lora`，按[产物支持与价格范围](lora.md#核对支持范围和调用费)分别判断。核对原训练方式、产物可用方案和地域价目。吞吐与并发由平台提供，预演中的 `capacity: 1` 是 CLI 填入的占位值，不能据此计算小时费用或承诺吞吐。空闲没有调用费，连续一个月未使用可能自动释放；复用前查询原服务。[Token 按量部署](https://help.aliyun.com/zh/model-studio/model-deployment-token)

分别合计输入和输出，包括约定的试跑、评测和每条样本的重复调用。按模型适用的上下文长度档、思考模式等分别计算；单价若为元/百万 Token，每档费用为 `(输入 Token × 输入单价 + 输出 Token × 输出单价) ÷ 1,000,000`。输出长度未知时，可用观测区间或约定的每次输出上限估算并标明假设。例：假设 1,000 次请求，每次输入 800、输出 200 Token，两侧单价分别为 2、8 元/百万 Token，则预计 3.20 元；这些数字仅演示单位换算。[模型部署计费](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

## MU 按规格和运行时间估价

先在所选 MU 模板核对后付费、规格、每个实例占用的单元数 `capacity_unit_per_instance`。统一实例的 `--capacity = 每实例单元数 × 副本数`。若拿到的是单个 MU 每小时的价格，乘总单元数；若价目已报整组规格（如“MU1 × 2”）的小时价，乘副本数即可。每个容量恒定的时段分别乘运行小时数再相加。没有对应的压测数据时，已知规格的费用可以估，能否满足目标吞吐仍待验证。[独占算力部署规格与价格](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)

后付费从部署进入运行中开始，包含空闲保留时间，按分钟计量。约定截至何时保留、由谁停用并回查，只有停用生效后才能截止该运行段的估算。例：假设一个双单元实例整组价为 40 元/小时，运行 30 分钟后又空闲保留 60 分钟，合计 60 元，两份相同副本为 120 元。若保留期限未定，先报小时费率和给定窗口的金额，不承诺总价。平台另有预付包月；目标 CLI 的文本 MU 创建仅支持 `POST_PAY`，用户指定包月或需分别配置 Prefill/Decode 容量时，保留这份需求并标记执行缺口。[MU 计费规则](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing) · [CLI 创建参数](https://help.aliyun.com/zh/model-studio/cli/deploy)

**已有 MU 启用自动伸缩时**，按生效策略和各时段的最小、最大副本分别估下限和上限。例：每副本整组 10 元/小时，4 小时内允许 1–4 副本，则资源费范围为 40–160 元。预算 80 元时，当前 1 个副本不能证明整段在预算内。PD 分离时按 Prefill 与 Decode 各自的每副本单元数、规格单价和副本上下限逐项计算，避免只算其中一侧。策略或生效时段未知时，标出哪些区间还算不出上限。[扩缩、定时策略与规格](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)

## DTU 按双向吞吐和包月周期估价

文本 DTU 首购仅支持预付。用户要求后付或只付实际运行小时，先交付[付费方式的适用条件](dtu.md)，保留原吞吐目标；若用户另要比较 MU 后付，再按 MU 的资源和费率单独估算。

1. 取得同一地域、模型版本、性能档位和模板的输入、输出基准 TPM。记录工作日/活动的峰值流量及延迟目标。已有峰值 RPM 时，两侧各用同一峰值窗口的每分钟请求数乘每个请求的输入或输出 Token；只有并发数时，还需代表性请求的长度及持续时间。按峰值并发 × 每请求 Token ÷ 对应实测耗时（分钟）分别推算两侧 TPM，并注明假设。TTFT、TPOT 和缓存命中率应在相同长度与并发下验证。单位统一为 Token/分钟，1 kTPM = 1,000 TPM。
2. 输入和输出的购买步长须采用**相同整数倍**。先用峰值分别除以对应步长，向上取整，取两者较大值并至少取 1，再提高到两侧均满足最低起购量。分别检查购入的 TPM 不超过当期各自上限，任一侧 `max=0` 表示没有可购额度。合成例子：两侧步长为 10,000 和 1,000 TPM，峰值 21,000 和 1,300 TPM，至少需 3 份，即 30,000 输入和 3,000 输出 TPM。
3. 核对预付月数（1–12）、续费开关及开启后的续费周期和月数。同地域微调产物可参考对应基模的月价。即使基模版本及性能档同名，也可能有多行不同的吞吐规格和价格。还应匹配该 SKU/模板的双向基准 TPM 和标准工况；仍匹配多行时只给出候选价格及缺少的区分条件。价表起售价和扩容价各自覆盖表内一组基准输入与输出 TPM。先把**购入的双向 TPM** 换算成价表的基准组合数，核对首档和新增组合的计价约定。空间的 `init` 是起购容量，`step` 是购买步长，均不能单独当作报价包含的容量。例如，已确认上例一步等于一个价表组合，首组 100 元/月、每多一组 80 元/月，购 3 组、首购 2 个月，参考价为 `(100 + 2 × 80) × 2 = 520` 元。若只知道起售价、缺少所报档位和容量的对应关系，先给 TPM 和月数，订单金额待核。
4. 购入的是整个周期的容量，低谷、停发请求或停止服务都不能据以折算已付金额。中途扩缩容、退订和续费分别核对订单差价、退款规则和下一周期金额。
5. 目标 CLI 的文本创建未提供 `plan=dtu`，交付可执行配置时将创建方案留空。只核现有报价、且报价属于其他模型或地域时，本次 DTU 金额与是否在预算内均待核。该创建命令也未提供按 DTU 取得完整 SKU、模板和实时配额的专用参数。保留所需的 `sku_code`、`template_code`、输入与输出容量、周期和报价来源。未开通时注明目标空间待开通；额度为 0 或低于所需容量时列出哪一侧还差多少 TPM，对照专篇的开通与额度申请说明。缺少空间回执时仍可给基于公开规格的容量和参考价，并标注“配额/订单金额待核”。停在方案交付，保留 DTU 的独占和付费要求；PTU 的标志或价格不能用于该订单。[DTU 容量与定价](https://help.aliyun.com/zh/model-studio/dtu-model-deployment) · [DTU 配额与订单参数](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)

## 比较预算并交回部署

交付原空间、源模型、方案、可执行参数、价格依据和币种、用量或窗口、预计金额范围、保留或续费约定。已有预付订单复用时分开写已付金额和此次新增支出。试用或评测若已包含在 MU/DTU 的容量和时段内，同一推理不再叠加 Token 费；LoRA 的试用调用按用量计入。延长资源保留、裁判模型或另一个对照模型产生的费用另列。[评测费用范围](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)

部署页面的预估金额、当前可购额度、实际订单分别取证。通用 QPM/TPM 限流、免费额度和训练 Token 估价不能代替专属部署报价。用户给定的预算用于约束 Agent 提交，运行中还须按具体商品监控用量和[停费结果](lifecycle.md)；账号预算告警不能当作 MU 或 DTU 自动释放回执。

仅在同币种、同范围的估算上限落在用户预算内时，报告“按当前估算在预算内”。上限超出或未知时写出差额或缺项，保持原方案待确认。用户授权的动作、对象、参数和费用范围均吻合后，再按[提交前交付](overview.md#提交前交付)接续原方案。
