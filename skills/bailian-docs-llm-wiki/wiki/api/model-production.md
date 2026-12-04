# model production

模型生产（Model Production）是百炼平台面向开发者的模型定制与上线能力，覆盖**模型调优 → Checkpoint 管理 → 模型导入/压缩 → 模型部署 → 吞吐预留/智能路由**的完整链路。所有能力均通过 DashScope OpenAPI（HTTP REST）暴露，统一使用 `Authorization: Bearer <api-key>` 鉴权，请求体为 JSON。本页汇总各接口的入口、关键参数、地域限制与常见坑点，便于快速集成。

## 能力总览

| 阶段 | 接口基础路径 | 说明 |
| --- | --- | --- |
| 模型调优 | `/api/v1/fine-tunes` | 文本 / 图像 / 视频 / 语音合成微调训练 |
| Checkpoint 管理 | `/api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出、查询验证结果 |
| 模型导入 | `/api/v1/custom-models/import` | 将 OSS 中的调优权重导入平台 |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型 |
| 模型部署 | `/api/v1/deployments` | 发布为在线推理服务 |
| 吞吐预留 | `/api/v1/deployments` + `/capacity-instances` | 预付费容量购买与扩缩容 |
| 智能路由 | `/api/v1/deployments?plan=mr` | 多模型路由策略服务 |

顶层目录见 [模型生产](../../raw/model-api-reference/model-production.md)。

## 认证与域名

- **公共请求头**：`Authorization: Bearer ${DASHSCOPE_API_KEY}`、`Content-Type: application/json`。
- **API Key 与地域绑定**，不可跨地域使用；子业务空间需额外携带 `X-DashScope-WorkSpace: <workspace-id>`。
- **域名选择**：
  - 华北2（北京）：`https://dashscope.aliyuncs.com`
  - 新加坡：`https://dashscope-intl.aliyuncs.com`
  - 业务空间专属：`https://{WorkspaceId}.{region}.maas.aliyuncs.com`（各地域通用）
  - 弗吉尼亚：`https://{workspaceId}.us-east-1.maas.aliyuncs.com`

> **注意**：DTU（独占吞吐）部署**必须**使用业务空间专属域名 `ws-xxx.cn-beijing.maas.aliyuncs.com` 及该业务空间的 API Key，不能用 `dashscope.aliyuncs.com`；而普通 MU / LoRA / 后付费部署两类域名均可。详见 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。

## 一、模型调优（Fine-tuning）

创建任务统一为 `POST /api/v1/fine-tunes`，按模态区分请求体。数据集支持两种来源：`training_file_ids`（上传文件 API 获取）或 `training_datasets`（OSS 挂载），二者互斥；验证集缺省时系统自动从训练集划分。

### 支持的模态与模型

| 模态 | 基准模型（示例） | `training_type` | 地域 |
| --- | --- | --- | --- |
| 文本生成 | 千问系列（如 `qwen3-14b`） | `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora` | 北京、新加坡 |
| 图像生成 | `wan2.7-image(-pro)`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/pro` | LoRA 高效微调 | 北京；`qwen-image-2.0` 系列另支持新加坡 |
| 视频生成 | `wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅 `efficient_sft` | 仅北京 |
| 语音合成 | `cosyvoice-v3-flash` | 仅 `efficient_sft` | 仅北京 |

文本生成参数细节见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)，图像/视频/语音分别见对应「创建调优任务」文档。

### 关键超参数

- **文本**：`n_epochs`、`batch_size`、`max_length`、`learning_rate`、`lr_scheduler_type`、`split`。不同模型的可选集合与默认值不同，以控制台同模型同调优方式的展示为准。
- **视频**：`task_type` 用于在 `wan2.7-i2v` 上切换首帧（`i2v`，默认）与首尾帧（`kf2v`）。
- **CosyVoice**：LM 与 FM 两个子网络已解耦，超参分别以 `lm_*` / `fm_*` 前缀区分且均为必选。LM 侧推荐 `lm_max_epoch=60`、`lm_step=5`、`lm_num=3`、`lm_batch_size=1000`；LM 影响韵律，FM 影响音色还原度。

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走本 REST 接口**，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。`/api/v1/fine-tunes` 仅适用于 SFT/CPT/DPO。

### 任务管理与 Checkpoint

[调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) 提供查询、取消、删除与日志查询：

```bash
curl "https://dashscope.aliyuncs.com/api/v1/fine-tunes/${JOB_ID}" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json'
```

