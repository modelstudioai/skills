# model production

百炼平台的模型生产（Model Production）能力覆盖从微调训练、Checkpoint 管理、模型导入与压缩，到专属部署、吞吐预留和智能路由的完整链路。开发者可通过统一的 DashScope OpenAPI（`/api/v1/fine-tunes` 与 `/api/v1/deployments` 系列接口）以编程方式完成"训练 → 产出模型 → 部署 → 调用"的全流程。本文汇总各能力的支持范围、关键参数与使用限制。

## 能力总览

| 能力 | 基础路径 | 说明 |
| --- | --- | --- |
| 模型调优（文本/图像/视频/语音） | `POST /api/v1/fine-tunes` | 创建微调任务，产出专属模型 |
| 调优任务管理 | `GET /api/v1/fine-tunes/{job_id}` | 查询、取消、删除任务及日志 |
| Checkpoint 管理 | `GET /api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出 Checkpoint，查询验证结果 |
| 模型导入 | `POST /api/v1/custom-models/import` | 将 OSS 中的调优模型文件导入平台 |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型 |
| 模型部署与管理 | `/api/v1/deployments` | 部署为在线服务，扩缩容、限流、删除 |
| 吞吐预留 | `/api/v1/deployments` + capacity-instances | 预留容量购买、续订、溢出策略 |
| 智能路由 | `/api/v1/deployments`（`plan="mr"`） | 多模型路由服务 |

## 模型调优

四类模态共用 `POST https://dashscope.aliyuncs.com/api/v1/fine-tunes` 接口，数据集支持 API 上传（`training_file_ids`）或 OSS 挂载（`training_datasets`），二者二选一；验证集不提供时系统自动从训练集划分。详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md)。

### 支持的模型与训练类型

| 模态 | 基准模型（示例） | training_type |
| --- | --- | --- |
| 文本生成 | 千问系列基础模型 ID，或其他调优任务产出的模型 ID（可再次调优） | `cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora` |
| 图像生成 | `wan2.7-image-pro`、`wan2.7-image`、`qwen-image-2.0`/`2.0-pro`/`2.1-turbo`/`2.1-pro` | 仅 `efficient_sft`（LoRA） |
| 视频生成 | `wan2.7-i2v`（首帧/首尾帧，超参 `task_type` 切换）、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash` | 仅 `efficient_sft`（LoRA） |
| 语音合成 | `cosyvoice-v3-flash` | 仅 `efficient_sft` |

> **注意**：强化学习（RL）与 OPD 蒸馏训练**不走 REST API**，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。文本生成的 `POST /fine-tunes` 接口仅适用于 SFT/CPT/DPO。

### 关键超参数

- **文本生成**：`n_epochs`、`batch_size`、`max_length` 影响计费且**必须填写**。数据量 < 10,000 推荐 epoch 3~5，> 10,000 推荐 1~2。其余超参默认值随模型和调优方式变化，以控制台为准。
- **图像生成**：万相模型用 `max_steps` 控制训练量，千问图像模型用 `n_epochs`；效果不佳时可调整 `learning_rate`。
- **视频生成**：`batch_size` 必选；`wan2.7-i2v` 通过 `task_type=i2v/kf2v` 区分首帧与首尾帧微调。
- **语音合成（CosyVoice）**：LM 与 FM 两个子网络解耦，超参分别以 `lm_*`、`fm_*` 前缀区分且全部必选。推荐值：`lm_max_epoch=60`、`lm_step=5`、`lm_num=3`、`lm_batch_size=1000`、`fm_max_epoch=100`。参见 [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md)。

### 任务与 Checkpoint 管理

- 轮询 `GET /fine-tunes/{job_id}`，关注 `output.status`（`SUCCEEDED` 表示完成）、`output.finetuned_output`（产出模型 ID，用于部署）和 `output.usage`（消耗 Token 数）。
- Checkpoint 列举/导出支持全部四类模态；验证列表与验证结果查询仅支持视频、图像生成。CosyVoice 的 step 编号由 LM epoch × FM epoch 组合（如 `checkpoint-00040004`），排序按乘积降序。

## 模型导入与压缩

**模型导入**：将 OSS 中存储的调优模型文件导入平台，支持 `full`（全参）与 `lora` 两种权重类型。流程为：创建导入任务 → 轮询状态至 `SUCCESSED` → 创建部署。前提为已创建 OSS Bucket 并完成百炼的 OSS 授权。接口使用业务空间域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/custom-models/import`。

**模型压缩**：当前仅支持量化（quantization），且仅适用于**自定义全参调优模型**，基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；LoRA 模型和已量化模型不支持。典型流程见 [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md)：

```
GET  /fine-tunes/compress/templates      # 获取 template_id 与可量化 model
POST /fine-tunes/compress/jobs           # 创建任务（output_model_suffix ≤8 字符，小写字母+数字）
GET  /fine-tunes/compress/jobs/{job_id}  # 轮询至 SUCCEEDED/FAILED/CANCELED
# SUCCEEDED 后用 quantized_output 创建部署
```

