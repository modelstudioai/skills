# model high speed inference

百炼平台面向低延迟、高吞吐场景提供多种推理加速与容量保障方案：Prime 模式（直接调用高速模型 ID）、吞吐预留（标准/高速模式锁定专属 TPM 容量）、独占算力部署（DTU/MU）等。它们的共同接入方式是**替换请求中的 `model` 参数**，业务代码基本无需改造，但在计费模型、资源隔离程度和协议支持上差异明显。本页汇总各方案的支持模型、关键参数、调用方式与限制，供开发者选型与接入参考。

## 方案总览

| 方案 | 加速/保障方式 | 计费 | 资源隔离 | 微调模型 |
| --- | --- | --- | --- | --- |
| Prime 模式 | TPS 为标准 API 的 1.5~2 倍 | 按 token（与标准 API 一致） | 共享 | 不支持 |
| 吞吐预留·高速模式 | TPS 相比标准模式提升 1.5~2 倍 + 专属容量 | TPM 额度 × 时长（预留内不再收 token 费） | 逻辑隔离 | 不支持 |
| 吞吐预留·标准模式 | 速度与标准 API 相同，仅保障容量 | 同上，单价更低 | 逻辑隔离 | 不支持 |
| 独占算力 DTU / MU | 独占 GPU，性能可自定义 | TPM × 时长 / 模型单元数 × 时长 | 物理隔离 | 全参 + LoRA |
| Token 按量部署 | 平台预置吞吐，不可调 | Token 用量，不使用不计费 | 专属服务 | 仅 LoRA |
| 批量推理 | 异步离线，非实时 | 实时推理的 50% | 共享公池 | — |

选型要点：只要输出更快 → Prime；要高峰期不被公共限流 → 吞吐预留；要物理隔离或部署微调模型 → DTU/MU；离线大批量作业 → 批量推理。方案对比另见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) 的选型表。

## 支持的模型与功能

### Prime 模式

调用时把 `model` 指定为 Prime 模型 ID 即可开启，**无需额外参数**；模型能力与使用限制与原版模型一致。详见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

华北2（北京）当前支持：

| 模型 ID | 输入（元/百万 token） | 输出 | 缓存命中 |
| --- | --- | --- | --- |
| `glm-5.3-prime` | 16 | 56 | 4 |
| `glm-5.2-fast-preview` | 16 | 56 | 4 |
| `kimi-k3.1-pro-prime` | 26 | 136 | 1.3 |

视频生成模型 `wan3.0-video-prime` 按**秒**计费，计费时长 = 输入视频时长 + 输出视频时长，单价由输出分辨率决定（480P 0.45、720P 0.9、1080P 1.8 元/秒，北京）。新加坡地域模型列表相同、单价不同。

> **注意**：GLM-5.2 的 Prime 模型 ID 仍为 `glm-5.2-fast-preview`，未采用 `-prime` 后缀，不要按 `glm-5.2-prime` 拼写。

### 吞吐预留（标准 / 高速模式）

创建时选择推理模式，系统生成**专属模型 code**，一个预留对应一个 code，追加容量（含叠加容量包）共用同一 code。高速模式支持的模型（以控制台为准，详见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md)）：

- 北京：Qwen3.8-Flash / Qwen3.8-Max、Qwen3.7-Flash-2026-07-15 / Qwen3.7-Max-2026-05-20 / Qwen3.7-Plus-2026-05-26、Qwen3.6-Flash-2026-04-16 / Qwen3.6-Plus-2026-04-02、Qwen3.5-Plus-2026-04-20、GLM-5.2、DeepSeek-v4-Flash（含 0731）、DeepSeek-v4-Pro。
- 新加坡：Qwen3.8-Max、Qwen3.7 三款、DeepSeek-v4-Flash（含 0731）、DeepSeek-v4-Pro。
- Qwen4-Max、GLM-5.4/5.3、DeepSeek-v4.1-Flash、Kimi-K2.6 等**仅支持标准模式**。

