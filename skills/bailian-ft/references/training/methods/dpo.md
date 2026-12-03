# DPO：用同一问题的优劣答复对齐偏好

DPO 从同一问题的优劣回答中学习业务偏好。例如，把“给出正确退款步骤”的回答标为优选，把“步骤顺序错误”的回答标为劣选。用户指定 DPO 却只有单个标准答案时，先说明需要补齐的偏好对。若用户愿意改用 [SFT](sft.md)，再将标准答案用作示范。

1. **核对地域、基模和更新方式。** 官方数据管理将 DPO 列在北京地域。沿用原模型及原空间，在[能力目录与空间参数](../select-model.md)中分别核对全参 `dpo`、高效 `dpo-lora`。已指定 LoRA 时保留这个选择。仅指定 DPO 时，先用兼容的起点及计划使用的部署方式筛选；两者都可行时，以同配置报价、已有对照效果和交付要求确定更新方式。若目录找不到原组合，交付具体缺口及可选模型，再由用户决定是否改变方案。[训练方式与地域](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
2. **按对计数。** `messages` 保留共同上下文，`chosen` 与 `rejected` 各是一条助手答复。用[偏好数据校验](../../data/text.md#文本-dpo-与-cpt)定位错误字段，一组只计一个偏好对。训练、显式验证分别统计；检查训练对数严格大于当前批大小的[适用条件](../../data/overview.md#检查开训条件)。官方建议为效果准备上百组。保留未参与训练的偏好对，用相同标准复评。
3. **先约定怎样算赢。** 按问题或会话分组留出开发集和独立验收集，同题的改写与近重复分在一组。预先定好偏好胜率、平局计法及关键错误上限。例如客服希望答复清楚，同时要求每百题最多出现一次错误承诺。

## 校验通过，但偏好方向可能错了

运行 `bl dataset validate --file "$path" --schema dpo --full-validate --output json`，同时读 `valid`、`errors` 和 `warnings`。例如 `chosen.role=user` 时，校验可能返回 `valid=true`，同时给出 `PREFERENCE_ROLE_NOT_ASSISTANT` 和字段位置。训练按 `chosen` 取优选答复、按 `rejected` 取劣选内容，不会替标注者调换方向。回到原记录核对最后一个用户问题、两个候选的实际作者和偏好理由。能证实是角色误标再改为 `assistant`；若填入的本就是用户发言，或两份答复相同，先留出，补齐可区分的真实候选再复验。用剩下的有效偏好对重新核对批大小。

## 选参数并预演

用 `bl finetune params --config "$profile" --workspace-id "$workspace_id" --base-model "$base_model" --training-type "$training_type" --param-type hyper --output json`，其中 `training_type` 取已选的 `dpo` 或 `dpo-lora`。沿用同模型、同方式已验证的设置。首轮从本组合推荐值起步，逐项核对范围和可编辑性。[文本选参](../params.md#文本训练)

| 参数 | 本轮怎么选 |
| --- | --- |
| 最大长度 | 用目标分词器分别量“共同上下文＋优选答复”和“共同上下文＋劣选答复”。如决定优劣的条款在较长一侧第 1,500 个 Token，1,024 与 2,048 两档中选能保住条款的 2,048。控制台说明 DPO 超长会截尾，文本创建 API 的通用说明写整条丢弃；按实际入口复核预处理后的有效对数，必要时缩短两侧共同的冗余上下文，再复验偏好理由。[控制台长度说明](https://help.aliyun.com/zh/model-studio/model-training-on-console) · [文本创建 API](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api) |
| 批大小、轮数、学习率 | 从模型允许的批大小里，选有效偏好对数能支持的值。用本组合的学习率和预算内的较短轮数建立基线。按预计更新步数选验证间隔。文本创建 API 的 `save_strategy`、`save_steps`、`save_total_limit` 只对 SFT 生效；需要指定步数的 DPO 产物时，先核实该入口的保存与发布能力。[文本创建参数](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api) |
| LoRA 与偏好损失系数 | LoRA 才核对 rank、alpha、dropout 和所选资源能承载的 rank 与长度。`beta` 控制标准 DPO 目标中偏离参考模型的代价，和学习率作用不同。用户指定 `beta` 时，同时核对模型开放字段与 `bl finetune text create --help`；该入口缺少对应选项时，保留指定值，查能明确传入并确认生效的入口。用户接受平台设置后才可省略。 |

已有训练和显式验证 Files ID 时，用已选方式与本轮覆盖值预演。其他设置按约定补入，例如 LoRA 修改了 rank 就追加 `--lora-rank "$lora_rank"`。

```bash
bl finetune text create --config "$profile" --base-model "$base_model" --training-type "$training_type" \
  --datasets "$train_file_id" --validations "$validation_file_id" \
  --max-length "$max_length" --n-epochs "$n_epochs" --dry-run --output json
```

检查 `body.training_type` 全参为 `dpo_full`，LoRA 为 `dpo_lora`。对照两个文件的角色和 `body.hyper_parameters` 中的显式覆盖。用户只要求选参就交付这份预演。

## 按原方案核费并提交

- **按 Token。** 全参按[文本估价命令](../costs.md#估算本次文本训练费)使用 `--training-type dpo`、训练数据对应的估价 ID 和本轮轮数。LoRA 选择 `--training-type dpo-lora`。旧版缺少该方式时取原模型与该方式的控制台预估或可核实的单价及用量区间。估量偏好数据时，共同上下文进入两条回答分支，应连同两侧答复和对话模板核对。仅有偏好对数、其中一侧的 Token 数或另一种方式的金额，整单上限仍待核。使用 `--batch-size`、`--max-length` 指定本次实际值，核对报价回显。北京文本 SFT 的[预置通用数据混训](../../data/overview.md#混入通用数据)不适用于 DPO。
- **算一笔两轮的账。** 假设同一配置的回执给出每轮有效计费 40 万～50 万 Token，无混训，单价 0.20 元/千 Token。本轮训练费为 `(400,000～500,000) × 2 ÷ 1,000 × 0.20 = 160～200 元`。若 `estimated_tokens` 已给出两轮合计 80 万～100 万，直接乘单价换算，轮数和回答数都已计入。硬预算 190 元时，上界超 10 元，应先调整方案重估。[训练计费](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)
- **指定训练单元（MTU）。** 先按[训练单元的接口选择](../mtu.md#选择接口)，核对原空间的模型、训练方式和可用规格。后付费按实例小时单价 × 实例数 × 预计计费小时，已有预付订单核对规格、余量和期限，需要新购则按实例月单价 × 数量 × 月数。普通文本预演无法传递 MTU 规格，保留可表达原资源的提交入口。[训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing)

把预演、对应报价和预算上界写入[确认单](../confirm.md)。按 Token 开训获准后，从已确认的命令移除 `--dry-run` [提交一次](../create.md)。保存 `job_id`，在原空间[回查受理、状态与失败原因](../jobs.md#查询和接续)，受理不明先对账。结算时用原任务的用量与账单回查。

## 用同一批留出偏好对检查效果

1. **读原任务的训练与验证指标。** 按步数查齐[指标与快照](../export.md)。若回执有 `rewards/accuracies`，它表示隐式奖励将优选排在劣选之前的比例；`rewards/margins` 是两者的平均奖励差。与相应验证曲线（如 `eval_rewards/accuracies`、`eval_rewards/margins`）分别跟踪。模型、参考模型或 `beta` 变化后，奖励差的尺度也可能改变。训练 loss 下降或训练偏好准确率上升，都要回到留出任务检验。缺哪条曲线就标明缺项。
2. **盲评模型实际生成的答复。** 先核实候选已发布、模型 ID 可用。标准控制台会自动发布末次产物，中间快照主动发布限于 SFT；若要比较 DPO 某个早期步数，按[导出规则](../export.md)核实该任务有对应的可用产物。用同一批留出问题、同一提示和采样设置让基模与候选各自作答，隐藏模型名，打乱两份回答的次序，并按同一准则记录候选的胜、平、负和调用失败。若有缺失预测，保留完整分母，补评后再作采用决定。[业务评测](../../evaluation/overview.md)
3. **用业务门槛收尾。** 例如 100 题全部有结果，候选胜 58、平 22、负 20。若事先约定平局半分，得分率为 `(58 + 22 × 0.5) / 100 = 69%`，严格胜率是 58%。即使 69% 达到约定的 65%，出现 3 起错误承诺仍超过最多 1 起的底线。

| 观察结果 | 采用或续训决定 |
| --- | --- |
| 偏好与关键错误门槛均达标 | 用未参与选型的独立验收题复核，交付已发布的合格产物，结束本轮。 |
| 偏好分提高，但关键错误超标；或训练指标改善而验证持续退化 | 复评已发布的较早候选。只有末次可用且不合格时保留基模；按开发集错例复核偏好方向，补充能区分正确与错误承诺的同题答复对。 |
| 关键场景稳定、偏好仍低于目标 | 若验证仍改善且偏好对质量、覆盖已核实，可提出只增加少量轮数的对照；若标注分歧集中，先统一偏好标准并复核样本。缺少可检验的改动时保留当前基线。 |

要再训时，按[下一轮交接](../retrain.md)核对父模型与该方式的兼容性、原数据版本、拟变更的一项和复评口径。用已有高效微调产物再做 DPO-LoRA 时，rank、alpha、dropout 须与父任务一致。[二次高效微调要求](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)用新方案重新预演与核费，获准后记录新的任务 ID。
