# model training

百炼平台的模型训练能力覆盖数据管理、模型调优（SFT/DPO/CPT/RL/OPD）、模型评测、模型压缩与模型管理的完整链路。开发者可通过控制台、HTTP API/CLI、离线 SDK 或 AI 编程助手 Skill 提交训练任务，训练产物发布到「我的模型」后部署为推理服务。除文本生成外，平台还支持图像生成、视频生成、语音合成与决策模型的微调。

## 训练方式与适用范围

五种训练方式递进而非互斥，推荐顺序为 `CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，详见 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

| 训练方式 | 用途 | 推荐数据量 | 地域 |
| --- | --- | --- | --- |
| SFT | 监督微调，增强指令跟随；支持全参 / 高效（LoRA） | 上千条 | 全部地域 |
| DPO | 偏好对齐，引入负反馈降低幻觉 | 上百条 | 仅北京 |
| CPT | 无标注数据继续预训练，注入领域知识 | ≥ 5000 万 Token | 仅北京 |
| RL | 奖励信号驱动策略优化，提升推理与决策 | 见 RL 专篇 | 仅北京 |
| OPD | 在线策略蒸馏，教师模型逐 token 监督学生模型 | 见 OPD 专篇 | 仅北京 |

各模态的支持情况：

- **文本生成 / 视觉理解**：千问系列，支持 SFT/DPO/CPT/RL/OPD，具体模型 code 与训练方式矩阵见 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。SFT 支持图片/视频输入、function calling 与深度思考；DPO 仅支持文本与深度思考；CPT 仅纯文本。
- **图像生成**：`wan2.7-image`、`wan2.7-image-pro`、`qwen-image-2.0/2.0-pro`（北京 + 新加坡）、`qwen-image-2.1-turbo/pro`（北京），仅 SFT-LoRA，见 [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)。
- **视频生成**：`wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`（首帧）；`wan2.2-kf2v-flash` 与 `wan2.7-i2v`（首尾帧），仅北京、仅 SFT-LoRA，见 [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)。
- **语音合成**：`cosyvoice-v3-flash`（`efficient_sft`）与 `qwen-audio-3.0-tts-flash`（`sft`，邀测），均仅北京、仅 API。
- **决策模型**：`decision-model-preview-2026-09-24`，输出分类/评分/是非判断及概率，不生成文本，需联系商务经理开通，见 [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)。

> **注意**：RL、OPD、Qwen-Audio-TTS 调优、决策模型微调、全参模型 OSS 导入均属白名单/邀测功能，需联系商务经理或客户经理开通；不同训练方式支持的模型列表不同，以控制台实际展示为准。

## 数据管理

数据集分为**训练集**与**评测集**，**类型创建后不可变更**。训练集支持文本生成、视觉理解、文生图片、图生图片、图生视频（首帧/首尾帧）、模型决策等 7 种场景。规格与限制见 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)：

- 名称 ≤ 50 字符，描述 ≤ 200 字符；不支持创建或发布空数据集；数据集数量与导入数据量无上限。
- 导入方式：本地上传、从 OSS 导入（需给 Bucket 打标签 `bailian-datahub-access=read`，评测集不支持）、日志回流；API 上传为独立通道，不在创建表单中。
- 切换类型、场景或训练方式会清空已上传文件；已发布版本不可再编辑。

数据格式（详见 [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)）：

| 训练方式 | 文件格式 |
| --- | --- |
| SFT 文本生成 | `jsonl`，ChatML `messages` 多轮结构 |
| SFT 多模态 | `zip`（`data.jsonl` + 图片/视频文件） |
| DPO | `jsonl`，`chosen` / `rejected` 偏好对 |
| CPT | `jsonl`，纯文本 `{"text": ...}` |
| RL / OPD | `jsonl`，`messages` + `rollout_extra`（如 `solution` 存标准答案），经 SDK 上传 |
| 评测集 | `xlsx`（prompt&completion）/ `jsonl`（ChatML-messages），多模态为 Zip |

辅助能力：

- **数据清洗与增强**：可视化数据流画布，支持特殊内容移除、敏感信息打码等十种清洗算子；仅北京地域、仅 SFT-文本生成训练集，暂无 API，见 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。法律、医学、文学等专业文本不建议清洗。
- **日志回流**：将 SLS 推理日志转为 JSONL 数据集，训练集仅支持 SFT-文本生成，单次上限 10 万条，可多次回流到同一数据集的不同版本。需按序开通审计日志 → 推理日志（关闭时反序），见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。

> **注意**：训练集提交后**立即发布**，不再支持存为草稿；部分文档仍描述"草稿版本可在线编辑或删除"，该说法仅适用于历史创建的草稿版本。

## 关键参数

**通用训练配置**（控制台，见 [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)）：

- `训练方式`：SFT / DPO / CPT / RL / OPD；SFT 可再选高效训练或全参训练。
- `任务优先级`：L0 > L1 > L2 > L3，影响调度顺序。
- `计费方式`：按 Token 计费或模型训练单元（预付费/后付费）。

**图像/视频生成**：万相按训练步数 `max_steps` 控制，千问图像按训练轮数 `n_epochs` 控制；首尾帧视频训练通过超参 `task_type=kf2v` 切换。

**RL / OPD**（SDK，见 [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)）：

- 配置优先级：`__init__()` < YAML < `run()` / `submit_job()` 运行时参数。
- `model` 为学生模型，传入 `teacher_model` 即触发 OPD 蒸馏。
- `functions`：纯 Model OPD 必须传 `None`（不可传空列表 `[]`）；传 Rollout 组件即为 Agentic OPD；Reward 组件可配 `weight`、`timeout`。
- Runtime：生产环境 `memory_size >= 4096`，可配 `cpu`、`disk_size`、`concurrency`、`capacity` 及扩缩容阈值。
- RL 函数组件：Rollout（必须）、Reward（可选，可多个）、Group Reward（可选），通过 `AgentOutput`（`messages` / `reward_score` / `rollout_extra` / `rollout_metrics`）传递数据，返回必须设置 `TaskStatus.SUCCESS` 或 `FAILED`，见 [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md)。
- 可观测：基于 OpenTelemetry，添加 `@observe_processor` / `@observe_llm` / `@observe_tool` 等装饰器后导出到 ARMS，在控制台查看轨迹与指标。

**语音合成**：Qwen-Audio-TTS 每任务仅一位说话人，录音总时长必须 > 30 分钟（建议 1~10 小时、≥150 段、每段 2~30 秒、≥16 kHz），风格指令填入 `tts_instruction`；CosyVoice 训练数据必须同一发音人，产物为单音色独立模型，调用时 `voice` 固定为 `default`，不支持 `instruction` 参数。

## 使用方式

1. **控制台**：模型调优页 → 创建训练任务 → 选择训练方式与数据集 → 配置超参 → 提交 → 发布 Checkpoint 到「我的模型」→ 部署。适合需要观察训练曲线与可视化报表的场景。
2. **API / CLI**：先 `POST https://dashscope.aliyuncs.com/api/v1/files`（`purpose="fine-tune"`）上传文件，再创建训练任务，见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。新加坡地域基础地址为 `https://dashscope-intl.aliyuncs.com`。
3. **离线 SDK**：RL / OPD 通过 `AgenticRL().run(...)` 一步完成函数注册、数据上传与任务提交；`run()` 为异步方法，需包在 `asyncio.run(main())` 中执行。提交前建议按 [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) 完成"免费本地校验 → 远程函数测试 → 立即取消的冒烟提交"三级检查。
4. **微调 Skill（bailian-ft）**：在 Qoder / Claude Code / Codex 中用自然语言完成全流程，需百炼 CLI ≥ 2.16.0、Node.js ≥ 18.17.0，并执行 `bl auth login --api-key` 与 `bl auth login --oauth`，见 [使用百炼微调 Skill 进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/use-bailian-ft-skill.md)。

