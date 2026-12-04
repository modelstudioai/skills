# model training

百炼平台的模型训练能力覆盖「数据管理 → 模型调优 → 模型压缩 → 部署 → 模型评测」的完整生产链路，支持文本生成、视觉理解、图像/视频生成、语音合成与决策模型等多种模态。训练方式包括 SFT（监督微调）、DPO（偏好优化）、CPT（继续预训练）、RL（强化学习）与 OPD（在线策略蒸馏），可通过控制台、HTTP API 或 DashScope SDK 发起。本文面向开发者，汇总各环节的支持范围、关键参数与限制。

## 整体链路

```text
数据管理（训练集/评测集、数据清洗、日志回流）
        ↓
模型调优（SFT / DPO / CPT / RL / OPD）
        ↓
模型压缩（可选，量化）
        ↓
我的模型 → 模型部署 → 模型评测（验证调优效果 / 选型对比）
```

推荐的方法组合是递进而非互斥的：`CPT（可选）→ SFT → DPO（可选）→ RL（可选）`。CPT 补领域知识，SFT 学任务范式，DPO 对齐偏好、抑制幻觉，RL 通过奖励信号提升推理与决策，OPD 用于低成本继承更强教师模型的能力。详见 [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

## 数据管理

数据集分为**训练集**与**评测集**，统一在控制台「数据管理」中管理，支持创建、新增版本、发布与删除。数据集类型创建后不可变更；切换类型、场景或训练方式会清空已上传文件。

### 训练方法与数据量建议

| 训练方法 | 用途 | 推荐数据量 | 站点可用性 |
| --- | --- | --- | --- |
| SFT | 指令微调 | 上千条 | 全部站点 |
| DPO | 偏好对齐（chosen/rejected） | 上百条 | 仅北京 |
| CPT | 领域知识注入 | ≥ 5000 万 Token | 仅北京 |
| RL | 奖励信号优化策略 | 见 RL 专篇 | 需商务开通 |
| OPD | 在线策略蒸馏 | 见 OPD 专篇 | 需商务开通 |

训练集支持 7 种训练场景：文本生成、视觉理解、图生视频（首帧/首尾帧）、文生图片、图生图片、模型决策。规格细节见 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) 与 [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)。

### 数据格式速查

| 训练方式 | 文件格式 |
| --- | --- |
| SFT 文本生成 | `jsonl`（ChatML `messages` 多轮结构） |
| SFT 多模态（图片/视频） | `zip`（`data.jsonl` + 媒体文件） |
| DPO | `jsonl`（`chosen` / `rejected`） |
| CPT | `jsonl`（纯文本 `{"text": ...}`） |
| RL / OPD | `jsonl`（`messages` + `rollout_extra`，SDK 上传） |
| 评测集 | `xlsx`（prompt&completion）/ `jsonl`、`xls`、`xlsx`（ChatML-messages） |
| 决策模型 | `jsonl`（`state` + `questions`，含 `label`/`target`） |

### 导入方式

- **本地上传**：无前置条件，适合小批量。
- **从 OSS 导入**：需给目标 Bucket 打标签 `bailian-datahub-access=read`，仅北京地域；评测集不支持。
- **日志回流**：从 SLS 推理日志抽取结构化数据（JSONL），仅北京与新加坡可用，单次上限 10 万条，可多次回流到同一数据集的不同版本。需按序开通「审计日志 → 推理日志」并授权服务关联角色；关闭时须反序，且关闭后数据不可复原。训练集回流仅支持文本生成 + SFT。详见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。
- **API 上传**：独立通道，不在控制台创建表单中提供，适合自动化集成。

### 数据清洗与增强

数据流（Data Flow）通过可视化画布编排模型算子，支持特殊内容移除、敏感信息打码等十种清洗操作及数据增广。仅北京地域可用，**仅支持 SFT-文本生成训练集**，不支持图片理解与 DPO 训练集，且暂无可用 API。法律文件、医学记录、文学作品、方言汇总等数据不建议做清洗增强。参见 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。

## 支持的模型与训练能力

