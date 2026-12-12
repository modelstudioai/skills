# model high speed inference

百炼「模型推理」下的高速与容量保障类能力集合，用于解决输出速度（TPS）、吞吐稳定性（TPM）与资源隔离三类问题。核心方案包括 **Prime 模式**（按 token 计费的高速输出）、**吞吐预留**（锁定专属 TPM 容量，可选标准/高速模式）与**独占算力部署 DTU/MU**（独占 GPU、支持微调模型）。本文汇总各方案的适用场景、关键参数、接入方式与限制。

## 方案选型总览

| 方案 | 加速/保障方式 | 资源隔离 | 计费 | 微调模型 |
| --- | --- | --- | --- | --- |
| Prime 模式 | TPS 为标准 API 的 1.5~2 倍 | 共享 | 按 token（与标准 API 同逻辑） | 不支持 |
| 吞吐预留·高速模式 | TPS 提升 1.5~2 倍 + 专属 TPM 容量 | 逻辑隔离 | TPM 额度 × 时长 | 不支持 |
| 吞吐预留·标准模式 | 速度与标准 API 相同，仅保障容量 | 逻辑隔离 | TPM 额度 × 时长 | 不支持 |
| 独占吞吐 DTU / 模型单元 MU | 独占 GPU，性能可自定义 | 物理隔离 | TPM×时长 / 单元数×时长 | 全参 + LoRA |
| Token 按量部署 | 平台预置吞吐，不可调 | 共享 | Token 用量，不用不计费 | 仅 LoRA |
| 批量推理 | 异步批处理，非实时 | 共享 | 实时推理的 50% | — |

选型细节见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) 的方案对比表。

## Prime 模式

面向 AI 编程助手、Agent 多步推理、实时对话等对输出速度敏感的场景，**无需额外参数**，把 `model` 指定为 Prime 模型 ID 即可开启。能力与使用限制与原版模型一致。

### 支持的模型（文本生成）

| 模型 ID | 北京 输入/输出（元/百万 Token） | 缓存命中 |
| --- | --- | --- |
| `glm-5.3-prime` | 16 / 56 | 4 |
| `glm-5.2-fast-preview` | 16 / 56 | 4 |
| `kimi-k3.1-pro-prime` | 26 / 136 | 1.3 |

新加坡地域同名模型单价更高（如 `glm-5.3-prime` 为 20.42 / 64.17）。视频生成 Prime 模型（`wan3.0-video-prime`、`happywan-prime`）按视频秒数计费，单价随输出分辨率（480P/720P/1080P）变化。中国香港、日本（东京）、德国（法兰克福）等地域**暂无文本生成 Prime 模型**。

> **注意**：GLM-5.2 的 Prime 模型 ID 为 `glm-5.2-fast-preview`，不遵循 `-prime` 后缀命名规则，接入时不要按 `glm-5.2-prime` 拼写。详见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

### 调用方式

Prime 模式使用**业务空间专属域名**，`{workspace_id}` 在控制台业务空间管理页查看：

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

## 吞吐预留

为指定模型购买专属推理容量，系统生成**专属模型 code**；调用时把 `model` 替换为该 code，请求即消耗预留容量，不受公共资源限流影响。一个预留对应一个 code，追加容量（含叠加容量包）共用同一 code；**创建后不支持更换基础模型**。

### 推理模式与付费周期

- **标准模式**：速度同标准 API，价格更低；可选预付费/按天、预付费/按 8 小时时段。
- **高速模式**：TPS 提升 1.5~2 倍，价格更高；可选预付费/按天、后付费/按小时。

| 付费周期 | 适用模式 | 说明 |
| --- | --- | --- |
| 预付费/按天 | 标准、高速 | 按自然日一次性支付，当日购买按 1 天计 |
| 预付费/按 8 小时时段 | 仅标准 | 仅当日 22:00–次日 00:00 可下单，起点为下单时刻所在整点（23:40 下单 → 23:00 生效至次日 07:00） |
| 后付费/按小时 | 仅高速 | 按实际使用时长计费，精确到分钟；删除实例或容量归零即停止计费 |

北京地域支持高速模式的模型包括 Qwen3.8-Flash/Max、Qwen3.7 系列、Qwen3.6 系列、Qwen3.5-Plus、GLM-5.2、DeepSeek-v4-Flash/-Pro 等；Qwen4-Max、GLM-5.4/5.3、Kimi-K2.6 等仅支持标准模式。完整清单见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。

> **注意**：概述页的「支持模型表」与「高速模式价格表」不完全一致——价格表中出现的 `Qwen3-VL-Plus-2025-09-23`、`DeepSeek-v3.2`、`Qwen-Flash-2025-07-28`、`Qwen-Plus-2025-12-01` 未列入支持表。以控制台实际可选项为准。

