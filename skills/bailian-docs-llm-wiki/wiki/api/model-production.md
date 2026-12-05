# model production

模型生产（Model Production）是百炼平台面向开发者的模型定制与交付能力集合，覆盖从微调训练、模型导入、模型压缩到在线部署的完整链路。所有能力均通过 DashScope OpenAPI 暴露，核心接口集中在 `/api/v1/fine-tunes`（调优/压缩）与 `/api/v1/deployments`（部署/吞吐预留/智能路由）两组路径下。本页汇总各能力的支持范围、关键参数与调用方式，详细字段请查阅对应原始文档。

## 能力总览

| 能力 | 基础路径 | 说明 |
| --- | --- | --- |
| 模型调优 | `POST /api/v1/fine-tunes` | 文本、图像、视频、语音四类模型的微调训练 |
| Checkpoint 管理 | `/api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出 Checkpoint，查询验证结果 |
| 调优任务管理 | `/api/v1/fine-tunes/{job_id}` | 查询状态、取消、删除、拉取日志 |
| 模型导入 | `/api/v1/custom-models/import` | 将 OSS 中的调优权重导入平台 |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型 |
| 模型部署 | `POST /api/v1/deployments` | 发布为在线推理服务（MU / DTU / lora / mu 等 plan） |
| 吞吐预留 | `/api/v1/deployments` + `/capacity-instances` | 预留 TPM 容量，含扩缩容、续订、溢出策略 |
| 智能路由 | `/api/v1/deployments`（`plan=mr`） | 多模型路由服务，仅后付费 |

入口索引见 [模型生产](../../raw/model-api-reference/model-production.md)。

## 认证与域名

- 请求头统一携带 `Authorization: Bearer <api-key>`；JSON 请求体需 `Content-Type: application/json`。
- **API Key 与地域绑定，不可跨地域使用**。北京地域用 `dashscope.aliyuncs.com`，新加坡地域用 `dashscope-intl.aliyuncs.com`。
- 业务空间专属域名格式：`https://{WorkspaceId}.{region}.maas.aliyuncs.com`，各地域均可用；指定子业务空间时携带 `X-DashScope-WorkSpace: <workspace-id>`。弗吉尼亚地域为 `{workspaceId}.us-east-1.maas.aliyuncs.com`。
- RAM 子账号需预先授予模型调用、训练和部署权限。

> **注意**：DTU（独占吞吐）部署**必须**使用业务空间的 `maas.aliyuncs.com` 域名及该业务空间的 API Key，不能用 `dashscope.aliyuncs.com`；且不支持 `AssumedRoleUser` 角色身份。详见 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。

## 模型调优

### 支持的模型类型与地域