> **注意**：概述中的「高速模式·按天」价格表出现了 `Qwen3-VL-Plus-2025-09-23`、`DeepSeek-v3.2`、`Qwen-Flash-2025-07-28`、`Qwen-Plus-2025-12-01` 等未列入支持模型表的条目，两处口径不一致，实际可购模型请以控制台创建页为准。

### 独占算力部署（DTU / MU）

DTU 按输入/输出 TPM 计量，面向新发布模型；MU 按模型单元数量 × 时长计量，用于已有模型，支持自定义性能指标与 PD 分离计算模式。两者均独占 GPU、支持基础模型与自定义模型，且不主动设置 RPM/TPM 上限。DTU 规格分 Efficient / Standard / Fast，Fast 规格的基准 TPM 显著更高（如 qwen3.8-27b：Efficient 输入 268,000 TPM，Fast 输入 1,172,000 TPM）。

> **注意**：[专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) 称「DTU 是 MU 的继任方案」，而 DTU 文档说明「新发布模型用 DTU、已有模型沿用 MU」，二者并非完全替代关系；同时预置吞吐单元（PTU）的创建管理已迁移至「吞吐预留」页面，旧 PTU 入口的说明可能过时。

## 关键参数

### 吞吐预留创建参数

| 参数 | 取值 / 约束 |
| --- | --- |
| 推理模式 | 标准模式 / 高速模式 |
| 付费周期 | 按天（两种模式）；按 8 小时时段（仅标准模式，且仅当日 22:00–次日 00:00 可下单）；按小时后付费（仅高速模式，精确到分钟） |
| 输入容量 | 单位 kTPM（1 kTPM = 1,000 tokens/分钟），起步 **200**，步长 **10** |
| 输出容量 | 起步 **20** kTPM，步长 **1** |
| 购买时长 | 1~30、60、90、120、365 天（仅预付费按天） |
| 到期自动续费 | 默认开启；到期前 1 天 8:20–20:00 扣款，最多 4 次 |
| 溢出策略 | `自动溢出`（默认，超出转按量计费）/ `仅使用预留容量`（超出返回 **429**） |

按天费用 = `输入单价 × 输入 kTPM + 输出单价 × 输出 kTPM`。创建成功即**全额扣费**，与是否调用无关。

### 容量折算参数

预留容量按**折算后**消耗扣减，不是原始 token 数（详见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)）：

- **缓存折算系数**：仅作用于命中前缀缓存的输入 token，如 glm-5.2 为 0.25、qwen4-max 为 0.05、deepseek-v4.1-flash 为 0.02。
- **长输入阶梯系数**：仅作用于超出阶梯边界的部分，如 qwen3.7-flash-2026-07-15 为 (0,32K] 1x、(32K,256K] 3x、(256K,1M] 6x，输入输出同系数；glm-5.1 输入 1.33x / 输出 1.17x。多数模型无阶梯（1.0）。

示例：Qwen3.7-Flash 50K 输入无缓存 = `32×1 + 18×3` = **86 kTPM**；前 30K 命中缓存则降至 **62 kTPM**。

### 响应校验字段

| 字段 | 含义 |
| --- | --- |
| `service_tier` | `ptu_default` = 命中标准模式预留容量；`ptu_fast` = 命中高速模式预留容量 |
| `provisioned_tokens` | 本次消耗的折算容量 |
| `usage.prompt_tokens_details.cached_tokens` | 缓存命中 token 数 |

### 部署 API 参数（MU / LoRA）

`POST /api/v1/deployments`，关键字段：`model_name`、`plan`（`mu` / `lora`）、`deploy_spec`（如 `MU1`）、`capacity`、`max_context_length`、`rpm_limit`、`tpm_limit`、`enable_thinking`。`plan=lora` 时 `capacity` 无效但必填，扩缩容需在控制台提交申请人工审核。参数细节见 [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)。

## 使用方式

