# model training

百炼平台的模型训练（Model Training）覆盖从数据准备、模型调优、模型评测到压缩部署的完整链路，支持文本生成、视觉理解、图像/视频生成、语音合成及决策模型等多种模态。开发者可通过控制台零代码操作或 API/SDK 编程方式完成 SFT、DPO、CPT、RL、OPD 五种训练方法，并对训练产物进行量化压缩以降低推理成本。

## 支持的训练方法与模型

### 五种训练方法

| 训练方法 | 用途 | 推荐数据量 | 地域可用性 |
|---------|------|-----------|-----------|
| **SFT**（监督微调） | 指令微调，使模型学会特定任务 | ≥1000 条 | 全部站点（北京+新加坡） |
| **DPO**（直接偏好优化） | 偏好对齐，引入正负样本降低幻觉 | ≥100 条 | 仅北京 |
| **CPT**（持续预训练） | 领域知识注入，无标注数据预训练 | ≥5000 万 Token | 仅北京 |
| **RL**（强化学习） | 通过奖励信号优化推理与决策能力 | 按场景定制 | 仅北京 |
| **OPD**（蒸馏训练） | 教师模型逐 token 概率分布监督学生模型 | 按场景定制 | 仅北京 |

推荐递进顺序：`CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，各方法不互斥。详见 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

### 支持的模型范围

- **文本生成**：Qwen3.8-27B、Qwen3.7-Plus、Qwen3.5 系列等（具体以控制台为准），支持 CPT/SFT/DPO 全参与高效训练组合。
- **图像生成**：wan2.7-image-pro、wan2.7-image、qwen-image-2.0/2.1 系列，仅支持 SFT-LoRA 高效微调。
- **视频生成**：wan2.7-i2v、wan2.5-i2v-preview、wan2.2-i2v-flash 等，仅支持 SFT-LoRA，限北京地域。
- **语音合成**：Qwen-Audio-3.0-TTS-Flash（邀测）、CosyVoice-v3-flash，仅 API 方式，限北京。
- **决策模型**：decision-model-preview-2026-09-24，输出分类/评分/是非判断，限时免费微调。
- **RL 专用模型**：qwen3.5-9b、qwen3.6-flash-2026-04-16 等，需联系商务经理开通。

> **注意**：新加坡地域目前仅支持 SFT 微调（高效与全参），DPO/CPT/RL/OPD、数据集 OSS 挂载与模型压缩均仅限华北2（北京）。两地域支持的模型列表不同，请以控制台实际展示为准。

## 数据管理

### 数据集类型与格式

数据集分为**训练集**和**评测集**，创建后类型不可变更。训练集支持 7 种场景：文本生成、视觉理解、图生视频（首帧/首尾帧）、文生图片、图生图片、模型决策。

核心数据格式要求（详见 [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)）：

| 训练方式 | 文件格式 | 结构说明 |
|---------|---------|---------|
| SFT 文本生成 | `.jsonl` | ChatML messages 多轮对话结构 |
| SFT 多模态 | `.zip` | data.jsonl + 图片/视频文件 |
| DPO | `.jsonl` | chosen/rejected 偏好对比 |
| CPT | `.jsonl` | 纯文本 `{"text": "..."}` |
| RL / OPD | `.jsonl` | messages + rollout_extra（含 solution 等） |

### 导入方式

- **本地上传**：无前置条件，适合小批量数据。
- **从 OSS 导入**：需为目标 Bucket 添加标签 `bailian-datahub-access=read`，适合大批量；仅北京地域。
- **日志回流**：从 SLS 推理日志自动提取训练数据，仅支持 SFT 文本生成训练集，限北京和新加坡，单次上限 10 万条。详见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。
- **API 上传**：通过 DashScope API 编程上传，适合自动化集成。

### 数据清洗与增强

通过数据流画布搭建处理流程，支持特殊内容移除、敏感信息打码等十种清洗操作及数据增广。仅支持 SFT 文本生成训练集，限北京地域，暂无 API。法律文件、医学记录等专业数据建议跳过清洗直接使用。

## 使用方式

### 控制台操作

前往[模型调优](https://bailian.console.aliyun.com/cn-beijing/model/tuning)页面，点击"创建训练任务"：

1. **选择训练方式**：SFT（可选高效/全参）、DPO、CPT、RL、OPD。
2. **选择基础模型**与已发布的训练数据集。
3. **配置超参数**：学习率、训练轮数/步数、batch size 等。
4. **设置任务优先级**：L0（最高）~ L3，影响调度顺序。
5. **提交任务**，在任务列表监控训练状态与指标。

### API / SDK 操作

通过 HTTP API 或 DashScope SDK 完成上传数据→创建任务→查询状态→部署模型的全流程。详见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

```bash
# 上传训练文件示例
curl --request POST \
  'https://dashscope.aliyuncs.com/api/v1/files' \
  --header 'Authorization: Bearer '${DASHSCOPE_API_KEY} \
  --form 'files=@"/path/to/train.jsonl"' \
  --form 'purpose="fine-tune"'
