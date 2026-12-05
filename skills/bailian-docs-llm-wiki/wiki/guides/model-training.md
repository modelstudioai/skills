# model training

百炼平台的模型训练（Model Training）覆盖从数据准备、模型调优、模型评测到模型压缩与管理的完整链路。支持文本生成、图像生成、视频生成、语音合成及决策模型等多种模型类型的微调，提供 SFT、DPO、CPT、RL、OPD 五种训练方式，可通过控制台或 API/SDK 发起训练任务。

---

## 支持的模型与训练方式

### 训练方式概览

| 训练方式 | 用途 | 推荐数据量 | 地域可用性 |
|---------|------|-----------|-----------|
| **SFT**（监督微调） | 指令微调，使模型学会特定任务 | ≥1000 条 | 全部站点 |
| **DPO**（直接偏好优化） | 偏好对齐，引入负反馈降低幻觉 | ≥100 条 | 仅北京 |
| **CPT**（持续预训练） | 领域知识注入 | ≥5000 万 Token | 仅北京 |
| **RL**（强化学习） | 通过奖励信号优化推理与决策能力 | 按场景定义 | 仅北京 |
| **OPD**（蒸馏训练） | 教师模型逐 token 指导学生模型 | 按场景定义 | 仅北京 |

推荐调优顺序为 `CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，各方式递进互补而非互斥。详见[模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

### 按模型类型分类

- **文本生成（千问系列）**：支持 SFT 全参/高效训练、DPO、CPT、RL、OPD。具体模型列表含 Qwen3.8-27B、Qwen3.7-Plus 等，详见控制台。
- **图像生成（万相/千问图像）**：仅支持 SFT-LoRA 高效微调。万相按 `max_steps` 控制训练，千问按 `n_epochs` 控制。支持文生图与图生图。
- **视频生成（万相）**：仅支持 SFT-LoRA 高效微调，限北京地域。支持图生视频（首帧/首尾帧）。
- **语音合成**：Qwen-Audio-TTS（邀测功能）和 CosyVoice 均通过 API 发起 SFT 微调，限北京地域。CosyVoice 产出单音色独立部署模型。
- **决策模型**：`decision-model-preview-2026-09-24`，输出分类/评分/是非判断，适合工单分流、内容审核等场景。

> **注意**：新加坡地域目前仅支持 SFT 微调（高效训练与全参训练），DPO/CPT/RL/OPD、数据集 OSS 挂载与模型压缩均仅限华北2（北京）地域。两地域支持的模型范围不同，请以控制台实际展示为准。

---

## 数据管理

### 数据集类型

数据集分为**训练集**和**评测集**，创建后类型不可变更。训练集支持 7 种训练场景（文本生成、视觉理解、图生视频首帧/首尾帧、文生图片、图生图片、模型决策），评测集支持文本生成及多模态场景。详见[训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)。

### 数据格式要求

| 训练方式 | 文件格式 | 说明 |
|---------|---------|------|
| SFT 文本生成 | `.jsonl` | ChatML messages 多轮结构 |
| SFT 多模态 | `.zip` | data.jsonl + 图片/视频文件 |
| DPO | `.jsonl` | chosen/rejected 偏好对比 |
| CPT | `.jsonl` | 纯文本 `{text}` |
| RL / OPD | `.jsonl` | messages + rollout_extra |

详细格式规格与限制见[调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)。

### 导入方式

- **本地上传**：无前置条件，适合小批量数据。
- **从 OSS 导入**：需为目标 Bucket 添加标签 `bailian-datahub-access=read`，适合大批量数据（仅北京地域）。
- **日志回流**：从 SLS 推理日志自动提取训练数据，仅支持 SFT 文本生成训练集，限北京和新加坡地域，单次上限 10 万条。
- **API 上传**：通过 DashScope API 编程上传，适合自动化集成。

### 数据清洗与增强

平台提供可视化数据流画布，支持特殊内容移除、敏感信息打码等十种清洗操作及数据增强。仅支持 SFT 文本生成训练集，限北京地域，暂无 API。法律文件、医学记录等专业数据建议跳过数据处理。

---

## 使用方式

### 控制台训练

前往[模型调优](https://bailian.console.aliyun.com/cn-beijing/model/tuning)页面，点击"创建训练任务"，选择训练方式、基础模型、数据集，配置超参数后提交。任务优先级分 L0–L3 四级，影响调度顺序。详见[在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

### API / SDK 训练

**文本生成模型（SFT/DPO/CPT）**：通过 DashScope HTTP API 上传文件并创建训练任务。API 创建的任务仅支持按 Token 计费，不支持训练单元。

```bash
# 上传训练文件
curl -X POST 'https://dashscope.aliyuncs.com/api/v1/files' \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -F 'files=@"/path/to/data.jsonl"' \
  -F 'purpose="fine-tune"'