### 关键参数

| 参数 | 取值 |
| --- | --- |
| 预留名称 | ≤ 50 字符 |
| 推理模式 | 标准 / 高速 |
| 输入容量 | 单位 kTPM（1 kTPM = 1,000 Tokens/分钟），起步 **200**，步长 **10** |
| 输出容量 | 起步 **20** kTPM，步长 **1** kTPM |
| 购买时长 | 1~30、60、90、120、365 天（仅预付费/按天） |
| 到期自动续费 | 默认开启；到期前 1 天 8:20–20:00 自动扣款，最多 4 次 |
| 溢出策略 | **自动溢出**（默认，超出转按量计费）/ **仅使用预留容量**（超出返回 429） |

按天费用 = `输入单价 × 输入 kTPM + 输出单价 × 输出 kTPM`。例如 Qwen3.8-Max（北京、标准模式）200 输入 + 100 输出 kTPM = `12.10×200 + 36.29×100 = 6049 元/天`。

> **警告**：创建成功即**全额扣费**，与是否发起调用无关，未调用也不按实际用量退减。

### 容量折算：长输入与前缀缓存

购买的 kTPM 按**折算后**消耗扣减，而非原始 token 数：

- **缓存折算系数**：仅作用于命中前缀缓存的输入 token，按折扣计入（如 GLM-5.2 为 0.25，DeepSeek-v4.1-Flash 为 0.02）。
- **长输入阶梯系数**：仅作用于超出阶梯边界的部分，按倍数放大；边界内保持 1x。多数模型无阶梯（1.0），Qwen3.7-Flash 为 `(0,32K] 1x / (32K,256K] 3x / (256K,1M] 6x`（输入输出相同），GLM-5.1 为输入 1.33x、输出 1.17x。

示例（Qwen3.7-Flash，50K 输入）：无缓存 = `32×1 + 18×3 = 86 kTPM`；前 30K 命中缓存 = `30×1×0.2 + 2×1 + 18×3 = 62 kTPM`。

购买前可用控制台 **TPM 容量计算器**（输入 RPM、平均输入/输出长度、缓存命中率）估算。

> **注意**：容量计算器按**原始 token** 估算，未包含长输入阶梯放大。输入普遍超过 32K 时须在建议值上自行上浮，否则易触发超额降级。折算规则详见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。

### 接入与命中校验

支持三种协议，均只需替换 `model` 为专属模型 code：

| 协议 | Endpoint | 鉴权 |
| --- | --- | --- |
| OpenAI Chat 兼容 | `https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions` 或 `https://{workspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1` | `Authorization: Bearer` |
| Anthropic 兼容 | `https://{workspaceId}.{region}.maas.aliyuncs.com/apps/anthropic/v1/messages` | `x-api-key` + `anthropic-version` |
| OpenAI Responses | `.../compatible-mode/v1/responses` | `Authorization: Bearer` |

```bash
curl -X POST https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "your-dedicated-model-code", "messages": [{"role":"user","content":"你好"}]}'
```

响应字段校验：

- `service_tier` = `ptu_default`（标准模式）或 `ptu_fast`（高速模式）→ 命中预留容量。
- `provisioned_tokens` → 本次消耗的折算容量。

> **注意**：专属模型 code 经 **OpenAI Responses 协议**调用当前**不消耗预留容量、按量计费**。需要容量保障请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。详见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)。

控制台监控提供「以购买容量观测 / 以折算容量观测 / 包含溢出用量」三种统计口径，以及超额降级次数、缓存命中量与命中率曲线。利用率超 100% 表示折算消耗超出购买容量，按溢出策略处理，不代表服务不可用。

## 独占算力部署（DTU / MU）

独占 GPU 资源、物理隔离，支持基础模型与自定义模型（百炼微调或 OSS 导入），平台负责底层运维，**不主动设 RPM/TPM 上限**，流量受实际承载力限制。

- **DTU（独占吞吐）**：按 Input/Output TPM 售卖，预付费按月。各模型有固定基准 TPM，**购买须为基准的整数倍**，输入输出各至少 1 倍，生产环境建议 2 倍以上。规格分 Efficient / Standard / Fast，如 `qwen3.8-27b` Fast 基准为 1,172,000 输入 / 146,000 输出 TPM。
- **MU（模型单元）**：`费用 = 时长(小时) × 单元数 × 小时单价`，预付费按月为 `包月数 × 单元数 × 月单价`。支持自定义性能指标与 PD 分离计算模式，可配置推理模式（Instruct/Thinking）、最长上下文、RPM/TPM 限流。

