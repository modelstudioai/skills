# model production

模型生产（model production）覆盖百炼平台上从「定制模型」到「上线服务」的完整 OpenAPI：模型调优（SFT/CPT/DPO/LoRA）、Checkpoint 管理、模型导入、模型压缩，以及模型部署、吞吐预留与智能路由。所有能力均以 HTTP REST 接口暴露，统一使用 `Authorization: Bearer <API-Key>` 鉴权，训练类接口位于 `/api/v1/fine-tunes`，部署类接口位于 `/api/v1/deployments`。本页汇总各模块的支持范围、关键参数与调用约束，便于开发者集成。

## 能力总览

| 模块 | 接口前缀 | 参考文档 |
| --- | --- | --- |
| 模型调优（文本/图像/视频/语音） | `POST /api/v1/fine-tunes` | [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) |
| 调优任务管理 | `GET/DELETE /api/v1/fine-tunes/{job_id}` | [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) |
| Checkpoint 管理 | `/api/v1/fine-tunes/{job_id}/checkpoints` | [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) |
| 模型导入 | `/api/v1/custom-models/import` | [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) |
| 模型压缩（量化） | `/api/v1/fine-tunes/compress/*` | [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) |
| 模型部署 | `/api/v1/deployments` | [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) |
| 吞吐预留 | `/api/v1/deployments` + `capacity-instances` | [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) |
| 智能路由 | `/api/v1/deployments`（`plan=mr`） | [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) |

## 通用调用约定

- **鉴权**：`Authorization: Bearer sk-xxxx`；JSON 请求体需带 `Content-Type: application/json`。API Key 与地域绑定，不可跨地域使用。
- **域名**：北京 `dashscope.aliyuncs.com`，新加坡 `dashscope-intl.aliyuncs.com`；业务空间专属域名 `https://{WorkspaceId}.{region}.maas.aliyuncs.com` 各地域可用。DTU 部署**必须**使用业务空间域名及该空间的 API Key。
- **子业务空间**：请求头 `X-DashScope-WorkSpace: <workspace-id>`。
- **响应包装**：成功为 `{"request_id": ..., "output": {...}}`；失败为 `{"request_id": ..., "code": ..., "message": ...}`。
- **权限**：RAM 子账号需授予模型调用、训练、部署权限。

## 模型调优

### 支持的模型与训练方式

统一入口 `POST https://dashscope.aliyuncs.com/api/v1/fine-tunes`，仅华北2（北京）可用。

| 模态 | 基准模型（示例） | `training_type` | 文档 |
| --- | --- | --- | --- |
| 文本生成 | 千问系列基础模型，或已调优产出的模型 ID（支持二次调优） | `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora` | [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) |
| 图像生成 | `wan2.7-image-pro`、`wan2.7-image`、`qwen-image-2.0/2.0-pro/2.1-turbo/2.1-pro` | 仅 `efficient_sft`（LoRA） | [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) |
| 视频生成 | `wan2.7-i2v`（首帧/首尾帧）、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅 `efficient_sft` | [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) |
| 语音合成 | `cosyvoice-v3-flash` | 仅 `efficient_sft` | [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) |

数据集二选一：`training_file_ids` / `validation_file_ids`（上传文件 API 获取的 file ID），或 `training_datasets` / `validation_datasets`（OSS 挂载）。未提供验证集时系统自动从训练集划分。

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走** REST `/fine-tunes` 接口，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。

### 关键超参数

`hyper_parameters` 的可用集合与默认值随模型和训练方式变化，以控制台同模型同方式显示的默认值为准。

- **文本生成**：`n_epochs`、`batch_size`、`max_length` 影响计费且**必填**；另有 `learning_rate`、`lr_scheduler_type`、`split` 等。数据量 < 10,000 推荐 `n_epochs` 3~5，> 10,000 推荐 1~2。
- **图像生成**：万相用 `max_steps` 控制训练量，千问图像用 `n_epochs`；效果不佳时优先调训练量或 `learning_rate`。
- **视频生成**：`batch_size` 必填；`wan2.7-i2v` 通过 `task_type` 切换首帧（`i2v`，默认）与首尾帧（`kf2v`）。
- **语音合成（CosyVoice）**：`hyper_parameters` 必填，LM 与 FM 两个子网络解耦，分别以 `lm_*` / `fm_*` 前缀配置：`lm_max_epoch`（推荐 60）、`lm_step`（5）、`lm_num`（3）、`lm_batch_size`（1000）、`fm_max_epoch`（100）、`fm_step` 等，取值范围均为 [1, 2147483647]。

> **注意**：视频生成文档在超参数说明中提及调整 `n_epochs`，但必填项列出的是 `batch_size`；实际字段以对应基准模型的超参数表为准，不要跨模态套用。

### 任务与 Checkpoint 管理

- 查询任务：`GET /api/v1/fine-tunes/{job_id}`，关注 `output.status`（`SUCCEEDED` 表示完成）、`output.finetuned_output`（产出模型 ID，用于部署）、`output.usage`（消耗 Token 数）。另支持取消、删除任务与查询日志。
- 列举 Checkpoint：`GET /api/v1/fine-tunes/{job_id}/checkpoints`，返回按 `step` 降序排列；`checkpoint_id` 格式为 `{job_id}:checkpoint-{step}`。
- 导出 Checkpoint 支持文本/图像/视频/语音；**查询验证列表与验证结果仅支持图像、视频生成**。
- CosyVoice 的 step 由 LM epoch 与 FM epoch 组合（如 `checkpoint-00040004` 表示 LM 第 4 轮 + FM 第 4 轮），排序按两者乘积降序。

