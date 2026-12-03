# model training

百炼平台提供覆盖文本、图像、视频、语音及决策等多模态场景的模型训练能力，支持从监督微调（SFT）到强化学习（RL）、蒸馏（OPD）等全栈训练范式。训练流程以数据管理为起点，贯穿训练任务配置、执行与效果验证，最终产出可部署的定制化模型。所有训练均需在华北2（北京）地域进行，部分高级功能（如DPO/CPT/RL/OPD）需联系商务经理开通权限。

## 支持的模型与功能

百炼支持五大类训练方式，覆盖不同优化目标与数据形态：

- **SFT（监督微调）**：适用于指令对齐、业务流程学习与安全合规强化，支持文本生成、视觉理解、图生视频（首帧/首尾帧）、文生图、图生图等全场景；支持高效（LoRA）与全参训练；[千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md)和[微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)均基于此范式。
- **DPO（直接偏好优化）**：用于偏好对齐与幻觉抑制，仅支持文本生成场景，且**仅限北京地域**；数据格式为 `chosen`/`rejected` 对比样本，推荐数据量上百条 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)。
- **CPT（持续预训练）**：面向领域知识注入，需海量无标注文本（建议 ≥5000 万 Token），**仅限北京地域**。
- **RL（强化学习）**：通过奖励信号驱动策略自主进化，适用于数学推理、工具调用稳定性提升等场景；需自定义 Rollout 与 Reward 函数，[强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)详细说明其“生成-评分-优化”闭环。
- **OPD（蒸馏训练）**：实现大模型能力向小模型迁移，支持纯蒸馏（Model OPD）与带工具调用的 Agentic OPD；教师模型逐 token 提供概率分布作为监督信号，[OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md)明确其与传统蒸馏的本质区别。

> **注意**：文档36《模型调优简介》称“本文档仅适用于华北2（北京）地域”，但文档5《模型调优》首页未标注地域限制，而文档8《在控制台进行模型调优》流程图中明确指向北京控制台URL。实际所有训练功能均强制要求北京地域，其他地域控制台不显示对应入口，该信息存在表述不一致，应以控制台行为为准。

## 关键参数

训练任务的核心参数按层级组织：

- **基础配置**：任务名称（≤50字符）、优先级（L0–L3，影响调度顺序）、计费方式（Token计费或训练单元，API方式仅支持前者）。
- **模型配置**：
  - SFT/DPO/CPT：指定基础模型ID（如 `qwen3.8-27b`），SFT可选 `efficient_training=true` 启用LoRA。
  - RL：必须指定 `model`（学生模型）与 `teacher_model`（若启用Reward），并配置函数组件（Rollout/Reward）的Runtime资源（CPU/Memory/Disk）。
  - OPD：必须传入 `teacher_model` 参数触发蒸馏，`functions=None` 表示纯蒸馏，传入 `RolloutFunctionComponent` 则启用Agentic模式 [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)。
- **数据配置**：训练/验证数据集ID或文件路径（JSONL/ZIP），RL/OPD需通过 `rollout_extra` 字段透传参考答案等元信息。
- **超参配置**：SFT支持 `n_epochs`（千问）或 `max_steps`（万相）；RL支持 `num_rollouts_per_iteration`、`reward_weight`；OPD支持 `kl_loss_weight` 等。

## 使用方式

训练任务可通过控制台或API两种方式发起：

- **控制台流程**：  
  1. 在[数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data)创建并发布训练集（类型不可变更）；  
  2. 进入[模型调优](https://bailian.console.aliyun.com/cn-beijing/model/tuning)，点击“创建训练任务”，选择训练方式（SFT/DPO/CPT/RL/OPD）；  
  3. 配置模型、数据集、参数后提交。RL/OPD任务需提前完成函数开发与授权 [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md)。

- **API流程**（推荐自动化集成）：  
  1. 使用 `POST /api/v1/files` 上传训练数据（单文件≤300MB）；  
  2. 调用 `AgenticRL().run(...)` 提交任务（RL/OPD）或 `FineTuningClient().create(...)`（SFT/DPO/CPT）；  
  3. 通过 `get_job_status` 轮询状态。[使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)提供完整代码示例。

## 限制和注意事项

- **地域与权限**：全部训练功能**仅支持华北2（北京）地域**；DPO/CPT/OSS导入/云存储挂载/RL/OPD需额外开通权限，部分模型（如Qwen3.7-Plus）调优后部署需联系商务经理。
- **数据限制**：  
  - 训练集不可为空，创建后类型不可变更；  
  - 日志回流单次上限10万条，仅支持文本生成SFT；  
  - 数据清洗功能**仅支持SFT-文本生成训练集**，不支持SFT-图片理解或DPO训练集 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。
- **功能边界**：  
  - 模型压缩不可逆，压缩后模型不支持继续微调或二次压缩；  
  - 多模态评测任务（视觉理解/文生图等）**仅支持人工评估维度**，大模型评估与规则评估暂不可用 [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md)；  
  - CosyVoice调优产物为单音色独立模型，`voice` 参数固定为 `default`，不可切换音色 [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)


