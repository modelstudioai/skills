# model production

百炼平台的模型生产（Model Production）能力覆盖从微调训练、模型导入、模型压缩到在线部署的完整链路，支持文本生成、图像生成、视频生成和语音合成四类模型。开发者可通过 REST API 完成调优任务创建、Checkpoint 管理、模型量化压缩、专属部署及吞吐预留等操作，实现定制模型的端到端生产与上线。

---

## 支持的模型与功能概览

| 功能模块 | 支持模型类型 | API 基础路径 |
|---------|------------|-------------|
| 微调训练 | 文本生成、图像生成、视频生成、语音合成 | `/api/v1/fine-tunes` |
| 模型导入 | 全参调优 / LoRA 调优模型（OSS） | `/api/v1/custom-models/import` |
| 模型压缩 | 自定义全参调优模型（量化） | `/api/v1/fine-tunes/compress` |
| 模型部署 | 文本、图像、视频、语音 | `/api/v1/deployments` |
| 吞吐预留 | 按 TPM 购买独占容量 | `/api/v1/deployments`（含 capacity-instances） |
| 智能路由 | 多模型路由策略 | `/api/v1/deployments`（`plan=mr`） |

详细接口说明参见 [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)、[模型部署](../../raw/model-api-reference/model-production/deployments-api.md) 和 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。

---

## 微调训练

### 各模态支持的基准模型与训练方式

**文本生成**：支持 `cpt`、`sft`、`efficient_sft`、`dpo_full`、`dpo_lora` 五种训练方式。关键超参数包括 `n_epochs`、`batch_size`、`max_length`（三者影响计费，必须填写）。强化学习（RL）与 OPD 蒸馏训练需通过 DashScope SDK/CLI 提交，不走 REST API。详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)。

**图像生成**：基准模型包括 `wan2.7-image-pro`、`wan2.7-image`、`qwen-image-2.0` 系列等，仅支持 `efficient_sft`（LoRA）。万相系列使用 `max_steps` 控制训练量，千问系列使用 `n_epochs`。

**视频生成**：基准模型包括 `wan2.7-i2v`（首帧/首尾帧）、`wan2.5-i2v-preview`、`wan2.2-i2v-flash` 等，仅支持 `efficient_sft`。通过超参数 `task_type` 切换首帧（`i2v`）与首尾帧（`kf2v`）模式。

**语音合成（CosyVoice）**：当前仅支持 `cosyvoice-v3-flash`，训练方式为 `efficient_sft`。超参数分为 LM（语言模型，`lm_*` 前缀）和 FM（流匹配模型，`fm_*` 前缀）两组，可独立调整。推荐值：`lm_max_epoch=60`、`fm_max_epoch=100`。

### 数据集传入方式

所有模态均支持两种方式（二选一）：
- **API 上传**：通过文件管理 API 获取 `file_id`，传入 `training_file_ids` / `validation_file_ids`
- **OSS 挂载**：传入 `training_datasets` / `validation_datasets`

若未提供验证集，系统自动从训练集中划分。

### 任务管理与 Checkpoint

通过 [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) 接口可查询任务状态（`GET /api/v1/fine-tunes/{job_id}`）、取消和删除任务、获取训练日志。任务成功后，`output.finetuned_output` 即为产出模型 ID，可用于后续部署。

[Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) 支持列举、导出 Checkpoint 及查询验证结果。语音合成模型的 Checkpoint step 编号由 LM epoch × FM epoch 组合而成，排序按乘积从大到小。

---

## 模型导入

将 OSS 中存储的调优模型文件导入百炼平台，支持 `full`（全参）和 `lora` 两种权重类型。流程为：创建导入任务 → 轮询状态至 `SUCCESSED` → 创建部署。

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import
```

前提条件：已创建 OSS Bucket 并完成百炼平台的 OSS 授权，模型文件符合平台规范。详见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。

---

## 模型压缩

通过量化技术压缩自定义全参调优模型，降低推理显存占用。当前仅支持量化，且基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`。**LoRA 模型和已量化模型不支持压缩**。

典型流程：
1. `GET /api/v1/fine-tunes/compress/templates` — 获取可量化模型与模板
2. `POST /api/v1/fine-tunes/compress/jobs` — 创建压缩任务（传入 `model`、`template_id`、`output_model_suffix`）
3. 轮询任务状态至 `SUCCEEDED`
4. 使用 `quantized_output` 创建部署

> **注意**：压缩产出的模型支持的部署规格由所选量化模板决定。当前压缩功能限时免费。

---

## 模型部署

