# model production

模型生产（Model Production）是百炼平台围绕"定制模型 → 上线服务"全链路的 OpenAPI 集合，覆盖模型调优（Fine-tuning）、Checkpoint 管理、模型导入、模型压缩、模型部署、吞吐预留与智能路由。所有接口沿用 DashScope 的 RESTful 风格与 API Key 鉴权，典型路径为：创建调优任务 → 轮询至 `SUCCEEDED` → （可选）压缩/导出 Checkpoint → 创建部署 → 调用推理服务。本页汇总各能力的支持范围、关键参数与使用约束，细节以对应原始文档为准。

## 能力总览

| 能力 | 基础路径 | 说明 |
| --- | --- | --- |
| 模型调优 | `/api/v1/fine-tunes` | 文本、图像、视频、语音合成的微调训练 |
| 调优任务管理 | `/api/v1/fine-tunes/{job_id}` | 查询、取消、删除任务及日志 |
| Checkpoint 管理 | `/api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出、查询验证结果 |
| 模型导入 | `/api/v1/custom-models/import` | 从 OSS 导入外部调优模型 |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型 |
| 模型部署 | `/api/v1/deployments` | 将模型发布为在线推理服务 |
| 吞吐预留 | `/api/v1/deployments` + `/capacity-instances` | 预留 TPM 容量，多实例扩缩容/续订 |
| 智能路由 | `/api/v1/deployments`（`plan="mr"`） | 按策略在备选模型间路由请求 |

整体目录结构见 [模型生产](../../raw/model-api-reference/model-production.md)。

## 通用约定

- **鉴权**：请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`；JSON 请求体需带 `Content-Type: application/json`。
- **域名**：北京地域 `dashscope.aliyuncs.com`，新加坡地域 `dashscope-intl.aliyuncs.com`；业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com` 各地域均可用。**DTU 部署必须使用业务空间域名**，不能用公共 DashScope 域名。
- **API Key 与地域绑定**，不可跨地域使用；RAM 子账号需授予模型调用、训练和部署权限。
- **响应包装**：成功统一为 `{"request_id": "...", "output": {...}}`；失败返回 `code` 与 `message`。
- **异步语义**：HTTP 200 仅表示请求受理，实际结果需轮询任务/部署状态。

## 模型调优

### 支持的模态与模型

| 模态 | 可微调模型（示例） | 训练方式 | 地域 |
| --- | --- | --- | --- |
| 文本生成 | 千问系列基础模型，或已调优产出的模型 ID（二次调优） | `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora` | 北京、新加坡 |
| 图像生成 | `wan2.7-image-pro`、`wan2.7-image`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/pro` | LoRA 等 | 北京；`qwen-image-2.0` 系列另支持新加坡 |
| 视频生成 | `wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅 `efficient_sft` | 仅北京 |
| 语音合成 | `cosyvoice-v3-flash` | 仅 `efficient_sft` | 仅北京 |

创建接口统一为 `POST /api/v1/fine-tunes`，详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)、[图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)、[视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) 与 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走本 REST 接口**，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。`/api/v1/fine-tunes` 仅适用于 SFT/CPT/DPO。

### 关键请求参数

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 基础模型 ID，或其他调优任务产出的模型 ID |
| `training_type` | string | 视模态 | 文本可选；视频/语音固定 `efficient_sft` |
| `training_file_ids` / `training_datasets` | array | 二选一 | 上传文件 API 得到的 file ID，或 OSS 挂载数据集 |
| `validation_file_ids` / `validation_datasets` | array | 否 | 均不传时系统自动从训练集划分 |
| `hyper_parameters` | object | 视模态 | 超参数集合，随模型与训练方式变化 |

文本常用超参：`n_epochs`、`batch_size`、`max_length`、`learning_rate`、`lr_scheduler_type`、`split`。不同模型支持的参数集合与默认值不同，建议在控制台选择相同模型与调优方式核对。

视频特有超参 `task_type`：`i2v`（首帧，默认）/ `kf2v`（首尾帧），`wan2.7-i2v` 通过该参数切换。

CosyVoice 的 LM（语言模型，影响韵律）与 FM（流匹配，影响音色）已解耦，超参分别以 `lm_*` / `fm_*` 前缀区分且均为必选，例如 `lm_max_epoch`（推荐 60）、`lm_step`（推荐 5）、`lm_num`（推荐 3）、`lm_batch_size`（推荐 1000）。

### 任务与 Checkpoint 管理

- 查询任务：`GET /api/v1/fine-tunes/{job_id}`，关注 `output.status`（终态 `SUCCEEDED` / `FAILED` / `CANCELED`）与 `output.finetuned_output`（产出模型 ID，用于部署）。另支持取消、删除与日志查询，见 [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)。
- Checkpoint：`GET /api/v1/fine-tunes/{job_id}/checkpoints`，`checkpoint_id` 格式为 `{job_id}:checkpoint-{step}`，按 step 倒序返回。列举与导出覆盖四种模态；验证列表/验证结果查询仅支持图像与视频。详见 [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)。

> **注意**：Checkpoint 管理接口仅在**华北2（北京）**开放，而调优任务管理接口同时支持北京与新加坡。在新加坡完成训练后如需导出 Checkpoint，需改用北京地域或控制台操作。CosyVoice 的 step 编号由 LM epoch 与 FM epoch 组合而成，排序按两者乘积降序，不能按普通步数理解。

## 模型导入

将 OSS 中已有的调优模型文件导入百炼，导入成功后即可创建部署。支持 `full`（全参）与 `lora` 两种权重类型。

```http
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import
```

流程：创建导入任务 → 轮询任务详情 → `SUCCESSED` 后创建部署 → 不再需要时列举并删除。任务状态为 `PENDING` / `RUNNING` / `SUCCESSED` / `FAILED`（失败时读 `error_code`）。前提条件是已创建 OSS Bucket 并完成百炼的 OSS 授权，模型文件结构符合要求。完整字段见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。

> **注意**：导入任务成功状态拼写为 `SUCCESSED`（非 `SUCCEEDED`），与调优/部署任务的状态枚举不一致，编写状态判断逻辑时需分别处理。该接口仅在北京 Region 开放，其他地域请走控制台。

## 模型压缩

通过量化压缩自定义**全参**调优模型，降低显存占用、提升吞吐。当前仅支持量化，LoRA 模型与已量化模型不支持；基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/fine-tunes/compress/templates` | 列举可量化模型与模板，取 `template_id` |
| POST | `/api/v1/fine-tunes/compress/jobs` | 创建压缩任务 |
| GET | `/api/v1/fine-tunes/compress/jobs[/{job_id}]` | 列举 / 查询任务 |
| GET | `/api/v1/fine-tunes/compress/jobs/{job_id}/logs` | 获取日志 |
| POST | `/api/v1/fine-tunes/compress/jobs/{job_id}/cancel` | 取消任务 |
| DELETE | `/api/v1/fine-tunes/compress/jobs/{job_id}` | 删除任务 |

