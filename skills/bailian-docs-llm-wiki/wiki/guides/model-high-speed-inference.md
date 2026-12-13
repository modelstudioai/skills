# model high speed inference

百炼「模型推理」下的高速与容量保障能力集合，用于解决输出速度（TPS）、吞吐稳定性（TPM 限流）与资源隔离三类问题。核心路径有三条：**Prime 模式**（换 model ID 即得 1.5~2 倍 TPS，按量计费）、**吞吐预留·高速模式**（预购专属容量，不受公共限流影响）、**独占算力部署 DTU/MU**（独占 GPU，可部署微调模型）。本页汇总各方案的适用模型、关键参数、接入方式与限制。

## 方案选型

| 方案 | 加速/保障方式 | 资源隔离 | 微调模型 | 计费 |
| --- | --- | --- | --- | --- |
| Prime 模式 | TPS 提升至标准 API 的 1.5~2 倍 | 共享公池 | 不支持 | 按 token（视频按秒） |
| 吞吐预留·标准模式 | 锁定容量，速度同标准 API | 逻辑隔离 | 不支持 | kTPM × 时长 |
| 吞吐预留·高速模式 | 锁定容量 + TPS 提升 1.5~2 倍 | 逻辑隔离 | 不支持 | kTPM × 时长 |
| DTU / MU（独占算力） | 独占 GPU，性能可自定义 | 物理隔离 | 全参 + LoRA | TPM 额度 × 时长 / 单元数 × 时长 |
| Token 按量部署 | 平台预置吞吐，不可调 | 共享 | 仅 LoRA | Token 用量，不用不计费 |
| 批量推理 | 异步，非实时 | 共享 | — | 实时推理的 50% |

选型细节见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) 与 [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)。

## Prime 模式

无需额外参数，把 `model` 换成 Prime 模型 ID 即可开启，能力与限制与原版模型一致。

- **接入域名**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`，`workspace_id` 在业务空间管理页查看。
- **文本模型**（北京、新加坡）：`glm-5.3-prime`、`glm-5.2-fast-preview`、`kimi-k3.1-pro-prime`。
- **视频模型**：`wan3.0-video-prime`（全地域）、`happywan-prime`（中国香港、东京等）。

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-5.2-fast-preview",
    "messages": [{"role": "user", "content": "你是谁"}],
    "stream": false
}'
```

北京地域价格（元/百万 token，输入/输出/缓存命中）：`glm-5.3-prime` 与 `glm-5.2-fast-preview` 均为 16 / 56 / 4；`kimi-k3.1-pro-prime` 为 26 / 136 / 1.3。视频按输出分辨率计秒：480P 0.45、720P 0.9、1080P 1.8 元/秒。完整地域价格见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

> **注意**：Prime 文档正文称「计费逻辑与标准 API 一致，按输入与输出 token 计费」，但同页价格表中 Prime 文本模型单价明显高于标准版（如 glm-5.3 标准 8/28 元 vs Prime 16/56 元），且视频模型按视频秒数而非 token 计费。以价格表为准，不要按标准 API 单价估算 Prime 成本。

> **注意**：GLM-5.2 的 Prime 模型 ID 仍为 `glm-5.2-fast-preview`，不是 `glm-5.2-prime`；命名不统一，硬编码模型名时需核对。

## 吞吐预留

为指定模型购买专属推理容量，系统生成**专属模型 code**，调用时替换 `model` 参数即消耗预留容量。一个预留对应一个 code，追加容量（含叠加容量包）共用同一 code；**创建后不支持更换基础模型**。

### 关键参数

