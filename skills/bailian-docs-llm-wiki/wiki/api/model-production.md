# model production

百炼平台的模型生产（Model Production）模块提供从模型调优、压缩到部署的全生命周期管理能力。开发者可通过 API 对文本、图像、视频及语音等多模态模型进行微调训练，并将产出的自定义模型部署为在线推理服务或吞吐预留实例。该模块旨在帮助开发者定制专属模型并优化推理成本与性能。

## 核心功能与支持的模型类型

模型生产主要包含三大子模块：**模型调优**、**模型部署**和**吞吐预留**。不同模态的模型在支持的地域和功能细节上存在差异。

### 1. 模型调优 (Fine-tuning)
通过微调训练定制专属模型，支持以下模态：
*   **文本生成**：支持 SFT、CPT、DPO 等训练方式。详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)。
*   **图像生成**：支持 `qwen-image` 系列和 `wan2.7-image` 系列的文生图/图生图微调。详见 [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)。
*   **视频生成**：支持基于首帧或首尾帧的视频生成微调（如 `wan2.7-i2v`）。详见 [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)。
*   **语音合成**：目前仅支持 CosyVoice 系列模型的高效微调。详见 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。

此外，平台还支持**模型导入**（将 OSS 中的模型文件导入百炼）和**模型压缩**（量化以降低推理成本）。

### 2. 模型部署 (Deployment)
将微调或导入的模型发布为在线 API 服务。部署方式包括：
*   **独占吞吐 (DTU)**：预付费，独占 GPU 资源，适合高稳定性需求。
*   **模型单元 (MU)**：后付费，按实例数量计费。
*   **智能路由 (MR)**：根据策略自动选择备选模型，仅支持后付费。
*   **LoRA 部署**：针对 LoRA 微调模型的轻量级部署方案。

### 3. 吞吐预留 (Throughput Reservation)
用于创建和管理专属的吞吐预留容量，确保推理服务的稳定性和低延迟。每个预留通过专属模型 code 标识，支持扩缩容、续订和释放操作。详见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

## 关键参数与使用方式

所有模型生产接口均遵循 DashScope OpenAPI 规范，基础路径通常为 `/api/v1/deployments` 或 `/api/v1/fine-tunes`。

### 认证与域名
*   **鉴权**：请求头需携带 `Authorization: Bearer <api-key>`。API Key 与地域绑定，不可跨地域使用。
*   **域名选择**：
    *   **华北2（北京）**：通用接口使用 `dashscope.aliyuncs.com`；DTU 部署必须使用业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。
    *   **新加坡**：通用接口使用 `dashscope-intl.aliyuncs.com`。
    *   **其他地域**：部分功能（如模型导入、视频/语音微调）可能仅在北京地域开放，具体需查阅对应文档。

### 典型工作流
1.  **准备数据**：通过上传文件 API 获取 `training_file_ids`，或使用 OSS 挂载数据集。
2.  **创建调优任务**：调用 `POST /api/v1/fine-tunes`，指定 `model`、`training_type` 和 `hyper_parameters`。
3.  **监控状态**：轮询 `GET /api/v1/fine-tunes/{job_id}`，直到状态变为 `SUCCEEDED`。
4.  **部署模型**：调用 `POST /api/v1/deployments`，传入微调产出的 `model_name`（即 `finetuned_output`）和部署方案 `plan`。
5.  **查询部署状态**：轮询 `GET /api/v1/deployments/{deployed_model}`，直到状态变为 `RUNNING`。

> **注意**：
> 1. **地域限制矛盾/过时信息提示**：[模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) 文档明确指出“当前模型导入 API 仅在北京 Region 开放”，而部分部署文档提到新加坡支持 DTU/MU。开发者需注意，若在新加坡使用非标准部署流程，可能需要通过控制台而非 API 完成模型导入。
> 2. **DTU 特殊要求**：DTU 部署不支持 `AssumedRoleUser` 角色身份，且续费与自动续费变更目前仅支持在控制台操作，API 无法直接处理。
> 3. **模型压缩前提**：模型压缩仅支持**全参调优**模型，LoRA 模型和已量化的模型不支持压缩。基础模型须为特定版本（如 `qwen3.5-flash` 或 `qwen3.6-plus`），详见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。

## 限制与注意事项

*   **部署耗时**：模型部署过程预计需要 **5～10分钟**，请合理设置轮询间隔。
*   **Checkpoint 管理**：对于长周期训练任务，建议定期列举和导出 Checkpoint。语音合成模型的 Checkpoint step 由 LM 和 FM epoch 组合而成，排序逻辑与其他模态不同。
*   **溢出策略**：在吞吐预留中，可修改溢出策略以决定当预留容量不足时是否允许请求溢出到共享池。
*   **权限配置**：使用 RAM 子账号时，必须显式授予模型调用、训练和部署权限，否则 API 调用将失败。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)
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
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)


