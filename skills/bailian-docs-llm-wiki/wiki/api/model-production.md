# model production

模型生产（Model Production）是百炼平台面向定制模型的一整套 OpenAPI 能力，覆盖**模型调优（Fine-tuning）→ Checkpoint 管理 / 模型导入 / 模型压缩 → 模型部署 → 吞吐预留与智能路由**的完整链路。所有接口沿用 DashScope OpenAPI 的域名与 `Authorization: Bearer <API-KEY>` 鉴权方式，调优类接口以 `/api/v1/fine-tunes` 为基础路径，部署类接口以 `/api/v1/deployments` 为基础路径。本文汇总各模块的接口入口、关键参数与地域/计费限制，便于开发者快速定位所需接口。

## 能力总览

| 模块 | 基础路径 | 说明 |
| --- | --- | --- |
| 模型调优 | `POST /api/v1/fine-tunes` | 文本、图像、视频、语音合成的微调训练 |
| 调优任务管理 | `/api/v1/fine-tunes/{job_id}` | 查询、取消、删除任务及查询日志 |
| Checkpoint 管理 | `/api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出 Checkpoint，查询验证结果 |
| 模型导入 | `/api/v1/custom-models/import` | 将 OSS 中的调优权重导入百炼 |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型 |
| 模型部署 | `/api/v1/deployments` | 部署、查询、扩缩容、限流、删除 |
| 吞吐预留 | `/api/v1/deployments` + `capacity-instances` | 预留容量购买、扩缩容、续订、溢出策略 |
| 智能路由 | `/api/v1/deployments`（`plan="mr"`） | 多模型路由服务 |

模块索引见 [模型生产](../../raw/model-api-reference/model-production.md)。

## 通用调用约定

- **鉴权**：`Authorization: Bearer sk-xxxx`；JSON 请求体需带 `Content-Type: application/json`。
- **域名**：北京 `dashscope.aliyuncs.com`，新加坡 `dashscope-intl.aliyuncs.com`；业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com` 各地域通用（弗吉尼亚为 `{WorkspaceId}.us-east-1.maas.aliyuncs.com`）。
- **API Key 与地域绑定**，不可跨地域使用；指定子业务空间时携带 `X-DashScope-WorkSpace: <workspace-id>`。
- **RAM 子账号**需授予模型调用、训练、部署权限。
- 成功响应统一包装为 `{"request_id": "...", "output": {...}}`；失败返回 `code` 与 `message`。

## 模型调优

### 支持的模型与地域

| 模态 | 代表基础模型 | 调优方法 | 地域 |
| --- | --- | --- | --- |
| 文本生成 | 千问系列（如 `qwen3-14b`），也可传入已调优产出的模型 ID 做二次调优 | `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora` | 北京、新加坡 |
| 图像生成 | `wan2.7-image(-pro)`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/pro` | 见对应文档 | `qwen-image-2.0(-pro)`：北京+新加坡；其余仅北京 |
| 视频生成 | `wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅 `efficient_sft` | 仅北京 |
| 语音合成 | `cosyvoice-v3-flash` | 仅 `efficient_sft` | 仅北京 |

文本生成接口参数详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)，图像与视频分别见 [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) 与 [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)。

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走** `/api/v1/fine-tunes` REST 接口，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。

### 关键请求参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string（必选） | 基础模型 ID，或已有调优产出的模型 ID |
| `training_type` | string | 调优方法；视频/语音仅支持 `efficient_sft` |
| `training_file_ids` / `training_datasets` | array | 二选一：上传文件 API 返回的 file ID，或 OSS 挂载数据集 |
| `validation_file_ids` / `validation_datasets` | array | 二选一；均不传时系统从训练集自动划分 |
| `hyper_parameters` | object | 超参数，随模型与调优方法变化 |

文本生成常见超参数：`n_epochs`、`batch_size`、`max_length`、`learning_rate`、`lr_scheduler_type`、`split`。不同模型支持的参数集合与默认值不同，建议先在控制台选择相同模型与调优方式确认取值。

视频生成通过超参数 `task_type` 切换任务：`i2v`（首帧，默认）/ `kf2v`（首尾帧），`wan2.7-i2v` 两者均支持。

语音合成（CosyVoice）的 `hyper_parameters` 为**必选**，LM 与 FM 两个子网络解耦、可独立调整，参数分别以 `lm_*` / `fm_*` 前缀区分，例如 `lm_max_epoch`（推荐 60）、`lm_step`（推荐 5）、`lm_num`（推荐 3）、`lm_batch_size`（推荐 1000）。详见 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。