| 类型 | 代表基准模型 | 开放地域 |
| --- | --- | --- |
| 文本生成 | qwen 系列（如 `qwen3-14b`） | 北京、新加坡 |
| 图像生成 | `wan2.7-image(-pro)`、`qwen-image-2.0(-pro)`、`qwen-image-2.1-turbo/pro` | 北京；`qwen-image-2.0` 系列另支持新加坡 |
| 视频生成 | `wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅北京 |
| 语音合成 | `cosyvoice-v3-flash` | 仅北京 |

### 关键请求参数

创建任务统一为 `POST /api/v1/fine-tunes`，公共字段：

- `model`（必选）：基准模型 ID，或已调优产出的模型 ID（支持二次调优）。
- `training_type`：文本支持 `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora`；视频与语音当前仅支持 `efficient_sft`（LoRA）。
- `training_file_ids` / `validation_file_ids`：通过上传文件 API 获取的文件 ID 数组；与 `training_datasets` / `validation_datasets`（OSS 挂载）**二选一**。验证集缺省时系统自动从训练集划分。
- `hyper_parameters`：超参数对象，不同模型集合与默认值不同，建议以控制台同模型同方法的默认值为基准。文本常用 `n_epochs`、`batch_size`、`max_length`、`learning_rate`、`lr_scheduler_type`、`split`。

特殊约定：

- 视频 `wan2.7-i2v` 通过超参 `task_type` 切换首帧（`i2v`，默认）与首尾帧（`kf2v`）微调。
- CosyVoice 的 `hyper_parameters` 为**必选**，LM 与 FM 两个子网络解耦，分别以 `lm_*`（如 `lm_max_epoch` 推荐 60、`lm_step` 推荐 5、`lm_num` 推荐 3、`lm_batch_size` 推荐 1000）与 `fm_*` 前缀区分。

完整参数与示例见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) 与 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走本 REST 接口**，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。

### 任务与 Checkpoint 管理

- 查询任务：`GET /api/v1/fine-tunes/{job_id}`，关注 `output.status`（终态 `SUCCEEDED` / `FAILED`）与 `output.finetuned_output`（产出模型 ID，用于部署）。另支持取消、删除与日志查询，北京与新加坡均可用，见 [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)。
- Checkpoint：`GET /api/v1/fine-tunes/{job_id}/checkpoints`，按 step 降序返回；`checkpoint_id` 格式为 `{job_id}:checkpoint-{step}`。CosyVoice 的 step 由 LM epoch × FM epoch 组合排序（如 `checkpoint-00040004` 表示 LM 第 4 轮 + FM 第 4 轮）。列举/导出覆盖全部四类模型，验证列表与验证结果查询仅支持视频与图像。**Checkpoint 管理接口仅北京可用**。

## 模型导入

将 OSS 中存储的调优权重导入平台，支持 `full`（全参）与 `lora` 两种 `weight_type`。流程：创建导入任务 → 轮询状态 → `SUCCESSED` 后创建部署。

```http
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import
```

任务状态机：`PENDING → RUNNING → SUCCESSED / FAILED`（失败时查 `error_code`）。前提：已创建 OSS Bucket 并完成百炼平台的 OSS 授权，模型文件结构符合要求。详见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。

> **注意**：模型导入 API 仅在北京 Region 开放，其他地域请走控制台。另注意成功状态拼写为 `SUCCESSED`（导入任务），与调优任务的 `SUCCEEDED` 不同，解析时勿混用。

## 模型压缩

通过量化压缩自定义**全参**调优模型，降低显存占用、提升吞吐。当前仅支持量化，限时免费。

- 前提：基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；**LoRA 模型与已量化模型不支持**。
- 流程：`GET /compress/templates` 获取 `template_id` → `POST /compress/jobs` 创建（传 `model`、`template_id`、`output_model_suffix`，后缀最多 8 字符、仅小写字母和数字）→ 轮询详情/日志至终态 → 用 `quantized_output` 创建部署。
- 支持列举、取消（`POST .../cancel`）、删除（`DELETE .../jobs/{job_id}`）。

接口清单与 Python 示例见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。仅北京 Region 开放。

## 模型部署

### 部署方式（plan）与地域

| plan | 计费 | 适用 | 地域 |
| --- | --- | --- | --- |
| `dtu` | 预付费（按月），按输入/输出 TPM 购买独占 GPU | 文本，MU 的继任方案，新购优先 | 北京 |
| `mu` | 模型单元 | 文本、CosyVoice 语音（仅支持 mu） | 北京 |
| `lora` | LoRA 高效微调模型部署 | 图像、视频 | 北京 |
| 吞吐预留 / 按 Token 用量 | — | 文本 | 北京、新加坡 |
| `mr` | 仅后付费（`charge_type="post_paid"`） | 智能路由 | 北京、新加坡 |

### 创建部署

统一 `POST /api/v1/deployments`，核心字段：

- `model_name`（必选）：**微调/导出/压缩产出的模型 ID**，非基础模型名。取调优响应的 `output.finetuned_output` 或导出详情的 `output[].model_name`。
- `plan`（必选）：见上表。
- `capacity`（必选）：实例/资源单元数，须为 `base_capacity` 的整数倍。图像/视频推荐 1；CosyVoice `MU5` 规格须为 1 的整数倍，`MU2`（旗舰级复杂推理版）须为 8 的整数倍。
- `deploy_spec`：部署模板规格，通过可部署模型列表接口的 `template_id` 获取。
- `billing_method`：如语音部署当前支持 `POST_PAY`。
- 视频部署额外必选 `aigc_config`：`use_input_prompt=false`（默认）时忽略调用传入的 prompt，强制使用配置的模板提示词；`true` 时直接使用传入 prompt。

前置条件：调优任务 `status` 为 `SUCCEEDED`。可部署模型与模板通过 `GET /api/v1/deployments/models?version=v1.0&model_source=base|custom` 查询；DTU 方案传 `plan=dtu`（无需 `version`，须用业务空间域名）。

### 部署管理与状态

[部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) 适用于全部模型类型：

- `GET /api/v1/deployments/{deployed_model}`：轮询状态，`status=RUNNING` 即部署成功可调用，过程约 **5～10 分钟**。
- 另支持列举部署、修改限流、扩缩容、删除。DTU 的续费与自动续费变更目前**仅支持控制台操作**。

> **注意**：[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 的"适用范围"称 MU/DTU 仅支持北京，但同页又给出了新加坡的 `POST` 端点。以 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) 的分 plan 地域说明为准：MU/DTU 仅北京，吞吐预留与按 Token 用量部署支持北京与新加坡。

## 吞吐预留

每个吞吐预留由专属模型 code（`deployed_model`，响应中亦称 `model_service_id`）标识，可包含多个容量实例，各实例独立扩缩容、续订或释放。主要接口：

| 操作 | 接口 |
| --- | --- |
| 创建 / 查询 / 删除预留 | `POST/GET/DELETE /api/v1/deployments[/{deployed_model}]` |
| 叠加购买实例 | `POST .../capacity-instances` |
| 扩缩容 / 续订 / 自动续费 | `PUT .../capacity-instances/{instance_id}/scale|renew|auto-renew` |
| 退订实例 | `DELETE .../capacity-instances/{instance_id}` |
| 修改溢出策略 | `PUT .../update-overflowstrategy` |
| 查询操作状态 | `GET .../operations/{operation_id}` |

约定：`instance_id`、`operation_id` 一律使用接口返回值，**不要根据字符串格式推断付费方式**；真实模型、容量最小值/步长/上限与购买时长以目标地域为准。完整说明见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

> **注意**：HTTP 请求成功不等于容量操作完成，扩缩容/续订等异步操作需通过 `operations/{id}` 轮询确认最终状态。

## 智能路由

复用部署接口，请求以 `plan="mr"` 区分，仅支持后付费，开放北京与新加坡。创建/编辑前先调 `GET /api/v1/deployments/model-routing/versions` 查询可选路由模型版本及其 `supported_strategies`（如 `EFFECT_FIRST`、`COST_FIRST`）与 `supported_candidate_model_ids`。列举用 `GET /api/v1/deployments?plan=mr`，编辑用 `PUT .../{deployed_model}/update`。详见 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

## 通用限制与注意事项

1. **地域隔离**：API Key、模型、部署均与地域绑定；视频/语音调优、模型导入、模型压缩、Checkpoint 管理、图像/视频/语音部署 API 目前仅北京开放，其他地域走控制台。
2. **响应包装**：成功统一为 `{"request_id": ..., "output": {...}}`；失败返回 `code` 与 `message`（如 `CAPACITY_INSTANCE_REQUIRED`），按错误码处理而非仅看 HTTP 状态。
3. **异步语义**：调优、导入、压缩、部署、容量操作均为异步任务，务必轮询至终态再进行下一步（部署前确认 `SUCCEEDED`，调用前确认 `RUNNING`）。
4. **模型 ID 传递链**：调优 `finetuned_output` → （可选压缩 `quantized_output` / 导入 `model_name`）→ 部署 `model_name` → 调用标识 `deployed_model`，各环节 ID 不可混用。
5. 文档中的示例 ID、模型名、容量值均为占位示例，实际取值以目标地域的查询接口与控制台为准。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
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



