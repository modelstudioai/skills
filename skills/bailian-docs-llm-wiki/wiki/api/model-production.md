# model production

`model production` 指在百炼平台上将训练/调优后的模型转化为可稳定、可扩展、可管理的在线推理服务的完整流程，涵盖模型微调、导入、压缩、部署、路由与容量保障等关键环节。该流程面向开发者提供标准化 API 接口，支持文本、图像、视频、语音等多模态模型的生产化落地。

## 支持的模型与功能

百炼 `model production` 支持以下核心能力：

- **模型微调（Fine-tuning）**：支持文本生成、图像生成、视频生成、语音合成（CosyVoice）四类任务。各类型均需在**华北2（北京）地域**调用，且必须使用该地域的 API Key [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)。图像与视频微调仅支持 `efficient_sft`（LoRA），语音合成（CosyVoice）则需分别配置 LM 与 FM 子网络超参 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。
- **模型导入（Custom Model Import）**：支持将 OSS 中存储的全参或 LoRA 调优模型文件导入平台，导入成功后即可部署。该功能当前**仅在北京 Region 开放** [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)。
- **模型压缩（Quantization）**：通过量化技术降低自定义全参调优模型的显存占用与推理成本，当前仅支持 `qwen3.5-flash-2026-02-23` 和 `qwen3.6-plus-2026-04-02` 基础模型衍生的全参模型 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。
- **智能路由（Model Routing）**：基于策略（如 `EFFECT_FIRST` 或 `COST_FIRST`）动态分发请求至多个备选模型，实现效果与成本的平衡。路由版本、策略与候选模型列表需通过 `/api/v1/deployments/model-routing/versions` 接口查询 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。
- **吞吐预留（TPM Reservation）**：为关键模型预购独占 GPU 容量（DTU），保障低延迟与高并发。DTU 部署需使用业务空间专属域名（如 `ws-xxx.cn-beijing.maas.aliyuncs.com`）并开通资源额度 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

> **注意**：文档 14（文本生成-部署模型）称 DTU 支持“华北2（北京）”，而文档 21（模型部署 API 参考）明确指出“DTU（DTU 独占算力）部署使用同一组部署接口……DTU 部署的请求需使用部署所在业务空间、地域对应的 `maas.aliyuncs.com` 业务空间域名”，二者不矛盾；但文档 16（图像生成-部署模型）和文档 18（视频生成-部署模型）均声明“仅在华北2（北京）地域开放”，而文档 22（部署模型管理）同样限定为北京地域，这与文档 1（智能路由 API 参考）中“支持华北2（北京）与新加坡地域”的表述存在地域覆盖不一致。实际开发应以各具体接口文档的适用范围为准，跨地域调用前务必核对对应文档的 `适用地域` 说明。

## 关键参数

- **`plan`**：部署方案标识，决定计费与资源模式。常用值包括：
  - `mu`：模型单元（Model Unit），后付费；
  - `dtu`：独占吞吐（Dedicated Throughput Unit），**预付费**（`charge_type="pre_paid"`），不支持后付费创建 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)；
  - `lora`：LoRA 共享部署，按 [Token](../concepts/token.md) 用量计费；
  - `mr`：智能路由（Model Routing），**仅支持后付费**（`charge_type="post_paid"`） [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。
- **`model_name`**：待部署模型的唯一 ID（非基础模型名），来源包括：
  - 微调任务响应中的 `output.finetuned_output`；
  - 导入任务响应中的 `output.model_name`；
  - 压缩任务成功后的 `quantized_output`。
- **`capacity`**：部署实例数量。图像/视频微调推荐设为 `1`；语音合成（CosyVoice）则需根据 `deploy_spec`（如 `MU5` 或 `MU2`）满足整数倍约束 [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)。
- **`aigc_config`**：视频生成部署必需字段，用于控制提示词生成逻辑（`use_input_prompt=true/false`）及预设模板 [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)。

## 使用方式

1. **准备模型**：  
   - 微调：调用对应模态的 `POST /api/v1/fine-tunes` 创建任务，轮询 `GET /api/v1/fine-tunes/{job_id}` 确认状态为 `SUCCEEDED`，获取 `finetuned_output` [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)；  
   - 导入：调用 `POST /api/v1/custom-models/import` 提交 OSS 路径，轮询任务状态至 `SUCCESSED` [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)；  
   - 压缩：先查模板 `GET /api/v1/fine-tunes/compress/templates`，再提交 `POST /api/v1/fine-tunes/compress/jobs`，轮询至 `SUCCEEDED` 获取 `quantized_output` [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。

2. **部署服务**：  
   - 统一调用 `POST /api/v1/deployments`，按模态选择 `plan` 并填充 `model_name`、`capacity` 等必填参数；  
   - DTU 部署必须使用业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`）及对应 API Key；  
   - 智能路由需在请求体中指定 `plan="mr"` 并引用有效的 `route_model_version` [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

3. **验证与管理**：  
   - 轮询 `GET /api/v1/deployments/{deployed_model}`，当 `status` 变为 `RUNNING` 表示部署就绪 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)；  
   - 吞吐预留、扩缩容、限流修改等操作均通过 `/api/v1/deployments/{deployed_model}/...` 子路径完成 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

## 限制和注意事项

- **地域强绑定**：所有微调、导入、压缩、图像/视频/语音部署 API **仅支持华北2（北京）地域**；智能路由与部分文本部署支持新加坡；DTU 部署必须使用业务空间专属域名，不可用 `dashscope.aliyuncs.com`。
- **HTTP 成功 ≠ 操作成功**：吞吐预留等异步操作返回 HTTP 200 仅表示请求接收，需检查响应体中 `output.operation_status` 是否为 `SUCCESS`，否则须查询操作状态 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。
- **模型兼容性限制**：模型压缩仅支持特定基础模型的全参调优产出；LoRA 模型和已量化模型不可再压缩；CosyVoice 调优模型部署仅支持 `mu` 方式，不支持 `lora` 或 `dtu` [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)。
- **命名与长度约束**：`display_name` 最多 50 字符，`suffix` 最多 24 字符，完整部署标识不超过 100 字符；`output_model_suffix`（压缩任务）最多 8 字符且仅限小写字母与数字 [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)、[模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)。

## 来源文档

- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md)