### Prime 模式调用

接入域名为业务空间专属域名：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`。

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-5.2-fast-preview",
    "messages": [{"role": "user", "content": "你是谁"}],
    "stream": true
  }'
```

GLM-5.2 默认返回 `reasoning_content`；流式场景下思考内容与回答分别通过 `delta.reasoning_content` 与 `delta.content` 推送，需分别处理。

### 吞吐预留接入

流程：创建预留 → 复制专属模型 code → 替换 `model` 发起调用 → 校验 `service_tier`。前提为实例状态「运行中」，且 API Key 属于目标业务空间。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="your-dedicated-model-code",   # 专属模型 code
    messages=[{"role": "user", "content": "你好"}],
)
print(resp.service_tier)  # ptu_default / ptu_fast 表示命中预留容量
```

三种协议支持情况（见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md)）：

- **OpenAI Chat 兼容**：`dashscope.aliyuncs.com/compatible-mode/v1` 或 `{workspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1` 均可。
- **Anthropic 兼容**：仅业务空间专属域名，路径 `/apps/anthropic/v1/messages`，鉴权用 `x-api-key` + `anthropic-version`。
- **OpenAI Responses**：可调用，但**不消耗预留容量、按量计费**。

> **注意**：需要容量保障时不要使用 Responses 协议调用专属 code，请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

### 容量估算与观测

购买前用控制台 **TPM 容量计算器**填入 RPM、平均输入/输出长度、缓存命中率获取建议 kTPM；购买后在预留卡片「概览」开启**以折算容量观测**查看真实消耗，「监控」查看缓存命中量与命中率。利用率 >100% 表示折算消耗超出购买容量，按溢出策略处理，并非服务不可用。

> **注意**：容量计算器按**原始 token** 估算，未包含长输入阶梯放大。输入普遍超过 32K 时，必须在建议值基础上自行上浮，否则会频繁触发超额降级或 429。

## 限制和注意事项

- **域名差异**：Prime 模式与智能路由仅支持业务空间专属 `maas.aliyuncs.com` 域名；智能路由明确不支持 `dashscope.aliyuncs.com`（含 compatible-mode）与 DashScope 原生协议，而吞吐预留的 Chat 兼容协议两种域名均可。迁移时不要照搬 base_url。
- **计费不可逆**：吞吐预留创建即全额扣费，未调用也不退减；专属部署计费方式创建后不可更改，需先下线/删除再重新部署；MU/DTU 预付费首月提前退订按日单价 **1.2 倍**结算。
- **预留绑定模型**：预留创建后不支持更换基础模型，需要其他模型容量时须新建预留（各自独立 code）。
- **协议与能力边界**：Prime 模型的能力与限制等同原版模型；吞吐预留不支持微调模型，微调模型需走 DTU/MU 或 Token 按量部署（后者仅 LoRA）。
- **机密推理互斥**：机密推理与专属部署是两种独立形态，**不能叠加**；机密推理仅北京地域、需商务开通并签署特别规则，密钥协商请求也计入 RPM（默认 TPM 500000 / RPM 300）。
- **批量推理不是加速方案**：Batch 为异步离线处理，成本为实时推理 50%，单文件 ≤50,000 请求且 ≤500 MB、单行 ≤6 MB，同文件须同模型同思考模式，`enable_thinking` 必须放在 `body` 顶层而非 `extra_body`；多模态媒体必须为公网 URL。
- **思考 token 计入成本**：qwen3.5~qwen4 系列默认开启思考模式，思考 token 按输出价计费；对 TPS 敏感的场景应显式设置 `enable_thinking` 并评估 `reasoning_tokens` 占比。
- **目录口径**：[模型推理](../../raw/model-user-guide/model-high-speed-inference.md) 目录页仅列出 Prime 模式、吞吐预留、机密推理三项，批量推理、模型部署、智能路由虽同属该目录树但未被收录，检索时以实际文档路径为准。

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)
- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)