前提条件：已开通百炼服务、获取对应地域的 API Key（环境变量 `DASHSCOPE_API_KEY`）；RAM 子账号需授予调用、训练、部署权限。

> **注意**：通过 API 创建的训练任务**仅支持按 Token 计费**，不支持模型训练单元；需要训练单元请走控制台。此外 API 文档目前仅覆盖 SFT/CPT/DPO，RL 与 OPD 需通过 SDK 提交。

## 评测、压缩与模型管理

**模型评测**（见 [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md)）分自定义评测与基线评测：

- 自定义评测支持大模型评估（分类型/数值型）、规则评估（字符串匹配/文本相似度）、人工评估三类共五种评分器，预置模板 47 个（大模型 19 + 规则 28）。维度名称 ≤ 20 字符、描述 ≤ 100 字符，评分器类型创建后不可更改；评分器 Prompt ≤ 20000 字符且至少含一个变量。
- 基线评测内置 13 个文本基线（MMLU-Pro、GSM8K、HumanEval、LongBench-v2 等）与 4 个视觉理解基线，**仅北京地域**。
- 多模态任务（视觉理解、文生图、图生图、图生视频）数据来源仅支持评测数据集，评测维度**仅支持人工评估-分类型**；人工标注最多 10 个维度，全部标注完成后任务才变为"评测完成"。
- 结果支持逐次采样与按题聚合 Pass@K（单样本推理次数为 1 时聚合视图不可用）、分桶导出回流；排行榜得分 0-100，评测维度创建后不可修改。

**模型压缩**：通过量化降低部署 MU 规格，链路为 调优 → 压缩 → 部署。仅北京地域、仅支持百炼微调产出的自定义模型；**压缩不可逆**，压缩后不支持继续微调或二次压缩。产出模型名后缀仅小写字母和数字、≤ 8 位。详见 [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)。

**我的模型**：统一管理调优模型与从 OSS 导入的 LoRA / 全参微调模型（全参导入为白名单）。导入仅支持控制台，不支持 API/CLI；Bucket 不支持归档类存储与 SSE-KMS 加密。详见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

## 限制与注意事项

- **地域**：DPO、CPT、RL、OPD、OSS 导入、云存储挂载、数据清洗、模型压缩、基线评测均仅华北2（北京）可用；新加坡仅支持 SFT（高效 + 全参）及部分图像模型微调；日志回流仅北京与新加坡。
- **不可逆操作**：数据集类型变更、已发布版本编辑、切换场景清空文件、模型压缩，均需谨慎。
- **成本**：RL 按训练单元小时计费（IV 型 24 实例后付费约 984 元/小时），任务启动后暴露的错误成本最高，务必先做本地与冒烟自检；日志回流开启后 SLS 持续产生存储读写费用，关闭日志后已有数据不可复原。
- **能力边界**：CosyVoice 调优无法扩展基础模型的语种支持，也不提供声音复刻/声音设计；只有单条参考音频时优先使用声音复刻而非调优。

> **注意**：[规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md) 中自定义文本相似度仅列出 7 种算法（模糊匹配、BLEU、余弦、ROUGE-1/2/L、Accuracy），但预置模板还包含 ROUGE-3/4/5、GLEU、Jaccard、F1、Levenshtein 等，可选算法以控制台实际列表为准。

> **注意**：模型压缩文档保留了"新加坡"页签但内容为空，其使用限制明确写明仅华北2（北京）可用，应以后者为准。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [使用百炼微调 Skill 进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/use-bailian-ft-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-ft-skill)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)


