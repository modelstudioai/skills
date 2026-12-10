# model training

百炼平台的模型训练（Model Training）覆盖从数据准备、模型调优、效果评测到压缩部署的完整链路，支持文本生成、视觉理解、图像/视频生成、语音合成与决策等多种模型类型。开发者可通过控制台零代码操作或 API/SDK 编程方式发起训练任务，训练方式包括 SFT、DPO、CPT、RL 和 OPD 五种。本页汇总核心功能、关键参数、使用方式与限制，详细规格以各原始文档为准。

## 支持的模型与训练方式

### 训练方式总览

根据 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)，五种训练方式定位递进、互不排斥：

`CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，OPD 用于低成本继承教师模型能力。

| 训练方式 | 用途 | 推荐数据量 | 地域可用性 |
| --- | --- | --- | --- |
| SFT（监督微调） | 指令微调，提升特定业务表现；分高效训练（LoRA）与全参训练 | 上千条 | 全部站点 |
| DPO（直接偏好优化） | 正负样本对比，降低幻觉、对齐偏好 | 上百条 | 仅北京 |
| CPT（持续预训练） | 无标注数据注入领域知识 | ≥5000 万 Token | 仅北京 |
| RL（强化学习） | 奖励信号驱动策略优化，提升推理与决策能力 | 见专篇 | 仅北京 |
| OPD（蒸馏训练） | 教师模型逐 token 概率分布监督学生模型 | 见专篇 | 仅北京 |

> **注意**：新加坡（国际）地域目前仅支持 SFT 微调（高效与全参）；DPO、CPT、RL、OPD、数据集 OSS 挂载与模型压缩均仅华北2（北京）可用。两地域支持的模型范围不同。

### 按模型类型的调优入口

- **千问文本/多模态模型**：SFT/DPO/CPT/RL/OPD，支持纯文本、图片/视频理解、工具调用（function calling）与深度思考（thinking）数据元素，详见 [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md) 中的支持矩阵（DPO 不支持视觉输入，CPT 仅纯文本）。
- **图像生成**：`wan2.7-image(-pro)`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/pro`，仅 SFT-LoRA。万相按 `max_steps` 控制训练，千问按 `n_epochs` 控制，数据格式一致。
- **视频生成**：图生视频首帧（`wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`）与首尾帧（`wan2.2-kf2v-flash`，或 `wan2.7-i2v` 设 `task_type=kf2v`），仅 SFT-LoRA、仅北京。
- **语音合成**：`cosyvoice-v3-flash`（`efficient_sft`，仅 API）与 `qwen-audio-3.0-tts-flash`（`training_type=sft`，邀测需商务开通）。均为单发音人音色定制，仅北京。
- **决策模型**：`decision-model-preview-2026-09-24`，输出分类/评分/是非判断及概率，不生成文本，适合工单分流、内容审核等场景，需商务授权。

### RL 与 OPD 要点

RL 通过"生成（Rollout）→ 评分（Reward）→ 策略更新"循环训练，需开发自定义函数组件：Rollout 必须，Reward / Group Reward 可选，函数自动部署到云端运行。支持 `qwen3.5-9b`、`qwen3.6-flash-2026-04-16` 等模型，需联系商务经理开通。提交流程与自检见 [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)。

OPD 由教师模型对学生输出逐 token 给出概率分布（KL 散度损失），学生自己采样生成。分两种模式：

- **Model OPD**：纯文本任务，纯蒸馏零代码（`functions=None`，注意须传 `None` 而非 `[]`），可选叠加 Reward。
- **Agentic OPD**：需工具调用/多轮交互，必须自定义 Rollout（传 `tools` 产生结构化 `tool_calls`）。

提交时传入 `teacher_model` 即触发蒸馏，例如学生 `qwen3.5-9b`、教师 `qwen3.5-397b-a17b`。

## 数据管理

[训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) 是训练的基础，平台统一管理数据集的创建、版本、发布与删除：

- **训练集**支持 7 种场景：文本生成、视觉理解、图生视频（首帧/首尾帧）、文生图片、图生图片、模型决策；**评测集**支持文本生成（单轮 prompt&completion / 多轮 ChatML）及多模态场景。
- 数据集类型创建后**不可变更**；名称 ≤50 字符，描述 ≤200 字符；不支持空数据集；创建数量与导入数据量无上限。
- 新提交的训练集版本立即发布，不再支持存草稿；已发布版本不可编辑。

### 数据格式速查

| 训练方式 | 文件格式 |
| --- | --- |
| SFT 文本生成 | jsonl（ChatML messages 多轮结构） |
| SFT 多模态 | zip（data.jsonl + 图片/视频文件） |
| DPO | jsonl（chosen/rejected 偏好对比） |
| CPT | jsonl（纯文本 `{text}`） |
| RL / OPD | jsonl（messages + rollout_extra，SDK 上传） |
| 评测集 | xlsx（prompt&completion）/ jsonl、xls、xlsx（ChatML） |

### 导入方式

