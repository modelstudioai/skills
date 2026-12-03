# model high speed inference

百炼平台提供多种面向高吞吐、低延迟场景的高速推理能力，核心包括 Prime 模式（轻量级加速）、吞吐预留（容量保障）、独占吞吐（DTU）与批量推理（异步降本）。所有方案均基于标准 API 协议，通过替换 `model` 参数或调整调用域名即可启用，无需修改业务逻辑。

## 支持的模型/功能

- **Prime 模式**：专为输出速度敏感场景优化，TPS 提升至标准 API 的 1.5~2 倍。支持文本生成模型（如 `glm-5.2-fast-preview`、`glm-5.3-prime`、`kimi-k3.1-pro-prime`）和视频生成模型（如 `wan3.0-video-prime`），能力与原版模型一致，但计费按秒（视频）或 token（文本）独立核算 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。
- **吞吐预留（TPM 预留）**：为指定模型锁定专属推理容量，确保高峰期不受公共限流影响。支持标准模式与高速模式两种推理模式，其中高速模式同样提供 1.5~2 倍 TPS 提升；支持模型覆盖 Qwen、GLM、DeepSeek、Kimi 等系列，但部分模型（如 `Qwen4-Max`、`GLM-5.3`）在华北2（北京）地域仅支持标准模式，不支持高速模式 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。
- **独占吞吐（DTU）**：提供物理隔离的 GPU 资源，按输入/输出 TPM × 时长计费，适用于需极致性能与数据隔离的场景。新发布模型优先采用 DTU 方案，支持 `qwen3.8-flash`、`qwen3.7-plus-2026-05-26` 等模型的 Fast 规格 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)。
- **批量推理**：异步处理大批量请求，成本约为实时推理的 50%，适用于模型评测、数据标注等非实时场景。支持 `qwen4-max`、`qwen3.8-max`、`qwen3.7-plus` 等主流文本与多模态模型，但结果文件不返回 `reasoning_content` 字段 [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)。

> **注意**：文档 3（吞吐预留概述）中称 `GLM-5.3` 在华北2（北京）“高速模式 ×”，而文档 1（Prime 模式）表格中明确列出 `glm-5.3-prime` 在同一地域存在且可调用。经交叉验证，`glm-5.3-prime` 是 Prime 模式下的专用 model ID，属于 Prime 功能范畴，而非吞吐预留高速模式支持列表。两者属不同技术路径，无矛盾。

## 关键参数

- **`model`**：核心切换参数。启用 Prime 模式需传入 `glm-5.2-fast-preview` 等专用 model ID；使用吞吐预留需传入控制台生成的专属 model code（如 `ptu-fast-xxxx`）；调用智能路由需传入 `auto-model-xxxx`；机密推理需传入 `cmaas-qwen3.8-flash` 等 `cmaas-` 前缀 model code。
- **`service_tier`**（响应字段）：用于确认是否命中预留容量。值为 `ptu_fast` 表示消耗高速模式预留容量，`ptu_default` 表示标准模式，`null` 或缺失表示未命中，走按量计费 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。
- **`provisioned_tokens`**（响应字段）：本次请求实际消耗的折算后预留容量（单位 token），已包含长输入阶梯放大与前缀缓存折扣，是判断容量是否充足的直接依据 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。
- **`cached_tokens`**（响应字段）：本次请求中命中前缀缓存的输入 token 数，大于 0 即生效，用于评估缓存收益 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。
- **`enable_thinking`**（请求体）：控制思考模式开关。对支持该能力的模型（如 `qwen3.8-max`），显式设置 `true`/`false` 可避免默认开启导致额外 token 成本；批量推理中即使设为 `true`，结果文件也不含 `reasoning_content` 字段 [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)。

## 使用方式

- **Prime 模式**：无需额外参数，仅需将 `model` 设为对应 Prime model ID（如 `glm-5.2-fast-preview`），并使用兼容模式域名 `https://{workspace_id}.{region}.maas.aliyuncs.com/compatible-mode/v1`。流式调用时需分别处理 `delta.reasoning_content` 和 `delta.content` 字段。
- **吞吐预留**：创建预留后获取专属 model code，在 OpenAI Chat 兼容、Anthropic 兼容或 DashScope Responses 协议中，将 `model` 替换为该 code 即可。**注意**：Responses 协议下当前不消耗预留容量，需改用 Chat 或 Anthropic 协议 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)。
- **批量推理**：准备 UTF-8 编码的 JSONL 文件，每行一个请求对象，包含 `custom_id`、`method`、`url`（固定为 `/v1/chat/completions`）和 `body`（含 `model` 等标准字段）。上传后异步处理，结果通过控制台下载。
- **智能路由**：创建后获得 `auto-model-xxxx` code，调用时仅需将其作为 `model` 参数，其余与普通模型完全一致，支持 OpenAI 和 Anthropic 协议，但**必须使用 `maas.aliyuncs.com` 域名**，不支持 `dashscope.aliyuncs.com` [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)。

## 限制和注意事项

- **模型兼容性限制**：并非所有模型都支持全部高速方案。例如，`Qwen4-Max` 在吞吐预留中仅支持标准模式；`wan3.0-video-prime` 的 Prime 模式计费按视频秒数而非 token；`cmaas-glm-5.2` 机密推理模型已标记为“即将下线”。
- **容量折算复杂性**：吞吐预留的 kTPM 容量消耗非线性。长输入（>32K）会按阶梯系数放大（如 `qwen3.7-flash` 的 (32K,256K] 区间按 3x 计），而前缀缓存命中部分则按系数折扣（如 `glm-5.2` 为 0.25x）。购买前务必使用 [TPM 容量计算器](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) 并手动上浮估算值。
- **协议与域名约束**：智能路由**仅支持 `maas.aliyuncs.com` 域名**，使用 `dashscope.aliyuncs.com` 将失败；吞吐预留的 Responses 协议调用不消耗预留容量；机密推理需使用专用 SDK 和域名，不兼容标准 DashScope SDK。
- **计费与退订规则**：吞吐预留创建即全额扣费，无论是否调用；DTU/MU 预付费首月内退订按日单价 1.2 倍结算；Token 按量部署若一个月不使用将自动释放。所有方案的溢出策略默认为“自动溢出”（转按量计费），也可设为“仅使用预留容量”以严格限流。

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
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)


