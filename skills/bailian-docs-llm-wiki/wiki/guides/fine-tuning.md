# fine tuning

百炼平台的模型调优（fine tuning）用于在 Prompt 工程、插件调用等手段无法满足业务要求时，通过训练把领域知识、输出风格与偏好对齐写入模型参数。平台提供 SFT（有监督微调）、CPT（继续预训练）、DPO（偏好训练）、RL（强化学习）、OPD（在线策略蒸馏）五种训练方式，覆盖文本生成、图像生成、视频生成、语音合成与决策模型。调优产物为自定义模型，需经（可选的）模型压缩后部署为推理服务才能调用。

## 支持的模型与训练方式

### 训练方式选型

推荐递进顺序（非互斥）：`CPT（可选）→ SFT → DPO（可选）→ RL（可选）`。

| 方式 | 作用 | 数据要求（经验值） | 训练粒度 |
| --- | --- | --- | --- |
| CPT 继续预训练 | 补领域知识 | ≥1000 万 Token 无标注文本 | 全参 |
| SFT 有监督微调 | 学业务流程、指令跟随、工具调用 | 1000+ 正样本 | 全参 / 高效（LoRA） |
| DPO 偏好训练 | 引入负反馈，针对 bad case 降幻觉 | 100+ 偏好对 | 全参 / 高效 |
| RL 强化学习 | 用 Reward 信号优化推理与决策 | messages + rollout_extra | 训练单元（MTU） |
| OPD 蒸馏训练 | 教师模型逐 token 监督学生模型 | messages + rollout_extra | 训练单元（MTU） |

详见 [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) 与 [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md)。

### 按模态划分

