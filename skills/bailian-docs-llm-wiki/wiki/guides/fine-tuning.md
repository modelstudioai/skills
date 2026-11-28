# fine tuning

fine tuning 是百炼平台提供的模型定制能力，允许用户基于自有数据对基础大模型进行增量训练，从而适配特定业务场景。该能力覆盖文本生成、图像/视频生成、语音合成、决策建模等多种模态，支持全参数微调、LoRA 等高效训练策略。所有 fine tuning 任务均通过 API 或控制台提交，并由平台统一调度训练资源。

## 支持的模型与功能

当前支持 fine tuning 的模型类型包括：  
- 文本生成类（如 Qwen 系列）：支持指令微调、领域适配、风格迁移等；  
- 多模态生成类：图像生成（[图像生成模型调优](../../raw/fine-tuning/wan-image-generation-finetune-guide.md)）、视频生成（[视频生成模型调优](../../raw/fine-tuning/wan-video-generation-finetune-guide.md)）、语音合成（[语音合成模型调优](../../raw/fine-tuning/fine-tune-speech-synthesis-model.md)）；  
- 决策与强化学习类：决策模型微调、RLHF 流程、OPD 蒸馏训练等（详见 [强化学习](../../raw/fine-tuning/rl-overview.md) 和 [OPD 蒸馏训练](../../raw/fine-tuning/opd-overview.md)）。  
> **注意**：部分文档中提及的“全量参数微调”在 v2.3+ 版本中已默认禁用，仅开放 LoRA、QLoRA 及适配器融合训练，具体以 [千问模型调优](../../raw/fine-tuning/fine-tune-text-generation-model.md) 中的最新配置说明为准。

## 关键参数

- `model_id`：必须为平台发布的可微调模型 ID（如 `qwen2-7b-chat`），不可使用自定义 checkpoint 路径；  
- `training_type`：取值为 `lora`（默认）、`qlora` 或 `full`（需白名单申请）；  
- `learning_rate`：推荐范围 `1e-5 ~ 5e-4`，LoRA 场景建议设为 `2e-4`；  
- `max_steps` / `num_epochs`：二者互斥，优先使用 `max_steps` 控制训练长度；  
- `lora_rank`：LoRA 低秩矩阵维度，常用值为 `8`、`16`、`32`，过高易过拟合。

## 使用方式

1. 准备符合格式要求的训练数据集（JSONL 格式，字段名依任务类型而定，如 `text`、`image_url`、`audio_path`）；  
2. 通过 `/v1/fine_tunes` API 提交训练任务，或在控制台「模型调优」页上传数据并配置参数；  
3. 训练完成后，系统自动评估并生成可部署的 `fine_tuned_model_id`，支持直接用于推理 API 调用。  
详细操作步骤请参考 [千问模型调优](../../raw/fine-tuning/fine-tune-text-generation-model.md) 中的端到端示例。

## 限制和注意事项

- 单次训练最大时长为 72 小时，超时任务将被强制终止；  
- 数据集大小上限为 100 GB（压缩后），单文件不超过 10 GB；  
- 微调后的模型不支持导出权重，仅限百炼平台内推理调用；  
- 同一 `model_id` 下最多保留 5 个活跃微调版本（含运行中、已完成、失败状态），超出需手动清理；  
- 图像/视频类微调暂不支持自定义分辨率输入，须严格遵循 [图像生成模型调优](../../raw/fine-tuning/wan-image-generation-finetune-guide.md) 中指定的预处理规范。

## 来源文档

- [模型调优](../../raw/model-user-guide/fine-tuning.md)