创建请求核心字段：`model`（自定义调优模型 ID）、`template_id`（如 `quant-flash-nvfp4-mlp-nomtp`）、`output_model_suffix`（最多 8 字符，仅小写字母与数字）。轮询至 `SUCCEEDED` 后用 `quantized_output` 创建部署。产出模型可用的部署单元规格由量化模板决定。详见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。

> **注意**：压缩功能当前限时免费且仅在北京 Region 开放，计费与地域策略可能调整，集成前请确认最新公告。

## 模型部署

### 部署方案（plan）

| plan | 计费 | 适用 | 地域 |
| --- | --- | --- | --- |
| `mu` | 模型单元 | 通用专属部署；CosyVoice 调优模型仅支持此项 | 北京 |
| `dtu` | 预付费（按月），按输入/输出 TPM 购买独占算力 | MU 的继任方案，新购独占部署优先选择 | 北京 |
| `lora` | — | LoRA 高效微调模型（图像/视频常用） | 北京 |
| 吞吐预留 / 按 Token 用量 | — | 弹性容量场景 | 北京、新加坡 |
| `mr` | 仅后付费 | 智能路由 | 北京、新加坡 |

创建接口统一为 `POST /api/v1/deployments`，请求体随 `plan` 变化。文本部署见 [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)，完整参数与扩缩容、限流、更新模型等接口见 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。

### 关键参数

