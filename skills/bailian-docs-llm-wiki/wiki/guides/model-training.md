# model training

百炼平台的模型训练（模型调优）覆盖数据准备、训练任务提交、产出模型管理与评测的完整链路，支持 SFT、DPO、CPT、RL、OPD 五种训练方式，以及文本生成、视觉理解、图像/视频生成、语音合成、决策模型等模型族。开发者可通过控制台、HTTP API/CLI、离线 SDK 或 AI 编程助手中的微调 Skill 发起训练，训练产出的模型经（可选）压缩后部署为推理服务。本文汇总各训练方式的支持范围、数据规格、关键参数与不可逆限制。

## 训练方式与地域支持

| 训练方式 | 用途 | 推荐数据量 | 地域 |
| --- | --- | --- | --- |
| SFT（监督微调） | 指令跟随、特定业务表现，支持全参/高效（LoRA）训练 | 上千条 | 全部站点 |
| DPO（直接偏好优化） | 正负样本偏好对齐、抑制幻觉、优化 bad case | 上百条 | 仅北京 |
| CPT（持续预训练） | 无标注数据注入领域知识 | ≥ 5000 万 Token | 仅北京 |
| RL（强化学习） | 奖励信号驱动策略优化，提升推理与工具调用能力 | 见专篇 | 仅北京 |
| OPD（蒸馏训练） | 教师模型逐 token 概率分布监督学生模型 | 见专篇 | 仅北京 |

推荐组合顺序为 `CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，各方式递进而非互斥，详见 [模型调优简介](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) 与 [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)。

按模型族划分的支持情况：

- **文本生成 / 视觉理解（千问系列）**：支持 SFT 全参与高效训练，部分模型支持 CPT/DPO；视觉理解的视频输入与工具调用需 qwen3.5+。具体模型 code 与支持矩阵以控制台为准。
- **图像生成**：`wan2.7-image`、`wan2.7-image-pro`、`qwen-image-2.0/2.0-pro/2.1-turbo/2.1-pro`，仅 SFT-LoRA，支持文生图与图生图，见 [微调图像生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-image-generation-finetune-guide.md)。
- **视频生成**：`wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`（首帧），`wan2.2-kf2v-flash` 及 `wan2.7-i2v` + `task_type=kf2v`（首尾帧），仅北京地域，见 [微调视频生成模型](../../raw/model-user-guide/model-training/fine-tuning/wan-video-generation-finetune-guide.md)。
- **语音合成**：`cosyvoice-v3-flash`（`efficient_sft`，仅 API）与 `qwen-audio-3.0-tts-flash`（`sft`，邀测），均仅北京地域。
- **决策模型**：`decision-model-preview-2026-09-24`，输出分类/评分/是非判断及概率，不生成文本，需联系商务经理开通，见 [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md)。

> **注意**：[调优数据上传规则](../../raw/_short/text-generation-tuning-data-upload-rules-28b04d7fad3dfa13.md) 称"日志回流全地域支持"，但 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) 明确仅华北2（北京）与新加坡可用，其他 Region 不显示入口。以日志回流专篇为准。

> **注意**：千问文本生成调优在新加坡仅支持 SFT，但图像生成中的 `qwen-image-2.0`、`qwen-image-2.0-pro` 在新加坡也可微调；不同模型族的地域清单不可互相套用。

## 数据准备

### 数据集与导入方式

数据集分为**训练集**与**评测集**，类型创建后不可变更。训练集支持文本生成、视觉理解、图生视频（首帧/首尾帧）、文生图片、图生图片、模型决策 7 种场景。导入方式见 [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md)：

| 方式 | 前置条件 | 说明 |
| --- | --- | --- |
| 本地上传 | 无 | 适合小批量 |
| 从 OSS 导入 | Bucket 打标签 `bailian-datahub-access=read` | 大批量；评测集不支持；仅北京 |
| 日志回流 | SLS 审计日志 + 推理日志开通并授权 | 仅 SFT 文本生成训练集 / prompt&completion 评测集 |
| API 上传 | API Key + 训练权限 | 独立通道，不在创建表单中 |

### 数据格式

| 训练方式 | 文件格式 |
| --- | --- |
| SFT 文本生成 | `jsonl`，ChatML `messages` 多轮结构 |
| SFT 多模态（图片/视频） | `zip`（`data.jsonl` + 媒体文件） |
| DPO | `jsonl`，`chosen` / `rejected` 偏好对 |
| CPT | `jsonl`，纯文本 `{"text": ...}` |
| RL / OPD | `jsonl`，`messages` + `rollout_extra`（SDK 上传） |
| 评测集 | `xlsx`（prompt&completion）/ `jsonl`、`xls`、`xlsx`（ChatML-messages） |

DPO 不支持视觉理解输入，CPT 仅支持纯文本；SFT 支持深度思考（thinking）与 function calling 样本。建议在创建数据集页面下载对应场景的数据模板。

### 数据清洗、增强与日志回流

- **数据流**：可视化画布搭建清洗（特殊内容移除、敏感信息打码等十种算子）与增强流程，仅北京地域，仅支持 SFT-文本生成训练集，暂不支持图片理解与 DPO 训练集，且**暂无可用 API**，见 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。
- **日志回流**：将 SLS 推理日志格式化为 JSONL 数据集，单次上限 10 万条，可多次回流到同一数据集的不同版本。开启顺序必须"先审计日志、再推理日志"，关闭必须反序；关闭后已有日志数据不可复原，且推理日志会持续产生 SLS 存储与读写费用。

## 关键参数

### 控制台训练任务

在**模型调优 → 创建训练任务**中配置：训练方式（SFT/DPO/CPT/RL/OPD）、SFT 下的**高效训练 / 全参训练**、任务名称、**任务优先级 L0–L3**（L0 最高，影响调度顺序）、计费方式。详见 [在控制台进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

### API 上传与提交

```bash
curl --request POST 'https://dashscope.aliyuncs.com/api/v1/files' \
  --header 'Authorization: Bearer '${DASHSCOPE_API_KEY} \
  --form 'files=@"/path/to/your/file.jsonl"' \
  --form 'purpose="fine-tune"'