## 模型导入

将 OSS 中的调优模型文件导入平台，随后可创建部署。仅北京 Region 开放，其他地域请用控制台。

- 入口：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import`
- 支持权重类型：`full`（全参）、`lora`。
- 前提：已创建 OSS Bucket 并完成百炼 OSS 授权，模型文件已上传且符合规范。
- 流程：创建导入任务 → 轮询任务详情 → 成功后创建部署 → 不需要的任务可列举后删除。
- 关键返回：`output.job_id`、`output.model_name`（基础模型名 + 时间戳后缀）、`output.weight_type`、`output.storage_info`（`bucket_name`/`object_key`）、`output.status`。

> **注意**：导入任务的成功状态拼写为 `SUCCESSED`（见 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)），而调优/压缩任务为 `SUCCEEDED`。轮询代码需按接口分别判断，不要复用同一常量。

## 模型压缩

通过量化压缩**自定义全参调优模型**，降低显存占用、提升吞吐。仅北京 Region 开放，当前限时免费。

- 前提：基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；**LoRA 模型与已量化模型不支持**。
- 流程：`GET /compress/templates` 取 `template_id` 与可量化 `model` → `POST /compress/jobs` → 轮询 `GET /compress/jobs/{job_id}`（可查 `/logs`）→ `SUCCEEDED` 后用 `quantized_output` 创建部署。
- 创建参数：`model`（自定义调优模型 ID）、`template_id`（如 `quant-flash-nvfp4-mlp-nomtp`）、`output_model_suffix`（≤8 字符，仅小写字母和数字）。
- 终态：`SUCCEEDED` / `FAILED` / `CANCELED`；支持取消与删除任务。
- 产出模型可用的部署单元规格由量化模板决定，部署数量在控制台专属部署中配置。

详见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。

## 模型部署

### 部署方式（plan）

创建入口 `POST /api/v1/deployments`，请求体随 `plan` 变化：

| plan | 说明 | 计费 |
| --- | --- | --- |
| `dtu` | 独占吞吐，按输入/输出 TPM 购买容量，独占 GPU；MU 的继任方案，新购独占部署优先选择 | 预付费（按月），`charge_type="pre_paid"` |
| `mu` | 模型单元部署 | 按规格 |
| `cu` | 算力单元 | — |
| `lora` | LoRA 共享部署 | 按 Token 用量 |
| `mr` | 智能路由服务 | 仅后付费 |

### 关键参数

- 通用：`model_name`（微调产出的 `output.finetuned_output`、导入/导出模型的 `model_name`，**不是基础模型名**）、`plan`、`capacity`。
- DTU：`display_name`（≤50 字符，其他方式用 `name`）、`suffix`（≤24 字符，完整部署标识 ≤100 字符）、`sku_code`、`template_code`；容量范围通过 `GET /api/v1/deployments/models?plan=dtu` 查询。
- 图像/视频（LoRA）：`capacity` 推荐 1，`plan=lora`；视频额外必填 `aigc_config`：`use_input_prompt=false`（默认）时忽略调用侧 prompt，强制使用 `aigc_config.prompt` 与 `lora_prompt_default` 模板自动生成；`true` 时直接使用传入 prompt，模板参数失效。
- 语音合成：`plan` 仅支持 `mu`；`deploy_spec` 取 `MU5`（`capacity` 为 1 的整数倍）或 `MU2`（`capacity` 为 8 的整数倍）；`billing_method=POST_PAY`。参见 [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)。

### 查询可部署模型与管理

- `GET /api/v1/deployments/models?version=v1.0&model_source=base|custom`：`version=v1.0` 返回完整部署方案与模板信息；`plan=dtu` 时仅返回 DTU 预付费模板（无需 `version`，须用业务空间域名）。分页 `page_size` 默认 50、最大 100。
- `GET /api/v1/deployments/{deployed_model}`：轮询至 `status=RUNNING` 表示部署成功，通常需 **5~10 分钟**；返回 `base_capacity`、`capacity`、`ready_capacity`、`charge_type` 等。
- 同一组接口支持列举部署、修改限流、扩缩容、更新模型与删除部署，适用于文本/图像/视频/语音全部模态，详见 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)。

> **注意**：地域说明在各文档间不一致——[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 同时给出北京与新加坡 Endpoint，但适用范围与 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) 声明 MU/DTU 仅华北2（北京）开放，图像/视频/语音部署文档也标注仅北京。集成时以「北京可用」为基线，其他地域先通过控制台确认。

> **注意**：DTU 被描述为 MU 的继任方案，但语音合成（CosyVoice）调优模型目前仍仅支持 `plan=mu`，不能直接迁移到 DTU。

## 吞吐预留

吞吐预留用于购买并管理预留吞吐容量：一个预留由专属模型 code（`deployed_model`，实例响应中为 `model_service_id`）标识，可包含多个**容量实例**，每个实例对应一次购买，可独立扩缩容、续订、释放。

| 操作 | 接口 |
| --- | --- |
| 创建预留 | `POST /api/v1/deployments` |
| 查询详情 / 列表 | `GET /api/v1/deployments

## 来源文档

- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)


