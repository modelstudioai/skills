# model production

百炼平台的模型生产（Model Production）模块提供从模型定制到服务上线的全链路 API 能力，涵盖**模型调优**、**模型部署**、**吞吐预留**及**智能路由**等核心功能。开发者可通过 OpenAPI 对文本、图像、视频及语音等多模态模型进行微调训练、导入外部模型、压缩优化，并将其部署为高可用的在线推理服务。本文档旨在梳理各子模块的关键接口、参数配置及地域限制，帮助开发者高效构建专属 AI 应用。

## 1. 模型调优 (Fine-tuning)

模型调优支持通过 SFT、DPO、CPT 等方法定制基础模型，或导入 OSS 中的自定义模型文件。不同模态的调优接口路径一致，但支持的模型列表和超参数有所差异。

### 核心接口与流程
*   **创建任务**：调用 `POST /api/v1/fine-tunes` 提交训练请求。需指定 `model`（基础模型 ID）、`training_type`（如 `sft`, `efficient_sft`）及数据集信息 [原文标题](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)。
*   **数据准备**：支持通过 API 上传文件或挂载 OSS Bucket。对于图像和视频生成模型，需特别注意 `task_type` 等超参数的配置以区分首帧/尾帧生成模式 [原文标题](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)。
*   **任务管理**：通过 `GET /api/v1/fine-tunes/{job_id}` 查询状态，当状态变为 `SUCCEEDED` 时方可进行后续部署。同时支持列举和管理 Checkpoint，以便选择最佳权重进行导出 [原文标题](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)。

### 关键参数说明
| 参数 | 类型 | 说明 |
| :--- | :--- | :--- |
| `model` | String | 必选。基础模型 ID 或已调优模型的 ID（用于二次调优）。 |
| `training_type` | String | 可选。包括 `cpt`, `sft`, `efficient_sft`, `dpo_full`, `dpo_lora` 等。 |
| `hyper_parameters` | Object | 可选。包含 `n_epochs`, `learning_rate`, `batch_size` 等，具体默认值因模型而异。 |
| `training_file_ids` | Array | 条件必选。训练集文件 ID 数组，与 `training_datasets` 二选一。 |

> **注意**：强化学习（RL）与 OPD 蒸馏训练不通过 REST API 提交，需使用 DashScope SDK/CLI (`dashscope rl run`)。此外，部分高级调优功能（如 Checkpoint 管理）目前仅在华北2（北京）地域完全可用。

## 2. 模型部署 (Deployment)

部署是将调优后的模型或导入的模型发布为在线 API 服务的步骤。百炼支持多种计费与资源隔离模式，主要通过 `plan` 参数区分。

### 部署模式对比
| 模式 | `plan` 值 | 适用场景 | 地域支持 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| **独占吞吐 (DTU)** | `dtu` | 高性能、低延迟、资源独占 | 仅华北2（北京） | 预付费，需使用业务空间专属域名 (`{WorkspaceId}.{region}.maas.aliyuncs.com`) [原文标题](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)。 |
| **模型单元 (MU)** | `mu` | 通用部署，按实例数计费 | 华北2（北京） | 传统部署方式，CosyVoice 等特定模型仅支持此模式。 |
| **LoRA 部署** | `lora` | 轻量级微调模型部署 | 华北2（北京） | 适用于图像、视频等 LoRA 微调产出的模型，推荐 `capacity=1`。 |
| **智能路由 (MR)** | `mr` | 多模型动态路由 | 华北2（北京）、新加坡 | 复用部署接口，仅支持后付费。需先查询路由版本列表 [原文标题](../../raw/model-api-reference/model-production/model-production/model-routing-api-reference.md)。 |

### 部署流程
1.  **查询可部署模型**：调用 `GET /api/v1/deployments/models` 获取当前账号下可部署的模型及其支持的 `sku_code` 和模板信息。
2.  **创建部署**：调用 `POST /api/v1/deployments`，传入 `model_name`（微调产出 ID）、`plan`、`capacity` 等参数。
3.  **轮询状态**：调用 `GET /api/v1/deployments/{deployed_model}`，等待状态变为 `RUNNING`。通常耗时 5-10 分钟 [原文标题](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)。

> **注意**：DTU 部署必须使用对应业务空间的 API Key 和专属域名，不能使用通用的 `dashscope.aliyuncs.com`。若文档中提及“新加坡地域支持 DTU”，请以最新控制台实际开放情况为准，目前 API 参考主要标注 DTU 仅限北京。

## 3. 高级功能：吞吐预留与模型压缩

### 吞吐预留 (Throughput Reservation)
针对需要保障 QPS 和延迟的企业级用户，提供容量购买与管理接口。
*   **核心概念**：每个预留对应一个专属 `deployed_model` code，包含多个容量实例。
*   **操作接口**：支持创建预留、叠加购买实例、扩缩容、续订及修改溢出策略。所有操作均基于 `/api/v1/deployments` 路径下的子资源 [原文标题](../../raw/model-api-reference/model-production/model-production/throughput-reservation-api.md)。
*   **认证要求**：严格绑定地域，API Key 不可跨地域使用。

### 模型压缩 (Model Compression)
通过量化技术降低全参调优模型的显存占用，提升推理吞吐。
*   **适用范围**：仅支持特定的自定义全参调优模型（如 `qwen3.5-flash` 系列），不支持 LoRA 模型。
*   **流程**：查询量化模板 -> 创建压缩任务 (`POST /api/v1/fine-tunes/compress/jobs`) -> 轮询状态 -> 使用 `quantized_output` 进行部署。
*   **限制**：当前仅在北京 Region 开放，且限时免费 [原文标题](../../raw/model-api-reference/model-production/model-compression-api.md)。

## 4. 限制与注意事项

1.  **地域差异**：
    *   **华北2（北京）**：功能最全，支持所有类型的调优、部署（含 DTU/MU/Lora）、压缩及吞吐预留。
    *   **新加坡**：主要支持文本生成的部分调优、智能路由及部分部署模式。图像、视频、语音的调优与部署大多仅限北京。
    *   **其他地域**：建议通过控制台操作，API 覆盖范围有限。
2.  **权限配置**：使用 RAM 子账号时，必须授予“模型调用”、“训练”和“部署”相关权限，否则 API 将返回 403 Forbidden。
3.  **域名规范**：
    *   通用 API：`dashscope.aliyuncs.com` (北京) / `dashscope-intl.aliyuncs.com` (新加坡)。
    *   业务空间专属 API（DTU/部分 MU）：`{WorkspaceId}.{region}.maas.aliyuncs.com`。
4.  **状态同步**：调优和部署均为异步任务，务必实现轮询机制检查 `status` 字段，避免在任务未完成时直接调用推理接口。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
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
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)


