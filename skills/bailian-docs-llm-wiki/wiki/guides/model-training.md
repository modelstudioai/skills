# model training

百炼平台的模型训练功能涵盖数据管理、多种微调策略（SFT/DPO/CPT/RL/OPD）、多模态模型调优及模型评测全链路。开发者可通过控制台、API 或 AI 编程助手 Skill 灵活选择训练方式，实现从数据清洗、模型训练到效果评估的闭环优化。本文档旨在梳理核心训练流程、关键参数配置及平台限制，帮助开发者高效完成模型定制。

## 1. 支持的模型与训练方式

百炼支持文本生成、视觉理解、图像生成、视频生成及语音合成等多种模型的调优。不同训练方式适用于不同的业务场景，且各方式的可用地域和模型范围存在差异。

### 1.1 文本生成模型调优
针对千问系列等大语言模型，平台提供五种主要训练方式：
*   **SFT (监督微调)**：通过指令数据增强模型特定任务能力，全地域支持。
*   **DPO (直接偏好优化)**：利用正负样本对进行偏好对齐，降低幻觉，仅北京地域支持。
*   **CPT (继续预训练)**：注入领域知识，需海量无标注数据，仅北京地域支持。
*   **RL (强化学习)**：通过奖励信号优化推理与决策能力，需自定义 Rollout 和 Reward 函数，仅北京地域支持。
*   **OPD (蒸馏训练)**：在线策略蒸馏，让学生模型在自身采样轨迹上对齐教师模型，仅北京地域支持。

> **注意**：新加坡（国际）地域目前仅支持 SFT 微调（高效训练与全参训练），不支持 DPO、CPT、RL、OPD 以及数据集挂载等功能。具体支持的模型列表请参见 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

### 1.2 多模态模型调优
*   **图像生成**：支持万相（wan2.7-image-pro 等）和千问图像生成模型的 SFT-LoRA 高效微调，用于定制特定风格或 IP 形象。
*   **视频生成**：支持万相图生视频模型（首帧/首尾帧）的 LoRA 微调，用于复现特定动作或特效。
*   **语音合成**：支持 Qwen-Audio-TTS 和 CosyVoice 模型的 SFT 调优，用于高还原度专属音色定制。CosyVoice 调优产物为独立部署的新模型，不支持声音复刻或设计功能切换。

## 2. 数据管理与格式规范

高质量的数据是模型训练成功的关键。百炼提供统一的数据管理功能，支持训练集和评测集的创建、版本管理及清洗增强。

### 2.1 数据集类型与导入
数据集分为**训练集**和**评测集**，创建后类型不可变更。支持以下导入方式：
*   **本地上传**：适合小批量数据，全地域支持。
*   **OSS 导入**：适合大批量数据，需在 Bucket 添加标签 `bailian-datahub-access=read`，仅北京地域支持。
*   **日志回流**：从 SLS 推理日志自动提取数据形成“推理→数据→微调”回路，仅北京和新加坡地域支持。
*   **API 上传**：通过 DashScope API 编程式上传，适合自动化集成。

详细的数据集创建与管理规则请参见 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)。

### 2.2 数据格式要求
不同训练方式对应不同的数据格式，构造错误将导致导入失败：
*   **SFT**：采用 ChatML 格式的 JSONL 文件，包含 `messages` 数组（system/user/assistant）。
*   **DPO**：JSONL 格式，每条数据需包含 `chosen` 和 `rejected` 字段以表示偏好对比。
*   **CPT**：纯文本 JSONL 格式，结构为 `{"text": "..."}`。
*   **RL/OPD**：JSONL 格式，包含 `messages` 和 `rollout_extra` 字段，其中 `rollout_extra` 可携带参考答案等业务数据供 Reward 函数使用。

建议下载控制台提供的数据模板进行准备。更多格式细节见 [调优数据格式与上传规则](../../raw/model-user-guide/model-training/model-data-overview/text-generation-tuning-data-upload-rules.md)。

### 2.3 数据清洗与增强
对于低质量或数据量不足的训练集，可使用“数据流”功能进行可视化清洗（如敏感信息打码、特殊内容移除）和增强。该功能目前仅适用于华北2（北京）地域，且暂不支持 API 调用。

## 3. 使用方式与关键参数

开发者可根据需求选择控制台、API 或 AI 编程助手三种途径发起训练。

### 3.1 控制台操作
在百炼控制台“模型调优”页面创建任务时，需配置以下关键参数：
*   **训练方式**：选择 SFT/DPO/CPT/RL/OPD。
*   **基础模型**：选择待微调的基座模型。
*   **超参数**：包括学习率、批次大小、训练轮数（Epochs）或步数（Steps）。例如，图像生成模型中，万相按 `max_steps` 控制，千问按 `n_epochs` 控制。
*   **优先级**：设置 L0-L3 四级优先级，影响任务调度顺序。

### 3.2 API 与命令行
通过 HTTP API 或 Shell 命令提交训练任务，适合集成到 CI/CD 流程。
*   **前提条件**：已获取 API Key，子账号需授予相应权限。
*   **计费说明**：API 创建的训练任务仅支持按 Token 计费，不支持使用模型训练单元（预付费/后付费）。如需使用训练单元，必须通过控制台创建。
*   **RL/OPD 开发**：需安装离线 SDK，编写并测试 Rollout/Reward 函数组件，通过 `AgenticRL().run()` 一步完成注册、上传与提交。

### 3.3 AI 编程助手 Skill
在 Qoder、Claude Code 等助手中安装 `bailian-ft` Skill，可通过自然语言对话完成全流程微调。Skill 会自动估算费用并在执行产生费用的动作前请求确认。此方式适合快速原型验证和非专业开发者。

## 4. 模型评测与压缩

训练完成后，需通过评测量化模型效果，并可选地进行压缩以降低部署成本。

### 4.1 模型评测
支持**自定义评测**和**基线评测**两种方式：
*   **自定义评测**：使用用户数据集和自定义维度（大模型评估、规则评估、人工评估）。多模态任务目前仅支持人工评估维度。
*   **基线评测**：内置通用知识、数学、代码等标准数据集，快速评估模型基础能力，仅北京地域可用。

评测结果支持 Pass@K 统计和多任务对比，可用于选型决策或验证调优效果。详见 [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md)。

### 4.2 模型压缩
模型压缩特指量化技术，将全精度微调模型转为低精度版本，降低部署 MU 规格和成本。
*   **限制**：仅北京地域可用；仅支持百炼平台微调产出的自定义模型；压缩不可逆，压缩后模型不支持继续微调或二次压缩。
*   **流程**：模型调优 → 模型压缩 → 模型部署。

## 5. 限制与注意事项

*   **地域差异**：大部分高级训练功能（DPO, CPT, RL, OPD, OSS 导入, 模型压缩, 基线评测）仅在**华北2（北京）**地域可用。新加坡地域功能受限较多。
*   **数据量建议**：SFT 建议上千条数据，DPO 建议上百条，CPT 建议至少 5000 万 Token。
*   **不可逆操作**：数据集类型创建后不可变更；已发布版本不可编辑；模型压缩后不可回退。
*   **权限要求**：使用 RAM 子账号时，需提前授予模型调用、训练和部署权限。
*   **费用提示**：RL 训练按训练单元小时计费，成本较高，提交前务必完成自检；API 上传数据可能产生存储和流量费用。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [调优数据格式与上传规则](../../raw/model-user-guide/model-training/model-data-overview/text-generation-tuning-data-upload-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [使用百炼微调 Skill 进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/use-bailian-ft-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-ft-skill)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)