### 任务与 Checkpoint 管理

```bash
# 查询调优任务
curl "https://dashscope.aliyuncs.com/api/v1/fine-tunes/${JOB_ID}" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

响应关注 `output.status`（`SUCCEEDED` 表示训练完成）与 `output.finetuned_output`（产出模型 ID，用于后续部署）。任务管理接口支持北京与新加坡，详见 [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)。

Checkpoint 接口（`GET /api/v1/fine-tunes/{job_id}/checkpoints` 等）**仅北京可用**：列举/导出支持四种模态，查询验证列表与验证结果仅支持图像、视频。`checkpoint_id` 格式为 `{job_id}:checkpoint-{step}`，按 step 倒序；CosyVoice 的 step 由 LM epoch 与 FM epoch 组合，按两者乘积倒序排列。参见 [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)。

## 模型导入

将 OSS 中的调优权重导入平台，导入成功后即可创建部署。支持 `full`（全参）与 `lora` 两种 `weight_type`。

```http
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import
```

流程：创建导入任务 → 轮询任务详情 → `SUCCESSED` 后创建部署 → 不再需要时列举并删除。任务状态为 `PENDING` / `RUNNING` / `SUCCESSED` / `FAILED`，失败时通过 `error_code` 定位原因。前提是先完成 OSS Bucket 创建与百炼 OSS 授权。详见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。

> **注意**：导入任务成功状态拼写为 `SUCCESSED`，与调优任务的 `SUCCEEDED` 不同，编写状态判断逻辑时不要复用同一常量。

## 模型压缩

通过量化压缩**自定义全参调优模型**，降低显存占用、提升吞吐。当前仅支持量化，且基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；**LoRA 模型与已量化模型不支持**。

| 方法 | 路径 |
| --- | --- |
| GET | `/api/v1/fine-tunes/compress/templates` |
| POST | `/api/v1/fine-tunes/compress/jobs` |
| GET | `/api/v1/fine-tunes/compress/jobs`、`/jobs/{job_id}`、`/jobs/{job_id}/logs` |
| POST | `/api/v1/fine-tunes/compress/jobs/{job_id}/cancel` |
| DELETE | `/api/v1/fine-tunes/compress/jobs/{job_id}` |

创建任务需传 `model`（自定义调优模型 ID）、`template_id`（由 templates 接口获取）、`output_model_suffix`（≤8 字符，仅小写字母与数字）。轮询至 `SUCCEEDED` / `FAILED` / `CANCELED`，成功后用 `quantized_output` 创建部署。压缩产出的部署单元规格由量化模板决定。详见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。

## 模型部署

### 部署方案（plan）与计费

| plan | 含义 | 计费 | 地域 |
| --- | --- | --- | --- |
| `lora` | LoRA 高效微调模型部署（图像/视频/文本常用） | 后付费 | 北京 |
| `mu` | 模型单元部署 | 后付费 `POST_PAY` | 北京 |
| `dtu` | 独占吞吐，按输入/输出 TPM 购买、独占 GPU | 仅预付费 `pre_paid` | 北京 |
| `mr` | 智能路由 | 仅后付费 `post_paid` | 北京、新加坡 |
| 吞吐预留 / 按 Token 用量 | 见下文与部署 API 参考 | — | 北京、新加坡 |

DTU 是 MU 的继任方案，新购独占部署优先选择 DTU；使用前需在控制台开通并申请资源额度。**DTU 请求必须使用业务空间域名**（如 `ws-vxxx.cn-beijing.maas.aliyuncs.com`）与该业务空间的 API Key，不能用 `dashscope.aliyuncs.com`；DTU 不支持 `AssumedRoleUser` 角色身份，续费与自动续费变更仅支持控制台操作。完整说明见 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。

> **注意**：[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 的"适用范围"声明 MU/DTU 仅开放北京，但正文仍给出新加坡 `dashscope-intl.aliyuncs.com` 的调用示例。以适用范围与部署 API 参考的地域矩阵为准：新加坡仅支持吞吐预留、按 Token 用量与智能路由。

### 关键请求参数

- `model_name`（必选）：**微调/导入/导出产出的模型 ID**，不是基础模型名。取调优响应的 `output.finetuned_output`，或导出模型详情的 `output[].model_name`。
- `plan`（必选）：部署方案，见上表。
- `capacity`（必选）：资源单元/实例数量，须为 `base_capacity` 的整数倍；图像/视频 LoRA 部署推荐 1。
- `deploy_spec`：部署模板规格，取自可部署模型列表的 `template_id`。CosyVoice 仅支持 `plan="mu"`，`MU5` 要求 capacity 为 1 的整数倍，`MU2` 要求为 8 的整数倍，参见 [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)。
- `billing_method`：如 `POST_PAY`。
- `aigc_config`（视频部署必选）：`use_input_prompt=false`（默认）时忽略调用传入的 prompt，强制使用 `prompt` 与 `lora_prompt_default` 模板自动生成；为 `true` 时直接使用调用方 prompt，模板参数失效。详见 [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)。

### 查询可部署模型与部署管理

```bash
# 基础模型 / 自定义微调模型的可部署方案与模板
curl "https://dashscope.aliyuncs.com/api/v1/deployments/models?page_no=1&page_size=100&version=v1.0&model_source=custom" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# DTU 方案（业务空间域名，plan=dtu 时无需 version）
curl "https://ws-vxxx.cn-beijing.maas.aliyuncs.com/api/v1/deployments/models?plan=dtu&model_source=base" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

