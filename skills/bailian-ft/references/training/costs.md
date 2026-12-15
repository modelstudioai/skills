# 估算本次训练费用

## 按训练方式确定费用

从[本次训练超参](params.md)、原数据回执和同空间的计价资料取值。用户只问费用时，可直接解读已有同方案报价。按下表选取用量口径；按每千 Token 报价时，金额为总 Token 数除以 1000 再乘模型训练单价。

| 本次训练 | 如何估算、还需要哪些依据 |
| --- | --- |
| 文本 SFT、DPO、CPT | 用[文本估价命令](#估算本次文本训练费)查询本次更新方式、参数和完整训练数据对应的区间。 |
| 千问 VL 视觉理解 | 用下方原生命令传入本方案的视觉参数，核对是否已覆盖图像及文本的有效训练 Token。用量未核实时保留金额待核。若训练目标还包括后续按量部署，另查[视觉主干设置与部署条件](methods/sft.md#视觉理解与思考模式)，分别交付训练费与推理费。 |
| 文本 SFT-LoRA、DPO-LoRA | 在支持 LoRA 估价的 CLI 上，按原方式传 `sft-lora` 或 `dpo-lora`。旧版帮助只列全参方式时，取原组合的控制台预估或适用单价和可信用量。北京文本 SFT-LoRA 启用预置混训时，按每轮业务与混入 Token 合计算费。DPO-LoRA 按[完整偏好对](methods/dpo.md#按原方案核费并提交)核对两端与共同上下文的计费用量。缺少用量上界就保留单价和缺项。 |
| CosyVoice | 从预演取 `lm_max_epoch`、`fm_max_epoch`，从训练集取音频总秒数。预估 Token 数为两组轮数之和 × 25 × 总秒数。 |
| [Qwen-Audio-TTS](methods/media.md#千问语音合成) | 使用该模型的 `lm_epoch` 和 `fm_epoch=50`。预估训练 Token = 两组轮数之和 × 25 × 合格训练录音秒数，乘以该模型的每千 Token 价格并除以 1000。已有任务用 `output.usage` 核对实耗。 |
| 万相图像生成 | 先按当前模型的方案询价并核对 `epochs_factor`。若无法预估，从预演取 `max_steps`、`generation_type`、`max_token_length`，按后两项查每步 Token 上限，再乘步数。 |
| 千问图像生成 | 计费使用轮数 × 训练图片数 ×（最大像素数 ÷ 1024）× GPU 系数。像素数使用宽 × 高。GPU 系数随调度变化，示例值 8 只能作假设。`image create` 预演可能只给 `max_steps`，这时仍缺本次对应的轮数；仅凭步数和示例系数不能核准硬预算。 |
| 万相视频生成 | 从数据回执取每条视频的时长，逐条按秒四舍五入后封顶，再求和。万相 2.7/2.5 单条最多 10 秒，2.2 最多 5 秒。总计费秒数 × `max_pixels` ÷ 1024 × `n_epochs` 得到预估 Token。 |
| RL | 按训练单元（MTU）核算。预付费区分已有实例和新增购买，核对规格、可用单元数和有效期。新购按本站报价的单元数、周期和币种核算。后付费按每 MTU 小时单价 × 单元数 × 实际计费小时数，事前使用有依据的运行时长区间。 |
| OPD | 核对原蒸馏方案的 `charge_type`、`mtu_spec_code` 和 `mtu_capacity`。纯模型 OPD 的官方 CLI 路径使用后付费，容量包含学生与教师 GPU；用该规格的小时单价、容量和预计计费时长核算。使用额外函数或外部工具时，另查其计费依据并标注是否纳入总预算。 |

训练单价查本次地域、模型和规格的价格。媒体用量按对应模型计算。[模型训练计费](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

RL 后付费按实际训练时长结算，最小计费粒度为一分钟。排队、预处理和保存产物的时间排除在外；主动取消要计入已经运行的时长，平台原因造成训练失败按官方异常规则处理。预付费则核对原订单有效期和可用容量。纯模型 OPD 按其专用入口核对资源。 [训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing) · [OPD 训练配置](https://help.aliyun.com/zh/model-studio/opd-training-config) · [官方 CLI 专篇](https://help.aliyun.com/zh/model-studio/cli/finetune)

例如一份 CosyVoice 方案的训练音频共 600 秒，预演中 LM 为 60 轮、FM 为 100 轮，预估用量为 `(60 + 100) × 25 × 600 = 2,400,000` Token。如果本次核得单价为 0.2 元/千 Token，训练费约 480 元。单任务硬预算为 400 元时，报告预计超出 80 元；该版本的语音创建命令使用固定轮数，若用户考虑缩小数据范围，应先确定新的数据版本再估价。

交付每个任务的单价、用量、估算区间和缺项，任务数大于一时合计与硬预算比较。超出预算、跨越上限或缺少可信上界时，给出差额或所缺依据，保留原方案。用户接受新的配置时，用新配置重新预演和估价。只估价到此结束；用户要求开训前汇总时，再填写[提交前确认单](confirm.md#交付一份提交前确认单)。

## 估算本次文本训练费

国际站先[核对站点与地域](../setup/site-routing.md)。检查本机 `bl finetune price` 的实际回执。它可能使用 `estimated_fee_yuan` 等固定字段名或缺省单位。以原始币种、计量单位及[同站训练价格](https://www.alibabacloud.com/help/en/model-studio/model-training-and-deployment-billing)核对，证据矛盾时保留原数值，币种待核。

用户说“这批数据训练几轮，要多少钱”或“会超过预算吗”，沿用已确认的模型、训练方式、轮数和训练文件。已有同一方案的报价回执就先解读；用户要刷新或还缺报价时，再查原空间。只要求估价时，交付报价和缺项即结束。要判断一份待提交方案能否开训，先[查明拟提交的超参并对照估价假设](confirm.md#将预算与待提交配置逐项对齐)。

**先看计费方式。** 原生只读命令 `bl finetune price` 有两条路径。按 Token 时，用 `bl finetune price --help` 核对本机列出的 `sft`、`sft-lora`、`dpo`、`dpo-lora`、`cpt`，按原方案选择已支持的方式。后付 MTU 走[按规格和小时询价](mtu/commands.md#查规格预付实例和报价)，已有预付实例按原订单核算。新购、续费和容量调整可先[预演订单参数](mtu/prepaid.md)，金额和币种另取本站预付报价。文本估价只传训练数据，多个 ID 用逗号连接，验证集和独立评测集单列。只有本地或 OSS 路径时先找原上传或导入回执，保留原数据，单次询价无需上传。

**SFT、DPO 的训练引用数。** 已核实的全参入口一次最多接收 10 项；重复 ID 也占一个位置。数清本次 `--datasets` 的全部条目，超过该方式的上限或收到“训练集个数不能超过十个”时，报告实际条目数和该估价入口的上限。保留原训练方案，用覆盖**全部**训练数据和原超参的用量依据核算；只有前 10 个的报价时，整单预算待核。CPT 走独立的估价入口；训练提交的约束按对应创建命令另行核对。

**区分估价和开训使用的 ID。** CLI 帮助给出的估价输入是训练 Files ID。若原空间的 [Files 详情](../data/files.md#查询和复用文件)能查到文件，估价仍报“训练语料无效”或找不到数据，保留原请求标识。部分估价入口按控制台训练数据集的 `datasetId` 查用量，CLI 会原样转发所填 ID。用[原空间的版本详情](../data/versions.md#查询已有数据集版本)核对训练版本及其关联的 `fileId`。回执能把每份训练文件对应到具体版本时，可用对应的 `datasetId` 再询价，开训仍沿用原 Files ID。只有组 ID、同名版本或关联不全时，取原方案的控制台预估费用明细；取不到就报告“训练费用待核”。

**按训练对话实算文本 SFT-LoRA 的 Token。** 固定原训练文件、基模 tokenizer 修订及训练使用的对话模板，逐条计数，按本次最大长度截断。以 Transformers 5.5.4 为例，`apply_chat_template` 默认返回包含 `input_ids` 等字段的映射。`len(映射)` 数出的是字段。对单条对话显式取 ID 列表，并抽查一条与 `len(编码["input_ids"])` 相同。[Transformers 5.5.4 分词器实现](https://github.com/huggingface/transformers/blob/v5.5.4/src/transformers/tokenization_utils_base.py)

```python
def training_row_tokens(tokenizer, messages, max_length):
    ids = tokenizer.apply_chat_template(
        messages, tokenize=True, add_generation_prompt=False, return_dict=False,
    )
    return min(len(ids), max_length)
```

逐条求和得到每轮用量，再按原轮数、混训设置和单价估价。只拿到部分样本时，标明抽样范围；数据、模板或平台截断策略有缺项时，注明估算假设。训练结束后按原任务的最终计量对账。 [模型训练计费](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

**获取报价。** 从待提交预演取模型、方式、轮数、批大小和最大序列长度，从训练回执取全部 `quote_dataset_ids`。沿用原站点、地域和[有 Console 权限的 profile](../setup/authentication.md#核对所选-profile)。只询价无需创建订单或训练任务。训练报价使用该 profile 的 Console 身份，回执没有空间字段。使用代理身份时，先[核对目标空间与代理的映射](../setup/authentication.md#取得原空间的管理面身份)，必要时加 `--console-switch-agent "$switch_agent"`。留存原 profile、已核空间、询价参数与时间。`--dry-run` 只预览入参。

```bash
bl finetune price --config "$profile" --workspace-id "$workspace_id" \
  --base-model "$base_model" --training-type "$training_type" \
  --datasets "$quote_dataset_ids" --n-epochs "$n_epochs" \
  --batch-size "$batch_size" --max-length "$max_length" --output json
```

按已确认方案追加选项。预置混训用 `--mixed-strategy "$mixed_strategy"`，格式为 `code:ratio,code:ratio`，编码和倍率对应创建时的 `--augmentation-types`、`--augmentation-ratio`。CPT 估价请求固定关闭混训。视觉模型只传实际配置的 `--max-pixels`、`--max-steps`、`--max-token-length`，其中 `--max-token-length` 与文本序列长度 `--max-length` 是不同参数。回执的 `hyper_parameters` 记录估价超参，混训策略另存本次请求。万相 `wan2.7-image`、`wan2.7-image-pro` 的 `epochs_factor=1`，返回的总量无需再乘轮数。[官方训练命令说明](https://github.com/modelstudioai/cli/blob/main/skills/bailian-finetune/reference/finetune.md)

若本机帮助只列轮数，缺少 `--batch-size` 或 `--max-length`，下面的兼容命令适用于估价默认批大小 16、最大长度 8192 且没有混训的匹配方案。若原方式或关键参数无法表达，保留原方案，取控制台的同配置预估明细或可靠的用量、单价上界。

```bash
bl finetune price --config "$profile" --workspace-id "$workspace_id" --base-model "$base_model" \
  --training-type "$training_type" --datasets "$quote_dataset_ids" --n-epochs "$n_epochs" --output json
```

| 报价回执或原方案 | Agent 应交付的结果 |
| --- | --- |
| 单价、计价单位、用量和金额上下限齐全 | 核对回执的模型、方式和轮数。报告 `unit_price`、`price_unit`、`estimated_tokens.min/max` 与 `estimated_fee_yuan.min/max`。Token 和金额已包含轮数。元/千 Token 的费用按总 Token 数乘单价再除以 1000 核对。缺少可靠单价、单位不符或上下限矛盾时标记待核。 |
| `estimate_status=Unsupport` 或仍为 `Estimating` | 配置无法预估或仍在统计。保留原请求、状态和已核实单价，将全量费用及预算结论留空。`Roughly` 只作粗估。 |
| 只有单价；或输入明明非空，Token 与金额却全为 0 | 保留有依据的单价和单位，标明“训练费用待核”，指出缺哪项有效 Token 用量。CLI 会把服务未返回的用量字段按 0 参与计算。只有一端有依据时，也不能把另一端的 0 当作可靠预算边界。 |
| 有非零 Token，`unit_price` 和金额都是 0 | 上游单价为 `null` 或空串时，CLI 可能显示 0；缺失的单位也可能显示“千Token”。保留用量，按本次地域、模型和训练方式核对正式单价及单位。核实后复算；核实前单价、金额和预算结论均待核。无需重传文件或轮询用量。 |
| 有非零 Token、已核实单价为正，但金额显示 0 | CLI 的金额最多保留四位小数。用总 Token 数与原始单价复算上下限，保留足以判断预算的小数位。例如总用量为 2 Token、单价为 0.01 元/千 Token，预估为 `2 ÷ 1000 × 0.01 = 0.00002` 元。用复算金额判断预算，实际费用以账单为准。 |
| 原方案要混入通用数据，或超参有定制 | 将本次询价请求和回显的超参逐项对照待提交方案。混入的计费 Token 要计入训练量；回执不能证实已覆盖本次混入量时，分别报告已取得的估算及未覆盖部分，整笔预算待核。 |

**刚上传的非空文件用量仍为零，且单价已核实。** 只问当前报价时，交付本次观测时间、已知单价和待核用量。用户要等到能判断预算时，沿用上面的只读命令，复用原 profile、空间、模型、方式、全部训练引用、超参和混训设置。服务端返回 `Estimating` 时，新版单次命令本身最多追加 10 次、每次间隔约 5 秒的用量查询，计入本轮等待预算。按用户给定的等待时间或次数复查。未指定时可在两分钟内间隔约半分钟复查至多两次。这个窗口仅限本次等待。每次保留观测时间与回执。拿到可信的用量和金额区间即核对预算。到期仍为零、仅一端有依据或查询失败，交付最后结果、缺项和同一条复查命令，停在付费提交前。仅凭零值不能确认服务端仍在统计。复查期间复用原文件，上传和创建次数均为零。

**和预算对照。** 用户给了训练预算，用相同币种和范围比较。区间上限在预算内，可报告“按当前估算在预算内”；下限已超预算，报告至少超出多少；区间横跨预算，报告上限可能超出多少。例如合成报价为 8–12 元、预算为 10 元，上限可能超出 2 元。如果用户的授权有金额上限，预计费用上限超出预算或仍未知时，暂停收费操作。仅获准估价时不提交训练；预算不足或方案变更时，保留原方案，等用户确认调整后的范围和预算。 [CLI 估价参数](https://help.aliyun.com/zh/model-studio/cli/finetune) · [训练计费说明](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

## 核对已结束任务的实际费用

用户问“这次实际花了多少”，用原任务 ID 和计费方式核对训练用量记录及对应账单。按 Token 或后付费 MTU 计费的任务即使已经成功、失败或取消，用量也可能仍是部分值或暂缺。此时报告任务状态、当前可见用量及“实际费用待结算”。已出账时，按任务分别报告有账单依据的金额和币种。只有开训前报价时，把它标为预估，实际金额保留待结算。只查本次训练费用，到此即可交付。

按 Token 计费时，`bl finetune fee`、`get` 或 `watch` 可按任务用量和适用单价估算；目录缺少训练单价时新版会尝试控制台单价。费用中心的匹配账单决定实付。MTU 任务先[查原任务计量和账单实例](mtu.md#直接查原任务用量)。后付按原任务、空间和计费类型精确匹配用量行，取 `billingInstanceId` 和账期查账单。`PretaxAmount` 是应付，`CashAmount` 是现金支付。返回空行或缺少相应字段，该项留空。预付按原资源包订单核账。[实例账单字段](https://help.aliyun.com/zh/user-center/developer-reference/api-bssopenapi-2017-12-14-describeinstancebill)

对按 Token 计费的训练，在费用中心核对训练账单时，先从原任务回读业务空间、地域及完整训练标识（如 `finetuned_output`）。训练账单常用的实例 ID 为 `业务空间ID!地域!训练任务标识`。逐笔精确匹配这三段再读取实付金额。仅按短 `job_id` 查询得到的空列表无法判断是否已出账；完整实例 ID 暂无账单行时，将实付金额留空，并另列已经回读的训练用量。[百炼训练账单字段](https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management)
