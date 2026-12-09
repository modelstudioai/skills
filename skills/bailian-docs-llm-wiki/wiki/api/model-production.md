# model production

模型生产（Model Production）是百炼平台面向开发者的模型定制与上线能力，覆盖模型调优（微调）、Checkpoint 管理、模型导入、模型压缩、模型部署、吞吐预留与智能路由的完整链路。所有能力均通过 DashScope OpenAPI 暴露，典型流程为：创建调优任务 → 轮询任务状态至 `SUCCEEDED` → （可选）导出 Checkpoint / 压缩 / 导入 → 创建部署 → 调用推理服务。本页汇总各接口的入口、关键参数与地域限制，详细字段请查阅对应原始文档。

## 功能总览

| 模块 | 基础路径 | 说明 |
| --- | --- | --- |
| 模型调优 | `/api/v1/fine-tunes` | 文本、图像、视频、语音合成模型的微调训练 |
| Checkpoint 管理 | `/api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出 Checkpoint，查询验证结果 |
| 模型导入 | `/api/v1/custom-models/import` | 将 OSS 中的调优模型文件导入平台 |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型，降低推理成本 |
| 模型部署 | `/api/v1/deployments` | 将模型发布为在线推理服务（含 DTU/MU/LoRA/按 Token 用量等方案） |
| 吞吐预留 | `/api/v1/deployments` + `/capacity-instances` | 预留吞吐容量，支持叠加购买、扩缩容、续订 |
| 智能路由 | `/api/v1/deployments`（`plan="mr"`） | 多模型路由服务，复用部署接口 |

模块索引见 [模型生产](../../raw/model-api-reference/model-production.md)。

## 认证与域名

- 请求头统一携带 `Authorization: Bearer <api-key>`；JSON 请求体需 `Content-Type: application/json`。
- **API Key 与地域绑定，不可跨地域使用**。北京地域使用 `dashscope.aliyuncs.com`，新加坡地域使用 `dashscope-intl.aliyuncs.com`。
- 业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com` 各地域均可用；指定子业务空间时携带请求头 `X-DashScope-WorkSpace: <workspace-id>`。
- **DTU 部署必须使用业务空间 `maas.aliyuncs.com` 域名及该业务空间的 API Key**，不能用 `dashscope.aliyuncs.com`。
- RAM 子账号需授予模型调用、训练和部署权限。

## 模型调优

### 支持的模型类型与训练方式