```

新加坡地域基础地址为 `https://dashscope-intl.aliyuncs.com`。完整流程见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

### RL / OPD（离线 SDK）

核心入口为 `AgenticRL().run(...)`（异步，需包在 `asyncio.run(main())` 中），一步完成函数注册、数据上传与任务提交：

- `model`：学生/待训练模型；`teacher_model`：**OPD 唯一新增参数，传入即触发蒸馏**。
- `functions`：纯蒸馏（Model OPD）必须传 `None`，**不可传空列表 `[]`**；自定义 Rollout 即 Agentic OPD；Reward 可选，可多个并配 `weight`、`timeout`。
- `training_datasets` / `validation_datasets`：`DataSourceType.FILE_ID` + 本地路径，SDK 自动上传换取 file id。
- `runtime`：`cpu`、`memory_size`（生产须 ≥ 4096）、`disk_size`、`concurrency`、`capacity/min_capacity/max_capacity`、扩缩容阈值。
- 配置优先级：`__init__()` < YAML 配置文件 < `run()` / `submit_job()` 运行时参数。

函数组件通过 `AgentOutput`（`messages`、`reward_score`、`rollout_extra`、`rollout_metrics`）传递数据，`process()` 必须返回 `TaskStatus.SUCCESS` 或 `FAILED`（失败需填 `error`，框架据此重试或丢弃样本）。详见 [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) 与 [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)。

### 图像 / 视频 / 语音

- 万相图像按训练步数 `max_steps` 控制，千问图像按训练轮数 `n_epochs` 控制；两者流程与数据格式一致，超参与计费公式不同。
- 视频首尾帧训练通过 `task_type=kf2v` 切换。
- CosyVoice 用 `efficient_sft`，Qwen-Audio-TTS 用 `training_type=sft`；CosyVoice 调优产物为单音色独立模型，调用时 `voice` 必须固定为 `default`，且不支持 `instruction` 参数。

## 使用方式选型

| 途径 | 适用场景 | 备注 |
| --- | --- | --- |
| 控制台 | 需要训练曲线与可视化报表 | 支持全部五种训练方式与训练单元计费 |
| API / CLI | 脚本化、自动化集成 | 覆盖 SFT/CPT/DPO；仅按 Token 计费 |
| 离线 SDK | RL / OPD | 函数代码自动部署到云端运行 |
| 微调 Skill（bailian-ft） | 在 Qoder / Claude Code / Codex 中用自然语言完成全流程 | 需百炼 CLI ≥ 2.16.0，Node.js ≥ 18.17.0；每个产生费用的动作先出确认单 |

Skill 用法见 [使用百炼微调 Skill 进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/use-bailian-ft-skill.md)。RL 提交前建议按 [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) 执行"免费本地校验 → 远程函数测试 → 立即取消的冒烟提交"三层检查。

## 训练后链路