部署创建后轮询 `GET /api/v1/deployments/{deployed_model}`，`status` 变为 **RUNNING** 表示部署成功，通常需要 **5～10 分钟**。管理接口适用于文本、图像、视频、语音所有模态，支持查询状态、列举部署、修改限流、扩缩容与删除，详见 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)。

## 吞吐预留

每个吞吐预留由一个专属模型 code（`deployed_model`，实例响应中对应 `model_service_id`）标识，可包含多个**容量实例**，每个实例对应一次容量购买，可独立扩缩容、续订或释放。

| 任务 | 接口 |
| --- | --- |
| 创建 / 删除吞吐预留 | `POST` / `DELETE /api/v1/deployments[/{deployed_model}]` |
| 查询详情 / 列表 | `GET /api/v1/deployments[/{deployed_model}]` |
| 叠加购买容量实例 | `POST .../{deployed_model}/capacity-instances` |
| 扩缩容 / 续订 / 自动续费 | `PUT .../capacity-instances/{instance_id}/scale`、`/renew`、`/auto-renew` |
| 退订释放实例 | `DELETE .../capacity-instances/{instance_id}` |
| 修改溢出策略 | `PUT .../{deployed_model}/update-overflowstrategy` |
| 查询容量操作状态 | `GET .../operations/{operation_id}` |

`instance_id`、`operation_id` 一律使用接口返回值，**不要根据字符串格式推断付费方式**。模型最小容量、步长、上限与购买时长以目标地域实际限制为准。完整参数与错误码见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

> **注意**：HTTP 请求返回成功不代表容量已生效，需通过查询容量操作状态或预留详情确认最终状态。

## 智能路由

智能路由复用部署接口，请求中以 `plan="mr"` 区分，**仅支持后付费**（`charge_type="post_paid"`），支持北京与新加坡。

| 功能 | 接口 |
| --- | --- |
| 获取路由模型版本列表 | `GET /api/v1/deployments/model-routing/versions` |
| 创建 / 列举 | `POST /api/v1/deployments`、`GET /api/v1/deployments?plan=mr` |
| 查询详情 / 编辑 / 删除 | `GET`、`PUT .../update`、`DELETE /api/v1/deployments/{deployed_model}` |

创建或编辑前先查询版本列表（不传 `plan`），返回每个 `route_model_version` 的 `supported_strategies`（如 `EFFECT_FIRST`、`COST_FIRST`）、`supported_candidate_model_ids` 与 `offline_model_ids`，据此选择路由策略与备选模型。分页参数 `page_no` 默认 1，`page_size` 默认 50（1–1000）。详见 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

## 限制与注意事项

1. **地域差异是最大约束**：模型导入、模型压缩、Checkpoint 管理、视频/语音调优与多数部署方式**仅北京开放**；其他地域需改用控制台完成同等操作。
2. **API Key 与地域/业务空间绑定**，DTU 必须使用业务空间 `maas.aliyuncs.com` 域名与对应 API Key。
3. **部署前置条件**：调优任务 `status` 必须为 `SUCCEEDED`（导入任务为 `SUCCESSED`）后才能创建部署；`model_name` 必须是产出模型 ID。
4. **计费方式不可混用**：DTU 仅预付费，智能路由仅后付费；DTU 续费/自动续费只能在控制台操作。
5. **压缩适用范围窄**：仅自定义全参调优模型且基础模型受限，LoRA 与已量化模型不可再次压缩；当前压缩功能限时免费，后续计费策略以官方公告为准。
6. **示例值均为占位**：文档中的模型名、容量值、SKU/模板 code、阶段状态均非固定返回，实际取值以目标地域的可部署模型列表与购买限制为准。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)


