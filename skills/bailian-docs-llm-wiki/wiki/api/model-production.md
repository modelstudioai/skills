# model production

`model production` 指在百炼平台上将训练/调优后的模型转化为可稳定、可扩展、可管理的在线推理服务的完整流程，涵盖模型部署、吞吐预留、智能路由、模型压缩等核心能力。该流程面向开发者提供标准化 API 接口，支持从文本、图像、视频到语音等多模态模型的生产化落地。

## 支持的模型与功能

- **模型类型**：支持文本生成（如 `qwen3.8-flash`）、图像生成（如 `wan2.7-image-pro`）、视频生成（如 `wan2.7-i2v`）、语音合成（如 `cosyvoice-v3-flash`）四类主流生成式模型。
- **核心功能**：
  - **模型部署**：通过 `POST /api/v1/deployments` 创建在线服务，支持 `mu`（模型单元）、`lora`（LoRA 共享部署）、`dtu`（独占吞吐）和 `mr`（智能路由）四种部署方案 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。
  - **吞吐预留（DTU）**：为关键模型预购独占 GPU 资源，保障低延迟与高稳定性，支持扩缩容、续订、自动续费及溢出策略配置 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。
  - **智能路由（MR）**：基于效果或成本策略，在多个候选模型间动态调度请求，仅支持华北2（北京）与新加坡地域，且**仅支持后付费** [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。
  - **模型压缩**：对全参微调模型进行量化压缩（如 `qwen3.5-flash-2026-02-23-ft-***`），降低显存占用并提升吞吐，当前仅支持北京地域 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。
  - **Checkpoint 管理**：支持对文本、图像、视频、语音四类调优任务产出的 Checkpoint 进行列举、导出与验证结果查询。

> **注意**：文档 17（文本生成-部署模型）称 DTU 部署“新购独占部署优先选择”，而文档 25（模型部署 API 参考）明确指出“DTU 部署仅支持预付费（`charge_type="pre_paid"`）”，但文档 19（图像生成-部署模型）和文档 22（视频生成-部署模型）均未提及 `charge_type` 字段，且示例请求体中缺失该参数。实际调用 DTU 部署时，必须显式传入 `"charge_type": "pre_paid"` 并使用业务空间专属域名（如 `ws-xxx.cn-beijing.maas.aliyuncs.com`），否则将失败。

## 关键参数

| 参数 | 类型 | 必选 | 说明 | 示例值 |
|------|------|------|------|--------|
| `plan` | string | 是 | 部署方案标识，决定计费与资源模式 | `"dtu"`, `"lora"`, `"mu"`, `"mr"` |
| `model_name` | string | 是 | 微调或导入后生成的模型 ID（非基础模型名） | `"qwen3-14b-suffix-ft-202410291653-1c7f"` |
| `deployed_model` | string | 是（查询/操作时） | 吞吐预留或部署服务的专属模型 code，即调用标识 | `"qwen-plus-202305099980-fac9-sample"` |
| `instance_id` | string | 是（容量实例操作时） | 容量实例唯一 ID，**必须从创建接口响应中获取，不可自行构造** | `"inst-abc123xyz"` |
| `job_id` | string | 是（调优/压缩任务操作时） | 调优或压缩任务 ID，用于轮询状态或管理任务 | `"ft-202511111122-xxxx"` |
| `route_model_version` | string | 是（智能路由创建时） | 从 `/api/v1/deployments/model-routing/versions` 获取的路由版本号 | `"model-router-20260908"` |

## 使用方式

1. **准备环境**：  
   - 在华北2（北京）地域获取并配置 API Key（所有调优、部署、压缩、DTU 接口均强制要求该地域 Key）；  
   - 确认工作空间已开通对应功能（如 DTU 需控制台申请额度，智能路由需开通权限）。

2. **模型准备（可选）**：  
   - 调优：调用 `/api/v1/fine-tunes` 创建文本/图像/视频/语音微调任务（文档 5/8/10/11）；  
   - 导入：调用 `/api/v1/custom-models/import` 将 OSS 模型导入（文档 6）；  
   - 压缩：调用 `/api/v1/fine-tunes/compress/jobs` 对全参模型量化（文档 26）。

3. **部署服务**：  
   - 标准部署：`POST /api/v1/deployments`，按 `plan` 提交对应参数（如 `lora` 需 `capacity`，`mu` 需 `deploy_spec` 和 `capacity`）；  
   - DTU 预留：`POST /api/v1/deployments` + `plan="dtu"`，**必须使用业务空间专属域名与对应 API Key**；  
   - 智能路由：`POST /api/v1/deployments` + `plan="mr"`，先查 `/model-routing/versions` 获取合法 `route_model_version`。

4. **运维管理**：  
   - 查询状态：`GET /api/v1/deployments/{deployed_model}`（部署）、`GET /api/v1/fine-tunes/{job_id}`（调优）、`GET /api/v1/fine-tunes/compress/jobs/{job_id}`（压缩）；  
   - 扩缩容：DTU 实例通过 `PUT /api/v1/deployments/{deployed_model}/capacity-instances/{instance_id}/scale` 调整；  
   - 删除：`DELETE /api/v1/deployments/{deployed_model}` 或 `DELETE /api/v1/fine-tunes/compress/jobs/{job_id}`。

> **注意**：文档 1（吞吐预留 API 参考）强调“HTTP 请求成功不等于容量操作成功”，所有写接口返回 HTTP 200 后，**必须轮询 `GET .../operations/{id}` 检查 `operation_status` 字段是否为 `SUCCEEDED`**，否则容量变更未生效。

## 限制和注意事项

- **地域强约束**：  
  - 所有调优（文本/图像/视频/语音）、模型导入、Checkpoint 管理、模型压缩、标准部署（`mu`/`lora`）及 DTU 预留，**仅支持华北2（北京）地域**；  
  - 智能路由仅支持华北2（北京）与新加坡地域；  
  - 新加坡地域仅支持 `mr` 和部分 `mu` 部署，不支持 DTU 或调优。

- **认证与域名**：  
  - DTU 部署必须使用业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`）和该空间的 API Key；  
  - 其他接口（调优、标准部署、压缩）统一使用 `dashscope.aliyuncs.com`（北京）或 `dashscope-intl.aliyuncs.com`（新加坡）。

- **模型兼容性**：  
  - 模型压缩仅支持特定基础模型（如 `qwen3.5-flash-2026-02-23`）的**全参微调模型**，LoRA 模型和已量化模型不支持；  
  - CosyVoice 语音合成模型部署**仅支持 `mu` 方式**（文档 23），不可用 `lora` 或 `dtu`。

- **异步操作可靠性**：  
  - 所有容量操作（创建/扩缩容/续订）、调优任务、压缩任务均为异步，**必须检查最终状态**（`output.status` 或 `operation_status`），不能依赖 HTTP 状态码。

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
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)