| 参数 | 说明 |
| --- | --- |
| `model_name` | **必须是微调/导入/导出产出的模型 ID**，不是基础模型名。取调优响应的 `output.finetuned_output` 或导出详情的 `output[].model_name` |
| `plan` | 部署方案，决定计费与资源形态 |
| `capacity` | 实例/资源单元数量，须为 `base_capacity` 的整数倍，一般推荐 1 |
| `deploy_spec` | 部署模板规格，来自可部署模型列表的 `template_id` |
| `billing_method` | 如 `POST_PAY`（后付费） |
| `charge_type` | DTU 固定 `pre_paid`；智能路由固定 `post_paid` |
| `aigc_config` | 视频部署必选，控制提示词来源 |

语音合成示例约束：`MU5` 单机部署，`capacity` 为 1 的整数倍；`MU2` 旗舰级复杂推理版，`capacity` 须为 8 的整数倍（见 [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)）。

视频部署的 `aigc_config.use_input_prompt`：`false`（默认）忽略调用时传入的 prompt，强制使用 `prompt` 与 `lora_prompt_default` 模板自动生成；`true` 则直接使用传入 prompt，上述两参数失效（见 [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)）。

### 查询可部署模型

```bash
curl "https://dashscope.aliyuncs.com/api/v1/deployments/models?page_no=1&page_size=100&version=v1.0&model_source=custom" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

- `version=v1.0` 返回包含部署方案与模板信息的完整响应，推荐使用。
- `model_source=base|custom` 区分基础模型与用户微调模型。
- 查询 DTU 方案传 `plan=dtu`（无需 `version`），且必须使用业务空间域名。
- `page_size` 默认 50，最大 100。

### 部署管理

`GET /api/v1/deployments/{deployed_model}` 查询状态，`status` 变为 **RUNNING** 表示部署成功可调用，过程约 **5～10 分钟**。同一组接口还支持列举部署、修改限流、扩缩容与删除，适用于文本、图像、视频、语音全部模态，见 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)。

> **注意**：图像、视频、语音的部署文档均写明"仅华北2（北京）开放"，而文本部署文档同时给出了新加坡 Endpoint。跨地域部署前请以 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) 中按部署方式划分的地域表为准：MU/DTU 仅北京，吞吐预留与按 Token 用量支持北京与新加坡。

> **注意**：DTU 仅支持预付费创建，不支持后付费；续费与自动续费变更目前只能在控制台操作，且 DTU 接口不支持 `AssumedRoleUser` 角色身份。使用前需在控制台开通 DTU 并申请资源额度。

## 吞吐预留

每个吞吐预留由专属模型 code（`deployed_model`，实例响应中同义字段为 `model_service_id`）标识，下挂多个容量实例（`instance_id`），每个实例对应一次容量购买，可独立扩缩容、续订或释放。

| 任务 | 接口 |
| --- | --- |
| 创建 / 删除预留 | `POST` / `DELETE /api/v1/deployments[/{deployed_model}]` |
| 查询详情 / 列表 | `GET /api/v1/deployments[/{deployed_model}]` |
| 叠加购买实例 | `POST .../{deployed_model}/capacity-instances` |
| 扩缩容 / 续订 / 自动续费 | `PUT .../capacity-instances/{instance_id}/{scale\|renew\|auto-renew}` |
| 退订释放实例 | `DELETE .../capacity-instances/{instance_id}` |
| 修改溢出策略 | `PUT .../{deployed_model}/update-overflowstrategy` |
| 查询操作状态 | `GET .../operations/{operation_id}` |

`instance_id`、`operation_id` 一律使用接口返回值，**不要根据字符串格式推断付费方式**。真实模型、容量最小值、步长、上限与购买时长以目标地域的购买限制为准。指定子业务空间时携带 `X-DashScope-WorkSpace: <workspace-id>`。完整参数与错误码见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

> **注意**：HTTP 请求成功不等于容量已生效，扩缩容/购买为异步操作，需通过 `operations/{id}` 确认最终状态后再调整调用流量。

## 智能路由

复用部署接口，请求中以 `plan="mr"` 区分，**仅支持后付费**（`charge_type="post_paid"`），支持北京与新加坡。

| 功能 | 接口 |
| --- | --- |
| 查询路由模型版本 | `GET /api/v1/deployments/model-routing/versions` |
| 创建 / 列举 / 详情 | `POST /api/v1/deployments`、`GET /api/v1/deployments?plan=mr`、`GET /api/v1/deployments/{deployed_model}` |
| 编辑路由配置 / 删除 | `PUT /api/v1/deployments/{deployed_model}/update`、`DELETE /api/v1/deployments/{deployed_model}` |

创建或编辑

## 来源文档

- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)


