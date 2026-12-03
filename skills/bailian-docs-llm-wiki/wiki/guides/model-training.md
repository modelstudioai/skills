# model training

百炼平台提供覆盖文本、图像、视频、语音及决策模型的全栈训练能力，支持从数据管理、模型调优（SFT/DPO/CPT/RL/OPD）、评测验证到压缩部署的完整闭环。所有训练任务均基于统一的数据管理底座，并严格遵循地域与权限约束，北京地域为当前主要训练支持区域。

## 支持的模型与功能

百炼支持多模态模型的端到端训练，涵盖五大类核心能力：

- **文本生成**：支持 Qwen3 系列（如 `qwen3.8-27b`、`qwen3.6-flash-2026-04-16`）的 SFT 全参/高效训练、DPO（仅北京）、CPT（仅北京）及 RL/OPD；其中 RL 训练需联系商务经理开通 [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)。
- **图像生成**：万相（`wan2.7-image-pro`）与千问图像模型（`qwen-image-2.1-pro`）支持 SFT-LoRA 高效微调，适用于文生图、图生图场景 [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)。
- **视频生成**：万相图生视频模型（`wan2.7-i2v`、`wan2.2-kf2v-flash`）支持基于首帧或首尾帧的 SFT-LoRA 微调 [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)。
- **语音合成**：Qwen-Audio-TTS（`qwen-audio-3.0-tts-flash`）与 CosyVoice（`cosyvoice-v3-flash`）支持 SFT 高效微调，但均为邀测功能，需联系商务经理开通 [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)。
- **决策模型**：`decision-model-preview-2026-09-24` 支持专属业务规则微调，适用于工单分流、内容审核等封闭集合高频决策场景 [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)。

> **注意**：文档 7 中表格显示 `qwen3.7-plus-2026-05-26` 不支持 CPT 全参训练，但文档 9 明确指出 CPT 适用于“提升模型在特定行业的表现”，且文档 2 表格中 CPT 的站点可用性为“北京地域”。结合文档 8 “地域可用性”说明“CPT、OSS 导入、云存储挂载仅支持北京地域”，可确认 CPT 在北京地域对部分模型可用，该表格属模型级兼容性限制，非地域功能缺失。

## 关键参数

训练任务的关键配置分为数据、模型与超参三类：

- **数据参数**：训练集必须为已发布版本；数据格式严格按训练方式区分——SFT 使用 ChatML 格式 JSONL，DPO 使用 `chosen/rejected` 字段 JSONL，CPT 使用纯文本 `{text}` JSONL，RL 使用含 `rollout_extra` 的 JSONL，OPD 使用含 `messages` 和 `rollout_extra.solution` 的 JSONL [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)。
- **模型参数**：必须指定基础模型 ID（如 `qwen3.5-9b`）；OPD 额外必填 `teacher_model`（如 `qwen3.5-397b-a17b`）；RL 必须配置 `RolloutFunctionComponent`；任务类型（如 `text-generation`）需与评测集场景严格匹配，否则控制台置灰不可选 [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md)。
- **超参与资源**：SFT 可选 `n_epochs`（千问）或 `max_steps`（万相）；RL/OPD 通过 `AgenticRL().run()` 配置 `cpu`/`memory_size` 等 Runtime 参数；所有训练单元计费以 IV 型为基准（如 RL 推荐 `IV型训练单元 * 40`）[强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)。

## 使用方式

训练流程遵循“数据准备 → 任务提交 → 状态观测 → 模型部署”四步法：

- **数据准备**：在[数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data)中创建训练集，选择类型（SFT/DPO/CPT 等）、场景（文本生成/视觉理解等），并通过本地上传、OSS 导入（需 Bucket 标签 `bailian-datahub-access=read`）或日志回流（需 SLS 审计日志+推理日志双授权）导入数据 [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)。
- **任务提交**：
  - *控制台*：进入[模型调优](https://bailian.console.aliyun.com/cn-beijing/model/tuning)，点击“创建训练任务”，选择训练方式（SFT/DPO/CPT/RL/OPD），填写模型、数据集、超参后提交。
  - *API*：使用 DashScope API 上传文件（`purpose="fine-tune"`），再调用 `AgenticRL().run()` 提交（RL/OPD）或 `FineTuningClient().create_job()`（SFT/DPO/CPT）[使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。
- **状态观测**：训练中通过控制台“任务详情”页查看日志、指标（如 RL 的 Reward 趋势、OPD 的蒸馏损失）；启用 Tracing 需在 `requirements.txt` 添加 OpenTelemetry 依赖并添加 `@observe_processor` 装饰器 [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md)。
- **模型部署**：训练完成后，Checkpoint 自动发布至“我的模型”，可一键部署为在线 API 服务；若需降本，可对微调模型执行量化压缩（仅北京地域，不支持二次压缩）[模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)。

## 限制和注意事项

- **地域限制**：DPO、CPT、RL、OPD、OSS 导入、云存储挂载、日志回流（除新加坡外）、基线评测、模型压缩等功能**仅在北京地域（华北2）可用**；新加坡仅支持日志回流与部分模型调优 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。
- **数据与模型约束**：数据集类型（训练集/评测集）创建后不可变更；训练集不支持空数据集；RL/OPD 数据量无明确下限，但文档 2 建议 SFT 数据量“上千条”、DPO“上百条”、CPT“5000万 Token”；Qwen3.7-Plus 等特定模型不支持 CPT 全参训练，属模型级限制。
- **权限与配额**：API 调用需 RAM 子账号具备 `AliyunBailianFullAccess` 或最小化权限策略；日志回流单次上限 10 万条；API 上传单文件最大 300MB；强化学习按训练单元小时计费（如 IV 型 24 实例约 984 元/小时），提交前务必完成 [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) 以规避高成本错误。
- **安全与合规**：零代码 SFT 可强化模型安全合规能力，通过高质量指令数据（含系统设定、用户提问、合规回答）使模型主动拒绝有害请求 [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md)