- **本地上传**：无前置条件，适合小批量。
- **从 OSS 导入**：需给 Bucket 打标签 `bailian-datahub-access=read`，仅北京；评测集不支持。
- **日志回流**：从 SLS 推理日志提取训练数据（仅 SFT 文本生成训练集与 prompt&completion 评测集），北京/新加坡可用，单次上限 10 万条。需按序开通审计日志→推理日志并授权服务关联角色，详见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。
- **API 上传**：独立通道，不在控制台创建表单中，适合自动化集成。

### 数据清洗与增强

数据流功能提供特殊内容移除、敏感信息打码等十种清洗算子及数据增强，仅支持 SFT-文本生成训练集、仅北京地域、暂无 API。法律文件、医学记录等专业数据不建议清洗增强。

## 使用方式

### 控制台

前往模型调优页面创建训练任务：选择训练方式（SFT 可进一步选高效/全参）→ 设置任务名称与优先级（L0~L3，越高越早调度）→ 选择模型与数据集 → 配置超参与计费方式。右侧摘要面板实时显示配置概览。

### API / SDK

通过 DashScope API 完成上传文件（`POST /api/v1/files`，`purpose=fine-tune`）→ 创建训练任务 → 查询状态 → 部署，详见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。前提：已获取 API Key，RAM 子账号需授予调用、训练和部署权限。

> **注意**：API 创建的训练任务仅支持按 Token 计费，不支持模型训练单元（预付费/后付费）；如需训练单元请走控制台。而 RL/OPD 按训练单元小时计费（IV 型 24 实例后付费约 984 元/小时），通过离线 SDK 的 `AgenticRL().run()` 提交，与文本 SFT/DPO/CPT 的 HTTP API 通道不同。

RL/OPD 支持三种提交方式：分步操作、一步完成（`run`，推荐）、YAML 配置。配置优先级：`__init__()` < YAML < 运行时参数。正式提交前建议按 [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) 完成免费本地校验 → 远程函数测试 → 冒烟提交（约 16 元起），避免任务启动后才暴露错误。

### 可观测性

RL/OPD 基于 OpenTelemetry 实现 Tracing，添加 `@observe_processor`、`trace_client`、`trace_tool` 等装饰器后，LLM 调用、工具调用与评分细节自动导出至 ARMS 并在控制台展示；自定义指标经 `rollout_metrics` / `reward_metrics` 上报。

## 模型评测

评测用于选型对比与调优效果验证，支持两种方式：

- **自定义评测**：用自己的评测集 + 评测维度。评分器分三类五种：大模型评估（数值型/分类型，裁判模型如千问-Max）、规则评估（字符串匹配 / 文本相似度 BLEU、ROUGE、余弦等）、人工评估（分类型 Pass/Fail）。平台提供 47 个预置模板（大模型 19 + 规则 28）。
- **基线评测**：内置 13 个文本基线（MMLU-Pro、GSM8K、HumanEval、LongBench-v2 等 5 大类）+ 4 个视觉理解基线，仅北京可用。

结果支持逐次采样与按题聚合 Pass@K、分桶导出回流为难例数据集，以及排行榜（0-100 得分）横向对比。

> **注意**：多模态评测任务（视觉理解、文生图、图生图、图生视频）当前仅支持人工评估维度，大模型评估与规则评估尚未上线；且数据来源仅支持评测数据集，不支持推理结果集。

## 模型压缩与我的模型

- **模型压缩**：对平台微调产出的模型做量化（不含剪枝/蒸馏），降低部署 MU 规格与成本，如 `qwen3.5-flash-2026-02-23` 从 MU1×2 降至 MU5/MU8/MU9。仅北京、仅平台微调模型。**压缩不可逆**：压缩后不能再微调或二次压缩。
- **我的模型**：统一管理调优模型与 OSS 导入模型（限 LoRA/全参微调，全参导入为白名单功能）。导入仅支持控制台操作，OSS Bucket 不支持归档类存储与 SSE-KMS 加密。

## 限制与注意事项汇总

1. **地域限制**：DPO/CPT/RL/OPD、OSS 导入、云存储挂载、模型压缩、基线评测、数据清洗仅北京；新加坡仅 SFT。
2. **不可逆操作**：数据集类型创建后不可改；已发布版本不可编辑；切换类型/场景/训练方式会清空已上传文件；模型压缩不可逆；关闭 SLS 日志后数据不可复原。
3. **邀测/白名单功能**：RL、Qwen-Audio-TTS 调优、决策模型需商务开通；全参模型 OSS 导入需客户经理开通；部分模型（如 Qwen3.7-Plus）调优后部署需联系商务。
4. **计费差异**：API 任务按 Token 计费，控制台可用训练单元；RL/OPD 按训练单元小时计费；大模型评估裁判模型当前限时免费，规则/人工评估无评分费用。
5. **语音调优边界**：CosyVoice 产物为单音色独立模型（`voice="default"` 锁定），语种不能超出基础模型支持范围，不支持指令控制；Qwen-Audio-TTS 录音总时长须超过 30 分钟、单一说话人。
6. **日志回流顺序**：开启先审计日志后推理日志，关闭反序；推理日志开启后 SLS 持续产生费用，不用时及时关闭。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)