压缩功能当前限时免费；产出模型的部署规格由量化模板决定。

## 模型部署

统一入口 `POST /api/v1/deployments`，通过 `plan` 字段区分部署方案：

| plan | 计费方式 | 适用场景 |
| --- | --- | --- |
| `dtu` | 预付费（按月，按输入/输出 TPM 购买） | 独占 GPU 资源，MU 的继任方案，新购优先选择 |
| `mu` | 后付费（`billing_method=POST_PAY`） | 模型单元部署；CosyVoice 调优模型仅支持此方式 |
| `cu` | — | 算力单元 |
| `lora` | 按 Token 用量 | LoRA 共享部署，图像/视频/文本 LoRA 微调推荐 |
| `mr` | 仅后付费 | 智能路由服务 |

关键参数（因 plan 而异）：

- `model_name`：待部署模型 ID，取微调响应的 `output.finetuned_output` 或导出模型的 `output[].model_name`，**不是基础模型名**。
- `capacity`：实例/资源单元数量，须为 `base_capacity` 的整数倍。CosyVoice 的 `deploy_spec=MU5` 要求 capacity 为 1 的倍数，`MU2` 要求为 8 的倍数。
- DTU 使用 `display_name`（≤50 字符），其他部署方式使用 `name`；`suffix` ≤24 字符，完整部署标识 ≤100 字符。
- 视频生成部署额外必选 `aigc_config`：`use_input_prompt=false`（默认）时忽略调用传入的 prompt，强制使用配置的模板自动生成；`true` 时直接使用传入 prompt。

部署前建议先调用 `GET /api/v1/deployments/models?version=v1.0&model_source=base|custom` 查询可部署模型与模板；DTU 方案传 `plan=dtu` 查询（无需 `version`）。部署约需 **5~10 分钟**，轮询 `GET /deployments/{deployed_model}` 至 `status=RUNNING` 即可调用。管理接口（查询、扩缩容、修改限流、删除）适用于所有模态，详见 [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) 与 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)。

> **注意**：DTU 部署的请求必须使用业务空间专属域名（如 `ws-vxxx.cn-beijing.maas.aliyuncs.com`）和该业务空间的 API Key，而非 `dashscope.aliyuncs.com`；仅支持 `charge_type="pre_paid"`，续费与自动续费变更目前只能在控制台操作，且不支持 `AssumedRoleUser` 角色身份。使用前需在控制台开通 DTU 并申请资源额度。

> **注意**：地域支持在不同文档间存在差异——[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 同时给出北京与新加坡（`dashscope-intl.aliyuncs.com`）端点，而部署模型管理、图像/视频/语音部署文档均声明"仅华北2（北京）"。跨地域部署前请以目标地域实际开放情况为准，未开放的地域需通过控制台操作。

## 吞吐预留与智能路由

**吞吐预留**：每个预留通过专属模型 code（`deployed_model`）标识，可包含多个容量实例，各实例可独立叠加购买、扩缩容、续订、设置自动续费、退订，并支持修改溢出策略（`PUT .../update-overflowstrategy`）。异步容量操作通过 `GET .../operations/{id}` 查询结果。完整接口见 [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)。

> **注意**：HTTP 200 不等于容量操作成功。实例写接口即使返回 HTTP 200，`output.operation_status` 仍可能为 `FAILED`，必须检查操作状态确认成功后再使用更新的容量。另外，不要根据 `instance_id` 字符串格式推断付费方式，一律使用接口返回值。

**智能路由**：复用部署接口，以 `plan="mr"` 区分，仅支持后付费，开放华北2（北京）与新加坡。创建前先调用 `GET /api/v1/deployments/model-routing/versions` 查询可选路由版本及其支持的策略（`EFFECT_FIRST` 效果优先 / `COST_FIRST` 成本优先）与备选模型。支持创建、列举（`?plan=mr`）、查询详情、编辑路由配置（`PUT .../update`）与删除，详见 [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)。

## 通用限制与注意事项

1. **地域与鉴权**：调优、Checkpoint、导入、压缩相关 API 目前仅在华北2（北京）开放，必须使用该地域的 API Key；API Key 与地域绑定，不可跨地域使用。请求头统一为 `Authorization: Bearer <api-key>` 与 `Content-Type: application/json`。
2. **域名规则**：北京 `dashscope.aliyuncs.com`，新加坡 `dashscope-intl.aliyuncs.com`；业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com` 各地域可用（DTU、模型导入必须使用）。指定子业务空间时携带 `X-DashScope-WorkSpace` 请求头。
3. **RAM 子账号**：需授予模型调用、训练和部署权限后方可使用上述接口。
4. **部署前置校验**：图像/视频/语音部署前必须确认调优任务 `status=SUCCEEDED`。
5. **异步语义**：训练、导入、压缩、容量操作均为异步任务，务必轮询终态（`SUCCEEDED`/`FAILED`/`CANCELED` 等）后再进行下一步；失败时读取 `error_code`/`message` 定位原因。

## 来源文档

- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md)
- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md)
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
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md)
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