| 模态 | 代表模型 | 训练方式 |
| --- | --- | --- |
| 文本生成 | qwen3.8-27b、qwen3.7-plus-2026-05-26、qwen3.6-27b、qwen3.6-flash-2026-04-16 等 | CPT 全参 / SFT 全参 / SFT 高效 / DPO（按模型不同） |
| 视觉理解 | 千问 VL 系列（qwen3.5+ 支持视频输入与工具调用） | SFT |
| 图像生成 | wan2.7-image-pro、wan2.7-image、qwen-image-2.0(-pro)、qwen-image-2.1-turbo/pro | SFT-LoRA 高效微调 |
| 视频生成 | wan2.7-i2v、wan2.5-i2v-preview、wan2.2-i2v-flash、wan2.2-kf2v-flash | SFT-LoRA 高效微调 |
| 语音合成 | qwen-audio-3.0-tts-flash（邀测）、cosyvoice-v3-flash | SFT / `efficient_sft`，仅 API |
| 决策模型 | decision-model-preview-2026-09-24 | 微调（需商务开通） |
| RL | qwen3.5-9b、qwen3.6-flash-2026-04-16、qwen3.5-flash-2026-02-23、qwen3.6-35b-a3b | 强化学习 |

完整矩阵以控制台为准，见 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

## 关键参数

### 控制台训练任务

- **训练方式**：SFT / DPO / CPT / RL / OPD；SFT 可进一步选择**高效训练**或**全参训练**。
- **任务优先级**：L0 > L1 > L2 > L3，优先级越高越早被调度。
- **计费方式**：按 Token 计费或模型训练单元（预付费/后付费）。

### 图像 / 视频生成

- 万相按训练步数 `max_steps` 控制训练过程；千问图像按训练轮数 `n_epochs` 控制。两者流程与数据集格式一致，仅超参与计费公式不同。
- 首尾帧图生视频：`task_type=kf2v`（wan2.7-i2v）。

### 语音合成

- Qwen-Audio-TTS：HTTP API 发起，`training_type=sft`；单任务仅一位说话人，WAV 录音总时长 **> 30 分钟**，建议 1～10 小时、≥150 段，每段 2～30 秒，采样率 ≥16 kHz；风格指令写入 `tts_instruction`。
- CosyVoice：`efficient_sft`，产物为独立部署的单音色模型，调用时 `voice` 必须固定为 `default`，不支持 `instruction` 指令控制，语种能力由基础模型决定，无法通过训练扩展。参见 [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)。

### RL / OPD（SDK）

核心参数：`job_name`、`model`（学生/待训模型）、`teacher_model`（**传入即触发 OPD 蒸馏**）、`training_datasets` / `validation_datasets`（`DataSourceType.FILE_ID`）、`functions`（函数组件列表）、`FunctionComponentRuntime`（`cpu`、`memory_size`、`disk_size`、`concurrency`、`capacity` 等，生产环境 `memory_size >= 4096`）。

- 配置优先级：`__init__()` < YAML 配置文件 < `run()` / `submit_job()` 运行时参数。
- RL 函数组件：**Rollout 必须**（轨迹生成）、Reward 可选（单条评分）、Group Reward 可选（批量评分）；通过 `AgentOutput`（`messages` / `reward_score` / `rollout_extra` / `rollout_metrics`）传递数据，`process()` 必须返回 `TaskStatus.SUCCESS` 或 `FAILED`。
- OPD 纯蒸馏须传 `functions=None`（**不可传空列表 `[]`**）；Agentic OPD 必须自定义 Rollout 并通过 `tools` 参数注入工具。

详见 [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) 与 [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)。

## 使用方式

### 1. 控制台

「模型调优」页 → 创建训练任务 → 选择训练方式与基础模型 → 关联已发布数据集 → 配置超参与计费 → 提交。右侧「训练任务摘要」实时展示配置概览。

### 2. HTTP API（SFT / DPO / CPT）

先上传文件，再创建训练任务：

```bash
curl --request POST \
  'https://dashscope.aliyuncs.com/api/v1/files' \
  --header 'Authorization: Bearer '${DASHSCOPE_API_KEY} \
  --form 'files=@"/path/to/your/file.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"'
```

