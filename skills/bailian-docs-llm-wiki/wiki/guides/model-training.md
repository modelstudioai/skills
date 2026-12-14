# model training

阿里云百炼平台提供全链路的模型训练能力，涵盖文本生成、多模态（视觉/图像/视频）、语音合成及决策模型的微调与优化。支持 SFT、DPO、CPT、RL 和 OPD 五种核心训练方式，并配套完善的数据管理、清洗增强、日志回流及评测体系，帮助开发者高效构建垂直领域专属模型。

## 支持的模型与训练场景

百炼平台针对不同模态和业务需求，提供了差异化的模型调优支持。具体支持的模型列表及训练方式可用性需参考官方文档，因为不同地域（如华北2-北京与新加坡）的支持范围存在显著差异。

*   **文本生成模型**：支持千问系列（Qwen3.8, Qwen3.7 Plus, Qwen3.5 等）。主要训练方式包括 SFT（监督微调）、DPO（直接偏好优化）、CPT（持续预训练）、RL（强化学习）和 OPD（在线策略蒸馏）。其中 DPO、CPT、RL、OPD 目前仅支持华北2（北京）地域 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)。
*   **多模态模型**：
    *   **视觉理解**：支持图片/视频输入的理解任务微调。
    *   **图像生成**：支持万相（Wan）和千问图像生成模型的 LoRA 微调，用于定制特定风格或 IP 形象 [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)。
    *   **视频生成**：支持基于首帧或首尾帧的图生视频模型微调，用于复现特定特效或动作 [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)。
*   **语音合成模型**：支持 Qwen-Audio-TTS 和 CosyVoice 模型的音色定制微调，需准备同一说话人的高质量录音数据 [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)。
*   **决策模型**：针对分类、评分等非生成式任务，支持 `decision-model-preview` 系列的微调，适用于工单分流、内容审核等高频决策场景 [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)。

> **注意**：新加坡（国际）地域目前仅支持文本生成模型的 SFT 微调（高效训练与全参训练），不支持 DPO、CPT、RL、OPD 以及数据集挂载等功能。请根据业务所在地域选择可用的训练方式 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

## 关键参数与数据要求

训练效果高度依赖数据质量与超参数配置。以下是各训练方式的核心参数建议和数据规格：

### 1. 训练方式选型与数据量
| 训练方式 | 用途 | 推荐数据量 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **SFT** | 指令跟随、特定任务能力提升 | 上千条 | 客服机器人、代码助手、工具调用 |
| **DPO** | 偏好对齐、降低幻觉 | 上百条 | 安全合规、回答风格优化 |
| **CPT** | 领域知识注入 | ≥ 5000 万 Token | 金融、医疗、法律等专业领域 |
| **RL** | 推理与决策能力优化 | 视任务而定 | 数学解题、复杂 Agent 交互 |
| **OPD** | 低成本继承强模型能力 | 视任务而定 | 小模型对齐大模型表现 |

*   **SFT/DPO/CPT 递进关系**：这三种方式不互斥，通常遵循 `CPT（可选）→ SFT → DPO（可选）` 的流程。CPT 补知识广度，SFT 学做事规范，DPO 做得更好 [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。
*   **RL 与 OPD 特殊性**：RL 需要开发 Rollout（轨迹生成）和 Reward（评分）函数；OPD 需要指定教师模型，通过 KL 散度最小化实现逐 token 蒸馏 [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)。

### 2. 数据格式规范
*   **文本生成**：
    *   SFT/DPO：采用 ChatML 格式的 JSONL 文件。SFT 包含 `messages` 数组；DPO 额外包含 `chosen` 和 `rejected` 字段 [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)。
    *   CPT：纯文本 JSONL，每行包含 `{text}` 字段。
    *   RL/OPD：JSONL 格式，包含 `messages` 和 `rollout_extra`（用于存储参考答案或元数据）。
*   **多模态**：
    *   图像/视频生成：通常使用 ZIP 包，包含 `data.jsonl` 和对应的媒体文件。
    *   语音合成：需 WAV 录音文件及对应的转写文本，建议录音总时长超过 30 分钟，采样率 ≥ 16kHz [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)。

### 3. 关键超参数
*   **优先级**：控制台创建任务时可选择 L0-L3 四级优先级，影响调度顺序。
*   **计费模式**：API 创建的训练任务仅支持按 Token 计费；控制台支持使用模型训练单元（预付费/后付费）。
*   **RL 资源配置**：Rollout 和 Reward 函数运行在云端 FC 环境中，生产环境建议 `memory_size >= 4096 MB`，并根据并发需求调整 CPU 和实例数 [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md)。

## 使用方式

百炼提供三种主要的训练入口，开发者可根据自动化程度和可视化需求选择：

1.  **控制台操作**：
    *   适合初次尝试或需要观察训练曲线、可视化报表的场景。
    *   流程：创建数据集 → 导入数据 → 创建训练任务 → 监控进度 → 部署模型。
    *   支持所有训练方式（受地域限制），并提供数据清洗、增强等辅助功能 [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

2.  **API / CLI 编程集成**：
    *   适合脚本化、CI/CD 集成或大规模自动化训练。
    *   通过 DashScope API 上传文件并创建微调任务。
    *   RL 和 OPD 训练强烈推荐使用 Python SDK (`dashscope.finetune`) 进行函数注册和任务提交，以支持复杂的自定义逻辑 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

3.  **AI 编程助手 Skill (bailian-ft)**：
    *   在 Qoder、Claude Code 等助手中通过自然语言对话完成全流程。
    *   自动处理数据准备、超参估算、费用确认及训练提交，适合快速原型验证 [使用百炼微调 Skill 进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/use-bailian-ft-skill.md)。

## 限制与注意事项

*   **地域限制**：
    *   **华北2（北京）**：功能最全，支持所有训练方式、OSS 导入、云存储挂载、基线评测及模型压缩。
    *   **新加坡**：仅支持文本生成 SFT 微调，不支持 DPO/CPT/RL/OPD、OSS 导入及基线评测。
    *   **其他地域**：部分高级功能可能不可用，请以控制台实际显示为准。

*   **数据管理约束**：
    *   数据集类型（训练集/评测集）创建后**不可变更**。
    *   已发布版本不可编辑，仅历史草稿可修改或删除。
    *   切换训练场景或方式会清空已上传文件，请谨慎操作 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)。

*   **模型压缩与部署**：
    *   模型压缩（量化）仅支持华北2（北京）地域，且仅针对百炼平台微调产出的自定义模型。
    *   压缩操作**不可逆**，压缩后的模型不支持继续微调或二次压缩 [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)。

*   **成本与性能**：
    *   RL 训练涉及函数计算资源消耗，若未正确配置 Runtime 可能导致超时或失败。建议在正式提交前使用 Demo 包中的 `test_functions.py` 进行本地冒烟测试 [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)。
    *   日志回流功能开启后，SLS 将持续产生存储和读写费用，不再需要时应及时关闭审计和推理日志 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。

## 来源文档

- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [使用百炼微调 Skill 进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/use-bailian-ft-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-ft-skill)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)


