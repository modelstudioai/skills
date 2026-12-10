# model production

模型生产（Model Production）是百炼平台面向开发者的一组 OpenAPI，覆盖从模型调优（SFT/CPT/DPO）、Checkpoint 管理、模型导入与压缩，到模型部署、吞吐预留和智能路由的完整链路。所有接口沿用 DashScope 的鉴权与地域域名规则，通过 `Authorization: Bearer <api-key>` 调用，产出物为可直接推理的专属模型标识（`finetuned_output` / `deployed_model`）。本页汇总各模块的支持范围、关键参数与调用约束，便于快速集成。

## 能力总览

| 模块 | 接口前缀 | 说明 | 参考 |
| --- | --- | --- | --- |
| 调优任务 | `/api/v1/fine-tunes` | 创建/查询/取消/删除训练任务、查日志 | [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)、[调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) |
| Checkpoint | `/api/v1/fine-tunes/{job_id}/checkpoints` | 列举、导出、查询验证结果 | [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) |
| 模型导入 | `/api/v1/custom-models/import` | 将 OSS 中的调优权重导入平台 | [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) |
| 模型压缩 | `/api/v1/fine-tunes/compress/*` | 量化压缩全参调优模型 | [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) |
| 模型部署 | `/api/v1/deployments` | 部署为在线服务、扩缩容、限流、删除 | [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md)、[部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) |
| 吞吐预留 | `/api/v1/deployments` + `/capacity-instances` | 预留吞吐容量、叠加实例、续订、溢出策略 | [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) |
| 智能路由 | `/api/v1/deployments`（`plan=mr`） | 多模型路由策略与备选模型 | [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) |

## 支持的模型与地域

各地域必须使用**对应地域的 API Key**，不可跨地域复用。北京：`dashscope.aliyuncs.com`；新加坡：`dashscope-intl.aliyuncs.com`；业务空间专属域名：`{WorkspaceId}.{region}.maas.aliyuncs.com`。

| 能力 | 可用地域 | 模型/方式 |
| --- | --- | --- |
| 文本生成调优 | 北京、新加坡 | `sft` / `efficient_sft` / `cpt` / `dpo_full` / `dpo_lora`，详见 [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) |
| 图像生成调优 | `qwen-image-2.0`、`qwen-image-2.0-pro`：北京+新加坡；`qwen-image-2.1-turbo/pro`、`wan2.7-image(-pro)`：仅北京 | 见 [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) |
| 视频生成调优 | 仅北京 | `wan2.7-i2v`、`wan2.5-i2v-preview`、`wan2.2-i2v-flash`、`wan2.2-kf2v-flash`，仅 `efficient_sft` |
| 语音合成调优 | 仅北京 | `cosyvoice-v3-flash`，仅 `efficient_sft` |
| Checkpoint / 导入 / 压缩 | 仅北京 | 导入支持 `full` 与 `lora`；压缩仅支持全参自定义模型 |
| 部署（MU / DTU） | 仅北京 | `plan=mu` / `plan=dtu` |
| 部署（吞吐预留 / 按 Token 用量） | 北京、新加坡 | — |
| 智能路由 | 北京、新加坡 | `plan=mr`，仅后付费 |

