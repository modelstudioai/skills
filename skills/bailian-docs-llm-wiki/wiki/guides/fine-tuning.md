# fine tuning

百炼平台的模型调优（Fine Tuning）用于在 Prompt 工程、插件调用等手段仍无法满足业务需求时，通过训练数据将行业知识、业务风格与人类偏好写入模型参数。平台提供 SFT（监督微调）、CPT（继续预训练）、DPO（偏好优化）、RL（强化学习）、OPD（在线策略蒸馏）五种训练方式，覆盖文本生成、图像生成、视频生成、语音合成与决策模型。完整生产链路为：模型调优 → （可选）模型压缩 → 模型部署。

## 支持的模型与功能

### 训练方式选型

各训练方式递进而非互斥，推荐顺序为 `CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，详见 [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)：

| 训练方式 | 目的 | 数据要求 |
| --- | --- | --- |
| CPT 继续预训练 | 补充领域知识（金融术语、药品病理等） | 海量无标注文本，建议 ≥1000 万 Token |
| SFT 监督微调 | 学习业务流程、指令跟随；分全参训练与高效训练（LoRA） | 输入 + 期望输出的正样本，建议 1000+ 条 |
| DPO 偏好优化 | 引入负反馈，针对 bad case 降低幻觉、对齐偏好 | chosen/rejected 对比样本，建议 100+ 条 |
| RL 强化学习 | 通过 Reward 信号驱动自主探索，提升推理/工具调用能力 | messages + rollout_extra，需自定义函数 |
| OPD 蒸馏训练 | 教师模型逐 token 概率分布监督学生模型，低成本继承强模型能力 | JSONL（messages + rollout_extra），纯蒸馏零代码 |

### 各类模型的调优支持

- **文本生成（千问系列）**：qwen3.8-27b、qwen3.6/3.5 系列等，不同模型对 CPT/SFT/DPO 及全参/高效训练的支持不同，以控制台展示为准。部分模型支持视觉理解模态与 Thinking 思考模式选择。
- **图像生成**：wan2.7-image(-pro)、qwen-image-2.0/2.1 系列，仅支持 SFT-LoRA 高效微调，支持文生图与图生图任务。万相按 `max_steps` 控制训练，千问按 `n_epochs` 控制，详见 [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md)。
- **视频生成**：wan2.7-i2v、wan2.5-i2v-preview、wan2.2-i2v-flash（首帧）及 wan2.2-kf2v-flash（首尾帧，或 wan2.7-i2v 设置 `task_type=kf2v`），仅 SFT-LoRA，仅北京地域，详见 [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md)。
- **语音合成**：Qwen-Audio-3.0-TTS-Flash（邀测，HTTP API SFT）与 cosyvoice-v3-flash（`efficient_sft`，仅 API）。两者均产出单音色定制模型，训练数据须为同一说话人。CosyVoice 调优产物 `voice` 固定为 `default`，不支持指令控制，且无法扩展基础模型语种范围，详见 [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md)。
- **决策模型**：decision-model-preview-2026-09-24（预览版，白名单开通），不生成文本，输出分类/评分/是非判断及概率，仅支持高效训练，超参仅 `batch_size`、`learning_rate`、`n_epochs` 三项，详见 [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md)。

> **注意**：地域限制——新加坡地域目前仅支持文本 SFT（高效与全参）及部分千问图像模型微调；DPO、CPT、RL、OPD、数据集挂载与模型压缩仅华北2（北京）可用。两地域支持的模型范围不同。

## 关键参数

### 通用配置

- **任务优先级**：L0～L3 四级，L0 最高，影响调度顺序。
- **计费方式**：按 Token 计费或模型训练单元（MTU，预付费/后付费）。API 创建的任务仅支持按 Token 计费；使用训练单元须通过控制台创建。
- **常用超参**：`n_epochs`（训练轮数）、`learning_rate`、`batch_size`；图像万相模型使用 `max_steps`；视频首尾帧任务用 `task_type=kf2v`。

### RL / OPD 专有配置

RL 与 OPD 通过 DashScope SDK（`AgenticRL` 客户端）提交，支持 run 一步完成、YAML 配置、分步 submit_job 三种方式，配置优先级为 `__init__()` < YAML < 运行时参数。核心要点见 [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md) 与 [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md)：

- **函数组件**：Rollout（轨迹生成，RL 必须）、Reward（单条评分，可选多个，带 `weight`）、Group Reward（批量对比评分，可选）。OPD 传入 `teacher_model` 即触发蒸馏；纯蒸馏须传 `functions=None`（而非空列表 `[]`）。
- **Runtime 资源**：`cpu`、`memory_size`（生产须 ≥4096）、`concurrency`、`capacity` 等弹性配置。
- **训练单元数量约束**：`mtu_capacity` 必须严格等于 `nnodes_rollout × n_gpus_rollout + nnodes_training × n_gpus_training`，调整任一参数须同步修改。
- **可观测**：基于 OpenTelemetry Tracing，通过 `@observe_processor`、`@observe_llm`、`@observe_tool` 等装饰器接入，指标导出至 ARMS 并在控制台展示。

## 使用方式

### 控制台

前往模型调优页面创建训练任务：选择训练方式 → 选择官方模型或"我的模型"（二次训练）→ 配置超参与数据集 → 提交。控制台支持全部五种训练方式，右侧摘要面板实时显示配置概览。操作细节见 [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

### API / SDK

SFT/DPO/CPT 通过 HTTP API 完成，流程见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)：

1. **上传文件**：`POST /api/v1/files`，`purpose="fine-tune"`，获取 `file_id`。
2. **创建任务**：`POST /api/v1/fine-tunes`。
3. **管理任务**：查询状态、日志、快照，以及列举/中止/删除均有对应接口。

RL 与 OPD 不走上述 HTTP 接口，须通过 SDK 提交；提交前建议使用 Demo 包的 `test_functions.py` 完成本地免费测试与冒烟验证（约 16 元起），避免任务启动后才暴露错误（IV 型 24 实例后付费约 984 元/小时），见 [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md)。

### 数据格式

各训练方式的数据规格详见 [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md)：

| 场景 | 格式 |
| --- | --- |
| SFT 文本 | jsonl，ChatML messages 多轮结构（system/user/assistant），支持深度思考、工具调用及组合 |
| SFT 多模态 | zip（data.jsonl + 图片/视频文件） |
| DPO | jsonl，chosen/rejected 偏好对比 |
| CPT | jsonl，纯文本 `{"text": ...}` |
| RL / OPD | jsonl，messages + rollout_extra（`solution` 存标准答案供 Reward 读取） |
| TTS | zip（data.jsonl + WAV 音频），Qwen-Audio-TTS 录音总时长须 >30 分钟 |
| 决策模型 | jsonl，state + questions（choice/noul/score 三类问题，label 硬标签 + 可选 target 软标签） |

## 限制和注意事项

- **文件配额**：单文件最大 300 MB（SFT 文本单文件上限 200 MB），有效文件总空间 100 GB、总数量 10000 个，存储无时间限制。
- **不可逆操作**：数据集类型创建后不可变更，已发布版本不可编辑；切换类型/场景/训练方式会清空已上传文件。
- **模型压缩**：仅北京地域、仅支持百炼微调产出的自定义模型；压缩不可逆，压缩后模型不能继续微调或二次压缩，创建任务前须确认量化模板。
- **邀测/白名单功能**：RL、OPD、Qwen-Audio-TTS 调优、决策模型均需联系商务经理开通；qwen3.7-plus-2026-05-26 调优后部署也需联系商务。
- **权限**：RAM 子账号须被授予模型调用、训练和部署权限。
- **TTS 能力边界**：调优不会新增语种支持；仅需单条音频克隆时用声音复刻，仅有文字描述时用声音设计，无需训练。

> **注意**：[模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) 中的支持模型表未列出 DPO 支持情况完整的最新模型清单（表中多数模型 DPO 列为 ×），而控制台文档声明支持 DPO 训练方式——具体某模型是否支持 DPO 请以控制台实际展示为准，勿仅依据文档表格判断。

## 来源文档

- [模型调优](../../raw/model-user-guide/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [千问模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [语音合成模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Model OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [Agentic OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [OPD 蒸馏训练](../../raw/model-user-guide/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)