| 参数 | 取值 |
| --- | --- |
| 推理模式 | 标准模式 / 高速模式（高速 TPS 提升 1.5~2 倍） |
| 付费周期 | 按天预付费（两种模式）；按 8 小时时段预付费（仅标准）；按小时后付费（仅高速） |
| 输入容量 | 单位 kTPM（1 kTPM = 1,000 tokens/分钟），起步 200，步长 10 |
| 输出容量 | 起步 20 kTPM，步长 1 kTPM |
| 购买时长 | 1~30、60、90、120、365 天（仅按天） |
| 自动续费 | 默认开启，到期前 1 天 8:20–20:00 扣款，最多 4 次 |
| 溢出策略 | 自动溢出（默认，转按量计费）/ 仅使用预留容量（超出返回 429） |

按天费用 = `输入单价 × 输入 kTPM + 输出单价 × 输出 kTPM`。高速模式单价约为标准模式的 2.85~4.3 倍（如 Qwen3.8-Max 北京：标准 12.1/36.29，高速 34.56/103.68）。支持高速模式的模型包括 Qwen3.8-Max/Flash、Qwen3.7 系列、Qwen3.6 系列、GLM-5.2、DeepSeek-v4-Flash/Pro 等；Qwen4-Max、GLM-5.4/5.3、Kimi-K2.6 仅支持标准模式。详见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。

> **注意**：概述页的支持矩阵与价格表不一致——高速模式价格表列出了 `Qwen3-VL-Plus-2025-09-23`、`DeepSeek-v3.2`、`Qwen-Flash-2025-07-28`、`Qwen-Plus-2025-12-01` 等未出现在支持矩阵中的模型。以控制台实际可选项为准。

### 容量折算（购买量 ≠ 原始 token）

输入/输出分别折算、分别扣减：

- **缓存折算系数**：仅作用于命中前缀缓存的输入 token（如 glm-5.2 为 0.25，deepseek-v4.1-flash 为 0.02）。
- **长输入阶梯系数**：仅作用于超出阶梯边界的部分。多数模型无阶梯（1.0）；`qwen3.7-flash-2026-07-15` 输入输出同规则：(0,32K] 1x、(32K,256K] 3x、(256K,1M] 6x；`glm-5.1` 超 32K 部分输入 1.33x、输出 1.17x。

示例：Qwen3.7-Flash 单次 50K 输入无缓存 = `32×1 + 18×3` = **86 kTPM**；前 30K 命中缓存则降至 62 kTPM。规则与算例见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。

> **注意**：控制台 TPM 容量计算器按**原始 token** 估算，未包含长输入阶梯放大。输入普遍超过 32K 时须在建议值上自行上浮。

### 接入与验证

三种协议均只需替换 `model` 为专属 code：

| 协议 | Endpoint | 鉴权 | 是否消耗预留容量 |
| --- | --- | --- | --- |
| OpenAI Chat 兼容 | `dashscope.aliyuncs.com/compatible-mode/v1` 或 `{workspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1` | `Authorization: Bearer` | 是 |
| Anthropic 兼容 | `{workspaceId}.{region}.maas.aliyuncs.com/apps/anthropic/v1/messages` | `x-api-key` + `anthropic-version` | 是 |
| OpenAI Responses | `.../compatible-mode/v1/responses` | `Authorization: Bearer` | **否，按量计费** |

响应字段：`service_tier` = `ptu_default`（标准模式）或 `ptu_fast`（高速模式）表示命中预留容量；`provisioned_tokens` 为本次折算消耗。控制台「概览」可切换*以折算容量观测*，利用率 >100% 表示超出购买容量并按溢出策略处理，不代表服务不可用。流程详见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)。

> **注意**：Responses 协议调用专属 code **不消耗预留容量**，需要容量保障时必须改用 Chat 兼容或 Anthropic 兼容协议。

> **注意**：预置吞吐单元（PTU）的创建与管理已迁移至「吞吐预留」页面，旧的专属部署入口不再作为 PTU 主路径。

## 独占算力部署（DTU / MU）

