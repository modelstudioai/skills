# DTU 独占吞吐部署

**文本 DTU 只支持预付包月。** 用户要求按小时后付或本次不能预付时，说明 DTU 与付款约定冲突，保留原模型、吞吐目标和现有报价，停在方案比较。只有用户同意改变付款约定或另选部署方式时，才按新约定重新核对支持范围和预算。[DTU 计费规则](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)

DTU 使用专用目录，按输入、输出 TPM 配对购买独占吞吐。PTU 属于另一种吞吐预留产品。当前 `bl deploy models` 没有专用目录的 `plan=dtu` 筛选，`bl deploy text create` 也不接受 `--plan dtu`。若能在同一空间和地域将原模型、预付 SKU、模板和双向容量唯一对应到控制台的 `tpm_mu` 档，可按[部署前询价](costs.md#部署前询价)用 `--plan tpm-mu --billing pre` 查价。多个模板无法区分时，核对控制台实际选中模板的订单报价。仅有相似方案名时保留金额待核。通用 `bl console call` 可发送管理面请求，当前 Skill 对 DTU 首购交付到方案和缺项。[平台 API 与专用目录](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)

## 核对预付条件

核对同一首购方案的多份草稿时，保留每份草稿的原编号，逐份独立检查。若用户只给了付款片段，就核对下表的付款条件。向用户解释时，按原编号说明出错字段、原因和修法，合规的草稿也逐份标明通过。已有拒绝回执时保留原回执所指的字段。

先核对 `charge_type`，再检查整个 `pre_paid_info` 对象。若对象缺失，报 `pre_paid_info`。对象已给出时，定位其中具体的子字段。例如购买时长为 0，出错的是 `pre_paid_info.duration`，应改为已约定的正整数月。这些字段用于交接部署 API 方案，不能直接拼到 `bl deploy text create` 上。

用户约定每份草稿只返回一个错误字段或 `null` 时，先建好用户指定的外层键，再把每个原草稿编号作为该映射的键。字段路径从**单份付款草稿**的第一层算起。例如续费约定有误，值填 `"pre_paid_info.auto_renewal"`。合规项填 JSON `null`。返回前核对映射的键与输入原编号完全一致，每个有错的值都只含一个字段路径。用户要求直接解析整条答复时，按约定只交付该对象。若用户要列出全部错误及原因，则按其约定的结构逐项返回。

| 订单字段 | Agent 检查什么 |
| --- | --- |
| `plan`、`charge_type` | 文本独占吞吐使用 `dtu` 和小写 `pre_paid`。创建时漏传付费方式、传 `post_paid` 或误填 `PRE_PAY`，都会在订购前被拒。收到指向 `charge_type` 的 `InvalidParameter`，先核对用户是否已同意预付，再修正原方案。 |
| `pre_paid_info.pricing_cycle`、`pre_paid_info.duration` | 首购计费周期明确写 `Month`，购买时长是正整数月。首购费用按整个购买周期计算；已返回的详情缺少周期时，查同一预付订单。 |
| `pre_paid_info.auto_renewal` | 沿用用户的续费约定，用布尔值明确是否自动续费。开启时还需核对商品允许的 `auto_renewal_cycle` 和正整数 `auto_renewal_duration`。续费金额和首购金额分别交付。 |

同一业务空间、地域和产物的专用目录须同时给出预付 SKU、模板和双向容量。若原请求因缺少 `pre_paid_info` 或 `dtu_capacity` 被拒，补齐错误所指的对象再复核。用户只提供报价或目录回执时，可以计算预算，实际扣款仍待订单或账单核实。[创建字段](https://help.aliyun.com/zh/model-studio/create-deployment-api) · [预付周期和续费要求](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)

## 核对专用目录、容量和首购价

- 核对目标业务空间、地域、已开通 DTU 的状态及该空间的 DTU 专用目录回执。按确切模型选择同一模板项的 `sku_code` 和 `template_code`。普通目录、其他空间的配额和其他版本的 SKU 都不能补足此项。未开通或额度不足时交付缺项及[开通与额度申请说明](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)。
- 控制台表单可能以 kTPM 展示，专用容量字段以 tokens/min 表示；交接应注明单位并只换算一次。按约定负载核对输入与输出高峰（单位为 tokens/min），从两侧 `init/max/step` 得到同一整数倍数，分别核对起购和可用上限。任一侧 `max=0` 即该侧无可购额度。记录模板的工况、月数、续费约定与[首购预算](costs.md#dtu-按双向吞吐和包月周期估价)。
- 用户后来提供原订单或部署回执时，沿用其来源及 ModelCode，按[查询和试用](overview.md#检查就绪并试用)接续。首购的 `WAIT_PRE_PAID_BILLING_TO_DEPLOYING` 和变配的 `WAIT_PRE_PAID_BILLING_TO_SCALING` 均表示订单处理中，此时沿用原服务与订单继续查询。待同一 ModelCode 返回 `RUNNING` 且双向容量均与目标一致，再按授权试用。实付金额单独以该预付实例的订单或账单核实。业务空间端点无法读回时交付待核项和原回执。[部署 API 的工作空间要求](https://help.aliyun.com/zh/model-studio/create-deployment-api)

## 规格或订购校验失败

如果客户只接受后付且希望另找方案，沿用原需求[比较合适的部署方式](overview.md#首选部署受阻后怎么办)。需要平台核实该空间的 DTU 资源或原订单时，可[准备工单](support.md#准备工单)。

| 可观察到的结果 | Agent 的下一步 | 何时可以接续 |
| --- | --- | --- |
| `InvalidParameter` 指向双向容量或模板组合 | 回到同一 SKU 和模板，核对 kTPM 到 TPM 的换算、两侧最低/最高、步长和相同倍数。 | 给出修正后的输入与输出目标，重新比价并取得该组合的有效校验。 |
| `QuotaExceeded`，目标空间的可购买额度不足 | 分别计算输入、输出还差多少，记录原空间及模板的配额回执。 | 配额获批后按原负载重算。降低承诺的峰值须先取得用户同意。 |
| `InsufficientResource`，目标规格资源不足 | 记录地域、规格、请求时间和原始错误。当前额度即使充足，也仍可能没有库存。 | 等原规格重新有货，或在用户接受其他规格或地域后重新核对模型、费用和时延。 |
| 访问被拒、变更冲突或原订单仍在处理 | 访问被拒先检查原空间身份与操作权限；冲突时查同一服务或订单最近的操作。 | 对象、权限和原操作已核实后再接续。一次失败无法证明资源不存在。 |

当前部署区域、商品库存和订单价格都要与原空间匹配。部分模型在多个地域有价目，管理 API 与实际所选方案的地域范围需单独核实。[部署错误与修正条件](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)

已有订单涉及续费、退订，或服务正在换模和变配时，按[原服务和订单的回执](lifecycle.md)核对实际生效的模型、容量和费用。