| 类型 | 基准模型示例 | training_type | 可用地域 |
| --- | --- | --- | --- |
| 文本生成 | qwen 系列（也可对已调优模型再次调优） | `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora` | 北京、新加坡 |
| 图像生成 | `wan2.7-image(-pro)`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/pro` | — | 北京；`qwen-image-2.0` 系列另支持新加坡 |
| 视频生成 | `wan2.7-i2v`（首帧/首尾帧，超参 `task_type` 切换）、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅 `efficient_sft` | 仅北京 |
| 语音合成 | `cosyvoice-v3-flash` | 仅 `efficient_sft` | 仅北京 |

创建接口统一为 `POST /api/v1/fine-tunes`，详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)、[图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)、[视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) 与 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走本 REST API**，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。`/api/v1/fine-tunes` 仅适用于 SFT/CPT/DPO 微调。

### 关键请求参数

- `model`（必选）：基础模型 ID，或已有调优任务产出的模型 ID。
- `training_file_ids` / `training_datasets`：二选一。前者为上传文件 API 返回的文件 ID 数组，后者支持 OSS 挂载。验证集同理（`validation_file_ids` / `validation_datasets`），均不提供时系统从训练集自动划分。
- `hyper_parameters`（可选）：超参数因模型而异，实际默认值以控制台同模型同训练方式的展示为准。文本生成常用 `n_epochs`、`batch_size`、`max_length`、`learning_rate`、`lr_scheduler_type`、`split`。
- CosyVoice 的 `hyper_parameters` 为**必选**，且 LM（韵律）与 FM（音色）两个子网络解耦，超参分别以 `lm_*`、`fm_*` 前缀区分，如 `lm_max_epoch`（推荐 60）、`lm_step`（推荐 5）、`lm_num`（推荐 3）、`lm_batch_size`（推荐 1000）。

### 任务管理与 Checkpoint

- 查询/取消/删除任务、查询日志：`GET /api/v1/fine-tunes/{job_id}` 等，北京与新加坡均可用，见 [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)。任务成功后 `output.finetuned_output` 即产出模型 ID，用于后续部署。
- Checkpoint 列举/导出支持全部四类模型；验证列表与验证结果查询仅支持图像、视频生成。**Checkpoint 管理接口仅北京可用**，见 [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)。
- `checkpoint_id` 格式为 `{job_id}:checkpoint-{step编号}`；CosyVoice 的 step 由 LM epoch × FM epoch 组合，排序按乘积从大到小。

## 模型导入与压缩

### 模型导入

将 OSS 中存储的调优模型文件导入平台，支持 `full`（全参）与 `lora` 两种权重类型。流程：创建导入任务 → 轮询状态（`PENDING` → `RUNNING` → `SUCCESSED`/`FAILED`）→ 创建部署。前提：已创建 OSS Bucket 并完成百炼平台的 OSS 授权。

```http
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import
```

**仅北京 Region 开放**，其他地域请使用控制台。详见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。

### 模型压缩

通过量化压缩自定义**全参调优**模型，降低显存占用、提升吞吐。当前限时免费。

- 前提：基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；**LoRA 模型和已量化模型不支持**。
- 流程：`GET /compress/templates` 获取 `template_id` → `POST /compress/jobs` 创建任务 → 轮询至 `SUCCEEDED` → 用 `quantized_output` 创建部署。
- `output_model_suffix` 最多 8 字符，仅小写字母和数字。
- 仅北京 Region 开放。完整接口与错误码见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。

## 模型部署

### 部署方案（plan）与地域

| plan | 计费 | 说明 | 地域 |
| --- | --- | --- | --- |
| `dtu` | 预付费（按月），`charge_type="pre_paid"` | 独占吞吐，按输入/输出 TPM 购买容量，独占 GPU；MU 的继任方案，新购优先选择 | 北京 |
| `mu` | 后付费 | 模型单元部署；CosyVoice 调优模型仅支持此方式 | 北京 |
| `lora` | — | LoRA 高效微调模型推荐部署方式（图像/视频） | 北京 |
| 吞吐预留 / 按 Token 用量 | — | 见下文吞吐预留 | 北京、新加坡 |
| `mr` | 仅后付费 | 智能路由 | 北京、新加坡 |

创建接口统一为 `POST /api/v1/deployments`，通用参数：

- `model_name`（必选）：**微调/导入/导出产出的模型 ID**（非基础模型名），来自调优响应的 `output.finetuned_output` 或导出详情的 `output[].model_name`。
- `capacity`（必选）：资源实例数量，须为 `base_capacity` 的整数倍。CosyVoice：`deploy_spec=MU5` 时 capacity 为 1 的整数倍，`MU2`（旗舰级复杂推理版）时为 8 的整数倍。
- `deploy_spec`：部署模板规格，通过可部署模型列表接口的 `template_id` 获取。
- 视频生成额外必选 `aigc_config`：`use_input_prompt=false`（默认）时忽略调用传入的 [prompt](../guides/prompt.md)，强制使用配置的模板提示词；`true` 时直接使用传入 [prompt](../guides/prompt.md)。

各类型创建接口详见 [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)、[图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md)、[视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)、[语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)。

> **注意**：[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 的"适用范围"称 MU/DTU 仅支持北京，但正文同时给出了新加坡的 `POST` 地址示例。以适用范围声明为准：MU/DTU 目前仅北京开放，新加坡地址仅适用于该地域已开放的部署方式（吞吐预留、按 Token 用量）。

### 部署管理

管理接口适用于所有模型类型（文本/图像/视频/语音），见 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) 与 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)：

- 查询可部署模型：`GET /api/v1/deployments/models`，推荐 `version=v1.0` 获取含部署方案与模板的完整响应；`model_source=base|custom` 区分基础/微调模型；DTU 传 `plan=dtu`（无需 `version`，须用业务空间域名）。
- 查询部署状态：`GET /api/v1/deployments/{deployed_model}`，轮询至 `status=RUNNING` 即部署成功，**预计耗时 5～10 分钟**。
- 其余：列举部署、修改限流、扩缩容、删除部署。

DTU 限制：仅预付费创建；续费与自动续费变更**仅支持控制台操作**；不支持 `AssumedRoleUser` 角色身份；使用前需在控制台开通 DTU 并申请资源额度。

## 吞吐预留

每个吞吐预留通过专属模型 code（`deployed_model`）标识，可包含多个容量实例（`instance_id`），每个实例对应一次容量购买，可独立扩缩容、续订或释放。核心接口：

| 操作 | 接口 |
| --- | --- |
| 创建吞吐预留 | `POST /api/v1/deployments` |
| 叠加购买容量实例 | `POST /api/v1/deployments/{deployed_model}/capacity-instances` |
| 扩缩容 / 续订 / 自动续费 | `PUT .../capacity-instances/{instance_id}/scale`、`/renew`、`/auto-renew` |
| 退订实例 | `DELETE .../capacity-instances/{instance_id}` |
| 修改溢出策略 | `PUT /api/v1/deployments/{deployed_model}/update-overflowstrategy` |
| 查询容量操作状态 | `GET .../operations/{operation_id}` |

> **注意**：HTTP 请求成功不等于容量操作成功。实例写接口即使返回 HTTP 200，也须通过操作状态查询接口确认最终结果。`instance_id`、`operation_id` 一律使用接口返回值，不要根据字符串格式推断付费方式。

完整参数、状态机与错误码见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

## 智能路由

智能路由复用部署接口，请求以 `plan="mr"` 区分，**仅支持后付费**（`charge_type="post_paid"`），支持北京与新加坡。

- 创建/编辑前先查询可选路由版本：`GET /api/v1/deployments/model-routing/versions`（不传 `plan`），返回每个版本的 `supported_strategies`（如 `EFFECT_FIRST`、`COST_FIRST`）与 `supported_candidate_model_ids`。
- 列举：`GET /api/v1/deployments?plan=mr`；编辑配置：`PUT /api/v1/deployments/{deployed_model}/update`；删除：`DELETE /api/v1/deployments/{deployed_model}`。

详见 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

## 限制与注意事项汇总

1. **地域差异是首要约束**：视频/语音调优、Checkpoint 管理、模型导入、模型压缩、图像/视频/语音部署、MU/DTU 均仅北京可用；文本调优与管理、吞吐预留、按 Token 用量部署、智能路由支持北京+新加坡。未开放地域请走控制台。
2. API Key 与地域、（DTU 场景下）业务空间绑定，域名选错会直接鉴权失败。
3. 部署前必须确认调优任务 `status=SUCCEEDED`；部署后轮询至 `RUNNING` 再调用。
4. 异步写操作（容量实例、导入、压缩）均需轮询终态，不能以 HTTP 状态码判断业务成功。
5. 模型压缩仅支持指定基础模型的全参调优产物；LoRA 与已量化模型不可压缩。
6. RL/OPD 训练走 SDK/CLI，不在 `/api/v1/fine-tunes` 范围内。
7. 超参数默认值随模型变化，以控制台同配置展示为准；初次训练建议先用默认值。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)