```

> **注意**：通过 API 创建的训练任务仅支持按 Token 计费，不支持模型训练单元（预付费/后付费）。如需使用训练单元，请通过控制台创建任务。

### RL 强化学习开发

RL 训练需开发三种函数组件：

| 组件 | 职责 | 是否必须 |
|------|------|---------|
| **Rollout** | 定义 Agent 如何调用 LLM 和工具，生成交互轨迹 | 必须 |
| **Reward** | 对单条输出评分，定义优化方向 | 可选 |
| **Group Reward** | 对同一问题多条输出集体评分 | 可选 |

推荐使用 `AgenticRL().run(...)` 一步完成函数注册、数据上传与任务提交。提交前务必使用 Demo 包的 `test_functions.py` 完成自检（本地测试免费，冒烟提交约 16 元起）。RL 按训练单元小时计费（IV 型 24 实例约 984 元/小时）。

### OPD 蒸馏训练开发

OPD 分为两种模式：

- **Model OPD（纯蒸馏）**：无需编写函数，`functions=None`，教师模型逐 token 概率分布为唯一监督信号。传入 `teacher_model` 即触发蒸馏。
- **Agentic OPD**：需自定义 Rollout（支持多轮交互、工具调用），Reward 可选叠加任务奖励。

```python
client = AgenticRL()
result = await client.run(
    job_name="my-opd-job",
    model="qwen3.5-9b",              # 学生模型
    teacher_model="qwen3.5-397b-a17b", # 教师模型
    training_datasets=[...],
    functions=None,                    # 纯蒸馏传 None
)
```

## 模型评测

训练完成后通过评测验证效果，支持两种方式：

- **自定义评测**：使用自有数据集 + 自定义维度，支持大模型评估（数值型/分类型）、规则评估（字符串匹配/文本相似度）、人工评估三种评分器。
- **基线评测**：内置 MMLU-Pro、GSM8K、HumanEval 等 13 个文本基线 + 4 个多模态基线，无需准备数据，仅北京可用。

评测结果支持 Pass@K 聚合、分桶导出与难例回流，可通过排行榜横向对比多模型表现。

## 模型压缩与部署

### 模型压缩（量化）

将全精度微调模型转为低精度版本，降低部署 MU 规格与成本。关键限制：

- 仅北京地域，仅支持百炼平台微调产出的模型。
- **压缩不可逆**：压缩后不支持继续微调或二次压缩。
- 当前支持 qwen3.5-flash-2026-02-23、qwen3.6-plus-2026-04-02 等，以控制台为准。

### 我的模型

统一管理调优产出模型与从 OSS 导入的外部微调模型（限 LoRA/全参微调的 Qwen 系列）。导入全参模型属白名单功能，需联系客户经理。导入仅支持控制台操作，不支持 API。

## 限制与注意事项

1. **地域差异**：SFT 全站点可用；DPO/CPT/RL/OPD/OSS 导入/模型压缩/基线评测仅北京。新加坡支持的模型范围较窄。
2. **数据集不可逆操作**：类型创建后不可变更；已发布版本不可编辑；切换场景或训练方式会清空已上传文件。
3. **RL/OPD 需商务开通**：强化学习和部分模型的调优需联系商务经理开启权限。
4. **语音合成调优**：Qwen-Audio-TTS 为邀测功能；CosyVoice 调优产物为单音色独立模型，`voice` 固定为 `default`，不支持指令控制。
5. **日志回流授权顺序**：必须先开启审计日志再开启推理日志；关闭时反序操作。关闭后已有数据不可复原。
6. **计费差异**：API 任务按 Token 计费；控制台可选训练单元；RL 按训练单元小时计费；图像/视频微调按步数或轮数计费。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)


