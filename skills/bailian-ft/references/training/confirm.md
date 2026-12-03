# 开训前确认

用户说“开训前把这次要提交的内容给我看一下”，先用已有方案、数据回执和预演结果填一份确认单。资料齐全就直接核对；需要刷新时只查原空间。只问价格走[按方式估价](costs.md#按训练方式确定费用)，已提交或受理未知则[查询原任务](jobs.md#创建请求超时后核对原任务)。

| 已选方式 | 怎样完成这张确认单 |
| --- | --- |
| 文本 SFT、SFT-LoRA、DPO、DPO-LoRA、CPT | 按下文核对文本参数、待发送请求与报价。 |
| CosyVoice、图像或视频生成 | 从[对应模态的指南](methods/media.md)取得原命令和文件角色，读[模态预演中的超参](params.md#音频图像和视频生成)，按[该模型的训练用量](costs.md#按训练方式确定费用)核算预算，再填下方确认单。 |
| Qwen-Audio-TTS | 按[千问专篇](methods/media.md#千问语音合成)核对邀测、数据和 SFT 参数，保留本机 CLI 的创建缺口。 |
| RL 或 OPD | 从[强化学习](methods/rl.md)或[在线蒸馏](methods/opd.md)取得专用配置和当前 CLI 能力边界，按[训练单元口径](costs.md#按训练方式确定费用)核对额度或预算，交付配置、报价依据与执行缺口。 |

## 确定本次超参

1. 沿用[已经核对的 profile 和工作空间](../setup/authentication.md#核对所选-profile)、精确基模和训练方式。文本入口支持 SFT、SFT-LoRA、DPO、DPO-LoRA 和 CPT。查询原组合可用的参数：

   ```bash
   bl finetune params --config "$profile" --workspace-id "$workspace_id" \
     --base-model "$base_model" --training-type "$training_type" --param-type hyper --output json
   ```

2. 按 `output.hyper_params[]` 的 `name` 对照原方案。列出轮数 `n_epochs`、批大小 `batch_size`、最大长度 `max_length`、学习率 `learning_rate`，以及本次改变的其他参数。LoRA 方案还要核对该组合开放的 rank、alpha、dropout；采用混训、切分、调度、验证或 checkpoint 保存策略时，列出对应值。显式验证文件与自动切分参数 `--split` 不能同时传。
3. 给每个值写明来源。用户或配方指定的覆盖项须满足可编辑性、类型、枚举、区间和步长。未覆盖项保留该组合 `defaultValue` 或 `recommend_value` 返回的值和字段名，分别注明平台默认或推荐。只有推荐值时，实际采用值待任务回执核实。用户已接受模型默认且能从该组合核实的，直接列入确认单，无需用户逐项重填。查询没有返回依据就标“待核”；两个字段冲突也保留差异。尤其是轮数未定时，不用估价命令自带的默认轮数替方案做决定。二次 LoRA 等场景若将参数锁定（`editable=false`），沿用锁定值并省略相应 flag。锁定值与用户硬性要求不一致、超参越界、配置缺失或 CLI 无法表达约定时，列出具体字段、允许值和可行调整，停在提交前。只有改变原方案需要用户决定。

## 预演同一份请求

用绑定原空间的 profile 执行原命令的 `--dry-run`。下面的例子已有两类 Files ID、任务名，并且方案明确指定轮数和批大小。只把本次明确指定且开放的参数写进命令。若预演请求还含未传入的字段，例如锁定的 `max_length`，逐项与本次参数查询的 `defaultValue` 核对，记录为 CLI 填入的平台默认值。其余沿用平台设置；若方案另有学习率等覆盖项，一并带入。

```bash
bl finetune text create --config "$profile" --base-model "$base_model" --training-type "$training_type" \
  --datasets "$train_file_ids" --validations "$validation_file_ids" --job-name "$job_name" \
  --n-epochs "$n_epochs" --batch-size "$batch_size" --dry-run --output json
```

核对 `action=finetune.create` 和 `body` 中的模型、方式、训练与验证文件、任务名及 `hyper_parameters`。CLI 在请求中会将 `sft-lora` 映射为 `efficient_sft`、`dpo` 映射为 `dpo_full`、`dpo-lora` 映射为 `dpo_lora`。文本预演只列拟显式发送的超参；全部沿用默认时，`hyper_parameters` 可以是 `{}`。把查询到的默认值单列，实际任务采用的值在获准提交后按任务 ID 查询。若输入是本地路径，核对 `pending_uploads` 中的路径和角色，并另查[有效条数与开训条件](../data/overview.md#检查开训条件)。预演成功只说明请求可按所示参数组装，不能证明文件已上传、样本数已达标或任务已受理。 [文本创建命令](https://help.aliyun.com/zh/model-studio/cli/finetune)

## 将预算与待提交配置逐项对齐

北京文本创建 API 将 `n_epochs`、`batch_size`、`max_length` 列为影响费用的必填项，目标 CLI 则允许预演省略。已确定且可编辑的三项按方案分别用 `--n-epochs`、`--batch-size`、`--max-length` 表达，再核对请求；模型锁定了其中某项时，记录锁定值和原组合采用该值的依据。仅有空的预演参数或一份推荐值时，不能据此核准硬预算或保证任务受理。[文本创建 API](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)

先核对报价的 profile、空间、模型、方式、数据与轮数，再对照 `hyper_parameters` 中的批大小、长度和视觉设置，以及原请求的混训编码、倍率。后付 MTU 核对规格、数量和预计小时区间。报价未覆盖的配置按同一方案重新估价；CPT 的固定切分和关闭混训仍要单列。[训练估价与预算上限](costs.md#估算本次文本训练费)

当模型、训练方式、数据、轮数和影响计费的假设都能对应，且同一范围内预计总额的上限不超过预算时，交付“按本次估算在预算内”，同时单列是否已获准提交。

例如，用户指定批大小 8，目标模型默认最大长度为 4096，报价用的是 16 和 8192。即使报价上限低于用户预算，也只能交付这组假设下的估价。列出差异；有覆盖本方案的计费 Token 上界和同单位单价时，据此核算并与预算比较，否则标记“本方案预算待核”，说明还缺哪项依据。轮数变化会改变总训练量；最大长度、有效训练数据及混训可能改变计费 Token。学习率等训练设置也要确认，但没有依据时不推断它会使费用增加多少。 [训练计费公式](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

## 交付一份提交前确认单

| 确认项 | 本次应展示的实值 |
| --- | --- |
| 目标与任务 | profile、站点/地域、工作空间、基模、训练方式、已定任务名和本次任务数。 |
| 输入和就绪状态 | 训练与显式验证各自的版本、Files ID 或待上传路径、有效条数及依据；采用自动切分或混训时注明约定。独立评测集留作训练后评分。 |
| 超参和预演 | 按“参数 / 将发送的值 / 沿用的模型设置 / 来源”列出关键项及全部覆盖项，写明预演是否与最后一次方案一致。 |
| 费用和预算 | 计费方式、单价及单位、用量区间、轮数、预计训练费用、预算上限，以及报价未覆盖的差异。多任务按本次授权数量核对总额。 |
| 授权与下一步 | 写明当前是只核对、待授权，还是已授权按这份方案提交。用户只要求核对时，交付确认单即结束。 |

能追溯到用户消息或审批原件的已有授权覆盖同一配置、任务数和预算，且用户要求执行时，文本任务按[创建文本训练任务](create.md)、音频图像视频按[对应模态的创建入口](methods/media.md)，沿用最终预演提交一次，保存任务 ID。RL 和 OPD 随各自方式指南交付可执行范围。关键值、数据或预算范围改变时，只就变化项重新确认。硬预算上限仍无法核实、报价超出授权，或用户尚未授权付费创建时，保持零上传、零创建；可继续做已获准的只读核对。