### 部署方式（plan）

| plan 值 | 说明 | 计费方式 |
|---------|------|---------|
| `dtu` | 独占吞吐，按输入/输出 TPM 购买容量，独占 GPU | 预付费（按月） |
| `mu` | 模型单元 | 后付费 |
| `cu` | 算力单元 | 后付费 |
| `lora` | LoRA 共享部署 | 按 Token 用量 |
| `mr` | 智能路由 | 后付费 |

DTU 是 MU 的继任方案，新购独占部署优先选择 DTU。使用前需在控制台开通并申请资源额度。

### 各模态部署要点

- **文本生成**：通过 `model_name` 指定微调产出模型 ID，`plan` 选择部署方式。DTU 部署需使用业务空间专属域名。详见 [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)。
- **图像/视频生成**：推荐 `plan=lora`，`capacity` 设为 1。视频生成额外需要 `aigc_config` 配置提示词模板。
- **语音合成**：CosyVoice 仅支持 `plan=mu`，需指定 `deploy_spec`（`MU5` 或 `MU2`），`capacity` 须为对应 base_capacity 的整数倍。

### 部署状态与管理

部署过程约需 **5～10 分钟**。通过 `GET /api/v1/deployments/{deployed_model}` 轮询，`status` 变为 `RUNNING` 即表示部署成功。[部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) 接口适用于所有模型类型，支持查询状态、修改限流、扩缩容及删除部署。

查询可部署模型列表：`GET /api/v1/deployments/models?version=v1.0&model_source=base|custom`，推荐使用 `version=v1.0` 获取完整部署方案信息。详见 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。

---

## 吞吐预留

吞吐预留通过专属模型 code 标识，每个预留可包含多个容量实例，各实例可独立扩缩容、续订或释放。核心接口包括创建预留、叠加购买容量实例、扩缩容、续订、设置自动续费、修改溢出策略等。

> **注意**：HTTP 请求成功（200）不等于容量操作成功。实例写接口返回的 `output.operation_status` 可能为 `FAILED`，必须通过查询容量操作状态接口确认成功后再使用更新的容量。

详见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

---

## 智能路由

智能路由复用部署接口，以 `plan=mr` 区分。支持 `EFFECT_FIRST`（效果优先）和 `COST_FIRST`（成本优先）两种路由策略，可配置备选模型。创建前需通过 `GET /api/v1/deployments/model-routing/versions` 查询可用路由版本及其支持的策略与候选模型。

> **注意**：智能路由仅支持华北2（北京）与新加坡地域，且仅支持后付费（`charge_type="post_paid"`）。

详见 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

---

## 认证与域名

所有接口统一使用 `Authorization: Bearer <api-key>` 鉴权，API Key 与地域绑定，不可跨地域使用。

| 场景 | 域名 |
|------|------|
| 北京地域通用 | `dashscope.aliyuncs.com` |
| 新加坡地域通用 | `dashscope-intl.aliyuncs.com` |
| 业务空间专属（各地域） | `{WorkspaceId}.{region}.maas.aliyuncs.com` |
| DTU 部署（必须） | 业务空间专属域名 |
| 弗吉尼亚地域 | `{WorkspaceId}.us-east-1.maas.aliyuncs.com` |

如需指定子业务空间，请求头携带 `X-DashScope-WorkSpace: <workspace-id>`。

---

## 限制与注意事项

1. **地域限制**：微调训练、模型导入、模型压缩、图像/视频/语音部署 API 当前仅在**华北2（北京）**开放。其他地域请通过控制台操作。文本生成部署的 MU/DTU 方式同样限北京，但新加坡地域有独立的部署入口。

2. **DTU 特殊约束**：DTU 仅支持预付费创建，不支持后付费；续费与自动续费变更目前仅支持控制台操作；不支持 `AssumedRoleUser` 角色身份；请求必须使用业务空间专属域名和对应 API Key。

3. **异步操作确认**：吞吐预留的容量操作为异步执行，HTTP 200 不代表操作成功，必须轮询操作状态确认。

4. **模型压缩范围**：仅支持特定基础模型的全参调优产出，LoRA 模型不可压缩。

5. **权限要求**：RAM 子账号需授予模型调用、训练和部署权限后方可使用相关 API。

> **注意**：不同文档中对部署地域的描述存在差异——文本生成部署文档提及新加坡地域入口（`dashscope-intl.aliyuncs.com`），而图像/视频/语音部署文档明确标注"仅北京"。实际使用时请以目标地域的控制台和可部署模型列表接口返回结果为准。

## 来源文档

- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)


