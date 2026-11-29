# fine tuning

百炼平台的 fine tuning 是面向特定业务场景提升模型效果的核心能力，支持文本生成、语音合成、图像/视频生成及决策模型等多种模态。它通过有监督微调（SFT）、继续预训练（CPT）、直接偏好优化（DPO）、强化学习（RL）和在线策略蒸馏（OPD）等多种训练范式，在保留基础模型通用能力的同时，精准注入领域知识、对齐人类偏好、抑制幻觉并降低推理延迟。所有调优任务均需在华北2（北京）地域执行，且多数高级功能（如 DPO、CPT、RL、OPD）需联系商务经理开通邀测权限。

## 支持的模型/功能

百炼支持多模态、多任务的 fine tuning，覆盖文本、语音、图像、视频及结构化决策场景：

- **文本生成模型**：支持 Qwen3 系列主流模型（如 `qwen3.8-27b`、`qwen3.5-9b`、`qwen3-32b`），训练方式包括 SFT（全参/高效）、CPT、DPO 和 RL。其中 `qwen3-32b` 是目前唯一支持全部五种训练方式（SFT/DPO/CPT/RL/OPD）的模型 [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。Qwen3.7-Plus-2026-05-26 仅支持 SFT 全参训练，且调优后部署需联系商务经理。
  
- **语音合成模型**：支持 `qwen-audio-3.0-tts-flash` 和 `cosyvoice-v3-flash` 的 SFT 高效微调，用于定制专属音色。两者均仅限华北2（北京）地域，且为邀测功能 [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)。

- **图像/视频生成模型**：万相（Wan）与千问图像模型（`wan2.7-image-pro`、`qwen-image-2.0`）支持 SFT-LoRA 高效微调，用于定制风格、IP形象或特效；万相视频模型（`wan2.7-i2v` 等）同样仅支持 SFT-LoRA [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md)。

- **决策模型**：`decision-model-preview-2026-09-24` 专用于封闭集合的分类、评分与是非判断，仅支持 SFT 高效训练，不支持全参 [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md)。

> **注意**：文档 2 中表格显示 `Qwen3.7-Plus-2026-05-26` 不支持 SFT 高效训练，但文档 4 的“全参训练与高效训练”小节明确指出“如果模型支持全参训练，请优先选择全参训练”，暗示其高效训练能力可能受限或未开放。实际使用中应以控制台可选配置为准，该模型高效训练选项不可见即视为不支持。

## 关键参数

不同训练方式的关键参数差异显著，开发者需按需配置：

- **通用超参**：`learning_rate`（默认 `1e-5`）、`n_epochs`（SFT/DPO 默认 `3`）、`batch_size`（范围 `[1, 1024]`）、`max_steps`（万相图像微调专用）。所有参数均以控制台或 API 实际可配项为准，非所有模型均支持全部参数调节。

- **SFT/DPO/CPT 数据格式参数**：
  - SFT：`messages` 数组（ChatML 格式），支持 `system`/`user`/`assistant` 角色及可选 `loss_weight`（Qwen3.5+ 支持）；
  - DPO：`chosen`/`rejected` 字段对比样本；
  - CPT：纯文本 `{text}` JSONL；
  - RL：`rollout_extra` 透传参考答案，`AgentOutput` 携带 `reward_score` 或 `rollout_metrics`；
  - OPD：`rollout_extra.solution` 存储标准答案供 Reward 评分 [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md)。

- **RL/OPD 特有参数**：RL 需配置 `mtu_capacity`（训练单元数量），必须严格等于 `nnodes_rollout × n_gpus_rollout + nnodes_training × n_gpus_training`；OPD 必须指定 `teacher_model`，且 `functions=None` 表示纯蒸馏，`functions=[RolloutComponent]` 表示 Agentic OPD [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md)。

## 使用方式

fine tuning 可通过控制台或 API 两种方式发起，推荐新用户从控制台入手：

- **控制台流程**：进入[模型调优](https://bailian.console.aliyun.com/cn-beijing/model/tuning) → “创建训练任务” → 选择训练方式（SFT/DPO/CPT/RL/OPD）→ 选择模型 → 配置超参 → 上传/选择数据集 → 提交。控制台实时显示任务摘要，并支持查看日志与快照 [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

- **API 流程**：先调用 `/api/v1/files` 上传数据（`purpose="fine-tune"`），再调用 `/api/v1/fine-tunes` 创建任务。RL 和 OPD 需使用 `dashscope.finetune.agentic_rl.AgenticRL().run()` SDK 方法，自动完成函数注册、数据上传与任务提交 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

- **特殊场景**：
  - 安全合规强化：使用零代码 SFT，通过 system/user/assistant 三元组构造拒绝有害请求的样本 [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md)；
  - 决策模型：控制台仅支持高效训练，且训练方式固定为 SFT，无需选择 [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md)。

## 限制和注意事项

- **地域与权限**：绝大多数 fine tuning 功能（DPO、CPT、RL、OPD、语音/图像/视频微调）仅在华北2（北京）地域可用，且需开通对应邀测权限。子账号需被授予 `AliyunBailianFullAccess` 或最小化自定义权限策略。

- **数据与资源限制**：
  - SFT/DPO/CPT 数据单文件上限 200 MB（API 上传为 300 MB），总存储配额 100 GB；
  - RL 训练按 MTU 小时计费（IV 型约 41 元/小时/实例），任务启动后即开始计费，建议提交前务必完成[强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md)；
  - 模型压缩仅支持华北2（北京）地域，且仅限百炼微调产出的自定义模型，压缩后不可再微调 [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md)。

- **关键约束**：
  - 数据集类型（训练集/评测集）创建后不可变更；已发布版本不可编辑；
  - RL/OPD 的函数组件（Rollout/Reward）必须使用 `@observe_processor` 装饰器接入 Tracing，否则无法在控制台观测指标；
  - CosyVoice 调优产物为单音色独立模型，`voice` 参数强制为 `default`，不再支持声音复刻或指令控制 [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md)。

- **推荐实践顺序**：`CPT（可选）→ SFT → DPO（可选）→ RL/OPD（可选）`，形成递进式能力增强链路，避免跳过基础微调直接使用高阶方法。

## 来源文档

- [千问模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model.md)
- [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)
- [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md)
- [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)
- [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md)
- [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md)
- [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md)
- [语音合成模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model.md)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)
- [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md)
- [强化学习](../../raw/model-user-guide/fine-tuning/rl-overview.md)
- [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md)
- [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md)
- [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-config-monitoring.md)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)
- [OPD 蒸馏训练](../../raw/model-user-guide/fine-tuning/opd-overview.md)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-overview.md)
- [Model OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-model-development-guide.md)
- [Agentic OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-agentic-development-guide.md)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/opd-overview/opd-observable-config.md)
- [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md)
- [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md)