单个文件最大 300 MB。完整流程见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

> **注意**：通过 API 创建的训练任务**仅支持按 Token 计费**，不支持模型训练单元（预付费/后付费）。需要训练单元时请走控制台。

### 3. DashScope SDK（RL / OPD）

三种提交方式：分步操作、一步完成 `run()`（推荐）、YAML 配置。`run()` 为异步方法，需包在 `async def main()` 中由 `asyncio.run(main())` 执行。

```python
from dashscope.finetune.agentic_rl import AgenticRL
client = AgenticRL()
result = await client.run(
    job_name="my-opd-job",
    model="qwen3.5-9b",
    teacher_model="qwen3.5-397b-a17b",   # 传入即触发蒸馏
    training_datasets=[...],
    functions=None,                      # 纯蒸馏
)
```

RL 按训练单元小时计费（IV 型 24 实例后付费约 984 元/小时），**正式提交前务必完成自检**：本地免费测试 → 远程函数测试（`test_functions.py`）→ 立即取消的冒烟提交（约 16 元起）。见 [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)。

### 4. 可观测

RL 与 OPD 均基于 OpenTelemetry 实现 Tracing，数据导出至 ARMS 并在控制台展示。在 `requirements.txt` 中加入 `opentelemetry-api/sdk/exporter-otlp-proto-http==1.41.1`、`opentelemetry-processor-baggage==0.62b1`、`loongsuite-util-genai==0.4.0`，再用 `@observe_processor`、`@observe_llm`、`@observe_tool` 等装饰器包裹函数即可。自定义指标通过 `rollout_metrics` / `reward_metrics` 上报。

## 模型评测

支持**自定义评测**（自有数据集 + 自定义维度）与**基线评测**（公开标准集，文本 5 大类 13 个 + 视觉理解 4 个，仅北京可用）。

评测维度共五种评分器：

| 类型 | 需要参考答案 | 适用场景 |
| --- | --- | --- |
| 大模型评估-分类型 | 否 | 内容安全、正确性判定 |
| 大模型评估-数值型 | 否 | 问答/生成质量打分（默认 0~5，阈值步长 0.1） |
| 规则评估-字符串匹配 | 是 | Function Calling、NL2SQL |
| 规则评估-文本相似度 | 是 | 翻译、摘要（BLEU/ROUGE/余弦等 7 种算法，阈值 0~1） |
| 人工评估-分类型 | 否 | 创意写作、专业审核 |

结果支持逐次采样与按题聚合的 **Pass@K**、分桶导出回流、多任务雷达对比（同模态、最多 5 个任务）与排行榜（0-100 分，维度创建后不可修改）。参见 [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) 与 [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md)。

> **注意**：多模态评测任务（视觉理解、文生图、图生图、图生视频）当前**仅支持人工评估维度**，数据来源仅支持评测数据集（推理结果集不可用），大模型评估与规则评估即将上线。

## 模型压缩与我的模型

- **模型压缩**特指量化（不含剪枝、蒸馏），仅北京地域可用，仅支持百炼平台微调产出的自定义模型。模板名中 MU 编号越大，部署规格越小、成本越低。
- **我的模型**统一管理调优产物与从 OSS 导入的模型（限 LoRA / 全参微调，全参导入为白名单功能）。导入仅支持控制台，不支持 API/命令行；OSS Bucket 不支持归档类存储与 SSE-KMS 加密，且不支持访问根目录文件，须使用子目录。见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

> **注意**：压缩**不可逆**——压缩后的模型不支持继续微调，也不支持二次压缩。请在压缩前确认量化模板。

## 限制与

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)
- [模型调优](../../raw/model-user-guide/model-training/fine-tuning.md)
- [千问模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md)
- [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)
- [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)
- [调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)
- [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)
- [0 代码强化大模型安全合规能力](../../raw/_short/enhance-the-security-compliance-of-large-models-20037a5f23c7138a.md)
- [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)
- [语音合成模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model.md)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md)
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md)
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
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md)