新发布模型采用 DTU，已有模型沿用 MU；新购时若模型支持 DTU 优先选 DTU。

> **注意**：[专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) 说明 **PTU 的创建与管理已迁移至「吞吐预留」页面**，旧的专属部署入口不再承载 PTU 容量管理；同时 MU 已被 DTU 定位为继任方案。另 DTU 文档中一处称「MU 与 DTU 均为预付费模式」，与前文 MU 支持后付费（按小时、先买到先得）的描述冲突，实际以控制台可选计费方式为准。

### API 部署示例

```bash
curl "https://dashscope.aliyuncs.com/api/v1/deployments" \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "name": "my_qwen_plus",
    "model_name": "qwen-plus-2025-12-01",
    "plan": "mu",
    "deploy_spec": "MU1",
    "enable_thinking": true,
    "capacity": 4,
    "max_context_length": 10000,
    "rpm_limit": 500,
    "tpm_limit": 1000
}'
```

`plan` 取 `mu`（模型单元）或 `lora`（Token 按量）。按模型单元计费的部署目前**仅支持华北2（北京）**。完整流程见 [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)。

## Token 按量部署

仅支持部分 LoRA 微调后的模型（API `plan=lora`），**不使用不计费**，吞吐/并发与生成速度由平台预置、用户不可调，适合调优后效果验证。

`费用 = 输入 Token × 输入单价 + 输出 Token × 输出单价`（最小计费单位 1 token）。

- 支持模型如 `qwen3.5-27b`、`qwen3-32b/14b/8b`、`qwen3-vl-8b-instruct`、`qwen2.5-*-instruct` 等；部分模型按上下文长度（<128K / 128K–256K）或思考/非思考模式分档定价。
- 扩缩容需在控制台提交表单**人工审核**；`capacity` 参数无效但必填。
- **一个月内不使用将自动释放**。

## 相关能力

- **批量推理**：异步处理 JSONL 批量请求，成本为实时推理的 50%，接口兼容 OpenAI，适合模型评测、数据标注。单文件 ≤ 50,000 请求且 ≤ 500 MB，单行 ≤ 6 MB，同文件须同模型同思考模式，`custom_id` 唯一且 ≤ 256 字符。`enable_thinking` 须放在 `body` 顶层、与 `model` 同级，不能置于 `extra_body`。详见 [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)。
- **智能路由**：`model` 传 `auto-model-XXXXXXXX`，按「效果优先 / 成本优先」策略在 ≥2 个备选模型间动态选模，按量计费。仅支持文本输入、仅支持 `maas.aliyuncs.com` 专属域名（不支持 `dashscope.aliyuncs.com`），支持 OpenAI Chat/Responses 与 Anthropic 协议。详见 [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)。
- **机密推理**：基于 TEE 的端到端加密推理，仅北京地域，需商务开通并签署《特别规则》，按 Token 目录价计费，通过专用 SDK 调用。模型 code 形如 `cmaas-qwen3.8-flash`、`cmaas-glm-5.3`。**与专属部署互斥，不可叠加**。详见 [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)。
- **模型导入**：从 OSS 导入 LoRA 模型（全参微调模型不可导入），需完成服务关联角色授权并为 Bucket 打 `bailian-datahub-access=read` 标签，文件须置于子目录。导入后可走 DTU/MU 或 Token 按量部署。详见 [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)。

## 限制与注意事项

1. **计费不可切换**：专属部署的计费方式在服务创建后无法更改，需先下线/删除再重新部署。
2. **提前退订惩罚**：MU/DTU 预付费首月内提前退订，已使用部分日单价按 **1.2 倍**系数结算（不满一天按一天）。
3. **部署即计费**：模型部署成功后即产生费用，与是否调用无关；吞吐预留同样创建即全额扣费。
4. **溢出行为**：吞吐预留默认自动溢出转按量计费；选择「仅使用预留容量」时超出直接返回 **429**，需业务侧做重试/降级。
5. **地域差异**：Prime 文本模型仅北京、新加坡；MU 计费仅北京；机密推理仅北京；智能路由仅北京 + 新加坡。跨地域接入前先确认模型可用性。
6. **容量估算口径**：吞吐预留按折算容量扣减，长输入阶梯会显著放大消耗，务必按折算规则而非原始 token 估算。
7. **下线模型**：`cmaas-glm-5.2` 标注为「即将下线」，新接入请改用 `cmaas-glm-5.3`。
8. **批量推理行数**：文档规模上限为 50,000 行，但官方生成脚本注释建议 ≤ 10,000 行；大任务建议拆分为多个任务提交。

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)


