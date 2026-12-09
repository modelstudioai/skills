# model production

模型生产（Model Production）是百炼平台围绕"定制专属模型"提供的一组 OpenAPI，覆盖模型调优（Fine-tuning）、Checkpoint 管理、模型导入、模型压缩、模型部署以及吞吐预留与智能路由等完整链路。典型流程为：准备数据集 → 创建调优任务 → 选取 Checkpoint / 导出模型 → （可选）压缩或导入 → 创建部署 → 通过专属 `deployed_model` 标识调用推理服务。本文汇总各能力的接口入口、关键参数、地域限制与常见坑点，便于开发者快速集成。

## 能力总览

| 能力 | 基础路径 | 说明文档 |
| --- | --- | --- |
| 模型调优（文本/图像/视频/语音） | `/api/v1/fine-tunes` | [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) |
| 调优任务管理（查询/取消/删除/日志） | `/api/v1/fine-tunes/{job_id}` | [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) |
| Checkpoint 列举/导出/验证 | `/api/v1/fine-tunes/{job_id}/checkpoints` | [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) |
| 模型导入（OSS → 平台） | `/api/v1/custom-models/import` | [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) |
| 模型压缩（量化） | `/api/v1/fine-tunes/compress/*` | [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) |
| 模型部署与管理 | `/api/v1/deployments` | [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)、[部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) |
| 吞吐预留（容量实例） | `/api/v1/deployments/{deployed_model}/capacity-instances` | [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) |
| 智能路由 | `/api/v1/deployments`（`plan=mr`） | [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) |

顶层导航见 [模型生产](../../raw/model-api-reference/model-production.md)。

## 认证与域名

所有接口统一使用百炼 API Key 鉴权：

```http
Authorization: Bearer ${DASHSCOPE_API_KEY}
Content-Type: application/json
```

- **API Key 与地域绑定**，不可跨地域使用；RAM 子账号需授予模型调用、训练、部署权限。
- 通用域名：北京 `https://dashscope.aliyuncs.com`，新加坡 `https://dashscope-intl.aliyuncs.com`。
- 业务空间专属域名：`https://{WorkspaceId}.{region}.maas.aliyuncs.com`（弗吉尼亚为 `us-east-1`）。指定子业务空间可加请求头 `X-DashScope-WorkSpace: <workspace-id>`。
- **DTU 部署必须使用业务空间 `maas.aliyuncs.com` 域名及该空间的 API Key**，不能用 `dashscope.aliyuncs.com`。

成功响应统一包装为 `{"request_id": "...", "output": {...}}`；失败时返回 `code` 与 `message`。

## 模型调优

### 支持的模型与调优方式

| 模态 | 基准模型（示例） | `training_type` | 地域 |
| --- | --- | --- | --- |
| 文本生成 | 千问系列基础模型 ID，或已调优产出的模型 ID（二次调优） | `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora` | 北京、新加坡 |
| 图像生成 | `wan2.7-image-pro`（推荐文生图/图生图）、`wan2.7-image`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/-pro` | 见对应文档 | `qwen-image-2.0` 系列：北京+新加坡；其余仅北京 |
| 视频生成 | `wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅 `efficient_sft` | 仅北京 |
| 语音合成 | `cosyvoice-v3-flash` | 仅 `efficient_sft` | 仅北京 |

详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)、[图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)、[视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)、[语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走 REST API**，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。`POST /api/v1/fine-tunes` 仅适用于 SFT/CPT/DPO。

### 关键请求参数

- `model`（必选）：基准模型 ID 或已有调优产出模型 ID。
- `training_file_ids` / `training_datasets`：**二选一**。前者为上传文件 API 返回的 file ID 数组，后者支持 OSS 挂载。
- `validation_file_ids` / `validation_datasets`：可选，二者均不传时系统从训练集自动划分（受 `split` 控制）。
- `hyper_parameters`：超参集合随模型与调优方式变化，实际默认值以控制台同模型同方式的展示为准。
  - 文本常用：`n_epochs`、`batch_size`、`max_length`、`learning_rate`、`lr_scheduler_type`、`split`。
  - 视频：`task_type` 切换首帧（`i2v`，默认）与首尾帧（`kf2v`），`wan2.7-i2v` 两者均支持。
  - CosyVoice：LM 与 FM 两个子网络解耦，超参分别以 `lm_*`、`fm_*` 前缀区分且均为必选，如 `lm_max_epoch`（推荐 60）、`lm_step`（推荐 5）、`lm_num`（推荐 3）、`lm_batch_size`（推荐 1000）。

### 请求示例

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/fine-tunes" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-14b",
    "training_type": "sft",
    "training_file_ids": ["<file-id>"],
    "hyper_parameters": {"n_epochs": 3, "batch_size": 32, "max_length": 8192}
  }'
