# fine tuning

百炼平台的模型调优（fine tuning）用于在 Prompt 工程、插件调用等手段仍无法满足业务需求时，通过训练数据将行业知识、输出风格与行为偏好写入模型参数。平台覆盖文本生成、图像生成、视频生成、语音合成与决策模型五类场景，提供 SFT、CPT、DPO、RL、OPD 五种训练方式，并支持训练后的量化压缩与部署。整体链路为：准备数据 → 创建训练任务 → 发布 Checkpoint → （可选）模型压缩 → 部署调用。

## 支持的模型与训练方式

### 训练方式总览

| 训练方式 | 定位 | 典型用途 |
| --- | --- | --- |
| CPT 继续预训练 | 无标注数据补领域知识 | 金融术语、药品病理、法条判例 |
| SFT 监督微调 | 有标注样本学"做事" | 客服流程、编程范式、工具调用 |
| DPO 偏好训练 | 正负样本对，抑制幻觉 | bad case 优化、安全对齐 |
| RL 强化学习 | Reward 信号驱动策略探索 | 数学推理、Agent 稳定性、代码可执行性 |
| OPD 蒸馏训练 | 教师模型逐 token 概率分布监督学生模型 | 用轻量同族模型继承强模型能力 |

推荐顺序为 `CPT（可选）→ SFT → DPO（可选）→ RL（可选）`，各阶段递进而非互斥。详见 [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。

SFT 进一步分为**全参训练**（更新全部参数）与**高效训练**（LoRA 低秩适应）。图像/视频生成模型仅支持 SFT-LoRA 高效微调。

### 文本生成模型

华北2（北京）地域支持 Qwen3.8-27B、Qwen3.7-Plus-2026-05-26、Qwen3.6 系列（27B / Flash / Plus）、Qwen3.5 系列（27B / 9B / 4B / Flash）等，各模型对 CPT/SFT/DPO 及全参/高效的支持组合不同，以控制台展示为准。部分模型可选择训练模态（文本生成、视觉理解）与思考模式（Instruct、Thinking）。

> **注意**：[模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) 明确新加坡（国际）地域**仅支持 SFT**（高效与全参），DPO、CPT、RL、OPD、数据集挂载与模型压缩均只在华北2（北京）可用；两地域支持的模型范围也不同。跨地域开发前请先确认目标地域的能力矩阵。

### 其他模态

- **图像生成**：万相 `wan2.7-image` / `wan2.7-image-pro`，千问 `qwen-image-2.0` / `2.0-pro` / `2.1-turbo` / `2.1-pro`，支持文生图与图生图（含多图生图）。万相按训练步数 `max_steps` 控制，千问按轮数 `n_epochs` 控制，其余流程与数据格式一致。参见 [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md)。
- **视频生成**：`wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`（首帧）；`wan2.7-i2v`（设 `task_type=kf2v`）、`wan2.2-kf2v-flash`（首尾帧）。仅北京地域。参见 [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md)。
- **语音合成**：`cosyvoice-v3-flash`（`efficient_sft`）与 `qwen-audio-3.0-tts-flash`（`sft`，邀测）。均为单说话人音色定制，仅北京地域。
- **决策模型**：`decision-model-preview-2026-09-24`，一次前向输出分类/评分/是非判断及概率，不生成文本，仅支持高效训练。参见 [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md)。

## 数据格式与限制

文本生成调优数据基于 ChatML `messages` 结构，各训练方式的格式与支持元素如下（完整规则见 [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md)）：

| 训练方式 | 文件格式 | 说明 |
| --- | --- | --- |
| SFT 文本 | jsonl | system/user/assistant 多轮；支持普通对话、深度思考、工具调用及其组合，同一数据集可混合不同格式行 |
| SFT 多模态 | zip | `data.jsonl` + 图片/视频文件；视频输入与工具调用需 qwen3.5+ |
| DPO | jsonl | chosen/rejected 偏好对比；不支持视觉理解 |
| CPT | jsonl | 纯文本 `{"text": ...}` |
| RL / OPD | jsonl | `messages` + `rollout_extra`（透传业务数据/标准答案），通过 SDK 上传 |
| 评测集 | xlsx / jsonl / xls | [prompt](prompt.md)&completion 或 ChatML messages |

关键约束：

- SFT 单文件上限 **200 MB**；API 上传单文件上限 **300 MB**，有效文件总空间 **100 GB**、总数量 **10000 个**。
- 数据集类型（训练集/评测集）创建后不可变更；已发布版本不可编辑；切换类型、场景或训练方式会清空已上传文件。
- 新增版本采用新建模式，需重新导入全部数据。
- OSS 导入、云存储挂载仅北京地域可用。
- 建议数据量：CPT ≥ 1000 万 Token，SFT ≥ 1000 条正样本，DPO ≥ 100 条反馈/bad case。

> **注意**：SFT 数据集单文件上限（200 MB）与 API 文件上传接口的单文件上限（300 MB）是两个不同口径的限制，构造大文件时应以更严格的 200 MB 为准。

语音合成数据要求单独遵循各自规范：Qwen-Audio-TTS 每任务仅一位说话人，WAV 录音总时长必须超过 30 分钟（建议 1～10 小时、≥150 段，每段 2～30 秒），目录含 `data.jsonl` 与 `train/`；CosyVoice 混合多发音人会导致音色还原度下降。

## 使用方式

### 控制台

前往模型调优页面创建训练任务，选择训练方式（SFT/DPO/CPT/RL/OPD）、基础模型或"我的模型"（二次训练）、训练方法与超参，配置训练集与验证集。任务优先级分 L0～L3 四级，影响调度顺序。完整步骤见 [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

### HTTP API / 命令行

适用于 SFT、DPO、CPT，流程为：上传文件 → 创建任务 → 查询状态/日志 → 发布 Checkpoint。

```bash
curl --request POST 'https://dashscope.aliyuncs.com/api/v1/files' \
  --header 'Authorization: Bearer '${DASHSCOPE_API_KEY} \
  --form 'files=@"/path/to/data.jsonl"' \
  --form 'purpose="fine-tune"'
```

随后调用 `POST /api/v1/fine-tunes` 创建任务。详见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

> **注意**：通过 API 创建的训练任务**仅支持按 Token 计费**，不支持模型训练单元（预付费/后付费）；需要训练单元请走控制台。此外 CosyVoice 调优仅支持 API，控制台暂不支持——两条通道的能力并不完全对称。

### SDK（RL / OPD）

RL 与 OPD 通过 DashScope SDK 提交，核心入口为 `AgenticRL().run(...)`，一步完成函数注册、数据上传与任务提交；也支持分步操作与 YAML 配置，优先级为 `__init__()` < YAML < 运行时参数。

```python
client = AgenticRL()
result = await client.run(
    job_name="my-opd-job",
    model="qwen3.5-9b",                 # 学生模型
    teacher_model="qwen3.5-397b-a17b",  # 传入即触发 OPD 蒸馏
    training_datasets=[...], validation_datasets=[...],
    functions=None,                     # 纯蒸馏须传 None，而非 []
    hyper_parameters={"algorithm": "gspo", "learning_rate": 1e-6,
                      "n_epochs": 1, "n_rollouts": 8, "batch_size": 128},
    resources={"charge_type": "mtu_postpaid", "mtu_spec_code": "MTU4", "mtu_capacity": 24},
)
```

RL 需自行开发三类函数组件：**Rollout**（必须，生成 Agent 轨迹）、**Reward**（可选，单条评分）、**Group Reward**（可选，批量对比评分），分别继承 `AbstractRolloutProcessor` / `AbstractRewardProcessor` 并实现 `setup()` 与 `process()`，返回结果必须携带 `TaskStatus.SUCCESS` 或 `FAILED`。OPD 分为 Model OPD（原生 Rollout，纯蒸馏零代码）与 Agentic OPD（必须自定义 Rollout，支持 tools 与多轮交互）。参考 [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md) 与 [OPD 蒸馏训练概述](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-overview.md)。

## 关键参数

- **通用超参**：`n_epochs`（训练轮数）、`batch_size`、`learning_rate`、`lr_scheduler_type`；图像万相改用 `max_steps`，视频首尾帧任务用 `task_type=kf2v`。
- **决策模型**：仅开放 `batch_size`（1～1024）、`learning_rate`、`n_epochs`（1～200）三项。
- **RL 资源公式**：`mtu_capacity` 必须严格等于 `nnodes_rollout × n_gpus_rollout + nnodes_training × n_gpus_training`，调整任一参数须同步修改。16k 上下文档位下 qwen3.5-9b 推荐 IV 型 × 24，MoE 模型推荐 × 40，128k 上下文为 48。
- **函数 Runtime**：`cpu`、`memory_size`（生产环境须 ≥ 4096）、`disk_size`、`concurrency`、`capacity` / `min_capacity` / `max_capacity`、扩缩容阈值。
- **OPD 特有**：`teacher_model`（唯一新增参数，触发蒸馏）、`opd_teacher_*` 部署参数、Reward 的 `weight` 与 `timeout`。

## 训练后处理：压缩与部署

模型压缩特指量化（不含剪枝或知识蒸馏），将全精度微调模型转为低精度版本以降低部署 MU 规格，例如 `qwen3.5-flash-2026-02-23` 由 MU1×2 降至 MU5/MU8/MU9。创建时需指定源模型、产出模型名后缀（小写字母数字，≤8 位）、量化模板，部分模板还需最多 5 个已发布校准数据集（不支持 OSS 挂载数据集）。详见 [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md)。

> **注意**：压缩**不可逆**——压缩后的模型既不能继续微调，也不能二次压缩，且任务创建后配置不可修改。若后续仍有迭代计划，请在压缩前保留未压缩的微调模型。

## 限制与注意事项

- **地域差异**：多数高级能力（DPO/CPT/RL/OPD、OSS 挂载、模型压缩、视频与语音调优）仅华北2（北京）可用，新加坡地域能力有限，且需使用对应地域的 API Key 与基础地址（`dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com`）。
- **邀测与白名单**：RL、OPD、Qwen-Audio-TTS 调优、决策模型微调均需联系商务经理开通；Qwen3.7-Plus-2026-05-26 调优后的部署同样需联系商务。
- **权限**：RAM 子账号需被授予模型调用、训练与部署权限，否则任务创建或部署会失败。
- **计费**：SFT/DPO/CPT 可按 Token 或训练单元计费；RL/OPD 按训练单元小时计费（IV 型 24 实例后付费约 984 元/小时），预付费提前退订按小时单价 1.2 倍计费。语音调优含训练费与部署费两部分。
- **能力边界**：调优不会扩展基础模型的语种支持；CosyVoice 调优产物为单音色独立模型，`voice` 固定为 `default`，不支持指令控制（`instruction`），也不再提供声音复刻/设计。仅有单条音频或仅需调整语速情绪时，应优先使用声音复刻、声音设计或 SSML/指令控制，而非调优。
- **提交前自检**：RL 任务启动后才暴露的错误成本最高，建议按"免费本地校验 → 远程函数测试（`test_functions.py`）→ 立即取消的冒烟提交（约 16 元起）"分层验证后再正式提交，参见 [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md)。
- **可观测性**：RL/OPD 基于 OpenTelemetry 上报至 ARMS，通过 `@observe_processor`、`trace_client`、`trace_tool` 等装饰器接入，自定义指标经 `rollout_metrics` / `reward_metrics` 上报，可在控制台指标、轨迹、产出、日志页签查看。

## 来源文档

- [模型调优](../../raw/model-user-guide/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [千问模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)
- [语音合成模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Model OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [Agentic OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [OPD 蒸馏训练](../../raw/model-user-guide/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)


