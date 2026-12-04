# model training

百炼平台的模型训练（Model Training）覆盖从数据准备、模型调优、模型评测到模型压缩与管理的完整生产链路。开发者可通过控制台或 API/SDK 对千问文本生成、万相图像/视频生成、语音合成及决策模型进行 SFT、DPO、CPT、RL、OPD 五种方式的训练，并通过评测量化效果、通过压缩降低部署成本。本页汇总各模块的支持范围、关键参数、使用方式与限制，便于快速定位对应文档。

## 整体链路

```
数据管理 → 模型调优 → （可选）模型压缩 → 模型部署 → 模型评测 / 日志回流
```

- **数据管理**：统一管理训练集与评测集，支持版本管理与数据清洗增强，详见 [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)。
- **模型调优**：五种训练方式 + 多模态模型微调，入口见 [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md)。
- **模型评测**：自定义评测与基线评测，验证调优效果，见 [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md)。
- **模型压缩**：量化微调产物以降低部署规格，见 [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)。
- **我的模型**：管理调优产物与 OSS 导入模型，见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

## 支持的训练方式与模型

### 五种训练方式（文本生成）

| 训练方式 | 用途 | 推荐数据量 | 地域可用性 |
| --- | --- | --- | --- |
| SFT（监督微调） | 指令微调，提升特定业务表现 | 上千条 | 全部站点 |
| DPO（直接偏好优化） | 正负样本对齐偏好、抑制幻觉 | 上百条 | 仅北京 |
| CPT（持续预训练） | 无标注数据注入领域知识 | ≥ 5000 万 Token | 仅北京 |
| RL（强化学习） | 奖励信号驱动推理与决策能力 | 见专篇 | 需商务开通 |
| OPD（蒸馏训练） | 教师模型逐 token 指导学生模型 | 见专篇 | 需商务开通 |

推荐递进顺序：`CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，各方式不互斥。选型与流程详见 [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) 与 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

### 各类模型的微调支持

| 模型类别 | 代表模型 | 训练方式 | 地域 |
| --- | --- | --- | --- |
| 文本生成（千问） | qwen3.8-27b、qwen3.6-27b、qwen3.7-plus-2026-05-26 等 | CPT/SFT/DPO（全参或高效，按模型而异） | 北京为主 |
| 视觉理解（千问 VL） | qwen3.5+ 系列 | SFT（图片/视频输入、工具调用、深度思考） | 全地域 |
| 图像生成 | wan2.7-image(-pro)、qwen-image-2.0/2.1 系列 | SFT-LoRA | 北京；qwen-image-2.0 系列另支持新加坡 |
| 视频生成 | wan2.7-i2v、wan2.5-i2v-preview、wan2.2-i2v-flash、wan2.2-kf2v-flash | SFT-LoRA（首帧/首尾帧） | 仅北京 |
| 语音合成 | qwen-audio-3.0-tts-flash（邀测）、cosyvoice-v3-flash | SFT / efficient_sft | 仅北京 |
| 决策模型 | decision-model-preview-2026-09-24 | 专属微调（分类/评分/是非判断） | 需商务开通 |

具体模型 × 训练方式支持矩阵以 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) 中表格为准。图像与视频微调流程分别见 [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md) 和 [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)；语音合成见 [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) 与 [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)；决策模型见 [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)。

> **注意**：万相与千问图像微调的数据格式一致，但训练控制参数不同——万相按训练步数 `max_steps`，千问按训练轮数 `n_epochs`，计费公式也不同，迁移脚本时勿混用。

## 数据管理

### 数据集类型与导入方式

数据集分为**训练集**（SFT/DPO/CPT/RL/OPD）与**评测集**，类型创建后不可变更。训练集支持文本生成、视觉理解、图生视频（首帧/首尾帧）、文生图片、图生图片、模型决策共 7 种场景。四种导入通道：

- **本地上传**：无前置条件，适合小批量。
- **从 OSS 导入**：需为 Bucket 添加标签 `bailian-datahub-access=read`，仅北京地域；评测集不支持。
- **日志回流**：从 SLS 推理日志提取数据，仅北京/新加坡，单次上限 10 万条，可多版本累积；仅支持 SFT 文本生成训练集与 prompt&completion 评测集。需按序开通审计日志→推理日志并授权服务关联角色，详见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。
- **API 上传**：编程式上传，单文件最大 300MB，详见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

数据集名称 ≤ 50 字符，描述 ≤ 200 字符；不支持空数据集；创建数量与导入数据量无上限。完整规则见 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)。

### 数据格式要点

| 训练方式 | 文件格式 |
| --- | --- |
| SFT 文本生成 | jsonl（ChatML messages 多轮结构） |
| SFT 多模态 | zip（data.jsonl + 图片/视频文件） |
| DPO | jsonl（chosen/rejected 偏好对比） |
| CPT | jsonl（纯文本 `{text}`） |
| RL / OPD | jsonl（messages + rollout_extra，SDK 上传） |
| 评测集 | xlsx（prompt&completion）或 jsonl/xls/xlsx（ChatML-messages） |

元素支持矩阵：SFT 支持文本、视觉理解（图片/视频）、工具调用与深度思考；DPO 仅文本与深度思考；CPT 仅纯文本。详见 [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)。

### 数据清洗与增强

数据流功能提供特殊内容移除、敏感信息打码等十种清洗算子及数据增广，仅支持 SFT-文本生成训练集（ChatML），仅北京地域，暂无 API。法律文件、医学记录等专业语料不建议清洗。详见 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。

> **注意**：[训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) 说明所有新建训练集提交后立即发布、不再支持草稿；已发布版本不可编辑，切换类型/场景/训练方式会清空已上传文件，操作前请确认。

## 使用方式

### 控制台（SFT/DPO/CPT/RL/OPD）

在[模型调优页面](https://bailian.console.aliyun.com/cn-beijing/model/tuning)创建训练任务：选择训练方式（SFT 可进一步选高效/全参训练）→ 选择基础模型与数据集 → 配置超参与计费方式 → 提交。任务优先级分 L0～L3 四级，影响调度顺序。

### API / Shell（SFT/DPO/CPT）

先上传文件再创建任务，示例：

```bash
curl --request POST \
  'https://dashscope.aliyuncs.com/api/v1/files' \
  --header 'Authorization: Bearer '${DASHSCOPE_API_KEY} \
  --form 'files=@"/path/to/your/file.jsonl"' \
  --form 'purpose="fine-tune"'
