# SFT：用示范教模型完成任务

有输入和期望输出时选 SFT。例如，要把客服请求分派到固定队列，每条示范应给出真实请求和正确队列名。先留出一组未参与训练的请求，用同一份评分规则比较基模和训练产物。[文本 SFT 数据](../../data/text.md)

## Swift 迁移后的开训条件

凡是从 ms-swift 迁移的数据，先回到[转换和等效性验证](../../data/swift-sft-conversion.md)核对转换清单、实际编码和原训练策略。核对目标模型与空间是否开放所需的损失策略、分渠道统计和长度。需要等效时，缺少编码证据、存在差异或训练入口无法传递已确认的参数，就停在本地核验。已有经确认的按意图训练方案时，在核验报告中单列变化，对客按[迁移交付规则](../../data/swift-sft-conversion.md#交付核验结果)说明。若训练配置或费用超出已有授权，先确认变更部分。预处理和训练回读须使用同一份数据与策略。首步回读有效标签数和分渠道损失，见[训练后的核验](../../data/swift-sft-conversion.md#核对实际训练)。

## 文本生成

用户要训练模型在高风险请求上按业务规则拒答或安全引导时，先让业务审核人确定应答与拒答边界，再按文本 SFT 准备示范。在未参加训练的样本上分别统计高风险请求的漏拒、正常请求的误拒，争议样本交给审核人；两项都满足约定才交付。已有在线模型只需检验时，直接沿用[已有预测或服务做评测](../../evaluation/overview.md)。[安全合规 SFT 实践](https://docs.bailian.console.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)

1. **选全参或 LoRA。** 全参 `sft` 更新整个模型，LoRA `sft-lora` 训练附加的低秩参数。已有约定直接沿用。按 Token 计费时，核对两种方式在原地域的适用单价；同价、同用量时两者费用相同。若均支持且尚未选定，百炼控制台指南建议优先全参。若用户要使用共享 LoRA 部署，核对基模和部署目录对该适配器的支持。在[目标模型的能力回执](../select-model.md)中核实所选方式。[全参与高效训练选型](https://help.aliyun.com/zh/model-studio/model-training-on-console)
2. **接收 Data 的回执。** 沿用原空间、模型、训练和验证各自的引用与有效条数。文本示范使用 ChatML `messages`。SFT 会丢弃整条超过 `max_length` 的记录。按目标模型分词统计超长条数，确认剩余记录中仍有关键业务场景，再按[开训条件](../../data/overview.md#检查开训条件)核对有效训练数和批大小。官方建议准备上千条高质量示范。
3. **定长度和批大小。** 用精确模型版本、方式、模态及思考模式读取[超参范围、默认值和可编辑性](../params.md)。例如两个可选长度为 1024 和 2048，一类关键投诉的完整示范约 1600 Token，选 1024 会丢掉整类示范。选 2048 后重算有效条数及费用，或先缩短冗余上下文再统计。批大小从该组合的推荐值起步。普通文本全本地输入的 CLI 预检要求训练记录数大于有效 `batch_size`，单独核对过滤后的训练数、显式验证数和服务端下限。用 Files ID 或仅做预演时，从数据回执补核这些数量。
4. **定轮数和学习率。** 有同一模型、方式和任务已验证的配方时沿用，并记录本轮准备检验的一项变化。首次训练采用该组合的推荐学习率。数据少、同类示范重复多时，在可选范围内先跑较少轮。若支持按步保存，让评估间隔 `--eval-steps` 与快照间隔 `--save-steps` 对齐，并核对最多保留多少份快照。LoRA 从本组合的推荐 rank、alpha、dropout 起步，分别控制适配器容量、更新缩放和正则化。切换全参或 LoRA 时重新查学习率及资源。用户指定值与可用范围冲突时列出冲突和可选值。要混入通用数据时，先核对[混训设置](../../data/overview.md#混入通用数据)。[控制台超参说明](https://help.aliyun.com/zh/model-studio/model-training-on-console)

### SFT-LoRA 调高 rank 后，原资源能否继续用

假设同一模型的超参回执允许 rank 8 和 64，用户把 rank 从 8 改成 64。在[预演](../confirm.md)中核对 `body.training_type=efficient_sft`、`body.hyper_parameters.lora_rank=64` 及约定的最大长度。这能确认准备提交的配置。原资源方案若声明了可承载的最大 rank 或长度，须用新值分别核对；例如只支持到 rank 32 的方案不能沿用。未给容量的方案标为待核，不能由旧报价推算支持范围。

已分别取得训练、验证 Files ID，且只覆盖 rank 和长度时，设置 `lora_rank` 和 `max_length` 为约定值，预演如下。

```bash
bl finetune text create --config "$profile" --base-model "$base_model" --training-type sft-lora \
  --datasets "$train_file_id" --validations "$validation_file_id" \
  --lora-rank "$lora_rank" --max-length "$max_length" --dry-run --output json
```

若原空间报当前配置无可用训练策略，保留精确模型、方式、新 rank、最大长度、资源规格及原请求回执，核实是否有能承载这组参数的资源，再按其[计费方式](../costs.md)核算。若只找到需要降低 rank 的方案，说明改动，请用户决定是否接受，再更新确认单。

### 训练费怎么算、何时提交

按 Token 计费时，只把本次训练数据传给估价。做全参 SFT 预演时，上例将 `--training-type` 设为 `sft`，去掉 `--lora-rank`，保留已约定的长度与文件角色。全参 SFT 按[文本估价命令](../costs.md#估算本次文本训练费)设置 `training_type=sft`。SFT-LoRA 在支持 LoRA 估价的 CLI 上选择 `sft-lora`。两种方式都传入已确认的长度和批大小，启用预置混训时追加原编码和倍率。若原方式无法估价，取同方案控制台预估或适用单价与可信的每轮有效 Token 区间。空用量或非空训练集报零时保留“费用待核”。[训练计费规则](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

例如同一方案每轮有效训练数据 80,000 Token、另混入 20,000 Token，跑 2 轮，假设核得单价 0.10 元/千 Token。训练费为 `(80,000 + 20,000) × 2 ÷ 1,000 × 0.10 = 20 元`。若报价的 `estimated_tokens` 已给出全程 200,000 Token，直接除以 1,000 再乘单价。用区间上界核对硬预算，例如预算 18 元时本方案超出 2 元。

若用户指定训练单元（MTU），先按[训练单元的接口选择](../mtu.md#选择接口)，核对原空间的模型、训练方式和可用规格。后付费用小时单价 × 实例数 × 预计计费小时数，预付费核对剩余配额，需要新购时按月单价 × 实例数 × 月数另列。保留明确支持该计费方式的创建入口，普通文本 CLI 预演无法确认 MTU 选择。[控制台资源配置](https://help.aliyun.com/zh/model-studio/model-training-on-console) · [训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing)

将参数、数据和费用上界填入[提交前确认单](../confirm.md)。按 Token 的文本方案用 `bl finetune text create` 预演，核对全参或 LoRA 的 `body.training_type` 分别为 `sft` 或 `efficient_sft`，以及训练和验证引用。硬预算上界待核或超限时先解决报价或调整方案。用户只问选型、参数或费用时交付到该步。获得本次开训授权后，从已核实的入口[提交一次](../create.md)，保存任务 ID，按[原任务查状态与失败原因](../jobs.md#查询和接续)。结算时用原任务 ID [对账](../costs.md#核对已结束任务的实际费用)。

### 训练结束后选快照、决定是否续训

用原任务 ID 读[训练指标与快照](../export.md)，对齐实际保存的 step 和可见的验证指标。训练 loss 反映对示范的拟合。留出的验证示范上，关注验证 loss 是否下降、验证 Token 准确率是否提升。训练 loss 持续下降、验证 loss 却开始回升时，把拐点前已保存的快照列为候选。用开发集比较前，确认每个候选快照已发布且有对应的可调用模型，所有候选和基模沿用相同提示词、解码设置、样本和评分规则。缺少验证曲线时仍可做这项业务对照。[控制台指标与快照发布](https://help.aliyun.com/zh/model-studio/model-training-on-console)

例如客服分派先约定，开发集 100 条中至少 95 条分派正确，错误承诺至多 1 起。较早快照答对 95 条、错误承诺 1 起，末次答对 97 条、错误承诺 3 起。选较早快照，用未参与选型的独立验收集检验业务门槛和关键场景，再记录采用的 step、模型 ID 和结果。[业务评测](../../evaluation/overview.md) · [导出所选快照](../export.md)

| 观察结果 | 下一步 |
| --- | --- |
| 所选快照已与基模同口径比较，并在独立验收集达到约定的业务目标与关键场景门槛 | 交付该产物和评测结果，结束本轮训练。 |
| 业务主指标尚未达标，验证指标仍在改善，关键场景稳定 | 若错例有正确示范、预算允许，可从选中的兼容产物提出一次短续训，以增加轮数为本轮唯一变化。 |
| 验证或关键场景退化，或同类错例来自错误标注、缺少示范 | 选择通过门槛的较早快照。若没有合格候选，保留原模型，修正或补充该类训练样本后重新评估。缺少业务评测结果时先补评测。 |

决定续训时按[从已训模型开新一轮](../retrain.md#从已训模型开新一轮)核对父模型、checkpoint 与目标方式的兼容性。LoRA 再训时核对原适配器的 rank、alpha 和 dropout。用新一轮数据与轮数重新预演、核费和确认，记录父子任务关联。

## 迁移多轮示范时，哪些答复会被学习

普通文本多轮 SFT 会学习样本中各轮 assistant 的答复。假设客服第一轮承诺“可退款”，第二轮才纠正为“需先核验”，原标注用 `weight: 0` 跳过第一轮。百炼的 ChatML 校验会报 `UNSUPPORTED_FIELD_WEIGHT`，指出具体消息。直接删掉这个字段，会把错误承诺也作为训练目标。[多轮格式与迁移说明](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

逐轮复核答复。能修正第一轮且后文仍连贯，就修正整段后复验。若必须保留错误事件作为背景，只将经过核实、上线时也能取得的事实写入输入，另写一条具有正确期望回复的示范；不能保真改写的对话先留出。运行 `bl dataset validate --file "$path" --schema chatml --full-validate --output json`，再抽读目标答复。若任务必须屏蔽某一轮监督，保留这个要求，待精确模型和入口支持该行为后再提交。

## 已有任务号，但有效样本不足

按[原任务](../jobs.md#查询和接续)读失败原因，分别核对训练和验证。预处理提示过滤后训练集为空时，先用目标模型的分词方式量完整对话，包含历史轮次和目标答复；核对有多少条能在本次 `max_length` 内保留。若错误指向验证集，查看独立验证文件或自动切分后实际留下的条数与该模型的验证下限。前者可在保留上下文和正确答复的前提下缩短示范，或核对可调长度与费用；后者按缺口补验证样本。修正后重新统计两份数据，按变更后的方案预演和核费。

## 视觉理解与思考模式

看图或视频后**输出文字**仍按 SFT 处理。检查[视觉理解数据](../../data/text.md#视觉理解-sft)的媒体引用和目标答复，沿用用户要求的模态及推理模式。对提供动态选项的模型，按实际组合查询，例如视觉理解且要求思考时：

```bash
bl finetune params --config "$profile" --workspace-id "$workspace_id" --base-model "$base_model" \
  --training-type "$training_type" --param-type hyper --modality vision --reasoning-mode thinking --output json
```

这个回执说明查询组合的参数。准备提交时，查看 `bl finetune text create --help`，核对创建入口是否提供所需的模态或思考模式选项，并从预演中核实实际请求。若选项由精确基模唯一确定，核对模型说明和数据。必须显式传值却无法表达时，保留查询回执和缺项，停在提交前。生成图片、视频或语音时改看[媒体生成训练](media.md)。[控制台动态选项](https://help.aliyun.com/zh/model-studio/model-training-on-console)

静态模型可能忽略 `params` 的模态和思考模式筛选。查询成功且 `precheck.performed=false` 时，核对 `output.hyper_params[]` 中 `supported_corpus_type.support_values` 是否含视觉理解 `vu_sft`，再按精确模型的上传规则确认图片或视频输入。若创建预演拒绝两个动态字段，而任务只要求视频理解，沿用已核实的视频文件和超参，省略不受支持的字段重新预演，核对请求后再按原授权提交。只有 `tg_sft` 或必须锁定但无法核实指定训练模式时，保留已有文件 ID 和拒绝回执，停在提交前。[微调命令说明](https://help.aliyun.com/zh/model-studio/cli/finetune) · [各模型的调优数据范围](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

千问 VL 若要在训练后使用按 Token 计费的部署，核对 `freeze_vit=true`（冻结视觉主干）以及产物是否支持该部署方式。查文本创建帮助是否支持设置冻结视觉主干；有相应参数时核对预演回执，没有时查目标模型的生效设置。取不到依据时，把冻结状态和按量部署条件列为待核。训练本身按所选 VL 模型的训练单价和训练用量另算。[视觉主干参数](https://help.aliyun.com/zh/model-studio/model-training-on-console) · [按量部署条件](https://help.aliyun.com/zh/model-studio/model-deployment-introduction) · [VL 训练价格](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

核费时计入视觉输入的有效训练 Token。验收时对基模和候选快照使用同一批留出的图像或视频、同一提问和评分规则，分别检查关键画面理解与目标答复，再决定采用哪个产物。

## 专用决策模型

指定百炼决策模型、输出布尔值、类别或有序等级的概率时，按[决策模型数据](../../data/text.md#决策模型)核对问题 ID、定义和硬标签。分开上传时训练、验证各至少 `batch_size` 条，只提供训练集时至少 `10 × batch_size` 条。普通对话分类仍可使用上面的文本 SFT。

官方专用流程采用 `efficient_sft`。目标 CLI 的独立校验支持 `decision`，普通文本创建命令的本地 LoRA 校验采用 `chatml`。文件校验通过只交付数据回执；目标空间与该版本的专用创建链路尚待验证。可先交付精确模型、两份文件、任务超参、费用依据及验收指标（准确率、Brier 分数或校准误差），保留原任务等专用入口核实后接续。[决策模型微调](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
