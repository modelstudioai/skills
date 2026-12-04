# model high speed inference

百炼「模型高速推理」目录汇总了在标准按量 API 之外提升吞吐、保障容量或降低成本的各种方案：Prime 模式（按量高速）、吞吐预留（标准/高速模式的专属容量）、独占算力部署（DTU/MU）、Token 按量部署，以及批量推理、智能路由与机密推理。这些方案的共同接入方式是**替换请求中的 `model` 参数**（Prime 模型 ID、专属模型 code、部署模型 Code 或路由 model-code），业务代码基本无需改造。本文按「选型 → 参数 → 调用 → 限制」组织，便于开发者快速落地。

## 方案选型总览

| 方案 | 加速/保障方式 | 计费 | 微调模型 | 资源隔离 |
| --- | --- | --- | --- | --- |
| Prime 模式 | TPS 为标准 API 的 1.5~2 倍 | 按 token（与标准 API 同逻辑） | 不支持 | 共享 |
| 吞吐预留·高速模式 | TPS 相比标准模式提升 1.5~2 倍 + 锁定容量 | kTPM 额度 × 时长 | 不支持 | 逻辑隔离 |
| 吞吐预留·标准模式 | 仅锁定容量，速度同标准 API | kTPM 额度 × 时长 | 不支持 | 逻辑隔离 |
| 独占算力 DTU / MU | 独占 GPU，性能可自定义 | TPM × 时长 / 单元数 × 时长 | 全参 + LoRA | 物理隔离 |
| Token 按量部署 | 平台预置吞吐，不可调 | Token 用量，不使用不计费 | 仅 LoRA | 共享 |
| 批量推理 | 异步批处理，非实时 | 实时推理的 50% | — | 共享 |
| 智能路由 | 按内容自动选模（效果/成本优先） | 按量 | — | 共享 |
| 机密推理 | TEE 硬件机密计算 | Token 目录价 | — | 独立资源池 |

方案对比与定位见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) 与 [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)。

## Prime 模式：按量计费的高速输出

无需购买容量，直接把 `model` 指定为 Prime 模型 ID 即可开启，无额外参数。能力与使用限制与原版模型一致。

**支持模型与价格（华北2·北京，元/百万 token）**

| 模型 ID | 输入 | 输出 | 缓存命中 |
| --- | --- | --- | --- |
| `glm-5.3-prime` | 16 | 56 | 4 |
| `glm-5.2-fast-preview` | 16 | 56 | 4 |
| `kimi-k3.1-pro-prime` | 26 | 136 | 1.3 |

视频模型 `wan3.0-video-prime` 按**秒**计费（480P 0.45 / 720P 0.9 / 1080P 1.8 元/秒），计费时长 = 输入视频时长 + 输出视频时长。新加坡地域单价不同，详见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

**调用方式**：使用业务空间专属域名 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`。

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"glm-5.2-fast-preview","messages":[{"role":"user","content":"你是谁"}],"stream":false}'
```

流式场景下，思考内容与回答分别通过 `delta.reasoning_content` 与 `delta.content` 推送；`usage.completion_tokens_details.reasoning_tokens` 给出思考 token 数。

> **注意**：GLM-5.2 的 Prime 模型 ID 是 `glm-5.2-fast-preview`，**不是** `glm-5.2-prime`，命名与其他 Prime 模型不一致，硬编码模型名时需特别处理。

## 吞吐预留：锁定专属容量

购买后系统生成**专属模型 code**，把 `model` 替换为该 code 即消耗预留容量，不受公共限流影响。一个预留对应一个 code，追加容量（含叠加容量包）共用同一 code；**创建后不支持更换基础模型**。完整概念见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。

### 关键参数

| 参数 | 取值与约束 |
| --- | --- |
| 推理模式 | 标准模式 / 高速模式（高速 TPS 提升 1.5~2 倍，价格更高） |
| 输入容量 | 起步 **200 kTPM**，步长 **10 kTPM**（1 kTPM = 1,000 tokens/分钟） |
| 输出容量 | 起步 **20 kTPM**，步长 **1 kTPM** |
| 付费周期 | 按天（两种模式）；按 8 小时时段（**仅标准模式**，且仅当日 22:00–次日 00:00 可下单）；按小时后付费（**仅高速模式**，精确到分钟） |
| 购买时长 | 1~30、60、90、120、365 天（仅预付费按天） |
| 到期自动续费 | 默认开启；到期前 1 天 8:20–20:00 扣款，最多尝试 4 次 |
| 溢出策略 | **自动溢出**（默认，超出转按量计费）/ **仅使用预留容量**（超出返回 429） |

按天费用 = `输入单价 × 输入 kTPM + 输出单价 × 输出 kTPM`。例如 Qwen3.8-Max（北京·标准模式）200 输入 + 100 输出 kTPM = `12.10 × 200 + 36.29 × 100 = 6049 元/天`；同模型高速模式单价为 34.56 / 103.68 元（kTPM·天）。