```

> **注意**：API 创建的训练任务仅支持按 Token 计费，不支持模型训练单元（预付费/后付费）；如需训练单元计费请走控制台。详见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

### SDK（RL / OPD）

RL 与 OPD 通过 `dashscope.finetune.agentic_rl.AgenticRL` 提交，推荐一步完成的 `run()`（自动注册函数 + 上传数据 + 提交任务），另支持分步操作与 YAML 配置。配置优先级：`__init__()` < YAML < `run()` 运行时参数。

- **RL**：必须开发 Rollout 函数（轨迹生成），Reward / Group Reward 可选；函数组件通过 `AgentOutput` 传递数据，`TaskStatus` 标记成败。支持 qwen3.5-9b、qwen3.6-flash-2026-04-16 等模型，按训练单元小时计费（IV 型 24 实例约 984 元/小时）。详见 [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)、[强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) 与 [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md)。
- **OPD**：传入 `teacher_model` 即触发蒸馏。Model OPD（纯文本）零代码，`functions=None`（须传 `None` 而非 `[]`）；Agentic OPD（工具调用/多轮）必须自定义 Rollout。详见 [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md)、[Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md)、[Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md) 与 [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)。

RL/OPD 均基于 OpenTelemetry 提供 Tracing 可观测能力（导出至 ARMS，控制台可视化），接入方式见 [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) 与 [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md)。RL 正式提交前建议按 [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) 完成免费本地测试 → 远程函数测试 → 冒烟提交（约 16 元起）的分层验证。

### 典型实践

零代码 SFT 强化模型安全合规能力的端到端示例（数据准备 → 微调 Qwen3-8B → 部署 → 评估），见 [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)。

## 模型评测

评测用于选型对比与调优效果验证，支持两种方式：

- **自定义评测**：用户数据集 + 自定义维度。数据来源可选评测数据集（产生推理费用）或推理结果集（直接评分）。任务类型覆盖文本生成、视觉理解、文生图、图生图、图生视频（首帧/首尾帧）。
- **基线评测**：内置文本 5 大类 13 个基线（MMLU-Pro、GSM8K、HumanEval、LongBench-v2 等）+ 视觉理解 4 个基线（CMMMU、MMMU-Pro），仅北京地域。见 [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md)。

评测维度共五种评分器：大模型评估（数值型/分类型，裁判模型打分，当前限时免费）、规则评估（字符串匹配/文本相似度，零评分费用）、人工评估（分类型 Pass/Fail 标注）。平台提供 47 个预置模板（大模型 19 + 规则 28）。选型与配置见 [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md)、[大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md)、[规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md)、[人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md)。

结果查看支持逐次采样、按题聚合 Pass@K、分桶导出回流与多任务雷达对比（最多 5 个同模态任务），见 [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md)；跨模型排名使用 [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)（0-100 综合得分，维度创建后不可修改）。任务创建与人工标注流程见 [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md) 与 [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md)。

> **注意**：多模态评测任务（视觉理解、文生图、图生图、图生视频）当前仅支持人工评估维度且数据来源仅限评测数据集，大模型评估与规则评估即将上线；另外任务类型命名（文生图/图生图）与数据集场景命名（文生图片/图生图片）存在差异，以创建页面实际选项为准。

> **注意**：评测维度名称长度限制在不同文档中不一致——[评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md) 写 50 字符，而大模型评估/规则评估/人工评估专篇均写 20 字符，请以控制台校验为准。

## 模型压缩与模型管理

### 模型压缩（量化）

将百炼微调产出的全精度模型量化为低精度版本，降低部署 MU 规格（如 qwen3.5-flash-2026-02-23 由 MU1×2 降至 MU5/MU8/MU9）。关键限制：

- 仅北京地域；仅支持平台微调产出的自定义模型，不支持基础模型或第三方模型。
- **压缩不可逆**：压缩后不支持继续微调，也不支持二次压缩。
- 产出模型名后缀仅小写字母和数字，最长 8 位；量化模板 MU 编号越大，部署规格越小、成本越低。

详见 [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)。

### 我的模型

统一管理调优产物与 OSS 导入模型（限 LoRA/全参微调，全参导入为白名单功能）。导入仅支持控制台操作（无 API），OSS Bucket 需为非归档存储类型、不支持 SSE-KMS 加密、文件须置于子目录。支持导入的模型包括千问3 系列（32B/14B/8B/4B-Instruct-2507）、千问3-VL-8B、千问2.5 及 2.5-VL 系列，仅北京地域。详见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

## 限制与注意事项汇总

1. **地域限制**：DPO、CPT、OSS 导入、云存储挂载、数据清洗、模型压缩、基线评测、视频/语音微调均仅北京地域；日志回流限北京/新加坡；SFT 与本地/API 上传全地域可用。
2. **需商务开通的功能**：RL 训练、OPD 训练、Qwen-Audio-TTS 调优（邀测）、决策模型微调、qwen3.7-plus-2026-05-26 调优后部署、全参模型导入（白名单）。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)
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
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)


