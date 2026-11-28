# model high speed inference

百炼平台提供多种面向高吞吐、低延迟场景的高速推理能力，核心包括 Prime 模式（轻量级加速）、吞吐预留（专属容量保障）、独占吞吐（DTU）与批量推理（异步降本）。所有方案均基于标准 API 协议，通过替换 `model` 参数即可接入，无需修改业务逻辑。性能提升以 TPS/TPM 为量化指标，实际效果受模型架构、输入长度、缓存命中率等多因素影响。

## 支持的模型/功能

- **Prime 模式**：专为输出速度敏感场景优化，TPS 较标准 API 提升 1.5~2 倍，支持 `glm-5.2-fast-preview`、`glm-5.3-prime`、`wan3.0-video-prime` 等模型，[原文标题](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) 中明确其计费逻辑与原版模型一致，但视频模型按秒计费。
- **吞吐预留（TPM Reservation）**：为指定模型锁定专属推理容量，分标准模式（TPS 与标准 API 相同）和高速模式（TPS 提升 1.5~2 倍），支持 Qwen3.x、GLM-5.x、DeepSeek-v4.x 等主流模型，[原文标题](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md) 列出各模型在华北2（北京）与新加坡地域的具体支持情况。
- **独占吞吐（DTU）**：面向新发布模型的独占算力方案，按输入/输出 TPM 计费，提供物理隔离资源，支持 `qwen3.8-flash`、`qwen3.7-plus-2026-05-26` 等模型，性能基准与价格详见 [原文标题](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)。
- **批量推理（Batch Inference）**：适用于非实时场景，成本约为实时推理的 50%，支持 `qwen4-max`、`qwen3.8-max`、`qwen3.7-plus` 等文本生成模型及多模态模型，[原文标题](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) 明确其不返回 `reasoning_content` 字段，思考过程需通过实时 API 获取。

> **注意**：文档 2（吞吐预留概述）与文档 11（独占吞吐 DTU）对“高速模式”的定义存在潜在冲突——前者将“高速模式”作为吞吐预留的一种付费选项（TPS 提升 1.5~2 倍），后者将“Fast”规格作为 DTU 的独立性能档位（如 `qwen3.8-flash` 的 Fast 规格基准输入 TPM 高达 1,272,000）。二者技术实现不同（逻辑隔离 vs 物理隔离），不可混用。开发者应根据 SLA 要求选择：需强资源保障选 DTU，需成本可控的弹性加速选吞吐预留高速模式。

## 关键参数

- **`model`**：核心路由参数。Prime 模式使用专用 model ID（如 `glm-5.2-fast-preview`）；吞吐预留使用专属 model code（如 `ptu-fast-xxxx`）；智能路由使用 `auto-model-xxxx`；机密推理使用 `cmaas-xxx` 前缀 model code。
- **`service_tier`**（响应字段）：标识本次调用是否命中预留容量，值为 `ptu_default`（标准模式）或 `ptu_fast`（高速模式），用于验证吞吐预留生效，详见 [原文标题](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)。
- **`provisioned_tokens`**（响应字段）：本次请求消耗的折算后预留容量（单位 token），已包含长输入阶梯系数与缓存折算系数，是容量规划的真实依据，同样出自 [原文标题](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)。
- **`cached_tokens`**（响应字段）：输入中命中前缀缓存的 token 数，用于评估缓存收益，路径为 `usage.prompt_tokens_details.cached_tokens`（OpenAI 兼容协议）。

## 使用方式

- **Prime 模式**：直接使用专用 model ID 发起标准 OpenAI 兼容调用，域名格式为 `https://{workspace_id}.{region}.maas.aliyuncs.com/compatible-mode/v1`，无需额外参数。
- **吞吐预留**：创建后获取专属 model code，将其填入 `model` 参数，其余请求结构与标准 API 完全一致。支持 OpenAI Chat、Anthropic Messages、DashScope Responses 三种协议，但 Responses 协议不消耗预留容量，[原文标题](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md) 明确指出此限制。
- **DTU / MU 部署**：通过控制台或 API 创建专属服务，获得 `deployed_model`（即 model code），调用时填入 `model` 参数。API 示例见 [原文标题](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)。
- **批量推理**：上传 JSONL 文件提交异步任务，文件内每行一个请求对象，`body` 中指定 `model`（如 `qwen-max`），不支持 `enable_thinking=true` 的思考模式结果回传。
- **智能路由**：使用 `auto-model-xxxx` model code 调用，路由策略（效果优先/成本优先）在创建时设定，响应体中 `model` 字段返回实际执行的模型名。

## 限制和注意事项

- **模型兼容性**：Prime 模式与吞吐预留高速模式均要求模型本身支持该加速路径，例如 `GLM-5.3` 在吞吐预留中仅支持标准模式，不支持高速模式（见文档 2 表格）；而 `Qwen3.8-Max` 在同一文档中两者均支持。
- **计费叠加**：吞吐预留容量内调用不收 [Token](../concepts/token.md) 费，但超出部分默认自动溢出至按量计费；若选择“仅使用预留容量”策略，则超限直接返回 429 错误。务必在创建时确认溢出策略。
- **长输入与缓存**：吞吐预留的容量消耗按折算后值扣减，非原始 token 数。长输入（>32K）按阶梯系数放大，前缀缓存按折算系数折扣，估算容量必须使用 [原文标题](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md) 提供的规则与计算器，否则易导致容量不足。
- **协议限制**：智能路由不支持 DashScope 原生协议，仅支持 `maas.aliyuncs.com` 域名下的 OpenAI 兼容与 Anthropic 协议；机密推理必须使用专用 SDK，不兼容标准 OpenAI 客户端。
- **地域约束**：机密推理当前仅支持华北2（北京）地域；批量推理在新加坡地域支持的模型子集少于北京（如缺失 `qwen3.8-flash`），调用前需核对 [原文标题](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) 的适用范围表格。

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)


