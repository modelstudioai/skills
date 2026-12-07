# 核对已有文本部署的状态、费用与处置

沿用原空间、发布产物、ModelCode、方案和付费方式。用户只问“还有没有扣费”时先读现状和账单，直接交付结论与未知项。只有用户要求变更资源时才进入相应的写操作。

## 核对同一个服务

用模型面详情核对调用标识和源版本。需要管理面状态或用户给的是控制台服务 ID 时，再用 Console 身份查询原空间：

```bash
bl deploy get --config "$profile" --deployed-model "$deployed_model" --output json
```

```bash
bl deploy instances --config "$profile" --workspace-id "$workspace_id" \
  --page "$page" --page-size 20 --model-service-id "$model_service_id" --output json
```

`page` 从 1 开始。未知服务 ID 时可用已知展示名的 `--keyword "$display_name"` 替换 ID 筛选。Console 每次返回一页，`records` 是行，`items` 是总服务数，按 `pageCount` 翻页。该命令在发起业务查询前解析所选空间的管理身份。解析失败时先恢复[原空间认证](../setup/authentication.md)，保留模型面已核实的信息。Console 能列出服务，只证明有读取权限。

用服务行的 `modelServiceId`、源模型和目标空间与模型面的 `deployed_model`、`model_name` 对齐。服务 ID 在部分回执中与 ModelCode 同值。文本独占吞吐在管理回执中可能写作 `tpm_mu`，模型面详情写作 `dtu`，用同一服务、原空间、源模型和双向容量核对其对应关系。预付实例号 `pre_paid_instance_id` 用于核对订单。只有展示名、关联不唯一或两边所指版本不同时，分别报告已查到的结果，暂停变更。

## 已受理的操作怎样验收

| 用户在等什么 | 应回查的证据 | 如何接续 |
| --- | --- | --- |
| MU 资源是否已就绪 | 同一 ModelCode 的 `status` 和 `mu_capacity.unified` 的规格、`capacity`、`ready_capacity`。PD 分离模板分别查 `prefill`、`decode` 节点。旧回执可能在顶层返回统一容量。 | 按用户约定的各个角色核对目标及生效单位。仅总数相同、单侧就绪、角色缺失时，保留原服务继续查。 |
| DTU 扩缩容是否生效 | 原预付订单、目标双向 TPM、详情 `status` 和 `dtu_capacity.input_tpm/output_tpm`。 | 变配须从可变配状态发起，两侧按同一方向变更。待付款或处理中可能仍显示旧容量。等到 `RUNNING` 且两侧均与目标一致才报生效。RPM/TPM 限流字段与购买容量分别核对。 |
| 已有 DTU 是否已换到新 checkpoint | 同一 ModelCode、原与新 `model_name`、基模名称和版本，以及模板的换模支持。 | 平台支持的换模要求源、目标微调产物属于同基模版本。发布中可能同时服务两个版本；回滚后也可能显示 `RUNNING`。只在详情恢复 `RUNNING` 且 `model_name` 等于选中产物时交付，之后才按授权试用。`bl deploy update` 只有修改限流的参数。若用户要求换模，交付所缺的已验证 CLI 入口，不自动重买服务。 |

已有订单或变配的金额、到期日、续费状态分别从同一实例的订单核对。`pre_paid_info.pricing_cycle` 为空表示详情没有提供周期。[部署 API 的状态、容量与更新模型](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)

## 更换部署计费方式