> **注意**：[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 的"适用范围"只声明 MU/DTU 支持北京，但正文同时给出了新加坡 Endpoint；而 [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) 明确"吞吐预留与按 Token 用量部署支持北京与新加坡"。以部署方式（plan）而非接口本身判断地域可用性，新加坡域名仅适用于吞吐预留/按 Token 用量等方案。

## 关键参数

### 调优任务（`POST /api/v1/fine-tunes`）

- `model`（必选）：基础模型 ID，或已调优产出的模型 ID（支持二次调优）。
- `training_type`：文本生成可选 `cpt`/`sft`/`efficient_sft`/`dpo_full`/`dpo_lora`；视频与语音当前仅 `efficient_sft`。
- 数据集：`training_file_ids` 与 `training_datasets` **二选一**；`validation_file_ids` / `validation_datasets` 同理，均不传时系统从训练集自动划分。文件 ID 由上传文件 API 获取，也支持 OSS 挂载。
- `hyper_parameters`：文本生成常用 `n_epochs`、`batch_size`、`max_length`、`learning_rate`、`lr_scheduler_type`、`split`；不同模型的参数集合与默认值不同，以控制台同模型同方式的默认值为准。
- 视频生成：`wan2.7-i2v` 通过 `hyper_parameters.task_type` 在 `i2v`（首帧，默认）与 `kf2v`（首尾帧）间切换。
- CosyVoice：超参分 LM（`lm_*`，影响韵律）与 FM（`fm_*`，影响音色）两组，可独立调整；`lm_max_epoch` 推荐 60、`lm_step` 推荐 5、`lm_num` 推荐 3、`lm_batch_size` 推荐 1000。

> **注意**：强化学习（RL）与 OPD 蒸馏**不走 REST API**，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。`/api/v1/fine-tunes` 仅适用于 SFT/CPT/DPO。

### 模型部署（`POST /api/v1/deployments`）

- `model_name`（必选）：**微调/导出产出的模型 ID**，不是基础模型名。取调优响应的 `output.finetuned_output`，或导出/导入结果的 `model_name`。
- `plan`（必选）：`mu`（模型单元）、`dtu`（独占吞吐，预付费）、`lora`（图像/视频 LoRA 推荐）、`mr`（智能路由）等。
- `capacity`（必选）：资源单元/实例数，须为 `base_capacity` 的整数倍。语音合成 `deploy_spec=MU5` 时按 1 的倍数、`MU2` 时按 8 的倍数。
- `deploy_spec`：部署模板规格，取自查询可部署模型接口的 `template_id`。
- `billing_method` / `charge_type`：`POST_PAY`(`post_paid`) 后付费、`pre_paid` 预付费；DTU 仅 `pre_paid`，智能路由仅 `post_paid`。
- 视频部署额外必选 `aigc_config`：`use_input_prompt=false`（默认）时忽略调用侧 [prompt](../guides/prompt.md)，强制使用模板生成；为 `true` 时直接使用传入 [prompt](../guides/prompt.md)，模板参数失效。

### 模型压缩（`/api/v1/fine-tunes/compress`）

`model`（自定义全参调优模型 ID）、`template_id`（由 `GET /templates` 获取）、`output_model_suffix`（≤8 字符，仅小写字母和数字）。成功后用 `quantized_output` 创建部署。

### 吞吐预留

`deployed_model` 为预留专属模型 code（实例响应中的 `model_service_id` 指同一对象）；一个预留可含多个 `capacity-instances`，各实例可独立扩缩容、续订、自动续费、释放；`operation_id` 用于查询异步容量操作状态；溢出策略通过 `PUT /{deployed_model}/update-overflowstrategy` 修改。

## 使用方式

典型链路：**准备数据 → 创建调优任务 → 轮询任务 → （可选）导出 Checkpoint / 压缩 → 创建部署 → 轮询至 RUNNING → 调用推理**。外部权重则走 **导入任务 → SUCCESSED → 创建部署**。

```bash
# 1. 创建文本调优任务
curl -X POST "https://dashscope.aliyuncs.com/api/v1/fine-tunes" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model":"qwen3-14b","training_type":"sft","training_file_ids":["<file-id>"]}'

# 2. 查询任务，status=SUCCEEDED 后取 finetuned_output
curl "https://dashscope.aliyuncs.com/api/v1/fine-tunes/<job_id>" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 部署（以图像 LoRA 为例）
curl -X POST "https://dashscope.aliyuncs.com/api/v1/deployments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model_name":"<finetuned_output>","capacity":1,"plan":"lora"}'

# 4. 轮询部署，status=RUNNING 即可调用（约 5～10 分钟）
curl "https://dashscope.aliyuncs.com/api/v1/deployments/<deployed_model>" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

查询可部署模型与模板：`GET /api/v1/deployments/models?version=v1.0&model_source=base|custom`（`page_size` 默认 50、最大 100）；DTU 方案改用 `plan=dtu` 且无需 `version`。智能路由先查 `GET /api/v1/deployments/model-routing/versions` 获取 `route_model_version`、`supported_strategies`（如 `EFFECT_FIRST`/`COST_FIRST`）与备选模型。

## 限制和注意事项

- **域名与身份**：DTU 请求必须使用部署所在业务空间的 `maas.aliyuncs.com` 域名和该业务空间 API Key，不能用 `dashscope.aliyuncs.com`；DTU 不支持 `AssumedRoleUser` 角色身份，续费与自动续费变更目前只能在控制台操作。使用 DTU 前需在控制台开通功能并申请资源额度。子业务空间可通过 `X-DashScope-WorkSpace` 头指定。
- **权限**：RAM 子账号需显式授予模型调用、训练、部署权限；模型导入还需完成 OSS 授权且权重文件符合规范。
- **异步语义**：吞吐预留的实例写接口即使返回 HTTP 200 也不代表容量操作成功，必须通过 `GET .../operations/{id}` 轮询确认。
- **压缩范围**：仅支持自定义**全参**调优模型，基础模型须为 `qwen3.5-flash-2026-02-23` 或 `qwen3.6-plus-2026-04-02`；LoRA 模型与已量化模型不支持。当前压缩功能限时免费，产出模型的部署规格由量化模板决定。
- **Checkpoint**：列举/导出覆盖文本、视频、图像、语音；验证列表与验证结果查询仅支持视频与图像。CosyVoice 的 `step` 由 LM epoch 与 FM epoch 组合，排序按两者乘积降序。
- **状态字段拼写不统一**：调优/部署任务成功态为 `SUCCEEDED` / `RUNNING`，而模型导入任务成功态在文档中写作 `SUCCESSED`。

> **注意**：[模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) 使用 `SUCCESSED`，[调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) 使用 `SUCCEEDED`。编写状态机判断时请按接口分别取值，或做兼容匹配，不要复用同一常量。

> **注意**：[文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) 指出 DTU 是 MU 的继任方案、新购独占部署优先选 DTU；但 [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) 明确 CosyVoice 调优模型仅支持 `plan=mu`。"优先 DTU"仅适用于文本类独占部署，多模态模型请按各自文档选择 plan。

- **示例值不可硬编码**：文档中的模型名、容量最小值/步长/上限、`sku_code`、`template_code`、路由版本等均为占位示例，实际以目标地域的可部署模型列表与购买限制查询结果为准。

## 来源文档

- [吞吐预留 API 参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/throughput-reservation-api)
- [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md) · [官网](https://help.aliyun.com/zh/model-studio/fine-tuning-jobs-api)
- [模型生产](../../raw/model-api-reference/model-production.md) · [官网](https://help.aliyun.com/zh/model-studio/model-production)
- [文本生成-创建调优任务](../../raw/_short/create-fine-tuning-job-api-ec89a5612f9a9ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)
- [模型导入](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api/custom-models-api.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-models-api)
- [图像生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-image-generation-api)
- [图像生成-创建调优任务](../../raw/_short/image-generation-create-fine-tuning-job-api-ae5bdcbb493e7a3e.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-create-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-video-generation-api)
- [智能路由 API 参考](../../raw/model-api-reference/model-production/model-routing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing-api-reference)
- [语音合成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-speech-synthesis-api)
- [语音合成（CosyVoice）-创建调优任务](../../raw/_short/voice-synthesis-create-fine-tuning-job-api-0ff3893c65aef5a2.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)
- [Checkpoint 管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md) · [官网](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)
- [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployments-api)
- [文本生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-text-generation-api)
- [视频生成-创建调优任务](../../raw/_short/video-generation-create-fine-tuning-job-api-2357b2afaa3e843c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-create-fine-tuning-job-api)
- [图像生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-image-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-image-generation-api)
- [调优任务管理](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api)
- [视频生成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-video-generation-api)
- [文本生成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-text-generation-api/create-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/create-deployment-api)
- [图像生成-部署模型](../../raw/_short/image-generation-deploy-model-api-5319791597a105b6.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api)
- [语音合成](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-speech-synthesis-api)
- [语音合成-部署模型](../../raw/model-api-reference/model-production/deployments-api/model-deployment-speech-synthesis-api/tts-deploy-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api)
- [模型部署 API 参考](../../raw/model-api-reference/model-production/deployments-api/model-deployment-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
- [模型压缩](../../raw/model-api-reference/model-production/model-compression-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-compression-api)
- [视频生成-部署模型](../../raw/_short/video-generation-deploy-model-api-83485cc2bfb54b4c.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api)
- [部署模型管理](../../raw/model-api-reference/model-production/deployments-api/get-deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-deployment-api)
- [文本生成](../../raw/model-api-reference/model-production/fine-tuning-jobs-api/model-fine-tuning-text-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/model-fine-tuning-text-generation-api)


