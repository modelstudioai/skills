# CPT：用领域原文做继续预训练

CPT 用未标注的连续文本学习领域词汇、文风和上下文。例如，从同一版设备手册中抽取完整段落，另外留出未参与训练的手册检查领域表现。若还希望模型按指令填写工单，可说明后续 [SFT](sft.md) 需要的输入和标准答复，由用户决定是否增加该阶段。

1. **先确认能训。** 核对目标站点、地域、精确基模和空间。官方数据管理将 CPT 列在北京地域；`bl finetune capability --config "$profile" --base-model "$base_model" --output json` 的结果应包含 `cpt`。当前入口只有全参 CPT。沿用[空间参数查询](../select-model.md)核实这一组合。[训练方式与地域](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
2. **交接两种计数。** [CPT 格式校验](../../data/text.md#文本-dpo-与-cpt)检查每条非空 `text`。有效记录数用于[批大小检查](../../data/overview.md#检查开训条件)，按目标分词方式得到的有效 Token 数用于衡量语料规模和估价。官方建议至少 5,000 万 Token。例如 8 条长记录即使达到该量级，按批大小 8 判断本地训练条数仍不足。
3. **先定验收口径。** 例如设备手册项目，把“能否答对未见手册里的操作问题”作为领域目标，把现有客服任务的通过率作为通用能力底线。记录基模在两组留出题上的分子、分母和本轮通过门槛；训练中的原文验证集另用于观察语言建模损失。

## 旧语料同时带有原文和问答

从索引或标注系统导出的行可能同时有 `text` 和旧的 `messages`。本地 CPT 校验只要读到非空 `text` 就可能通过；有的训练预处理会优先读取已有的 `messages`。若用户要学手册原文，先在副本中只保留原文，例如 `{"text":"复核结束后，将设备切回自动模式。"}`。只有 `content`、`raw_content` 等历史字段时，也先确认哪列是原文，再映射为 `text`。训练和验证文件分别执行 `bl dataset validate --file "$path" --schema cpt --full-validate --output json`，抽核整理后的 JSONL 中的原文与来源相符。来源不明的行留出复核。

## 验证是否要求整本文档留出

自动切分会从记录中抽样。同一手册若已经拆成多行，实际可能用第一章训练、第二章验证。要衡量对新手册的泛化，先按原文档标识划分，再在各组内分段；同一文档的重印本或重复版本也归到同组。在本地来源清单核实训练与验证的文档标识交集为空。交接每组的文档数、有效记录数、Token 数及对应文件，缺少出处时标记文档隔离待核。

若原任务报验证样本不足，按该模型回执中的验证下限核对留出文件的有效条数。例如要求至少 8 条，留出的手册仅有 4 条有效记录，就还差 4 条。提高训练轮数只会重复训练数据，解决不了验证集缺口。补足独立来源的验证记录后，再查训练与验证各自的计数。

**提交前从预演回执取实际批大小。** 即使省略了 `--batch-size`，CLI 也可能在 `body.hyper_parameters.batch_size` 填入模型推荐值。例如训练 160 条、显式验证 32 条，预演返回 512 时，验证至少缺 480 条有效记录。可以保留原文件，从该组合开放的批大小里选择 8，再预演并逐项核对两个 Files ID、轮数与新的批大小。也可以补足独立验证数据后再提交。预处理还可能过滤记录，验收时要核对实际有效数。若云单已报验证集过小，保留原失败单号和原因，用新单验证修正。 [文本调优创建 API](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)

## 用领域语料选参并预演

先用原空间和精确基模查询 `bl finetune params --config "$profile" --workspace-id "$workspace_id" --base-model "$base_model" --training-type cpt --param-type hyper --output json`。保留已约定且可表达的设置。首轮没有可复用配方时，以该模型的 CPT 推荐值作候选，区分平台默认与本轮显式覆盖，核查可编辑性及允许取值。[文本选参](../params.md#文本训练)

| 要选的参数 | 按什么决定 |
| --- | --- |
| `max_length` | 按目标分词器统计切段后长度，重点抽查较长段落里的条件、例外和结论能否放在同一段。例如同一段约 3,000 Token 才能保留操作条件和结论，可在模型支持的长度中比较整段保留和按小节切段。若长段只多了重复页眉，先清理再统计。更改长度后重新核实有效条数和计费用量。 |
| `batch_size`、`learning_rate` | 先从模型可用的批大小中核对训练记录数和有效更新机会。学习率沿用相同模型、方式的已验配方或当前推荐；后续比较学习率时固定数据、轮数和批大小。 |
| `n_epochs`、`eval_steps` | 先用能覆盖本轮语料、预算允许的轮数做基线。增加一轮会再遍历训练语料，并增加计费用量。需要据曲线选模型时，核对该配置的预计步数能否覆盖验证间隔，以及想比较的步数是否会保存快照。 |

已取得训练与显式验证的 Files ID 时，先用这条命令核对文件角色。沿用平台默认的参数可省略。若有已选覆盖，在同一条命令追加相应的 `--max-length`、`--batch-size`、`--learning-rate`、`--n-epochs` 等选项及其值，再以该次预演作为确认依据。

```bash
bl finetune text create --config "$profile" --base-model "$base_model" --training-type cpt \
  --datasets "$train_file_id" --validations "$validation_file_id" --dry-run --output json
```

检查 `body.training_file_ids` 和 `body.validation_file_ids` 各指向正确的文件。显式验证文件与 `--split` 同传会被拒绝；按整本文档留出的约定保留验证文件，去掉自动切分，再预演。输入仍是本地路径时，`pending_uploads` 只列待上传文件；训练、验证的内容与隔离情况要用上面的校验和来源清单确认。

## 为同一配置算费并提交

按 Token 计费时，只将训练文件对应的估价 ID 传给下列命令。训练 Files ID 若在报价入口无效，先按[文本估价](../costs.md#估算本次文本训练费)核实原版本映射。开训仍用预演里的 Files ID。

```bash
bl finetune price --config "$profile" --workspace-id "$workspace_id" \
  --base-model "$base_model" --training-type cpt --datasets "$quote_dataset_ids" \
  --n-epochs "$n_epochs" --batch-size "$batch_size" --max-length "$max_length" --output json
```

复核 `estimated_tokens.min/max`、`unit_price`、`price_unit` 和 `estimated_fee_yuan.min/max`。例如合成报价写明 2 轮合计 1 亿至 1.2 亿 Token、0.01 元/千 Token，则训练费为 1,000–1,200 元；硬预算 1,100 元时，上限超出 100 元。总 Token 已含两轮。只有拿到每轮用量时，才将每轮有效训练 Token 和计费混入 Token 相加，再乘轮数。[训练计费说明](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

CPT 估价采用传入的轮数、批大小和长度；请求固定按 0.9 切分且关闭混训。比如本轮已按整本手册留出独立验证文件，报价却按自动切分估算，就取得覆盖原配置的费用明细或可信的每轮用量上界重新计算。原配置的用量上界未知、非空训练文件报零用量或上限超过硬预算时，交付差额或待核项，停在付费提交前。

若用户指定训练单元（MTU），先按[训练单元的接口选择](../mtu.md#选择接口)，核对原空间的模型、训练方式和可用规格。后付费按实例小时单价 × 实例数 × 预计计费小时数，预付费先核原订单的有效期和可用容量，需要新购时按月单价 × 实例数 × 月数估算。普通文本创建命令无法指定 MTU 资源，获准后从能选择该规格和计费方式的入口提交。[控制台资源配置](https://help.aliyun.com/zh/model-studio/model-training-on-console) · [训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing)

按 Token 提交时，核对预演的 `body.training_type=cpt`、原模型、文件角色及 `body.hyper_parameters` 中的显式覆盖，将费用上限和预算写入[确认单](../confirm.md)。获准后从这条已确认的文本创建命令移除 `--dry-run`，[提交一次并回读](../create.md)。保存返回的 `job_id`，用原空间[查任务](../jobs.md#查询和接续)；受理不明时先对账。实际费用以该任务的用量和账单为准。

## 训练完成后决定是否再训

按原任务用 `bl finetune metrics --config "$profile" --job-id "$job_id" --page "$page" --output json` 从第 1 页查齐指标。记录每个步数实际返回的训练损失和领域验证损失（越低越好），有验证 Token 准确率时也记录（越高越好）。若只看到训练曲线，先查验证数据、评估间隔和后续页，保留缺项。按[导出规则](../export.md)核实原任务实际发布的模型 ID；想用验证最优步时，须核到同一步可用产物。控制台的中间快照主动发布适用于 SFT；CPT 若只交付末次模型，就用末次模型与基模对照。用基模与该产物在相同留出题、提示和评分规则下[评测](../../evaluation/overview.md)。领域正确率和通用通过率各自保留完整分母。[控制台训练指标](https://help.aliyun.com/zh/model-studio/model-training-on-console)

| 观察到什么 | 这一轮怎样收尾 |
| --- | --- |
| 领域目标达标，通用能力守住底线 | 用独立验收题复核达标后，交付模型、基线对照和账单状态，结束训练。 |
| 训练损失继续下降，领域验证损失持续回升，或通用能力跌破底线 | 暂停沿用原配方加轮。回查训练语料的重复、覆盖和配比，核实较早产物在同批题上的结果。例如领域题从 72/100 升到 86/100，但通用题从 96/100 降到 89/100，低于约定的 94/100，就保留基模或已达标的早期产物。 |
| 领域目标未达，通用能力合格 | 错例集中在缺少原文的主题时，按开发集错例补独立来源的语料，保留原有验收题。若验证损失仍有改善、数据覆盖已足，可把少量增加轮数作为单项对照，先重算费用。只有训练损失或缺业务对照时，先补评。 |

用户决定再训时，记录父任务、已核实的模型或快照、本轮改动、费用上限和复评口径，按[下一轮交接](../retrain.md)确认该产物在原空间能作新 CPT 的起点。若新目标是按指令输出工单格式，另备 SFT 示范，核实该产物可作 SFT 起点，再确认新任务。