- **文本生成（千问）**：`qwen3.8-27b`、`qwen3.7-plus-2026-05-26`、`qwen3.6-*`、`qwen3.5-*` 等，各模型对 CPT/SFT/DPO 及全参/高效的支持不同，以控制台展示为准。部分模型可选训练模态（文本生成 / 视觉理解）与思考模式（Instruct / Thinking）。
- **图像生成**：`wan2.7-image`、`wan2.7-image-pro`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/pro`，仅支持 SFT-LoRA，支持文生图与图生图（含多图生图）。见 [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md)。
- **视频生成**：`wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`（首帧）；`wan2.2-kf2v-flash` 及 `wan2.7-i2v` + `task_type=kf2v`（首尾帧），仅 SFT-LoRA。见 [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md)。
- **语音合成**：`cosyvoice-v3-flash`（`efficient_sft`）与 `qwen-audio-3.0-tts-flash`（`training_type=sft`），均仅支持 HTTP API 提交。
- **决策模型**：`decision-model-preview-2026-09-24`，一次前向输出分类/评分/是非判断及概率，仅支持高效训练。见 [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md)。
- **RL / OPD**：RL 支持 `qwen3.5-9b`、`qwen3.6-flash-2026-04-16`、`qwen3.5-flash-2026-02-23`、`qwen3.6-35b-a3b`；OPD 为教师-学生配对（如 `qwen3.5-397b-a17b` → `qwen3.5-27b`），教师须为已开通且能力更强的同族模型。

### 地域可用性

| 能力 | 华北2（北京） | 新加坡（国际） |
| --- | --- | --- |
| SFT（高效/全参）、本地上传、日志回流、API 上传、多模态数据 | ✓ | ✓（模型范围不同） |
| DPO / CPT / RL / OPD、OSS 导入、云存储挂载 | ✓ | ✗ |
| 模型压缩 | ✓ | ✗ |
| 视频生成微调、CosyVoice / Qwen-Audio-TTS 调优、决策模型微调 | ✓ | ✗ |
| 图像生成微调 | ✓ | 仅 `qwen-image-2.0`、`qwen-image-2.0-pro` |

## 训练数据格式

| 训练方式 | 文件格式 | 结构要点 |
| --- | --- | --- |
| SFT 文本生成 | jsonl | ChatML `messages`，system/user/assistant；同一数据集可混合普通对话、深度思考、工具调用等格式，逐行独立 |
| SFT 多模态 | zip | `data.jsonl` + 图片/视频文件；支持视频抽帧 |
| DPO | jsonl | `chosen` / `rejected` 偏好对比 |
| CPT | jsonl | 纯文本 `{"text": "..."}` |
| 评测集 | xlsx / xls / jsonl | [prompt](prompt.md)&completion 或 ChatML messages |
| RL / OPD | jsonl（SDK 上传） | `messages` + `rollout_extra`（如 `solution` 存 ground truth） |
| 决策模型 | jsonl | `state` + `questions`，问题类型 `choice` / `noul` / `score`，含 `label`（硬标签）与可选 `target`（软标签概率） |
| Qwen-Audio-TTS | zip 目录 | `data.jsonl`（`wav_fn`/`text`/可选 `tts_instruction`、`language`）+ `train/*.wav` |

元素支持矩阵（文本生成范畴）：SFT 支持文本、图片理解、视频理解（qwen3.5+）、工具调用（qwen3.5+）、深度思考；DPO 仅支持文本与深度思考；CPT 与评测集仅支持文本。完整规格见 [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md)。

**配额与限制**

- 数据集单文件上限 200 MB；API 文件接口单文件上限 300 MB。
- API 有效文件总空间 100 GB、总数量 10000 个，存储无时间限制。
- 数据集类型（训练集/评测集）创建后不可变更；已发布版本不可编辑；切换类型、场景或训练方式会清空已上传文件；新增版本需重新导入全部数据。

> **注意**：[调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md) 标注单文件上限 200 MB，而 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) 的文件上传接口标注 300 MB。前者为数据集导入限制，后者为文件存储接口限制，准备数据时建议按 200 MB 从严控制。

## 关键参数

### 通用（SFT / DPO / CPT）

- `n_epochs`：训练轮数；`batch_size`：批大小；`learning_rate`：学习率。
- 训练方法：**全参训练**（全量更新参数）/ **高效训练**（LoRA 低秩适应）。
- 任务优先级：L0 > L1 > L2 > L3，影响调度顺序。
- 二次训练时选择「我的模型」中已产出的模型作为基座。

### 图像 / 视频生成

- 万相图像：以 `max_steps`（训练步数）控制训练过程；千问图像：以 `n_epochs`（训练轮数）控制。两者数据格式一致，超参与计费公式不同。
- 视频：`task_type=kf2v` 切换首尾帧训练；仅上传训练集时系统自动划分验证集。

### RL

- 函数组件：Rollout（必须）、Reward（可选，可多个并配 `weight`）、Group Reward（可选）。
- Runtime：`cpu`、`memory_size`（生产须 ≥4096）、`disk_size`、`concurrency`、`capacity`/`min_capacity`/`max_capacity`。
- 资源：`charge_type`（如 `mtu_postpaid`）、`mtu_spec_code`（如 `MTU4`）、`mtu_capacity`。

> **注意**：`mtu_capacity` 必须严格等于 `nnodes_rollout × n_gpus_rollout + nnodes_training × n_gpus_training`。推荐值随上下文档位变化（16k 与 128k 不同，如 128k 为 48），调整任一参数须按公式同步修改，详见 [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md)。

### OPD

- `teacher_model`：唯一新增参数，传入即触发蒸馏。
- `functions`：决定运行模式——`None` = 纯蒸馏（原生 Rollout）；仅 Reward 组件 = Model OPD + 任务奖励；含 Rollout 组件 = Agentic OPD（多轮/工具调用）。**纯蒸馏须传 `None` 而非 `[]`**。
- 超参示例：`algorithm="gspo"`、`learning_rate=1e-6`、`lr_scheduler_type="cosine"`、`n_epochs`、`n_rollouts`、`batch_size`；教师侧另有 `opd_teacher_*` 部署参数。

配置细节见 [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md)。

### 决策模型

仅 `batch_size`（[1,1024]）、`learning_rate`、`n_epochs`（[1,200]）三项；训练/评估/线上请求的问题 ID、类型、`instructions`、`criteria` 必须一致。

## 使用方式

### 控制台

进入[模型调优](https://bailian.console.aliyun.com/cn-beijing/model/tuning) → 创建训练任务 → 选择训练方式（SFT/DPO/CPT/RL/OPD）→ 选择模型与模态 → 配置超参 → 选择训练集/验证集（数据集选择或 OSS 挂载）→ 提交。右侧「训练任务摘要」实时展示模型、优先级与计费方式。建议在新增数据集页面下载对应场景的数据模板。

### HTTP API / Shell（SFT、DPO、CPT）

```bash
# 1. 上传调优文件
curl --request POST 'https://dashscope.aliyuncs.com/api/v1/files' \
  --header 'Authorization: Bearer '${DASHSCOPE_API_KEY} \
  --form 'files=@"/path/to/your/file.jsonl"' \
  --form 'purpose="fine-tune"'

# 2. 创建调优任务：POST /api/v1/fine-tunes（携带 file_id、model、训练方式与超参）
```

任务的查询、日志、快照管理及列举/中止/删除均有对应接口。国际地域改用 `https://dashscope-intl.aliyuncs.com`。完整流程见 [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

### SDK（RL / OPD）

三种提交方式：分步操作、一步完成 `run()`、YAML 配置；配置优先级 `__init__()` < YAML < `run()`/`submit_job()` 运行时参数。

```python
from dashscope.finetune.agentic_rl import AgenticRL
from dashscope.finetune.reinforcement import TrainingDataset, ValidationDataset, DataSourceType

client = AgenticRL()
result = await client.run(
    job_name="my-job",
    model="qwen3.5-9b",
    # teacher_model="qwen3.5-397b-a17b",  # 传入即为 OPD 蒸馏
    training_datasets=[TrainingDataset(data_source_type=DataSourceType.FILE_ID,
                                       file_name="./data/train.jsonl")],
    validation_datasets=[ValidationDataset(data_source_type=DataSourceType.FILE_ID,
                                           file_name="./data/validation.jsonl")],
    functions=None,                       # 纯蒸馏；RL 需注册 Rollout/Reward 组件
    hyper_parameters={...},
    resources={"charge_type": "mtu_postpaid", "mtu_spec_code": "MTU4", "mtu_capacity": 24},
)
```

`run()` 为异步方法，须包在 `async def main()` 中用 `asyncio.run(main())` 执行。函数开发见 [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md)；提交前建议按 [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md) 完成「本地免费校验 → 远程函数测试 → 立即取消的冒烟提交」三层检查（RL 按训练单元小时计费，启动后暴露的错误成本最高）。

### 可观测

RL 与 OPD 基于 OpenTelemetry 实现 Tracing，数据导出至 ARMS 并在控制台展示。在 `process()` 上加 `@observe_processor`，配合 `trace_client`/`@observe_llm`、`trace_tool`/`@observe_tool` 形成调用链；自定义指标通过 `rollout_metrics` / `reward_metrics` 上报。参考 [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md)。

## 训练后链路：压缩与部署

完整链路：**模型调优 → 模型压缩（可选）→ 模型部署**。模型压缩特指量化，不含剪枝或蒸馏，用于降低部署所需 MU 规格与成本。控制台「模型压缩」页配置任务名称、源模型、产出模型名后缀（小写字母+数字，≤8 位）、量化模板、校准数据（最多 5 个已发布数据集，不支持 OSS 挂载）。详见 [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md)。

## 限制和注意事项

**权限与开通**

- RAM 子账号需授予模型调用、训练、部署权限。
- RL、OPD、Qwen-Audio-TTS 调优、决策模型微调为邀测/白名单功能，需联系商务经理开通；`qwen3.7-plus-2026-05-26` 调优后部署也需联系商务经理。

**计费**

- 通过 API 创建的训练任务**仅支持按 Token 计费**，不支持模型训练单元；需使用训练单元（预付费/后付费）请走控制台。
- 训练单元预付费按月购买、最小计费粒度小时，提前退订按小时单价 1.2 倍计费；后付费按分钟折算。
- 图像模型中万相按训练步数、千问按训练轮数计费，公式不同。

**不可逆操作**

- 数据集类型创建后不可变更；已发布版本不可编辑；切换类型/场景/训练方式清空已上传文件。
- 模型压缩不可逆：压缩后不支持继续微调，也不支持二次压缩；压缩任务创建后配置不可修改。
- 仅支持压缩百炼平台微调产出的自定义模型，不支持基础模型或第三方模型。

**语音调优的能力边界**

- CosyVoice 调优产物是独立部署的单音色模型，`voice` 必须固定为 `default`，不再提供声音复刻/声音设计，且**不支持 `instruction` 指令控制**（SSML 与 LaTeX 仍可用）。
- 训练数据必须为同一发音人，混合多人会降低还原度；调优**不会扩展基础模型的语种支持**。
- Qwen-Audio-3.0-TTS-Flash 每任务仅一位说话人，录音总时长必须 >30 分钟，建议 1～10 小时、≥150 段、每段 2～30 秒、采样率 ≥16 kHz。
- 只有单条音频、或只需请求级调整语速情绪时，优先使用声音复刻 / 声音设计 / 指令控制 / SSML，而非调优。参考 [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md) 与 [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md)。

> **注意**：[0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md) 以 **Qwen3-8B** 为基座演示，而 [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) 的支持模型列表已为 Qwen3.5 及以上系列。该最佳实践中的模型名可能已过时，实际训练请以控制台可选模型为准（数据格式与流程仍适用）。

> **注意**：[在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) 中「百炼提供的三种调优方式并不互斥」为早期表述，当前控制台已支持 SFT/DPO/CPT/RL/OPD 五种；同时该文的调优顺序 `CPT → SFT → DPO` 在 RL 文档中已扩展为 `CPT → SFT → DPO → RL`。

## 来源文档

- [模型调优](../../raw/model-user-guide/fine-tuning.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning)
- [千问模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-text-generation-model)
- [调优数据上传规则](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)
- [模型调优简介](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-overview)
- [在控制台进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-on-console)
- [0 代码强化大模型安全合规能力](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/enhance-the-security-compliance-of-large-models.md) · [官网](https://help.aliyun.com/zh/model-studio/enhance-the-security-compliance-of-large-models)
- [使用 API 或命令行进行模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-api-guide)
- [微调图像生成模型](../../raw/model-user-guide/fine-tuning/wan-image-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)
- [微调视频生成模型](../../raw/model-user-guide/fine-tuning/wan-video-generation-finetune-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)
- [语音合成模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model)
- [模型压缩](../../raw/model-user-guide/fine-tuning/model-compression-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-introduction)
- [CosyVoice模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-speech-synthesis-model-by-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)
- [强化学习](../../raw/model-user-guide/fine-tuning/rl-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-overview)
- [强化学习训练概述](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-overview)
- [强化学习开发指南](../../raw/model-user-guide/fine-tuning/rl-overview/rl-function-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- [强化学习提交前自检](../../raw/model-user-guide/fine-tuning/rl-overview/rl-pre-submission-checklist.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
- [强化学习训练配置 — 提交与配置](../../raw/model-user-guide/fine-tuning/rl-overview/rl-training-config-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- [强化学习的可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/rl-overview/observable-configuration-for-reinforcement-learning.md) · [官网](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
- [OPD 蒸馏训练](../../raw/model-user-guide/fine-tuning/opd-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-overview)
- [OPD 蒸馏训练概述](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-overview)
- [Model OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-model-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-model-development-guide)
- [Agentic OPD 开发](../../raw/model-user-guide/fine-tuning/opd-overview/opd-agentic-development-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)
- [OPD 蒸馏训练配置](../../raw/model-user-guide/fine-tuning/opd-overview/opd-training-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-training-config)
- [OPD 蒸馏训练可观测配置与指标参考](../../raw/model-user-guide/fine-tuning/opd-overview/opd-observable-config.md) · [官网](https://help.aliyun.com/zh/model-studio/opd-observable-config)
- [决策模型微调最佳实践](../../raw/model-user-guide/fine-tuning/decision-model-tuning-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)
- [Qwen-Audio-TTS模型调优](../../raw/model-user-guide/fine-tuning/fine-tune-speech-synthesis-model/fine-tune-qwen-audio-tts.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)


