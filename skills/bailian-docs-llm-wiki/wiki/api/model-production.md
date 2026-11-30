# model production

`model production` 是百炼平台中模型从训练、压缩、部署到高可用推理服务的全生命周期管理能力集合，涵盖微调（Fine-tuning）、导入（Import）、压缩（Compression）、部署（Deployment）、吞吐预留（Throughput Reservation）和智能路由（Model Routing）六大核心环节。所有能力均通过统一 OpenAPI 接口提供，支持自动化集成与规模化运维。

## 支持的模型/功能

- **微调（Fine-tuning）**：支持文本生成、图像生成、视频生成、语音合成（CosyVoice）四类任务，各类型对应专属 API 和模型约束。例如，语音合成仅支持 `cosyvoice-v3-flash` 基准模型 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)，视频生成仅支持 `wan2.7-i2v` 等万相系列模型 [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)。
- **模型导入**：支持将 OSS 中存储的全参或 LoRA 调优模型文件导入平台，仅在北京地域开放 [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。
- **模型压缩**：通过量化技术降低全参调优模型的显存占用与推理延迟，当前仅支持 `qwen3.5-flash-2026-02-23` 和 `qwen3.6-plus-2026-04-02` 基础模型衍生的自定义模型 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。
- **部署方式**：
  - `mu`（模型单元）：后付费，按资源单元计费；
  - `dtu`（独占吞吐）：预付费，按 TPM 容量购买，需使用业务空间专属域名（如 `ws-xxx.cn-beijing.maas.aliyuncs.com`）；
  - `lora`（LoRA 共享部署）：按 Token 用量计费，适用于 LoRA 微调模型；
  - `mr`（智能路由）：后付费，支持 `EFFECT_FIRST`/`COST_FIRST` 策略，仅限北京与新加坡地域 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。
- **吞吐预留（TPM Reservation）**：为关键模型预留独占 GPU 资源，保障低延迟与高并发，支持扩缩容、续订、自动续费及溢出策略配置 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

> **注意**：文档 17（图像生成-部署模型）与文档 20（图像生成-部署模型）内容重复，且文档 20 的请求体示例中 `capacity` 为必选字段，而文档 17 未明确该约束；实际以文档 20 为准，`capacity` 在 `lora` 部署中为必填项。

## 关键参数

| 参数 | 所属功能 | 类型 | 必选 | 说明 |
|------|----------|------|------|------|
| `model_name` | 部署 | string | 是 | 微调产出模型 ID（如 `qwen3-14b-suffix-ft-202410291653-1c7f`），非基础模型名；取自调优任务响应 `output.finetuned_output` 或导入任务响应 `output.model_name` |
| `plan` | 部署 | string | 是 | 部署方案：`mu`/`dtu`/`lora`/`mr`；不同 `plan` 对应不同计费模式与参数集 |
| `capacity` | 部署（`lora`/`mu`） | integer | 是 | 实例数量；`lora` 部署推荐设为 1；`mu` 部署需满足 `deploy_spec` 的倍数约束（如 `MU5` 要求 capacity 为 1 的整数倍） |
| `deploy_spec` | 语音合成部署 | string | 是 | 模板规格，如 `MU5` 或 `MU2`，决定 `capacity` 的取值步长 [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) |
| `training_type` | 所有微调 | string | 是 | 文本/图像/视频生成支持 `sft`/`dpo_full`/`efficient_sft`；语音合成仅支持 `efficient_sft`；视频生成当前仅支持 `efficient_sft` |
| `hyper_parameters` | 微调 | object | 条件必选 | 各模型类型要求不同必填字段：文本生成需 `n_epochs`/`batch_size`/`max_length`；语音合成需 `lm_max_epoch`/`fm_max_epoch` 等双网络参数；视频生成需 `batch_size`/`n_epochs` |

## 使用方式

1. **准备环境**：  
   - 获取并配置北京地域的 API Key（所有微调、导入、压缩、`mu`/`lora` 部署均强制要求华北2）；  
   - 确认模型来源：微调任务需先完成并确认 `status=SUCCEEDED`；导入任务需提前完成 OSS 授权与文件上传。

2. **调用流程**（以文本生成为例）：  
   - 创建微调任务 → 轮询 `GET /api/v1/fine-tunes/{job_id}` 直至 `status=SUCCEEDED`；  
   - （可选）对全参模型执行压缩 → 查询 `GET /api/v1/fine-tunes/compress/jobs/{job_id}` 直至 `status=SUCCEEDED`，获取 `quantized_output`；  
   - 部署模型：`POST /api/v1/deployments`，传入 `model_name`（来自上步输出）、`plan`、`capacity` 等；  
   - 轮询部署状态：`GET /api/v1/deployments/{deployed_model}`，待 `status=RUNNING` 后即可调用。

3. **地域与域名**：  
   - 北京：`https://dashscope.aliyuncs.com`（通用 API）或 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（DTU/业务空间专属）；  
   - 新加坡：`https://dashscope-intl.aliyuncs.com`（仅 `mu`/`mr`）；  
   - DTU 部署必须使用业务空间专属域名，且 `plan=dtu`；智能路由 `plan=mr` 仅支持后付费 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

> **注意**：文档 25（模型部署 API 参考）指出 DTU 仅支持 `charge_type="pre_paid"`，但文档 24（部署模型管理）的说明中未强调此限制；实际创建 DTU 部署时若传入 `charge_type="post_paid"` 将报错，应以文档 25 为准。

## 限制和注意事项

- **地域限制**：微调、导入、压缩、Checkpoint 管理、`mu`/`lora` 部署全部仅限华北2（北京）；智能路由仅支持北京与新加坡；DTU 部署虽在文档中提及“支持北京”，但其控制台开通与资源额度申请亦绑定北京地域。
- **异步操作必须轮询状态**：所有写操作（创建微调/部署/吞吐预留/压缩等）均为异步，HTTP 200 不代表成功。必须调用对应查询接口（如 `GET /api/v1/fine-tunes/{job_id}` 或 `GET /api/v1/deployments/{deployed_model}`）检查 `output.status` 字段，直至变为终态（`SUCCEEDED`/`RUNNING`/`FAILED`）。
- **模型与部署强绑定**：部署时 `model_name` 必须为平台内已存在模型 ID（如微调产出或导入成功后的标识），不可直接传入基础模型名（如 `qwen3-14b`）；错误示例见文档 20 中对 `model_name` 的明确定义。
- **DTU 特殊要求**：  
  - 创建前需在控制台开通 DTU 功能并申请资源配额；  
  - 续费与自动续费开关变更**仅支持控制台操作**，API 不提供对应接口；  
  - 不支持 `AssumedRoleUser` 角色身份调用 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。
- **吞吐预留关键提醒**：  
  - `deployed_model`（即吞吐预留专属模型 code）是容量实例的唯一标识，后续所有扩缩容、续订操作均依赖此值；  
  - 修改溢出策略（`update-overflowstrategy`）会影响超出预留容量的请求是否被拒绝或排队，需谨慎配置 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

## 来源文档

- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)


