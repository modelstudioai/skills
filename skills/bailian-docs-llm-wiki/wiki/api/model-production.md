# model production

模型生产（Model Production）是百炼平台围绕"自定义模型全生命周期"提供的一组 OpenAPI，覆盖模型调优（微调训练）、模型导入、模型压缩、模型部署与在线服务管理，以及吞吐预留和智能路由等推理资源类能力。所有能力均以 REST 接口暴露，核心路径为 `/api/v1/fine-tunes`（训练侧）与 `/api/v1/deployments`（部署侧），典型链路为：训练 → 获取产出模型 ID → （可选压缩）→ 创建部署 → 轮询至 `RUNNING` → 调用推理。总入口见 [模型生产](../../raw/model-api-reference/model-production.md)。

## 能力总览

| 模块 | 主要接口前缀 | 说明 |
| --- | --- | --- |
| 模型调优 | `POST /api/v1/fine-tunes` | 文本、图像、视频、语音四类模型的微调任务创建 |
| 调优任务管理 | `GET/DELETE /api/v1/fine-tunes/{job_id}` | 查询、取消、删除任务与查询日志 |
| Checkpoint 管理 | `/api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出 Checkpoint，查询验证结果 |
| 模型导入 | `POST /api/v1/custom-models/import` | 从 OSS 导入外部调优权重 |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型 |
| 模型部署 | `POST /api/v1/deployments` | 将微调/导入模型发布为在线服务 |
| 部署管理 | `/api/v1/deployments/*` | 查询状态、可部署模型列表、扩缩容、限流、删除 |
| 吞吐预留 | `/api/v1/deployments/{deployed_model}/capacity-instances/*` | 预留容量的购买、扩缩容、续订、释放 |
| 智能路由 | `/api/v1/deployments`（`plan="mr"`） | 多模型路由服务 |

## 通用调用约定

- **鉴权**：请求头 `Authorization: Bearer <api-key>`；POST/PUT 请求体为 JSON 时须带 `Content-Type: application/json`。API Key 与地域绑定，不可跨地域使用。
- **域名**：北京 `dashscope.aliyuncs.com`，新加坡 `dashscope-intl.aliyuncs.com`；业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com` 各地域通用。**DTU 部署与模型导入必须使用业务空间专属域名**及该业务空间的 API Key。
- **子业务空间**：通过请求头 `X-DashScope-WorkSpace: <workspace-id>` 指定。
- **权限**：RAM 子账号需授予模型调用、训练、部署权限；DTU 接口不支持 `AssumedRoleUser` 角色身份。
- **响应结构**：成功统一为 `{"request_id": "...", "output": {...}}`；失败返回 `code` 与 `message`。

## 模型调优

### 支持的模型与训练方式

| 模态 | 基准模型（示例） | `training_type` | 地域 |
| --- | --- | --- | --- |
| 文本生成 | 千问系列基础模型，或其他调优任务产出的模型 ID（支持二次调优） | `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora` | 北京、新加坡 |
| 图像生成 | `wan2.7-image-pro`（推荐）、`wan2.7-image`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/pro` | 见对应文档 | `qwen-image-2.0(-pro)`：北京+新加坡；其余仅北京 |
| 视频生成 | `wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅 `efficient_sft`（LoRA） | 仅北京 |
| 语音合成 | `cosyvoice-v3-flash` | 仅 `efficient_sft` | 仅北京 |

文本生成接口的完整参数与地域说明见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)。

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走** `/api/v1/fine-tunes` REST 接口，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。本组 REST 接口仅适用于 SFT/CPT/DPO。

### 关键请求参数

- `model`（必选）：基准模型 ID 或已调优模型 ID。
- `training_file_ids` / `validation_file_ids`：通过上传文件 API 获得的文件 ID 数组；与 `training_datasets` / `validation_datasets`（OSS 挂载）**二选一**。验证集两者均不传时，系统从训练集自动划分。
- `training_type`：训练方法，取值随模态受限（视频、语音仅 `efficient_sft`）。
- `hyper_parameters`：超参数对象，**不同模型支持的集合与默认值不同**，建议在控制台选择相同模型与调优方式查看可用项。
  - 文本常见项：`n_epochs`、`batch_size`、`max_length`、`learning_rate`、`lr_scheduler_type`、`split`。
  - 视频：`task_type` 切换首帧（`i2v`，默认）与首尾帧（`kf2v`），`wan2.7-i2v` 两者均支持。
  - 语音（CosyVoice）：LM 与 FM 两个子网络解耦，超参分别以 `lm_*` / `fm_*` 前缀区分且为必选，如 `lm_max_epoch`（推荐 60）、`lm_step`（推荐 5）、`lm_num`（推荐 3）、`lm_batch_size`（推荐 1000）。

首次训练建议直接使用默认超参。

### 任务管理与 Checkpoint

- 查询任务：`GET /api/v1/fine-tunes/{job_id}`，关注 `output.status`（`SUCCEEDED` 表示训练成功）与 `output.finetuned_output`（产出模型 ID，部署时使用）。详见 [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)。
- 列举 Checkpoint：`GET /api/v1/fine-tunes/{job_id}/checkpoints`，按 `step` 从大到小排序；`checkpoint_id` 格式为 `{job_id}:checkpoint-{step}`。CosyVoice 的 step 由 LM epoch 与 FM epoch 组合，排序按两者乘积降序。
- 列举/导出 Checkpoint 支持文本、视频、图像、语音；**验证列表与验证结果查询仅支持视频与图像**。Checkpoint 相关接口仅在北京地域开放，参见 [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)。

## 模型导入

将 OSS 中的调优权重导入平台，导入成功后即可创建部署。

```http
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import
```

- 支持 `weight_type` 为 `full`（全参）与 `lora`；`source` 返回大写 `OSS`，`storage_info` 含 `bucket_name`、`object_key`。
- 前提：已创建 OSS Bucket 并完成百炼的 OSS 授权，模型文件结构符合导入规范。
- 流程：创建导入任务 → 轮询任务详情 → 成功后用 `output.model_name` 创建部署 → 不再需要时删除任务。
- 仅北京地域开放，详见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。

> **注意**：导入任务的成功状态拼写为 `SUCCESSED`，而调优任务与压缩任务使用 `SUCCEEDED`。编写状态机判断时不要复用同一常量。

## 模型压缩

通过量化降低显存占用、提升吞吐，接口位于 `/api/v1/fine-tunes/compress`：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/templates` | 列举可量化模型与配置模板 |
| POST | `/jobs` | 创建压缩任务 |
| GET | `/jobs`、`/jobs/{job_id}`、`/jobs/{job_id}/logs` | 列举、查询、日志 |
| POST | `/jobs/{job_id}/cancel` | 取消 |
| DELETE | `/jobs/{job_id}` | 删除 |

关键约束（详见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)）：

- 仅支持**自定义全参调优模型**，基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；**LoRA 模型与已量化模型不支持**。
- 请求体：`model`（调优模型 ID）、`template_id`（由 `/templates` 获取，如 `quant-flash-nvfp4-mlp-nomtp`）、`output_model_suffix`（≤8 字符，仅小写字母与数字）。
- 终态为 `SUCCEEDED` / `FAILED` / `CANCELED`；成功后用 `quantized_output` 创建部署，部署单元规格由量化模板决定。
- 仅北京地域开放；当前压缩功能限时免费（计费策略可能变化，以控制台为准）。

## 模型部署

### 部署方式（`plan`）

| `plan` | 计费 | 适用与地域 |
| --- | --- | --- |
| `lora` | 后付费 | LoRA 高效微调模型（图像/视频等）推荐 |
| `mu` | 后付费（`billing_method=POST_PAY`） | 模型单元部署；CosyVoice 调优模型仅支持 `mu`。北京 |
| `dtu` | 预付费（`charge_type=pre_paid`，按月） | 独占吞吐，按输入/输出 TPM 购买容量，独占 GPU；MU 的继任方案，新购独占部署优先选择。北京 |
| 吞吐预留 / 按 Token 用量 | 见对应文档 | 北京、新加坡 |
| `mr` | 仅后付费（`charge_type=post_paid`） | 智能路由。北京、新加坡 |

完整参数、可部署模型查询与扩缩容说明见 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。

> **注意**：[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 的"适用范围"声明 MU/DTU 仅支持北京，但正文同时给出了新加坡 Endpoint。以"适用范围"与部署 API 参考中的地域矩阵为准：新加坡仅开放吞吐预留与按 Token 用量部署，其余部署方式请走该地域控制台。

### 关键请求参数

- `model_name`（必选）：**微调或导入产出的模型 ID，不是基础模型名**。取调优响应的 `output.finetuned_output`（如 `wan2.5-i2v-preview-ft-202511111122-xxxx`），或导入/导出响应的 `output[].model_name`。
- `plan`（必选）：部署方式，见上表。
- `capacity`（必选）：资源单元/实例数量，须为 `base_capacity` 的整数倍；图像、视频部署推荐设为 1。
- `deploy_spec`（语音必选）：部署模板规格，取自可部署模型接口的 `template_id`。CosyVoice：`MU5` 要求 `capacity` 为 1 的整数倍，`MU2`（旗舰级复杂推理版）要求为 8 的整数倍。
- `billing_method`：语音部署当前支持 `POST_PAY`。
- `aigc_config`（视频必选）：提示词配置。`use_input_prompt=false`（默认）时忽略调用方传入的 prompt，强制使用 `aigc_config.prompt` 与 `lora_prompt_default` 模板；为 `true` 时直接使用传入 prompt，上述两项失效。
- DTU 额外项：`sku_code`、`template_code` 与容量范围通过 `GET /api/v1/deployments/models?plan=dtu` 查询；使用前需在控制台开通 DTU 并申请资源额度。

图像与语音的部署示例分别见 [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) 与 [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)。

### 查询可部署模型

```bash
curl "https://dashscope.aliyuncs.com/api/v1/deployments/models?page_no=1&page_size=100&version=v1.0&model_source=custom" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

- `model_source=base` 查基础模型，`custom` 查用户微调模型；推荐 `version=v1.0` 以获取含部署方案与模板信息的完整响应。
- `plan=dtu` 时仅返回 DTU 预付费模板，无需 `version`，且必须使用业务空间域名。
- `page_size` 默认 50，范围 1–100。

### 部署管理与状态轮询

`GET /api/v1/deployments/{deployed_model}` 查询状态，`status` 变为 **RUNNING** 表示部署成功可调用，过程通常需 **5～10 分钟**。响应含 `base_capacity`、`capacity`、`ready_capacity`、`charge_type` 等字段。管理接口（查询列表、修改限流、扩缩容、删除）适用于文本、图像、视频、语音全部模态，参见 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)。

> **注意**：DTU 的续费与自动续费变更**仅支持控制台操作**，API 不覆盖；而吞吐预留的容量实例支持通过 API 续订与设置自动续费。两者不要混用。

## 吞吐预留

吞吐预留用于预留推理容量：每个预留由一个专属模型 code（`deployed_model`，实例响应中同义字段为 `model_service_id`）标识，可包含多个容量实例，每个实例对应一次容量购买，可独立扩缩容、续订或释放。

| 任务 | 接口 |
| --- | --- |
| 创建吞吐预留 | `POST /api/v1/deployments` |
| 查询详情 / 列表 | `GET /api/v1/deployments/{deployed_model}`、`GET /api/v1/deployments` |
| 叠加购买容量实例 | `POST .../{deployed_model}/capacity-instances` |
| 扩缩容 / 续订 / 自动续费 | `PUT .../capacity-instances/{instance_id}/scale`、`/renew`、`/auto-renew` |
| 退订释放实例 | `DELETE .../capacity-instances/{instance_id}` |
| 修改溢出策略 | `PUT .../{deployed_model}/update-overflowstrategy` |
| 删除吞吐预留 | `DELETE /api/v1/deployments/{deployed_model}` |
| 查询操作状态 | `GET .../operations/{operation_id}` |

使用要点（详见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)）：

- `instance_id`、`operation_id` 一律使用接口返回值，**不要根据字符串格式推断付费方式**。
- 模型最小容量、步长、上限与可购买时长以目标地域的模型与购买限制为准，文档示例值均为占位。
- **HTTP 请求成功不等于容量已生效**，需通过查询详情或操作状态接口确认。

## 智能路由

智能路由复用部署接口，以 `plan="mr"` 区分，仅支持后付费，开放北京与新加坡地域。

- 创建前先调 `GET /api/v1/deployments/model-routing/versions`（不传 `plan`）获取 `route_model_version`、`supported_strategies`（如 `EFFECT_FIRST`、`COST_FIRST`）与 `supported_candidate_model_ids`；`page_size` 默认 50，范围 1–1000。
- 列举用 `GET /api/v1/deployments?plan=mr`；编辑路由配置用 `PUT /api/v1/deployments/{deployed_model}/update`；删除用 `DELETE /api/v1/deployments/{deployed_model}`。
- 路由版本会随模型上下线变化（响应含 `offline_model_ids`），建议在创建/编辑前实时查询而非硬编码。接口细节见 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

## 限制与注意事项

1. **地域差异是最大坑点**：视频/语音微调、Checkpoint 管理、模型导入、模型压缩、图像/视频/语音部署均**仅北京**；文本微调与调优任务管理支持北京+新加坡；部署侧仅吞吐预留与按 Token 用量支持新加坡。未开放地域请改用当地控制台。
2. **部署前置条件**：必须先确认调优任务 `status=SUCCEEDED`（导入任务为 `SUCCESSED`）再创建部署，`model_name` 使用产出模型 ID。
3. **数据集参数互斥**：`training_file_ids` 与 `training_datasets`、`validation_file_ids` 与 `validation_datasets` 各自二选一。
4. **超参数不可跨模型照搬**：可用集合、默认值、取值范围随模型与训练方式变化；语音模型 LM/FM 超参全部必选。
5. **压缩适用范围窄**：仅全参调优模型且基础模型受限，LoRA 与已量化模型不可压缩。
6. **计费与身份限制**：DTU 仅预付费、需控制台开通额度、不支持 `AssumedRoleUser`；智能路由仅后付费；CosyVoice 部署仅 `mu` + `POST_PAY`。
7. 文档中的模型名、容量值、`template_id`、示例 ID 多为占位示例，实际取值请通过可部署模型列表 / 模板列表 / 路由版本列表接口获取。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)


