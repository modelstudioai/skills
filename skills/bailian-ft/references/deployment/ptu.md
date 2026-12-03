# 基模 PTU 吞吐预留

用户明确要跳过训练，为某个基模预留吞吐时，从该地域、空间的模型目录开始。已有 ModelCode 或容量订单时，先查原服务和已生效容量。只问价格、支持范围或要求草稿时停在报价或预演。PTU 和 DTU 是不同的产品；指定 DTU 的任务沿用 [DTU 首购](dtu.md)。

## 核实基模与预算

1. 在原空间用 `bl deploy models --config "$profile" --source base --page "$page" --page-size 100 --output json` 从第一页起核对目录。精确匹配 `model_name` 和该行 `supported_plans` 或 `plans[].plan` 中的 `ptu`。需要时[继续翻页](overview.md#查精确产物和模板)。目录没有证实该精确版本支持 PTU 时，交付缺少的能力或准入证据；不默认把基模当作共享 LoRA。
2. 按[查找可复用服务](overview.md#查找可复用服务)匹配原空间、源模型、服务档位和已生效的输入/输出容量。若已有订单在途，先核对原操作。以每分钟输入和输出 Token 峰值为两项独立需求，按目标规格和步长换算成 `input_ktpm`、`output_ktpm`，分别保留来源。1 kTPM 为 1,000 Token/分钟；已经换算过的值直接传给创建命令。独立的思考输出容量仅在原模型支持且本次有要求时增加 `--thinking-output-tpm`。
3. 按[PTU v2 部署前询价](costs.md#部署前询价)用相同模型、两侧 kTPM、服务档位和保留时长取原空间报价。记录币种、时间单位、预算上界。后付预留即使无业务调用也可能产生资源费用；预付另核周期、时长与续费意愿。

## 创建预演

`base_model` 使用上一步的精确基模名。先用 `bl deploy text create --help` 核对本机提供 PTU、双向 kTPM 及本次所需的计费字段。所选周期在本机无法表达时，交付缺项及报价，暂停创建。两条命令按已选计费方式执行其一。后付使用 `post_paid`、`ptu_fast`：

```bash
bl deploy text create --config "${profile:?}" --model-name "${base_model:?}" \
  --plan ptu --charge-type post_paid --service-tier ptu_fast \
  --input-tpm "${input_ktpm:?}" --output-tpm "${output_ktpm:?}" --dry-run --output json
```

下面是按天预付且本次已决定不续费的草稿。`service_tier` 取已核实的 `ptu_fast` 或 `ptu_default`，`days` 为已约定的正整数天数。用户已选择续费时显式传 `--auto-renewal true --auto-renewal-duration <续费天数>`，核准续费周期与未来费用。用户尚未决定续费时保留待确认项。

```bash
bl deploy text create --config "${profile:?}" --model-name "${base_model:?}" \
  --plan ptu --charge-type pre_paid --service-tier "${service_tier:?}" \
  --input-tpm "${input_ktpm:?}" --output-tpm "${output_ktpm:?}" \
  --pricing-cycle Day --duration "${days:?}" --auto-renewal false --dry-run --output json
```

若本机帮助仅提供 `--duration <days>`，且本次明确按天预付，从预演命令中移除 `--pricing-cycle Day`，按帮助核准天数。预演保留 `duration` 与 `auto_renewal`，单列周期字段未回显。此入口无法购买 8 小时闲时包。

8 小时闲时订单仅适用于已支持该产品的基模，组合为 `pre_paid`、`--service-tier ptu_default --pricing-cycle Hour --duration 8 --auto-renewal false`。服务时段须完整落在北京时间 22:00 到次日 08:00，实际下单窗口为 22:00 到 24:00，按本站时间与服务端结果核实。后付不得携带预付时长、续费或 `ptu_default`。[部署 CLI 的计费限制](https://help.aliyun.com/zh/model-studio/cli/deploy)

核对 `action=deploy.create`，以及 `body.model_name`、`plan=ptu`、`charge_type`、`service_tier`，逐侧比对 `body.ptu_capacity.input_tpm` 和 `output_tpm` 与确认单中的 **kTPM 数值**。预付再核 `body.pre_paid_info.pricing_cycle`、`duration`、`auto_renewal` 及启用续费时的续费参数。后付预演中不应出现 `pre_paid_info`。预演只组装请求，实际可购模型、窗口、配额和价格仍以原空间、原订单的回执为准。

## 提交与容量生效

用户已确认该模型、双向容量、付款方式、续费设置及本次费用时，复用核准的命令，将 `--dry-run` 换为 `--yes`，只提交一次。保存 `output.deployed_model` 和原回执的操作 ID（如 `output.operation_id`），用原空间查询同一个操作：

```bash
bl deploy operation get --config "$profile" --deployed-model "$deployed_model" --operation-id "$operation_id" --output json
bl deploy capacity list --config "$profile" --deployed-model "$deployed_model" --page 1 --output json
```

按需分页，核对容量包是否已生效、两侧有效容量和服务状态。只收到购买受理或容量仍在生效时，继续查原操作。原服务就绪、容量已生效，且授权包含试调时，用这个 `deployed_model` 调用一次。首次创建 ModelCode 不提供幂等保证；提交超时先[按原请求核对服务](overview.md#创建后核对原服务)，保留原请求号、空间、基模和时间窗；受理不明时停止新增订单。[创建与查询操作](https://help.aliyun.com/zh/model-studio/cli/deploy)