1. **我的模型**：统一管理调优产出模型与从 OSS 导入的 LoRA/全参微调模型（全参导入为白名单功能）。导入仅支持控制台，不支持 API/CLI；OSS Bucket 不支持归档类存储与 SSE-KMS 加密。见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。
2. **模型压缩（量化）**：将全精度微调模型转为低精度版本以降低部署 MU 规格。仅北京地域，仅支持百炼微调产出的自定义模型；**压缩不可逆，压缩后不支持继续微调或二次压缩**。见 [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md)。
3. **模型评测**：自定义评测（自有数据集 + 自定义维度）与基线评测（13 个文本基线 + 4 个视觉理解基线，仅北京）。评分器分大模型评估（数值型/分类型）、规则评估（字符串匹配/文本相似度）、人工评估三大类五种；支持多次采样 Pass@K、分桶导出与难例回流。见 [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) 与 [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md)。

> **注意**：多模态评测任务（视觉理解、文生图、图生图、图生视频）当前**仅支持人工评估维度**，且数据来源只能是评测数据集；大模型评估与规则评估文档中标注为"即将上线"，与控制台实际可选项可能存在时间差。

## 限制与注意事项

**不可逆操作**

- 数据集类型创建后不可变更；切换类型、场景或训练方式会清空已上传文件。
- 已发布版本不可再编辑，仅历史创建的草稿版本可在线编辑或删除。
- 模型压缩不可逆；关闭 SLS 日志后已有数据不可复原。
- 评测维度的评分器类型、排行榜关联的评测维度创建后不可修改，选错需删除重建。

**规格与配额**

- 数据集名称 ≤ 50 字符，描述 ≤ 200 字符；不支持创建或发布空数据集；数据集数量与导入数据量无上限。
- 日志回流单次 ≤ 10 万条。
- 评测维度名称 ≤ 20 字符、描述 ≤ 100 字符；大模型评估评分器 Prompt ≤ 20000 字符且至少含一个变量；人工标注维度最多 10 个。
- Qwen-Audio-TTS 训练录音总时长必须 > 30 分钟，单任务仅一位说话人，建议 1–10 小时、≥150 段、每段 2–30 秒。
- CosyVoice 训练数据必须为同一发音人，混合发音人会降低音色还原度；语种不能超出基础模型支持范围。

**计费与开通**

- 通过 API 创建的训练任务**仅支持按 Token 计费**，不支持模型训练单元（预付费/后付费）；需用训练单元请走控制台。
- RL 按训练单元小时计费（IV 型 24 实例后付费约 984 元/小时），冒烟提交约 16 元起，本地测试免费。
- RL、OPD、决策模型微调、Qwen-Audio-TTS 调优、全参模型导入均需联系商务经理/客户经理开通。
- 自定义评测会先调用被评测模型推理，产生推理费用；大模型评估另产生裁判模型评分费用（当前限时免费）；规则评估与人工评估无评分费用。

> **注意**：[训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) 说明"所有训练集创建提交后均为立即发布，不再支持先存为草稿"，而部分文档仍描述草稿编辑流程——草稿相关操作仅适用于历史创建的版本，新建流程请按立即发布理解。

> **注意**：模型支持列表（如 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) 中的千问3/2.5 导入清单与调优文档中的 qwen3.5/3.8 系列）更新节奏不同，文档数据可能滞后，实际以控制台界面显示为准。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [训练集与评测集](../../raw/model-user-guide/model-training/model-data-overview/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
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
- [CosyVoice模型调优](../../raw/_short/fine-tune-speech-synthesis-model-by-api-961a082a0e1a5d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/model-training/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/model-training/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [强化学习训练概述](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习提交前自检](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习开发指南](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [OPD 蒸馏训练](../../raw/model-user-guide/model-training/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Model OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [Agentic OPD 开发](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [决策模型微调最佳实践](../../raw/model-user-guide/model-training/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/model-training/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [使用百炼微调 Skill 进行模型调优](../../raw/model-user-guide/model-training/fine-tuning/use-bailian-ft-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-ft-skill)
- [创建自定义评测任务](../../raw/_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [模型评测](../../raw/model-user-guide/model-training/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [查看评测结果](../../raw/_short/view-evaluation-results-57262b43138e3408.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [评测任务](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建基线评测任务](../../raw/_short/create-baseline-evaluation-task-644af05297696563.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [人工标注评测](../../raw/_short/evaluation-manual-annotation-d9499dc8f91f52e8.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [排行榜](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [大模型评估](../../raw/_short/evaluation-dimension-llm-0e79ce833f170957.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [规则评估](../../raw/_short/evaluation-dimension-rule-d98afe2913f0935b.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [人工评估](../../raw/_short/evaluation-dimension-manual-f3bd8ee18da624b1.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [模型压缩](../../raw/model-user-guide/model-training/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)
- [评测维度](../../raw/_short/evaluation-metrics-e2db7de73abf0cc7.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [评测维度](../../raw/model-user-guide/model-training/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)


