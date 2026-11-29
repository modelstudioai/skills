# model production

`model production` 指在百炼平台完成模型从训练、压缩、导入到部署上线的全生命周期管理，覆盖微调（Fine-tuning）、模型压缩（Quantization）、自定义模型导入（OSS Import）、专属部署（MU/DTU/Lora）及智能路由（MR）等核心能力。所有操作均通过统一的 `/api/v1/deployments` 和 `/api/v1/fine-tunes` 等 OpenAPI 接口驱动，支持华北2（北京）与新加坡等多地域，但部分功能存在严格的地域与计费模式约束。

## 支持的模型与功能

- **微调（Fine-tuning）**：支持文本生成、图像生成、视频生成、语音合成（CosyVoice）四类任务，对应不同基准模型与训练范式（如 `sft`、`dpo_lora`、`efficient_sft`）。各模态的创建接口均统一为 `POST /api/v1/fine-tunes`，但参数结构与支持的 `model` ID 差异显著，例如语音合成仅支持 `cosyvoice-v3-flash` [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)，而视频生成支持 `wan2.7-i2v` 等多版本。
- **模型压缩**：当前仅支持对**全参微调产出的 Qwen 系列模型**（如 `qwen3.5-flash-2026-02-23-ft-***`）进行量化压缩，LoRA 模型和已量化模型不支持 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。
- **模型导入**：支持将 OSS 中存储的全参或 LoRA 微调模型文件导入平台，导入后可部署为服务；该功能**仅在北京 Region 开放** [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。
- **专属部署**：提供多种部署方案：
  - `lora`：LoRA 共享部署，按 Token 用量计费；
  - `mu`（模型单元）：后付费，适用于 CosyVoice 等语音模型；
  - `dtu`（独占吞吐）：预付费（按月），独占 GPU 资源，需控制台开通额度；
  - `mr`（智能路由）：后付费，支持效果优先（`EFFECT_FIRST`）或成本优先（`COST_FIRST`）策略 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。
- **吞吐预留**：通过 `plan="tpm-reservation"`（文档未显式命名但接口行为一致）管理容量实例，支持扩缩容、续订、溢出策略配置，其操作结果需轮询确认，HTTP 200 不代表操作成功 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

> **注意**：文档 17（图像生成-部署模型）与文档 21（视频生成-部署模型）均明确要求 `plan="lora"`，而文档 23（语音合成-部署模型）则强制要求 `plan="mu"`。这表明部署方式由模型类型强约束，并非用户自由选择。此外，DTU 部署在文档 25 中明确要求 `charge_type="pre_paid"`，但文档 1 的智能路由（`plan="mr"`）又明确限定为 `charge_type="post_paid"`，二者计费模式互斥，不可混淆。

## 关键参数

- **地域与域名**：北京地域使用 `dashscope.aliyuncs.com` 或 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`；新加坡地域使用 `dashscope-intl.aliyuncs.com`；DTU 和 MR 部署必须使用业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`）。
- **模型标识**：
  - 微调产出模型取自 `create-fine-tuning-job-api` 响应中的 `output.finetuned_output`；
  - 导入模型取自 `custom-models-api` 响应中的 `output.model_name`；
  - 基础模型 ID 需严格匹配文档中列出的受支持列表（如 `qwen3-14b`, `wan2.7-i2v`, `cosyvoice-v3-flash`）。
- **部署必选字段**：
  - `model_name`：待部署模型 ID（必填）；
  - `plan`：部署方案（`lora`/`mu`/`dtu`/`mr`）（必填）；
  - `capacity`：实例数量（`lora`/`mu` 必填；`dtu` 通过 `sku_code` 隐式指定）；
  - `display_name`（`lora`/`mu`）或 `name`（`dtu`/`mr`）：服务展示名（必填）；
  - `aigc_config`（视频生成）：含 `use_input_prompt` 和 `prompt`，控制提示词生成逻辑（必填）。
- **微调关键参数**：
  - `training_type`：必须与模型类型匹配（如语音合成仅支持 `efficient_sft`）；
  - `hyper_parameters`：各模态差异大，如语音合成需分别配置 `lm_*` 和 `fm_*` 前缀参数，而文本生成需 `n_epochs`、`batch_size` 等。

## 使用方式

1. **准备**：确保使用正确地域的 API Key，完成 OSS 授权（导入场景），并阅读对应模态的用户指南（如 [千问模型调优](../../../../model-user-guide/fine-tuning/fine-tune-text-generation-model.md)）。
2. **训练/导入**：
   - 微调：调用 `POST /api/v1/fine-tunes`，轮询 `GET /api/v1/fine-tunes/{job_id}` 直至 `status="SUCCEEDED"`；
   - 导入：调用 `POST /api/v1/custom-models/import`（仅北京），轮询状态至 `SUCCESSED`。
3. **（可选）压缩**：对全参微调模型调用 `/api/v1/fine-tunes/compress/jobs` 创建量化任务，轮询至 `SUCCEEDED` 后获取 `quantized_output`。
4. **部署**：调用 `POST /api/v1/deployments`，传入 `model_name`、`plan` 等参数；部署耗时约 5–10 分钟，需轮询 `GET /api/v1/deployments/{deployed_model}` 直至 `status="RUNNING"`。
5. **调用与管理**：部署成功后，使用 `deployed_model` 作为 `model` 参数调用推理 API；通过 `GET /api/v1/deployments?plan={plan}` 列举服务，`PUT /api/v1/deployments/{deployed_model}/update` 修改配置。

## 限制和注意事项

- **地域限制**：模型导入、模型压缩、所有微调任务（文本/图像/视频/语音）及大部分部署 API **仅在华北2（北京）开放**；智能路由与部分部署（如 `mu`）支持新加坡，但需切换域名。
- **计费约束**：
  - DTU 部署仅支持 `pre_paid`，且必须使用业务空间域名和对应 API Key；
  - 智能路由（`mr`）仅支持 `post_paid`；
  - `lora` 部署按 Token 计费，无预付费选项。
- **模型兼容性**：
  - 模型压缩仅接受特定 Qwen 全参微调模型，不支持 LoRA、基础模型或非 Qwen 模型；
  - CosyVoice 部署强制使用 `mu` 方案，不支持 `lora` 或 `dtu`。
- **异步操作可靠性**：吞吐预留、模型压缩、微调等均为异步任务，HTTP 200 仅表示请求接收成功，**必须检查响应体中的 `output.status` 或 `output.operation_status` 字段**，否则可能误判任务完成 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。
- **参数来源**：`model_name`、`template_id`、`sku_code` 等关键参数**不可手写猜测**，必须通过 `GET /api/v1/deployments/models`（查可部署模型）或 `GET /api/v1/fine-tunes/compress/templates`（查压缩模板）等接口动态获取。

## 来源文档

- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)