关注 `output.status`（终态 `SUCCEEDED` / `FAILED`）与 `output.finetuned_output`——后者即部署时使用的模型 ID。

[Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) 支持列举、导出（四种模态均可），以及验证列表/验证结果查询（**仅图像、视频**）。`checkpoint_id` 格式为 `{job_id}:checkpoint-{step}`，列表按 step 降序；CosyVoice 的 step 由 LM epoch 与 FM epoch 组合（如 `checkpoint-00040004` 表示 LM 第 4 轮 + FM 第 4 轮），排序按两者乘积降序。

> **注意**：Checkpoint 管理接口目前**仅北京地域**可用，而调优任务管理已支持北京与新加坡。在新加坡完成文本微调后，无法通过 API 列举/导出 Checkpoint。

## 二、模型导入

将 OSS 中已有的调优权重导入平台，成功后可直接创建部署。支持 `full`（全参）与 `lora` 两种 `weight_type`。

```http
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import
```

流程：创建导入任务 → 轮询任务详情 → `SUCCESSED` 后创建部署 → 不再需要时列举并删除。前提是先创建 OSS Bucket 并完成百炼平台的 OSS 授权。任务状态机：`PENDING → RUNNING → SUCCESSED / FAILED`（失败时读 `error_code`）。完整字段见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。

> **注意**：导入 API 仅北京开放，且成功状态拼写为 `SUCCESSED`（非 `SUCCEEDED`），与调优/部署任务的状态字符串不一致，做状态判断时不要复用同一常量。

## 三、模型压缩

