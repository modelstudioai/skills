# fine tuning

百炼平台的模型调优（fine tuning）用于在 Prompt 工程、插件调用等手段仍无法满足效果要求时，通过训练把业务知识、风格与偏好写入模型参数。平台覆盖文本生成、图像生成、视频生成、语音合成与决策模型五类场景，提供 SFT、DPO、CPT、RL、OPD 五种训练方式，支持控制台零代码提交与 API/SDK 编程提交两条路径。完整生产链路为：数据准备 → 模型调优 → （可选）模型压缩 → 模型部署 → 调用。

## 支持的模型与训练方式

### 文本生成模型

概念、流程与支持模型清单见 [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

| 训练方式 | 作用 | 典型数据量建议 |
| --- | --- | --- |
| CPT 继续预训练 | 无标注语料补领域知识 | ≥ 1000 万 Token |
| SFT 有监督微调 | 学业务流程、指令跟随、工具调用 | 1000+ 条正样本 |
| DPO 直接偏好优化 | 引入负反馈，针对 bad case 降幻觉 | 100+ 条偏好对 |
| RL 强化学习 | Reward 信号驱动推理/决策能力 | 问题 + 参考答案 |
| OPD 蒸馏训练 | 教师模型逐 token 监督学生模型 | messages + rollout_extra |

推荐顺序为 `CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，各阶段递进而非互斥。

SFT 进一步分为**全参训练**与**高效训练（LoRA）**。两者费用相同，若模型支持全参训练应优先选择全参。

部分可微调的文本模型（以控制台展示为准）：

- `qwen3.8-27b`：CPT / SFT 全参 / SFT 高效
- `qwen3.6-plus-2026-04-02`：CPT / SFT 全参
- `qwen3.5-27b`、`qwen3.5-9b`、`qwen3.5-4b`：SFT 全参 / SFT 高效
- `qwen3-32b`：CPT / SFT / DPO 全参与高效均支持
- Plus / Flash 系列快照版通常仅支持 SFT 全参；`qwen3.7-plus-2026-05-26` 调优后部署需联系商务经理

> **注意**：[模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) 声明"仅适用于华北2（北京）地域"，但 [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md) 明确 SFT、本地上传、日志回流、API 上传、多模态格式为全地域支持，仅 DPO/CPT/OSS 导入/云存储挂载限北京。实际以控制台可选项为准。

### 其他模态

| 场景 | 支持模型 | 训练方式 | 参考文档 |
| --- | --- | --- | --- |
| 图像生成（文生图/图生图） | wan2.7-image-pro、wan2.7-image、qwen-image-2.0/2.0-pro/2.1-turbo/2.1-pro | SFT-LoRA | [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md) |
| 视频生成（图生视频） | wan2.7-i2v、wan2.5-i2v-preview、wan2.2-i2v-flash、wan2.2-kf2v-flash | SFT-LoRA | [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md) |
| 语音合成 | qwen-audio-3.0-tts-flash（邀测）、cosyvoice-v3-flash | SFT / efficient_sft | [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)、[CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md) |
| 决策模型 | decision-model-preview-2026-09-24 | SFT 高效训练 | [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md) |

图像/视频微调均为北京地域、SFT-LoRA。万相按 `max_steps` 控制训练过程，千问图像按 `n_epochs` 控制，数据集格式一致但超参与计费公式不同。首尾帧视频通过 `task_type=kf2v` 指定。

## 数据格式与限制

详细规格见 [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md)。

| 训练方式 | 文件格式 | 结构要点 |
| --- | --- | --- |
| SFT 文本 | jsonl | ChatML `messages`，system/user/assistant |
| SFT 多模态 | zip | data.jsonl + 图片/视频文件 |
| DPO | jsonl | chosen / rejected 偏好对 |
| CPT | jsonl | 纯文本 `{"text": ...}` |
| RL / OPD | jsonl | `messages` + `rollout_extra`（SDK 上传） |
| 评测集 | xlsx / xls / jsonl | [prompt](prompt.md)&completion 或 ChatML |
| 决策模型 | jsonl | `state` + `questions`（choice/noul/score，label 必填、target 可选） |

关键约束：

- 单文件大小上限 200 MB（数据集侧），API 上传单文件上限 300 MB；有效文件总量配额 10000 个、总空间 100 GB，无存储时限。
- 同一数据集可混合不同格式行，每条记录独立选格式。
- SFT 支持普通对话、深度思考（thinking）、工具调用（function calling）及组合；视觉理解视频输入与工具调用需 qwen3.5+。
- `loss_weight` 取值 `(0.0, 1.0]`，默认支持 Qwen3.5 及以上。
- 数据集类型（训练集/评测集）创建后不可变更；已发布版本不可编辑；切换类型/场景/训练方式会清空已上传文件；新增版本需重新导入全部数据。

> **注意**：训练方式支持矩阵中评测集一行标记视觉理解为 ✗，但同文档说明评测集实际支持视觉理解、文生图、图生图、图生视频等多模态评测场景。矩阵仅覆盖文本生成调优范畴，多模态评测请以评测集格式章节为准。

TTS 调优数据要求：每个任务仅一位说话人，WAV 录音总时长必须超过 30 分钟，建议 1～10 小时、≥150 段，每段 2～30 秒，采样率 ≥16 kHz，目录含 `data.jsonl` 与 `train/`。

## 使用方式

### 控制台

参见 [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。流程：选择训练方式 → 选择模型（官方模型或"我的模型"二次训练）→ 选择训练模态/思考模式 → 超参配置 → 数据配置（数据集选择、OSS 挂载、验证集自动切分默认 10%）→ 训练资源配置 → 提交。任务优先级 L0～L3，级别越高越早调度。

### API / 命令行

参见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)，覆盖 SFT/DPO/CPT。

```bash
# 1. 上传数据
curl --request POST 'https://dashscope.aliyuncs.com/api/v1/files' \
  --header 'Authorization: Bearer '${DASHSCOPE_API_KEY} \
  --form 'files=@"/path/to/data.jsonl"' \
  --form 'purpose="fine-tune"'

# 2. 创建任务：POST /api/v1/fine-tunes
#    body: model / training_datasets / hyper_parameters / training_type
```

后续查询、日志、快照管理、列举/中止/删除均通过对应 API 完成。

> **注意**：通过 API 创建的训练任务仅支持按 Token 计费，不支持模型训练单元（预付费/后付费）。需要训练单元请走控制台。

### SDK（RL / OPD）

RL 与 OPD 不走 HTTP 调优接口，通过 `dashscope.finetune.agentic_rl.AgenticRL` 提交，支持分步操作、一步完成 `run()`、YAML 三种方式，配置优先级为 `__init__()` < YAML < 运行时参数。详见 [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md) 与 [OPD 蒸馏训练概述](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-overview.md)。

- **RL**：需自行开发 Rollout（必须）、Reward（可选）、Group Reward（可选）三类函数，继承 `AbstractRolloutProcessor` / `AbstractRewardProcessor`，返回结果必须带 `TaskStatus`。函数自动部署到云端，模型端点由框架注入 `RolloutInput.model_resource`，不要硬编码。开发细节见 [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md)。
- **OPD**：传入 `teacher_model` 即触发蒸馏。`functions=None` 为纯蒸馏（零代码）；仅传 Reward 为 Model OPD 加奖励；传 Rollout 组件则进入 Agentic OPD（支持多轮与结构化 tool_call）。参见 [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md)。

> **注意**：纯蒸馏必须传 `functions=None`，不能传空列表 `[]`，控制面对两者处理不保证相同。

## 关键参数

- **通用超参**：`n_epochs`、`learning_rate`、`batch_size`、`lr_scheduler_type` 等；并非所有模型都开放全部参数，以控制台显示为准。
- **决策模型**：仅 `batch_size`（[1,1024]）、`learning_rate`、`n_epochs`（[1,200]）三项，且只支持高效训练。
- **RL/OPD**：`algorithm`（如 gspo）、`n_rollouts`、`batch_size`、`learning_rate` 等，另需 `resources` 中的 `charge_type`（mtu_postpaid / mtu_prepaid）、`mtu_spec_code`、`mtu_capacity`。
- **函数 Runtime**：`cpu`、`memory_size`（生产须 ≥4096）、`disk_size`、`concurrency`、`capacity` / `min_capacity` / `max_capacity`、扩缩容阈值。
- **图像/视频**：万相 `max_steps`，千问图像 `n_epochs`，视频首尾帧 `task_type=kf2v`。

RL 资源存在硬性约束：`mtu_capacity` 必须严格等于 `nnodes_rollout × n_gpus_rollout + nnodes_training × n_gpus_training`，调整任一参数须同步修改。IV 型（MTU4）后付费 41 元/小时/实例，预付费 19,914 元/月/实例。

## 可观测与提交前自检

RL/OPD 基于 OpenTelemetry 实现 Tracing，数据导出至 ARMS 并在控制台展示。接入只需添加 OTel 依赖并在 `process()` 上加 `@observe_processor`，配合 `trace_client` / `@observe_llm` / `trace_tool` 形成调用链；自定义指标通过 `rollout_metrics` / `reward_metrics` 上报。参见 [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)。

RL 按训练单元小时计费（IV 型 24 实例约 984 元/小时），强烈建议先执行 [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md)：本地免费校验 → `test_functions.py` 远程函数测试 → 立即取消的冒烟提交（约 16 元起）→ 正式提交。

## 模型压缩（可选后置环节）

[模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md) 通过量化把全精度微调模型转为低精度版本，降低部署 MU 规格与成本，不涉及剪枝或知识蒸馏。

- 仅北京地域；仅支持百炼平台微调产出的自定义模型。
- 压缩不可逆：压缩后不支持继续微调，也不支持二次压缩；任务创建后配置不可修改。
- 校准数据最多选 5 个已发布数据集，不支持 OSS 挂载数据集。

## 限制与注意事项汇总

1. **地域**：DPO/CPT/OSS 导入/云存储挂载、图像与视频微调、TTS 调优、模型压缩、决策模型控制台提交均限华北2（北京），且须使用该地域 API Key。
2. **权限**：RAM 子账号需授予调用、训练、部署权限。
3. **邀测功能**：RL、OPD、Qwen-Audio-3.0-TTS-Flash、决策模型均需联系商务经理开通。
4. **能力边界**：CosyVoice 调优产物为单音色独立模型，`voice` 固定为 `default`，不支持指令控制（`instruction`），也不会扩展基础模型语种；只有单条音频或仅有文字描述时应改用声音复刻/声音设计。
5. **不可逆操作**：数据集类型变更、已发布版本编辑、模型压缩均不可回退，操作前确认。
6. **安全合规**：可通过零代码 SFT 将安全对齐写入参数，做法见 [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md)。

## 来源文档

- [千问模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model.md)
- [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md)
- [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)
- [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)
- [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md)
- [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md)
- [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md)
- [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md)
- [语音合成模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model.md)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)
- [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md)
- [强化学习](../../raw/model-user-guide/fine-tuning/rl-overview.md)
- [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md)
- [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md)
- [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-config-monitoring.md)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)
- [Model OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-model-development-guide.md)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-overview.md)
- [Agentic OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-agentic-development-guide.md)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/opd-overview/opd-observable-config.md)
- [OPD 蒸馏训练](../../raw/model-user-guide/fine-tuning/opd-overview.md)
- [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md)