用户要求把现有模型从按量改为独占或改用其他计费方式时，先核对原产物支持的新方案、两套服务并存的预算和验收窗口。选择新计费方式需另建服务。获得创建授权后按[部署总览](overview.md)准备并创建新资源，保留原 ModelCode；待新服务同一产物就绪、试用成功，按用户授权切换调用方并核对新 ModelCode 的实际请求。新服务未通过时继续使用原服务。切换完成后，有释放或退订授权时再处理原资源，分别记录新服务生效与原资源停费回执。[官方计费方式切换说明](https://docs.bailian.console.aliyun.com/zh/model-studio/model-deployment-introduction)

## 停止调用、停用服务与解除订阅

| 已核对的方案 | 用户的目标 | Agent 的动作与完成凭据 |
| --- | --- | --- |
| 共享 LoRA 按调用量 | 避免后续费用 | 找出仍会调用该 ModelCode 的试用、评测及业务流量；停止后续调用即可避免新增 Token 用量。用量及账单可能延后出现。共享服务不支持自助暂停或扩缩容。申请更高 RPM/TPM 须有审批结果。 |
| MU 后付费 | 暂停运行以结束本段资源费 | 核准目标和管理面身份、服务当前可暂停、用户已授权中断后，再对该服务执行暂停一次。只收到受理或 `STOPPING` 时继续查同一对象。记录实际停止时点，费用用对应计费项核对。恢复会重新占用资源，须有运行窗口、预算、可用额度和库存。若收到拒绝，保留原操作与服务 ID，按[MU 的权限、额度与库存](mu.md#创建失败后如何接续)核对；修正后仍查或恢复同一服务。 |
| MU 预付费或 DTU 预付费 | 本期结束、取消续费或立即退订 | 区分三个目标：停止推理、避免下一期扣款、提前结束当前订单。分别核对服务状态、续费设置和该实例的退订/退款回执。通用部署删除无法替 DTU 退订；保留原订单与服务。退订可能不可逆，提前结束的退款取决于订单和已用时长。尚无经本 Skill 验收的相应变更入口时，交付选中的订阅和待核金额。 |

对**已核实支持暂停的后付费 MU**，`bl deploy pause` 和 `resume` 使用 Console 管理面。按原站点、地域和空间[取得唯一有效的管理面身份](../setup/authentication.md#取得原空间的管理面身份)，用它作为 `switch_agent`，并沿用已核实的 `model_service_id`。可先核对目标：

```bash
bl deploy pause --config "$profile" --console-site "$console_site" --console-region "$console_region" \
  --workspace-id "$workspace_id" --console-switch-agent "$switch_agent" \
  --deployed-model "$model_service_id" --dry-run --output json
```

预演只回显动作与 ID。实际执行前须已查明身份、服务、状态、付费类型和授权；移除 `--dry-run` 会发起暂停。CLI 的内部列表预检可能找不到行仍继续提交，因此预检不能代替上述匹配。查到 `STOPPED` 时记为停用完成。恢复时在同一管理身份下用 `bl deploy resume` 的相同目标参数先预演，授权覆盖新增运行成本后才执行；原 ModelCode 回到 `RUNNING`、所需容量就绪后才可试用。若用户明确要永久删除，另核对是否关联有效预付实例、删除条件及删除授权。常规 `bl deploy delete` 会先读详情；DTU 在本版默认预检不能安全识别，已识别的 MU、CU、LoRA 只允许 `STOPPED` 或 `FAILED`。[部署 CLI](https://help.aliyun.com/zh/model-studio/cli/deploy) · [停止计费](https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management) · [DTU 续费与退订](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)

**永久释放本次后付 MU。** 仅授权暂停时到 `STOPPED` 即结束。已获准永久释放时，对照创建回执核实原 ModelCode、后付方案和预付实例关联。`STOPPING` 期间只查原服务；确认 `STOPPED` 且无预付实例关联后，保留 CLI 默认预检，提交一次删除。

```bash
bl deploy delete --config "$profile" --deployed-model "$model_code" --yes --output json
```

收到 `DELETING` 或提交结果不明时，用 `bl deploy get --config "$profile" --deployed-model "$model_code" --output json` 回查。原空间同一服务返回 `404 NotFound` 才记为已释放。实扣金额需取得相应账期的账单，账单缺失时交付停止与释放回执，金额标为待核。[查询账单](https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management)

**释放本次创建的共享 LoRA 服务。** 用户已授权永久释放时，先确认评测结果已保存，用原空间 `bl deploy get` 核对 ModelCode、源模型、`plan=lora`、`charge_type=post_paid` 与创建回执。只需避免闲置费用时，停止调用即可。

若服务仍为 `RUNNING`，先看默认删除命令是否已发出请求。只有明确在本地预检被拦截时，才沿用这次释放授权继续。北京后付共享服务实测可在上述条件满足后用 `bl deploy delete --deployed-model "$model_code" --skip-precheck --yes --output json` 提交一次，由服务端校验。公开 API 参考列出的状态条件更窄，其他环境以实际响应判定。记录删除请求 ID；收到 `DELETING` 后继续查询同一 ModelCode，收到 `404 NotFound` 才记录已释放。响应不明先查询原服务，拒绝则保存平台错误与当前状态。该操作只移除推理服务，训练产物另有生命周期。[部署管理 API](https://help.aliyun.com/zh/model-studio/get-deployment-api) · [部署 API 状态说明](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