- **DTU**：按输入/输出 TPM 售卖，预付费按月，购买量必须为模型基准 TPM 的整数倍，输入输出各至少 1 倍（生产建议 2 倍以上）。面向新发布模型，新购优先选 DTU。
- **MU**：`费用 = 时长 × 单元数 × 单价`，支持自定义性能指标、PD 分离、推理模式（Instruct/Thinking）、最长上下文与 RPM/TPM 限流。用于已有模型。
- 两者均独占 GPU、物理隔离、支持基础模型与自定义模型，不主动设 RPM/TPM 上限。

API 部署示例（`POST /api/v1/deployments`）：

```bash
curl "https://dashscope.aliyuncs.com/api/v1/deployments" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"name":"my_qwen_plus","model_name":"qwen-plus-2025-12-01","plan":"mu",
           "deploy_spec":"MU1","capacity":4,"max_context_length":10000,
           "rpm_limit":500,"tpm_limit":1000}'
```

`plan` 取 `mu`（模型单元）或 `lora`（Token 按量）。Token 按量部署仅支持 LoRA 微调模型，`capacity` 无效但必填，扩缩容需控制台提交人工审核；一个月不使用自动释放。参数与流程见 [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)、[Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)。

> **注意**：MU 计费口径在文档间不一致——DTU 页称「MU 与 DTU 均为预付费模式」，同页又给出 MU 后付费小时单价与「先买到先得、购买不成功全额退款」的说明。下单前以控制台展示的计费模式为准。

> **注意**：计费方式在服务创建后不可更改，切换需先下线/删除再重新部署；MU/DTU 首月提前退订，日单价按 **1.2 倍**结算。部署成功即开始计费，与是否调用无关。

## 相关能力

- **智能路由**：`model-code` 形如 `auto-model-xxxxxxxx`，按请求内容在 ≥2 个备选模型间动态选模，策略为效果优先 / 成本优先。仅北京与新加坡、仅文本输入，**只支持 `maas.aliyuncs.com` 域名**，不支持 DashScope 原生协议与 `dashscope.aliyuncs.com`。按量计费，按实际路由模型限流。见 [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)。
- **机密推理**：基于 TEE，端到端加密 + 远程证明，仅北京地域，需商务开通并签署《特别规则》。模型 code 形如 `cmaas-qwen3.8-flash`、`cmaas-glm-5.3`、`cmaas-deepseek-v4-pro-0813`；每个模型需独立创建部署，按 Token 目录价计费，默认 TPM 500000 / RPM 300（密钥协商请求也计入 RPM）。**与专属部署互斥，不能叠加**。见 [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)。
- **批量推理**：非实时场景，成本为实时推理 50%，JSONL 单文件 ≤50,000 请求且 ≤500 MB，单行 ≤6 MB，`custom_id` ≤256 字符且文件内唯一，同文件模型与思考模式须一致。见 [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)。
- **模型导入**：从 OSS 导入 LoRA 模型（全参微调模型不可导入），需完成服务关联角色授权并给 Bucket 打 `bailian-datahub-access=read` 标签，不支持 Bucket 根目录文件。见 [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)。

## 限制与注意事项汇总

1. **加速不等于扩容**：Prime 只提升 TPS，不改变限流额度；需要吞吐保障必须走吞吐预留或独占部署。
2. **地域差异大**：Prime 文本模型仅北京与新加坡；机密推理仅北京；MU 计费部署仅北京；智能路由仅北京与新加坡。
3. **容量按折算扣减**：长输入放大、缓存折扣共同作用，监控须看「以折算容量观测」曲线与超额降级统计。
4. **预留创建即全额扣费**，与调用量无关，不按实际用量退减；8 小时时段仅当日 22:00–次日 00:00 可下单且不支持自动续费。
5. **模型清单动态变化**：Prime、吞吐预留、模型导入的可选清单均以控制台实际展示为准，不要硬编码依赖文档表格。
6. `cmaas-glm-5.2` 标注为**即将下线**，新接入请选 `cmaas-glm-5.3`。

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)