```

### 任务与 Checkpoint 管理

- `GET /api/v1/fine-tunes/{job_id}`：查询状态，关注 `output.status`（终态 `SUCCEEDED`）与 `output.finetuned_output`（部署所需的模型 ID）。
- `GET /api/v1/fine-tunes/{job_id}/checkpoints`：列举 Checkpoint，按 `step` 从大到小排序；`checkpoint_id` 格式为 `{job_id}:checkpoint-{step}`。
- 导出 Checkpoint 后可用 `output[].model_name` 部署；验证列表/验证结果接口**仅支持视频与图像生成**。

> **注意**：Checkpoint 相关接口仅在**华北2（北京）**开放，而调优任务的创建/查询在新加坡也可用。跨地域场景下无法通过 API 管理新加坡任务的 Checkpoint。

> **注意**：CosyVoice 的 `step` 由 LM epoch 与 FM epoch 组合而成，排序按两者乘积降序，不能按普通文本模型的 step 语义理解。

## 模型导入

将 OSS 中的调优模型文件导入平台，支持 `full`（全参）与 `lora` 两种 `weight_type`。

```http
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import
```

流程：创建导入任务 → 轮询 `output.status`（`PENDING` → `RUNNING` → `SUCCESSED` / `FAILED`）→ 用 `output.model_name` 创建部署 → 不再需要时列举并删除任务。前提是先创建 OSS Bucket 并完成百炼平台的 OSS 授权，模型文件结构需符合平台规范（系统会做结构与安全校验）。

> **注意**：模型导入 API **仅在北京 Region 开放**，其他地域请走控制台。另注意成功状态拼写为 `SUCCESSED`（导入任务）而非调优任务的 `SUCCEEDED`，判断终态时不要混用。

## 模型压缩

当前仅支持量化（quantization），用于降低显存占用、提升吞吐。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/fine-tunes/compress/templates` | 列举可量化模型与配置模板，取 `template_id` |
| POST | `/api/v1/fine-tunes/compress/jobs` | 创建压缩任务 |
| GET | `/api/v1/fine-tunes/compress/jobs[/{job_id}]` | 列举 / 查询详情 |
| GET | `/api/v1/fine-tunes/compress/jobs/{job_id}/logs` | 获取日志 |
| POST | `/api/v1/fine-tunes/compress/jobs/{job_id}/cancel` | 取消 |
| DELETE | `/api/v1/fine-tunes/compress/jobs/{job_id}` | 删除 |

创建请求核心字段：`model`（自定义调优模型 ID）、`template_id`（如 `quant-flash-nvfp4-mlp-nomtp`）、`output_model_suffix`（≤8 字符，仅小写字母和数字）。终态为 `SUCCEEDED` / `FAILED` / `CANCELED`，成功后用 `quantized_output` 创建部署。

限制：
- 仅北京 Region 开放 API。
- 输入必须是**自定义全参调优模型**，基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；**LoRA 模型与已量化模型不支持**。
- 产出模型可用的部署单元规格由量化模板决定，部署数量在控制台"专属部署"中配置。
- 压缩功能当前限时免费。

## 模型部署

### 部署方案（plan）与地域

| plan | 计费 | 适用 | 地域 |
| --- | --- | --- | --- |
| `dtu` | 预付费（按月，按输入/输出 TPM 购买容量，独占 GPU） | 文本，MU 的继任方案，新购优先 | 北京 |
| `mu` | 模型单元 | 文本、语音合成（CosyVoice 仅支持 `mu`） | 北京 |
| `lora` | LoRA 高效微调模型部署 | 图像、视频 | 北京 |
| 吞吐预留 / 按 Token 用量 | — | 文本 | 北京、新加坡 |
| `mr` | 仅后付费 `post_paid` | 智能路由 | 北京、新加坡 |

> **注意**：[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 的"适用范围"称 MU/DTU 仅支持北京，但同页又给出了新加坡的 `POST https://dashscope-intl.aliyuncs.com/api/v1/deployments` 端点。以 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) 的按 plan 划分口径为准：新加坡端点用于吞吐预留与按 Token 用量部署，MU/DTU 请勿使用。

