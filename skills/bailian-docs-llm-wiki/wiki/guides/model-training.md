# model training

模型训练是百炼平台的核心能力之一，支持通过监督微调（SFT）、直接偏好优化（DPO）、持续预训练（CPT）、强化学习（RL）及OPD蒸馏等多种方式，对文本生成、多模态（视觉理解/图生图/图生视频）、语音合成等模型进行定制化能力增强。所有训练任务均需在华北2（北京）地域执行，且依赖高质量数据集与明确的训练目标。

## 支持的模型与功能

百炼支持多类模型的训练与调优：
- **文本生成模型**：Qwen3系列（如 `qwen3.8-27b`、`qwen3.6-flash-2026-04-16`）支持SFT全参/高效训练、CPT全参训练；DPO仅限北京地域，且部分新模型暂不支持（如 `qwen3.7-plus-2026-05-26` 仅支持SFT）[原文标题](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。
- **多模态模型**：万相（`wan2.7-image-pro`、`wan2.7-i2v`）和千问VL支持SFT-LoRA高效微调，覆盖文生图、图生图、图生视频（首帧/首尾帧）等场景[原文标题](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)。
- **语音合成模型**：`qwen-audio-3.0-tts-flash` 和 `cosyvoice-v3-flash` 支持SFT高效微调，但仅限北京地域，且需商务邀测开通[原文标题](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)。
- **决策模型**：`decision-model-preview-2026-09-24` 支持专属业务规则微调，输出分类/评分/是非判断，计费限时优惠。
- **强化学习（RL）与OPD蒸馏**：需联系商务经理开通，支持自定义Rollout/Reward函数，适用于工具调用、数学推理等复杂策略优化场景。

> **注意**：文档5中表格显示 `qwen3.7-plus-2026-05-26` 不支持CPT，但文档7的流程图及文字描述将CPT列为可选前置步骤，存在逻辑矛盾。实际以模型支持矩阵为准，该模型当前仅支持SFT。

## 关键参数

训练任务的关键配置包括：
- **训练方式**：SFT（指令微调）、DPO（偏好对齐）、CPT（领域知识注入）、RL（奖励驱动）、OPD（教师逐token蒸馏）。推荐递进顺序为 `CPT（可选）→ SFT → DPO（可选）→ RL/OPD（可选）` [原文标题](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。
- **数据量要求**：SFT建议上千条样本；DPO建议上百条；CPT需至少5000万Token；RL训练数据无固定下限，但需覆盖足够多样的策略轨迹。
- **地域与存储限制**：DPO、CPT、OSS导入、云存储挂载、日志回流（除新加坡外）均**仅支持北京地域**；评测集不支持OSS导入；训练集类型创建后不可变更。
- **超参数差异**：图像/视频模型微调中，万相按`max_steps`控制训练步数，千问按`n_epochs`控制轮数，二者超参含义不同。

## 使用方式

训练任务可通过控制台或API两种方式发起：
- **控制台**：进入[模型调优](https://bailian.console.aliyun.com/cn-beijing/model/tuning)页面，点击“创建训练任务”，选择训练方式（SFT/DPO/CPT/RL/OPD），配置基础信息（任务名、优先级）、模型、数据集、超参（如学习率、batch size）后提交。
- **API/命令行**：使用DashScope SDK或HTTP API上传数据文件（单文件≤300MB），再调用`AgenticRL().run()`等方法提交任务。API方式**仅支持按Token计费，不支持训练单元预付费/后付费** [原文标题](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。
- **数据准备**：训练集需提前在[数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data)中创建并发布，支持本地上传、OSS导入（需Bucket标签`bailian-datahub-access=read`）、日志回流、API上传四种方式；日志回流支持SFT/DPO/CPT，但单次上限10万条，且需先授权SLS服务角色。

## 限制和注意事项

- **地域强约束**：绝大多数训练能力（DPO/CPT/OSS导入/日志回流/数据清洗/模型压缩）**仅限华北2（北京）地域**，其他地域控制台不显示对应入口。
- **数据集不可变性**：数据集类型（训练集/评测集）、场景（文本生成/视觉理解等）创建后不可修改；切换类型会清空已上传文件。
- **版本与编辑限制**：已发布数据集版本不可编辑；仅历史草稿版本可删除或在线编辑；训练任务提交后不可修改参数。
- **安全与合规**：SFT是强化模型安全合规能力的有效手段，能将安全对齐目标写入参数，使模型主动拒绝高危请求并提供正面引导，优于纯Prompt工程或后处理过滤[原文标题](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)。
- **模型压缩限制**：压缩仅支持百炼平台微调产出的自定义模型，压缩后模型不可继续微调或二次压缩，且仅北京地域可用。
- **评测集特殊限制**：多模态评测任务（视觉理解/文生图/图生视频）**仅支持人工评估维度**，大模型评估与规则评估暂不开放。

## 来源文档

- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)
- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)


