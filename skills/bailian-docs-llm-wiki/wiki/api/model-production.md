# model production

百炼平台的模型生产（Model Production）能力覆盖从微调训练、Checkpoint 管理、模型导入与压缩，到专属部署、吞吐预留和智能路由的完整链路。开发者可通过统一的 DashScope OpenAPI（`/api/v1/fine-tunes` 与 `/api/v1/deployments` 系列接口）以编程方式完成"训练 → 产出模型 → 部署为在线推理服务"的全流程，支持文本生成、图像生成、视频生成和语音合成四类模型。

## 功能总览

| 能力 | 基础路径 | 说明 |
| --- | --- | --- |
| 模型调优（微调） | `POST /api/v1/fine-tunes` | SFT/CPT/DPO 等训练，详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) |
| 调优任务管理 | `GET /api/v1/fine-tunes/{job_id}` | 查询、取消、删除任务及日志 |
| Checkpoint 管理 | `GET /api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出 Checkpoint，查询验证结果 |
| 模型导入 | `POST /api/v1/custom-models/import` | 将 OSS 中的调优模型文件导入平台 |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型 |
| 模型部署 | `POST /api/v1/deployments` | 按 `plan` 区分计费/部署方式 |
| 吞吐预留 | `/api/v1/deployments` + capacity-instances 子接口 | 容量购买、扩缩容、续订 |
| 智能路由 | `/api/v1/deployments`（`plan="mr"`） | 多模型路由策略配置 |

## 支持的模型与调优方式

### 文本生成

- 训练类型（`training_type`）：`cpt`、`sft`、`efficient_sft`、`dpo_full`、`dpo_lora`。
- `model` 可传基础模型 ID，也可传已调优产出的模型 ID 进行二次调优。
- 强化学习（RL）与 OPD 蒸馏**不走 REST API**，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。

### 图像生成

- 支持模型：`wan2.7-image`、`wan2.7-image-pro`（推荐文生图/图生图微调）、`qwen-image-2.0`、`qwen-image-2.0-pro`、`qwen-image-2.1-turbo`、`qwen-image-2.1-pro`。
- 地域差异：`qwen-image-2.0` 系列支持北京与新加坡；`qwen-image-2.1` 与 `wan2.7` 系列仅北京。详见 [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)。

### 视频生成

- 图生视频（首帧）：`wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`。
- 首尾帧生视频：`wan2.7-i2v`（超参数 `task_type=kf2v`）、`wan2.2-kf2v-flash`。
- 仅支持 `efficient_sft`（LoRA 高效微调），仅北京地域。

### 语音合成（CosyVoice）

- 当前仅支持 `cosyvoice-v3-flash`，训练类型仅 `efficient_sft`，仅北京地域。
- 超参数分为 LM（韵律相关，`lm_*` 前缀）与 FM（音色相关，`fm_*` 前缀）两组，可独立调整。关键必选参数如 `lm_max_epoch`（推荐 60）、`lm_step`（推荐 5）、`lm_batch_size`（推荐 1000）、`fm_max_epoch`（推荐 100）等，参见 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。

## 关键参数

### 微调任务通用请求体

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 基准模型 ID 或已调优模型 ID |
| `training_type` | 视模型 | 文本生成可选；图像/视频/语音仅 `efficient_sft` |
| `training_file_ids` / `training_datasets` | 二选一 | API 上传的文件 ID 或 OSS 挂载数据集 |
| `validation_file_ids` / `validation_datasets` | 否 | 均不提供时系统自动从训练集划分 |
| `hyper_parameters` | 视模型 | 文本生成中 `n_epochs`、`batch_size`、`max_length` 影响费用，**必须填写**；不同模型的参数集合与默认值以控制台为准 |

### 部署请求体（按 plan 区分）

| 参数 | 说明 |
| --- | --- |
| `model_name` | 微调/导入/压缩产出的模型标识（非基础模型名），来自 `output.finetuned_output` 或导入任务的 `output.model_name` |
| `plan` | `dtu`（独占吞吐，预付费）、`mu`（模型单元）、`cu`（算力单元）、`lora`（共享部署，按 Token 计费）、`mr`（智能路由，后付费） |
| `capacity` | 实例/资源单元数量，须为 `base_capacity` 的整数倍 |
| `deploy_spec` | 部署模板规格（如 CosyVoice 的 `MU5`/`MU2`），通过可部署模型列表接口的 `template_id` 获取 |
| `billing_method` / `charge_type` | 计费方式，如 `POST_PAY`、`post_paid`、`pre_paid` |
| `aigc_config` | 视频生成部署必选，控制提示词来源（`use_input_prompt`）与预设模板 |

完整参数与示例见 [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 和 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。

## 使用方式

### 认证与域名

所有接口通过 `Authorization: Bearer <api-key>` 鉴权，JSON 请求体附带 `Content-Type: application/json`。**API Key 与地域绑定，不可跨地域使用**。

- 北京：`dashscope.aliyuncs.com`
- 新加坡：`dashscope-intl.aliyuncs.com`
- 业务空间专属域名：`{WorkspaceId}.{region}.maas.aliyuncs.com`（各地域均可用）
- **DTU 部署必须使用业务空间专属域名**（如 `ws-vxxx.cn-beijing.maas.aliyuncs.com`）及该业务空间的 API Key，不能用 `dashscope.aliyuncs.com`。
- 指定子业务空间时携带请求头 `X-DashScope-WorkSpace: <workspace-id>`。

### 典型流程

1. **训练**：`POST /api/v1/fine-tunes` 创建任务 → 轮询 `GET /api/v1/fine-tunes/{job_id}` 直到 `status=SUCCEEDED`，取 `finetuned_output` 作为产出模型 ID。
2. **（可选）Checkpoint 导出**：`GET .../checkpoints` 列举中间产物并导出，图像/视频模型还可查询 Checkpoint 验证结果。
3. **（可选）压缩**：`GET /api/v1/fine-tunes/compress/templates` 获取 `template_id` → `POST .../compress/jobs` 创建任务 → 轮询至 `SUCCEEDED` 后用 `quantized_output` 部署。
4. **部署**：先 `GET /api/v1/deployments/models?version=v1.0&model_source=custom` 查询可部署模型与模板 → `POST /api/v1/deployments` 创建 → 轮询 `GET /api/v1/deployments/{deployed_model}` 直到 `status=RUNNING`（约 5～10 分钟）。
5. **管理**：修改限流、扩缩容、删除均复用 deployments 系列接口，见 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)。

### 模型导入

将 OSS 中的调优模型文件（`full` 全参 / `lora`）导入平台：创建导入任务 → 轮询状态至 `SUCCESSED` → 创建部署。需先完成 OSS Bucket 授权，且**仅北京地域开放 API**，其他地域走控制台。详见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。

### 吞吐预留

每个吞吐预留由专属模型 code（`deployed_model`）标识，可包含多个容量实例（`instance_id`），支持叠加购买、扩缩容、续订、自动续费开关、退订及溢出策略修改。操作为异步：写接口返回 `operation_id`，需通过 `GET .../operations/{id}` 确认最终状态。详见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

### 智能路由

复用部署接口，以 `plan="mr"` 区分，仅支持后付费（`charge_type="post_paid"`）。创建前先调用 `GET /api/v1/deployments/model-routing/versions` 查询可用路由版本、支持的策略（如 `EFFECT_FIRST`、`COST_FIRST`）与备选模型。详见 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

## 限制和注意事项

### 地域限制汇总

| 功能 | 北京 | 新加坡 |
| --- | --- | --- |
| 文本生成微调 / 调优任务管理 | ✅ | ✅（模型范围有差异） |
| 图像生成微调 | ✅ | 部分模型（qwen-image-2.0 系列） |
| 视频生成 / 语音合成微调 | ✅ | ❌ |
| Checkpoint 管理、模型导入、模型压缩 | ✅ | ❌（走控制台） |
| MU / DTU 部署 | ✅ | ❌ |
| 吞吐预留、按 Token 用量部署、智能路由 | ✅ | ✅ |

> **注意**：[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 的适用范围声明 MU/DTU 仅支持北京，但同页仍给出新加坡的 `POST` 端点示例；而 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) 明确吞吐预留与按 Token 用量部署也支持新加坡。请以部署方式（plan）而非页面端点判断地域可用性。

### 其他要点

- **HTTP 200 ≠ 操作成功**：吞吐预留的实例写接口即使返回 200，`output.operation_status` 也可能为 `FAILED`，必须检查操作状态后再使用更新的容量。
- **DTU 约束**：仅预付费（`pre_paid`），不支持后付费创建；续费与自动续费变更仅支持控制台；不支持 `AssumedRoleUser` 角色身份；使用前需在控制台开通并申请资源额度。DTU 是 MU 的继任方案，新购独占部署优先选择 DTU。
- **模型压缩前提**：仅支持自定义**全参**调优模型，基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；LoRA 模型和已量化模型不支持。`output_model_suffix` 最多 8 字符，仅小写字母和数字。当前压缩功能限时免费。
- **部署前置校验**：图像/视频/语音部署前须确认调优任务 `status=SUCCEEDED`；CosyVoice 部署仅支持 `plan="mu"`，`MU5` 要求 capacity 为 1 的整数倍，`MU2` 要求为 8 的整数倍。
- **权限**：RAM 子账号需授予模型调用、训练和部署权限。
- **分页参数**：多数列表接口 `page_size` 上限为 100，但智能路由版本列表接口上限为 1000，注意区分。

> **注意**：模型导入任务的成功状态拼写为 `SUCCESSED`（见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)），而调优/压缩任务为 `SUCCEEDED`。编写状态轮询逻辑时勿混用。

## 来源文档

- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)