### 创建部署

```bash
curl -X POST 'https://dashscope.aliyuncs.com/api/v1/deployments' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model_name": "<微调产出的模型ID>", "capacity": 1, "plan": "lora"}'
```

关键参数：
- `model_name`（必选）：**不是基础模型名**，而是微调响应的 `output.finetuned_output`、导出/压缩产出的 `model_name` / `quantized_output`，或"我的模型"中的模型 ID。
- `capacity`（必选）：资源单元/实例数，须为 `base_capacity` 的整数倍。图像/视频推荐 1；CosyVoice `MU5` 为 1 的整数倍、`MU2` 为 8 的整数倍。
- `deploy_spec`：部署模板规格，取自可部署模型列表的 `template_id`（语音合成必选）。
- `billing_method` / `charge_type`：如 `POST_PAY`（后付费）、`pre_paid`（DTU 仅此项）。
- `aigc_config`（视频必选）：`use_input_prompt=false`（默认）时忽略调用传入的 [prompt](../guides/prompt.md)，强制使用 `prompt` 与 `lora_prompt_default` 模板自动生成；`true` 时直接使用传入 [prompt](../guides/prompt.md)，上述两参数失效。

### 查询可部署模型

```bash
GET /api/v1/deployments/models?page_no=1&page_size=100&version=v1.0&model_source=base
```

- `model_source=base` 查基础模型，`custom` 查用户微调模型。
- 推荐 `version=v1.0` 以获取包含部署方案与模板信息的完整响应。
- 查 DTU 方案传 `plan=dtu`（此时无需 `version`），且必须使用业务空间域名。
- `page_size` 默认 50，范围 1–100。

### 部署管理与状态

`GET /api/v1/deployments/{deployed_model}` 查询详情，`status` 变为 **RUNNING** 表示部署成功可调用，过程预计 **5～10 分钟**。同一组接口还支持列举部署、修改限流、扩缩容、更新模型与删除部署，适用于文本/图像/视频/语音全部模态。

> **注意**：DTU 的续费与自动续费变更目前**仅支持控制台操作**，且 DTU 接口不支持 `AssumedRoleUser` 角色身份；使用前需在控制台开通 DTU 并申请资源额度。

## 吞吐预留

吞吐预留通过专属模型 code（`deployed_model`，实例响应中同义字段为 `model_service_id`）标识，一个预留可包含多个**容量实例**，每个实例对应一次容量购买，可独立扩缩容、续订或释放。

| 任务 | 接口 |
| --- | --- |
| 创建吞吐预留 | `POST /api/v1/deployments` |
| 查询详情 / 列表 | `GET /api/v1/deployments/{deployed_model}`、`GET /api/v1/deployments` |
| 叠加购买容量实例 | `POST .../capacity-instances` |
| 扩缩容 | `PUT .../capacity-instances/{instance_id}/scale` |
| 续订 / 自动续费 | `PUT .../renew`、`PUT .../auto-renew` |
| 退订释放 | `DELETE .../capacity-instances/{instance_id}` |
| 修改溢出策略 | `PUT /api/v1/deployments/{deployed_model}/update-overflowstrategy` |
| 删除预留 | `DELETE /api/v1/deployments/{deployed_model}` |
| 查询容量操作状态 | `GET .../operations/{operation_id}` |

> **注意**：**HTTP 请求成功不等于容量操作成功**。实例写接口即使返回 HTTP 2xx，仍需通过操作查询接口确认最终状态。此外 `instance_id`、`operation_id` 必须使用接口返回值，**不要根据字符串格式推断付费方式**；最小容量、步长、上限与购买时长以目标地域的实际购买限制为准，文档示例值均为占位。

## 智能路由

复用 `/api/v1/deployments` 系列接口，请求中以 `plan="mr"` 区分，仅支持后付费。

- `GET /api/v1/deployments/model-routing/versions`：查询可选路由模型版本及其 `supported_strategies`（如 `EFFECT_FIRST`、`COST_FIRST`）与 `supported_candidate_model_ids`。**创建或编辑前必须先调用此接口**，无请求体、不传 `plan`；分页 `page_no` 默认 1，`page_size` 默认 50（1–1000）。
- `POST /api/v1/deployments`：创建；`GET /api/v1/deployments?plan=mr`：列举。
- `PUT /api/v1/de

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)