```

**RL 训练**：通过 `dashscope.finetune.agentic_rl.AgenticRL` SDK 提交，需开发 Rollout（必须）和 Reward（可选）函数组件。支持三种提交方式：分步操作、一步完成（`run()`）、YAML 配置。

```python
from dashscope.finetune.agentic_rl import AgenticRL
client = AgenticRL()
result = await client.run(
    job_name="my-rl-job",
    model="qwen3.5-9b",
    training_datasets=[...],
    functions=[RolloutFunctionComponent(...), RewardFunctionComponent(...)],
)
```

**OPD 蒸馏训练**：同样使用 `AgenticRL` SDK，额外传入 `teacher_model` 参数即触发蒸馏。纯蒸馏无需编写函数（`functions=None`），Agentic OPD 需自定义 Rollout。

```python
result = await client.run(
    model="qwen3.5-9b",           # 学生模型
    teacher_model="qwen3.5-397b-a17b",  # 教师模型
    functions=None,                # 纯蒸馏
    ...
)
```

> **注意**：RL 训练需联系商务经理开通功能，按训练单元小时计费（IV 型 24 实例约 984 元/小时）。提交前务必完成[强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)中的分层检查，避免高额无效费用。

---

## 关键参数

### SFT 训练参数

- **训练模式**：高效训练（LoRA）或全参训练
- **n_epochs**：训练轮数
- **learning_rate**：学习率
- **batch_size**：批大小

### RL 训练参数

- **Runtime 资源**：cpu、memory_size（生产须 ≥4096）、disk_size、concurrency
- **弹性伸缩**：min_capacity / max_capacity、memory_scale_threshold、concurrency_scale_threshold
- **函数组件**：Rollout（必须）、Reward（可选，支持多个加权组合）、Group Reward（可选）

### OPD 训练参数

- **teacher_model**：教师模型 ID（传入即触发蒸馏）
- **functions**：`None` 为纯蒸馏（Model OPD），传 Rollout 组件为 Agentic OPD
- 配置优先级：`__init__()` < YAML 配置文件 < `run()` 运行时参数

### 图像/视频微调参数

- 万相图像：`max_steps` 控制训练步数
- 千问图像：`n_epochs` 控制训练轮数
- 视频首尾帧：设置 `task_type=kf2v`

---

## 模型评测

训练完成后，通过模型评测验证调优效果。支持两种评测方式：

- **自定义评测**：使用业务数据集 + 自定义评测维度，支持大模型评估（数值型/分类型）、规则评估（字符串匹配/文本相似度）、人工评估三种评分方式。
- **基线评测**：内置 13 个文本基线 + 4 个多模态基线（MMLU-Pro、GSM8K、HumanEval 等），无需准备数据，仅北京地域可用。

评测结果支持 Pass@K 聚合统计、分桶导出与难例回流，可通过排行榜横向对比多个模型。多模态评测任务当前仅支持人工评估维度。

---

## 模型压缩与管理

### 模型压缩

通过量化将全精度微调模型转为低精度版本，降低部署 MU 规格和成本。仅北京地域可用，仅支持百炼平台微调产出的模型。

> **注意**：压缩不可逆——压缩后的模型不支持继续微调，也不支持二次压缩。请在压缩前确认量化模板选择。

### 我的模型

在[我的模型](https://bailian.console.aliyun.com/model/custom)页面统一管理调优产出的模型和从 OSS 导入的模型（限 LoRA/全参微调）。导入全参微调模型属白名单功能，需联系客户经理开通。OSS 导入不支持 API 操作，且 Bucket 不支持归档存储类型和 SSE-KMS 加密。

---

## 限制与注意事项

1. **地域限制**：DPO/CPT/RL/OPD、OSS 导入、云存储挂载、模型压缩、基线评测均仅限华北2（北京）。新加坡仅支持 SFT。
2. **数据集不可逆操作**：已发布版本不可编辑；数据集类型创建后不可变更；切换类型/场景/训练方式会清空已上传文件。
3. **API 计费差异**：API 创建的训练任务仅支持按 Token 计费；如需使用训练单元（预付费/后付费），须通过控制台创建。
4. **RL/OPD 开通门槛**：RL 训练和 Qwen-Audio-TTS 调优均为邀测功能，需联系商务经理开通。
5. **日志回流依赖**：必须先开启审计日志再开启推理日志，关闭顺序相反。关闭后已有数据不可复原，SLS 持续产生费用。
6. **CosyVoice 调优产物**：为单音色独立模型，`voice` 参数固定为 `default`，不支持声音复刻/设计/指令控制，语种受限于基础模型已支持范围。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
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
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)