> **注意**：**创建成功即全额扣费**，与是否发起调用无关，未调用也不按实际用量退减。

### 接入与命中校验

支持三种协议（详见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)）：

- **OpenAI Chat 兼容**：`https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions` 或业务空间专属域名 `/compatible-mode/v1`。
- **Anthropic 兼容**：专属域名 `/apps/anthropic/v1/messages`，鉴权用 `x-api-key`，需带 `anthropic-version`。
- **OpenAI Responses**：`/compatible-mode/v1/responses`。

响应字段用于确认容量命中：

| 字段 | 含义 |
| --- | --- |
| `service_tier` | `ptu_default` = 命中标准模式容量；`ptu_fast` = 命中高速模式容量；`null`/缺失 = 未命中，按量计费 |
| `provisioned_tokens` | 本次消耗的预留容量，**已折算**（含长输入阶梯与缓存折扣） |
| `cached_tokens` | 命中前缀缓存的输入 token 数（Chat 协议路径 `usage.prompt_tokens_details.cached_tokens`） |

> **注意**：专属模型 code 经 **Responses 协议**调用当前**不消耗预留容量、按量计费**。需要容量保障时必须走 OpenAI Chat 兼容或 Anthropic 兼容协议。

### 容量折算：长输入与前缀缓存

购买的 kTPM 按**折算后**消耗扣减，不等于原始 token 数（见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)）：

- **缓存折算系数**：仅作用于命中缓存的输入 token，乘系数折扣。
- **长输入阶梯系数**：仅作用于超出阶梯边界的部分，边界内保持 1x；个别模型输出也放大。
- 输入、输出分别折算并扣减各自容量。

典型系数：`qwen3.8-max` 缓存 0.125、无阶梯；`glm-5.2`/`glm-5.3` 缓存 0.25、无阶梯；`qwen3.7-flash-2026-07-15` 缓存 0.2，输入输出同阶梯 (0,32K] 1x /(32K,256K] 3x /(256K,1M] 6x；`glm-5.1` 输入 >32K 部分 1.33x、输出 1.17x、缓存 0.2。

算例（Qwen3.7-Flash，50K 输入）：无缓存 = `32×1 + 18×3 = 86 kTPM`；前 30K 命中缓存 = `30×1×0.2 + 2×1 + 18×3 = 62 kTPM`。GLM-5.2 同样 50K 输入、30K 命中 = `30×0.25 + 20 = 27.5 kTPM`。

> **注意**：控制台 **TPM 容量计算器按原始 token 估算，未包含长输入阶梯放大**。输入普遍超过 32K 时，需在建议值基础上自行上浮，否则会出现「利用率 >100%」与超额降级。

### 支持情况差异

高速模式并非全模型可用：北京地域 Qwen4-Max、GLM-5.3、DeepSeek-v4.1-Flash、DeepSeek-v4-Pro-0813、Kimi-K2.6 仅支持标准模式；新加坡地域 Qwen3.6-Flash 也不支持高速模式。

> **注意**：GLM-5.3 在吞吐预留中标注为「高速模式不支持」，但 Prime 模式提供 `glm-5.3-prime`、DTU 价格表也列出 `glm-5.3` 的 Fast 规格。三处口径不一致，实际以控制台可选项为准。

> **注意**：折算系数表包含 `qwen3.8-flash`、`glm-5.1` 等未出现在吞吐预留支持模型表中的模型，两表覆盖范围不同步，未列出的模型一律以控制台展示为准。

## 独占算力部署（DTU / MU）与 Token 按量部署

- **DTU（独占吞吐）**：按输入/输出 TPM 售卖，全托管、底层独占 GPU 由平台运维。各模型有固定基准 TPM，**购买须为基准 TPM 的整数倍**，输入输出各至少 1 倍，生产建议 2 倍以上；预付费按月。例如 `qwen3.8-27b` Fast 规格基准 1,172,000 输入 / 146,000 输出 TPM，起售 278,460 元/月。
- **MU（模型单元）**：`费用 = 时长 × 单元数 × 单价`（后付费取小时单价，预付费按月）。支持自定义性能指标、PD 分离、推理模式（Instruct/Thinking）、最长上下文与 RPM/TPM 限流。
- 两者均不主动设 RPM/TPM 上限（MU 可选配置限流），流量受实际承载力限制；支持基础模型与自定义模型。
- **Token 按量部署**：仅支持 LoRA 微调模型，API `plan=lora`，`capacity` 无效但必填；吞吐与生成速度平台预置不可调，扩缩容需控制台提交表单人工审核；一个月不使用自动释放。详见 [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)。

API 创建示例（[API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)）：

```bash
curl "https://dashscope.aliyuncs.com/api/v1/deployments" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"name":"my_qwen_plus","model_name":"qwen-plus-2025-12-01","plan":"mu",
           "deploy_spec":"MU1","capacity":4,"max_context_length":10000,
           "rpm_limit":500,"tpm_limit":1000}'
```

返回中的 `deployed_model` 是服务唯一 ID，后续查询/删除接口 path

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)