通过量化降低显存占用、提升吞吐，当前**仅支持量化**，且仅接受**自定义全参调优模型**（LoRA 模型与已量化模型不支持），基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/fine-tunes/compress/templates` | 列举可量化模型与模板 |
| POST | `/api/v1/fine-tunes/compress/jobs` | 创建压缩任务 |
| GET | `/api/v1/fine-tunes/compress/jobs[/{job_id}]` | 列举 / 查询详情 |
| GET | `/api/v1/fine-tunes/compress/jobs/{job_id}/logs` | 获取日志 |
| POST | `/api/v1/fine-tunes/compress/jobs/{job_id}/cancel` | 取消 |
| DELETE | `/api/v1/fine-tunes/compress/jobs/{job_id}` | 删除 |

创建时传 `model`（调优模型 ID）、`template_id`（如 `quant-flash-nvfp4-mlp-nomtp`）、`output_model_suffix`（≤8 字符，仅小写字母与数字）。终态 `SUCCEEDED` 后用 `quantized_output` 创建部署。产出模型可用的部署规格由量化模板决定。详见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。压缩功能当前限时免费，仅北京地域开放。

## 四、模型部署

统一入口 `POST /api/v1/deployments`，通过 `plan` 区分部署形态：

| `plan` | 计费 | 适用场景 | 地域 |
| --- | --- | --- | --- |
| `dtu` | 预付费（按月，`pre_paid`） | 独占 GPU 吞吐，MU 的继任方案，新购优先 | 北京 |
| `mu` | 后付费为主 | 模型单元部署（CosyVoice 仅此方式） | 北京 |
| `lora` | — | LoRA 高效微调模型（图像/视频常用） | 北京 |
| 吞吐预留 / 按 Token 用量 | 预付费 / 后付费 | 共享高速推理容量 | 北京、新加坡 |
| `mr` | 仅 `post_paid` | 智能路由服务 | 北京、新加坡 |

### 通用请求体

- `model_name`（必选）：**微调/导入/压缩产出的模型 ID**，不是基础模型名。取 `output.finetuned_output`、导入对象的 `model_name` 或压缩的 `quantized_output`。
- `capacity`（必选）：资源单元数，须为 `base_capacity` 的整数倍，一般推荐 1。
- `plan`（必选）：见上表。
- 语音合成额外必选 `deploy_spec`（`MU5`：capacity 为 1 的倍数；`MU2`：capacity 为 8 的倍数）与 `billing_method`（当前 `POST_PAY`）。
- 视频生成额外必选 `aigc_config`：`use_input_prompt=false`（默认）时忽略调用方 [prompt](../guides/prompt.md)，强制使用 `prompt` / `lora_prompt_default` 模板；`true` 时直接使用传入 [prompt](../guides/prompt.md)，模板参数全部失效。

各模态示例见 [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)、[图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md)、[视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)、[语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)。

### 部署管理

[部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) 适用于全部模态：

- `GET /api/v1/deployments/models?version=v1.0&model_source=base|custom` —— 查询可部署模型与模板（DTU 用 `plan=dtu`，无需 `version`）。
- `GET /api/v1/deployments/{deployed_model}` —— 轮询状态，`status=RUNNING` 表示可调用，**预计耗时 5～10 分钟**。
- `GET /api/v1/deployments` —— 部署列表；另有修改限流、扩缩容、更新模型、删除等接口。

> **注意**：图像、视频、语音合成的部署文档写明「仅北京地域」，而部署管理文档说明吞吐预留与按 Token 用量部署也支持新加坡。请按**具体 plan** 而非模态判断地域可用性。

> **注意**：DTU 仅支持预付费创建，续费与自动续费变更目前只能在控制台操作；DTU 接口不支持 `AssumedRoleUser` 角色身份，使用前需在控制台开通功能并申请资源额度。

## 五、吞吐预留

每个吞吐预留由专属模型 code（`deployed_model`，响应中亦称 `model_service_id`）标识，下挂多个**容量实例**（`instance_id`），每个实例对应一次容量购买，可独立扩缩容、续订或释放。

| 任务 | 接口 |
| --- | --- |
| 创建 / 删除预留 | `POST` / `DELETE /api/v1/deployments[/{deployed_model}]` |
| 查询详情 / 列表 | `GET /api/v1/deployments[/{deployed_model}]` |
| 叠加购买实例 | `POST .../capacity-instances` |
| 扩缩容 / 续订 / 自动续费 | `PUT .../capacity-instances/{instance_id}/scale｜renew｜auto-renew` |
| 退订释放实例 | `DELETE .../capacity-instances/{instance_id}` |
| 修改溢出策略 | `PUT .../update-overflowstrategy` |
| 查询实例列表 / 操作状态 | `GET .../capacity-instances`、`GET .../operations/{id}` |

成功响应统一包装为 `{"request_id": "...", "output": {}}`，失败返回 `code` + `message`（如 `CAPACITY_INSTANCE_REQUIRED`）。完整参数与错误码见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

> **注意**：HTTP 请求成功**不等于**容量已生效。扩缩容、续订等为异步操作，必须通过 `operations/{id}` 轮询操作状态确认结果。另外，`instance_id` 请直接使用接口返回值，**不要根据字符串格式推断付费方式**；示例中的模型名、最小容量、步长、上限与购买时长均为占位值，实际以目标地域的购买限制为准。

## 六、智能路由

复用部署接口，请求中以 `plan="mr"` 区分，**仅支持后付费**（`charge_type="post_paid"`），支持北京与新加坡。

- `GET /api/v1/deployments/model-routing/versions` —— 先查可选路由模型版本及其 `supported_strategies`（如 `EFFECT_FIRST`、`COST_FIRST`）与 `supported_candidate_model_ids`，再创建或编辑。分页参数 `page_no`（默认 1）、`page_size`（默认 50，范围 1–1000）。
- `POST /api/v1/deployments` 创建；`GET /api/v1/deployments?plan=mr` 列举；`PUT .../{deployed_model}/update` 编辑路由配置；`DELETE .../{deployed_model}` 删除。

详见 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

## 通用限制与注意事项

1. **地域碎片化**：调优（文本）与部署管理跨北京/新加坡，其余多数能力（视频/语音调优、Checkpoint、导入、压缩、图像/视频/语音部署、MU/DTU）仅北京。未开放地域请改用当地控制台。
2. **RAM 子账号**需显式授予模型调用、训练、部署权限，否则接口报权限错误。
3. **模型 ID 语义**：调优入参 `model` 是基础模型 ID（或已有调优产出模型 ID，支持二次调优）；部署入参 `model_name` 必须是产出模型 ID，二者不可混用。
4. **状态字符串不统一**：调优/部署为 `SUCCEEDED` / `RUNNING`，导入为 `SUCCESSED`，压缩含 `CANCELED`。
5. **异步语义**：训练、导入、压缩、部署、容量操作均为异步，需轮询；部署就绪标志是 `RUNNING` 而非 `SUCCEEDED`。
6. **Windows 环境变量**：CMD 用 `%DASHSCOPE_API_KEY%`，PowerShell 用 `$env:DASHSCOPE_API_KEY`，示例中的 `$DASHSCOPE_API_KEY` 仅适用于 Bash。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)



