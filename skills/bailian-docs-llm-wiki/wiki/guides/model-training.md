# model training

模型训练是百炼平台的核心能力之一，支持从监督微调（SFT）、直接偏好优化（DPO）、持续预训练（CPT）到强化学习（RL）和OPD蒸馏等全谱系训练范式。所有训练任务均基于统一的数据管理底座，依赖高质量训练集与评测集，并通过控制台或API进行配置与调度。训练结果可直接部署为推理服务，或进一步压缩以优化推理成本。

## 支持的模型与功能

百炼支持多模态、多任务的模型训练，覆盖文本生成、视觉理解、图生视频、语音合成等场景：

- **文本生成**：支持 SFT、DPO、CPT、RL 和 OPD 五种训练方式。Qwen3.8-27B 支持全部训练方式（含 CPT 全参），而 Qwen3.7-Plus-2026-05-26 仅支持 SFT 全参/高效训练 [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。
- **图像/视频生成**：万相（wan2.7-i2v 等）与千问图像模型（qwen-image-2.0）仅支持 SFT-LoRA 高效微调；图生视频模型（如 wan2.7-i2v）支持首帧/首尾帧两种训练模式 [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)。
- **语音合成**：Qwen-Audio-3.0-TTS-Flash 和 CosyVoice-v3-flash 均仅支持 SFT 高效微调，且必须使用北京地域 API Key [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)。
- **决策模型**：`decision-model-preview-2026-09-24` 专用于封闭集合分类/评分任务，支持微调，计费限时 0 元/千 token [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)。
- **强化学习与OPD**：RL 和 OPD 均需通过 SDK 编写函数组件（Rollout/Reward），但 OPD 提供“纯蒸馏”零代码路径（仅需 JSONL 数据 + `teacher_model` 参数）[OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md)。

> **注意**：文档 7 与文档 10 对 DPO/CPT 的地域支持描述一致（仅北京），但文档 4 明确日志回流在**北京与新加坡**均支持 DPO/CPT 训练集创建。实际训练任务提交时，DPO/CPT 训练仍仅限北京地域执行，新加坡仅支持日志回流数据导入，不可用于训练——此为功能边界差异，非矛盾。

## 关键参数

不同训练方式的关键参数差异显著，需严格匹配场景：

| 训练方式 | 核心参数 | 说明 | 来源约束 |
|----------|-----------|------|-----------|
| **SFT** | `n_epochs`（千问） / `max_steps`（万相）、`learning_rate`、`lora_rank` | 文本生成推荐 1000+ 样本；图像/视频需 ZIP 包含 `data.jsonl` + 图片/视频文件 | [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md) |
| **DPO** | `beta`（KL 散度权重）、`chosen/rejected` 字段 | 仅支持文本生成；推荐数据量上百条；不支持多模态输入 | [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) |
| **CPT** | `total_tokens`、`warmup_ratio` | 推荐数据量 ≥5000 万 [Token](../concepts/token.md)；纯文本 JSONL 格式 `{text: "..."}` | [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) |
| **RL** | `reward_function`、`rollout_extra`、`rollout_metrics` | 必须开发 Rollout 函数；Reward 可选；`rollout_extra.solution` 用于提供参考答案 | [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) |
| **OPD** | `teacher_model`、`functions=None`（纯蒸馏） | `teacher_model` 为必填项；纯蒸馏无需函数，Agentic OPD 需自定义 Rollout | [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md) |

## 使用方式

训练任务可通过控制台或 API 两种方式发起：

- **控制台流程**：进入 [模型调优](https://bailian.console.aliyun.com/cn-beijing/model/tuning) → 创建训练任务 → 选择训练方式（SFT/DPO/CPT/RL/OPD）→ 配置基础信息（任务名、优先级 L0–L3）→ 绑定训练集与模型 → 提交。SFT 支持高效/全参切换，DPO/CPT 仅显示于北京地域控制台。
- **API 流程**：需先通过 DashScope API 上传训练文件（`purpose="fine-tune"`），再调用 `/api/v1/jobs` 提交训练任务。RL 和 OPD 必须使用 `dashscope.finetune.agentic_rl.AgenticRL().run()` SDK 方法，支持 YAML 配置或运行时参数覆盖 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。
- **数据准备**：训练集必须提前在 [数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data) 中创建并发布。支持本地上传、OSS 导入（需 Bucket 标签 `bailian-datahub-access=read`）、日志回流（需 SLS 授权）和 API 上传四种方式 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)。

## 限制和注意事项

- **地域限制**：DPO、CPT、OSS 导入、云存储挂载、数据清洗/增强、模型压缩、基线评测等功能**仅在北京地域可用**；新加坡仅支持日志回流数据导入（见文档 4），不支持训练执行。
- **数据与格式**：训练集类型（训练集/评测集）创建后不可变更；SFT 多模态数据必须为 ZIP 包（含 `data.jsonl` + 媒体文件），而 DPO/CPT 仅接受纯文本 JSONL；日志回流单次上限 10 万条，需多次回流积累数据 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。
- **权限与配额**：RAM 子账号需被授予 `AliyunDashScopeFullAccess` 或最小化策略权限；API 上传单文件 ≤300MB，总文件数无硬限制但受账户配额约束；RL 训练按训练单元小时计费（IV型约 984 元/小时），提交前建议运行 `test_functions.py` 自检 [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)。
- **模型生命周期**：压缩后的模型不可继续微调或二次压缩；调优产出的模型可部署，但导入的 OSS 模型（如 LoRA）仅支持部署，不支持再训练 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

## 来源文档

- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)
- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md)


