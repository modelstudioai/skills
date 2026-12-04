# fine tuning

百炼平台的模型调优（fine tuning）用于在 Prompt 工程、插件调用等手段仍无法满足业务要求时，通过训练把行业知识、输出风格与偏好约束写入模型参数。平台提供 SFT、CPT、DPO、RL、OPD 五种训练方式，覆盖文本生成、图像生成、视频生成、语音合成与决策模型，并可选做量化压缩以降低部署成本。整体链路为：数据准备 → 训练 → （可选）压缩 → 部署 → 调用。

## 支持的模型与功能

### 训练方式

| 方式 | 作用 | 提交入口 |
| --- | --- | --- |
| SFT 微调 | 有监督学习指令跟随，支持全参 / 高效（LoRA） | 控制台、API |
| CPT 继续预训练 | 无标注语料补领域知识 | 控制台、API |
| DPO 偏好训练 | chosen/rejected 正负样本，抑制幻觉、修 bad case | 控制台、API |
| RL 强化学习 | Rollout + Reward 驱动策略优化，提升推理与工具调用 | SDK（邀测） |
| OPD 蒸馏训练 | 教师模型逐 token 概率分布监督学生模型 | SDK（邀测） |

推荐递进顺序：`CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，各阶段互不排斥。数据量经验值：CPT ≥ 1000 万 Token，SFT ≥ 1000 条，DPO ≥ 100 条反馈样本。详见 [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) 与 [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

### 按模态划分

- **文本生成（千问）**：qwen3.8-27b、qwen3.6/3.5 系列等，不同型号对 CPT/SFT/DPO 及全参/高效的支持不同；部分 Plus/Flash 快照版仅支持 SFT 全参。支持视觉理解（图片/视频输入）、function calling、深度思考模式。
- **图像生成**：wan2.7-image(-pro)、qwen-image-2.0(-pro)、qwen-image-2.1-turbo/pro，仅 SFT-LoRA，支持文生图与图生图（含多图）。见 [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md)。
- **视频生成**：wan2.7-i2v、wan2.5-i2v-preview、wan2.2-i2v-flash（首帧）；wan2.7-i2v（`task_type=kf2v`）、wan2.2-kf2v-flash（首尾帧），仅 SFT-LoRA。见 [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md)。
- **语音合成**：`cosyvoice-v3-flash`（`efficient_sft`）与 `qwen-audio-3.0-tts-flash`（`sft`，邀测），均为单说话人音色定制。
- **决策模型**：`decision-model-preview-2026-09-24`，一次前向输出分类/评分/是非判断及概率，仅高效训练。见 [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md)。

> **注意**：地域能力不一致。新加坡仅支持文本 SFT（高效+全参）与 qwen-image-2.0/2.0-pro 图像微调；DPO、CPT、RL、OPD、数据集挂载、模型压缩、视频与语音调优均仅华北2（北京）可用。跨地域调用需切换 API Key 与基础地址（`dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com`）。

## 数据格式与限制

| 训练方式 | 文件格式 | 结构要点 |
| --- | --- | --- |
| SFT 文本 | jsonl | ChatML `messages`（system/user/assistant），可混合普通对话、thinking、tool_call 行 |
| SFT 多模态 | zip | `data.jsonl` + 图片/视频文件 |
| DPO | jsonl | `chosen` / `rejected` 偏好对 |
| CPT | jsonl | 纯文本 `{"text": ...}` |
| RL / OPD | jsonl | `messages` + `rollout_extra`（如 `solution` 存 ground truth），经 SDK 上传 |
| 评测集 | xlsx / jsonl / xls | [prompt](prompt.md)&completion 或 ChatML messages |
| TTS | zip | `data.jsonl`（`wav_fn`/`text`/`tts_instruction`）+ `train/*.wav` |
| 决策模型 | jsonl | `state` + `questions`（choice/noul/score，`label` 必填、`target` 软标签可选） |

关键约束（详见 [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md)）：

- 数据集类型（训练集/评测集）创建后不可变更；已发布版本不可编辑；切换类型/场景/训练方式会清空已上传文件。
- 新增版本为新建模式，需重新导入全部数据。
- 视觉理解视频输入与工具调用需 qwen3.5+；DPO/CPT 不支持多模态。
- TTS 录音总时长必须 > 30 分钟，建议 1–10 小时、≥150 段，每段 2–30 秒，采样率 ≥16 kHz，且必须为同一说话人。

> **注意**：单文件大小上限在不同文档中不一致——[调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md) 写 SFT 单文件 200 MB，而 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) 的文件接口限制为 300 MB。以实际上传接口校验为准，建议按 200 MB 切分。API 侧另有配额：有效文件总量 100 GB、总数 10000 个。

## 关键参数

**通用训练超参**：`n_epochs`、`batch_size`、`learning_rate`、`lr_scheduler_type`；SFT 需选择全参训练或高效训练（LoRA）。任务优先级 L0–L3，级别越高越早调度。

**图像/视频 LoRA**：万相按训练步数 `max_steps` 控制，千问图像按轮数 `n_epochs` 控制，两者计费公式不同；视频首尾帧任务用 `task_type=kf2v`。

**RL**：`hyper_parameters` 中的 `nnodes_rollout × n_gpus_rollout + nnodes_training × n_gpus_training` 必须严格等于申请的 `mtu_capacity`（16k 上下文与 128k 上下文推荐值不同）。函数 Runtime 生产环境 `memory_size >= 4096`，另需配置 `concurrency`、`capacity`、`timeout`、多 Reward 的 `weight`。参见 [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md) 与 [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-config-monitoring.md)。

**OPD**：传入 `teacher_model` 即触发蒸馏；`functions=None`（不能传空列表 `[]`）为纯蒸馏，仅传 Reward 组件为 Model OPD 叠加奖励，传 Rollout 组件为 Agentic OPD。典型超参 `algorithm=gspo`、`learning_rate=1e-6`、`n_rollouts=8`、`batch_size=128`，资源用 `resources={"charge_type":"mtu_postpaid","mtu_spec_code":"MTU4","mtu_capacity":N}`。见 [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md)。

**决策模型**：仅 `batch_size`（1–1024）、`learning_rate`、`n_epochs`（1–200）三项。

## 使用方式

### 控制台

进入模型调优页 → 创建训练任务 → 选择训练方式与模型（含训练模态、思考模式）→ 配置超参与数据集（选择已有数据集或挂载 OSS）→ 提交。二次训练时在「我的模型」中选择上一轮产出模型。控制台是唯一可使用模型训练单元（预付费/后付费）的入口。

### HTTP API（SFT / CPT / DPO）

```bash
# 1. 上传数据
curl -X POST 'https://dashscope.aliyuncs.com/api/v1/files' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F 'files=@"/path/data.jsonl"' -F 'purpose="fine-tune"'
# 2. 创建任务：POST /api/v1/fine-tunes（model / training_data 等）
```

后续可做任务查询、日志、快照管理、列举/中止/删除。完整流程见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

> **注意**：API 创建的任务仅支持按 Token 计费，不支持模型训练单元；需要独占算力请走控制台。

### SDK（RL / OPD）

`AgenticRL().run(...)` 一步完成函数注册、数据上传与任务提交；也支持分步操作与 YAML 配置，优先级为 `__init__()` < YAML < 运行时参数。RL 需实现 `AbstractRolloutProcessor`（必需）与 `AbstractRewardProcessor`（可选），返回结果必须带 `TaskStatus.SUCCESS/FAILED`；Rollout 的推理端点由框架注入 `RolloutInput.model_resource`，不要硬编码。开发细节见 [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md)。

提交前务必执行分层自检（本地校验 → 远程函数测试 → 立即取消的冒烟提交），参考 [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md)：RL 按训练单元小时计费（IV 型 24 实例后付费约 984 元/小时），启动后暴露的错误代价最高。

### 可观测

RL/OPD 基于 OpenTelemetry，添加 `@observe_processor`、`trace_client`、`trace_tool` 等装饰器后，轨迹与指标导出至 ARMS 并在控制台展示；自定义指标写入 `rollout_metrics` / `reward_metrics`。见 [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)。

## 模型压缩（可选环节）

对百炼微调产出的全精度模型做量化，降低部署 MU 规格与成本，例如 qwen3.5-flash-2026-02-23 从 MU1×2 降至 MU5/MU8/MU9。控制台创建任务需选择源模型、产出后缀（小写字母数字 ≤8 位）、量化模板，部分模板需校准数据（≤5 个已发布数据集，不支持 OSS 挂载）。

限制：仅北京地域；仅支持平台微调产出的自定义模型；**压缩不可逆**，压缩后不能再微调或二次压缩，任务创建后配置不可修改。详见 [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md)。

## 限制与注意事项

- **邀测/白名单**：RL、OPD、Qwen-Audio-TTS 调优、决策模型微调需联系商务经理开通；Qwen3.7-Plus-2026-05-26 调优后部署也需商务对接。
- **权限**：RAM 子账号需授予调用、训练、部署权限，并使用对应地域的 API Key。
- **能力边界**：TTS 调优不会扩展基础模型语种；CosyVoice 调优产物为单音色独立模型，`voice` 固定 `default`，不支持 `instruction` 指令控制（SSML/LaTeX 可用）。仅有单条录音应优先用声音复刻，仅有文字描述用声音设计。
- **成本取舍**：只有单条素材或仅需请求级风格调整时，不要用调优；调优涉及数据准备、训练与部署三重成本。
- **安全合规**：可通过零代码 SFT 将拒答与正向引导写入参数，参考 [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md)。

## 来源文档

- [模型调优](../../raw/model-user-guide/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [千问模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [语音合成模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [强化学习](../../raw/model-user-guide/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [OPD 蒸馏训练](../../raw/model-user-guide/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [Model OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [Agentic OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)


