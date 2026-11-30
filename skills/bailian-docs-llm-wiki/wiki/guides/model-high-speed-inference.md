# model high speed inference

百炼平台提供多种面向高吞吐、低延迟场景的高速推理能力，核心包括 Prime 模式（轻量级加速）、吞吐预留（TPM 专属容量保障）、独占吞吐（DTU）与智能路由（动态模型匹配）。所有方案均基于标准 API 协议，无需修改业务逻辑即可接入，适用于 AI 编程助手、实时对话、Agent 多步推理等对输出速度敏感的生产环境。

## 支持的模型/功能

- **Prime 模式**：专为输出速度优化的轻量加速通道，支持 `glm-5.2-fast-preview`、`glm-5.3-prime`、`kimi-k3.1-pro-prime` 及 `wan3.0-video-prime` 等模型，TPS 提升至标准 API 的 1.5~2 倍，[详见原文标题](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。  
- **吞吐预留（TPM Reservation）**：为指定模型锁定专属推理容量，支持标准模式与高速模式两种推理模式。高速模式在华北2（北京）支持 `Qwen3.8-Max`、`GLM-5.2`、`DeepSeek-v4-Pro` 等模型；`GLM-5.3` 在高速模式下暂不支持（见文档 2 表格），而 `Qwen4-Max` 仅支持标准模式 [详见原文标题](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。  
- **独占吞吐（DTU）**：面向新发布模型的独占算力方案，按输入/输出 TPM 计费，提供物理隔离资源，支持 `qwen3.8-flash`、`qwen3.7-plus-2026-05-26`、`glm-5.3` 等模型的 Fast 规格 [详见原文标题](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)。  
- **智能路由**：自动匹配请求内容与最优备选模型，支持 `qwen3.8-flash`、`glm-5.2`、`deepseek-v4-pro-0813` 等多模型混合调度，仅限文本输入且需使用 `maas.aliyuncs.com` 域名调用。  
- **其他高速能力**：批量推理（异步、低成本）、机密推理（TEE 加密）、Token 按量部署（LoRA 微调模型专用）亦可满足特定高速或安全场景需求。

> **注意**：文档 1 中称 `glm-5.2-fast-preview` 是 Prime 模式模型，而文档 2 的吞吐预留表格中 `GLM-5.2` 明确支持高速模式，但未列出 `glm-5.2-fast-preview` 这一 code；二者是否为同一底层能力尚不明确。开发者应以控制台实际可选模型 code 为准，避免依赖文档中未在控制台展示的 code。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `model` | 启用高速能力的核心标识符，非通用模型名，而是专属 code | `"glm-5.2-fast-preview"`（Prime）、`"your-dedicated-model-code"`（吞吐预留）、`"auto-model-abcd1234"`（智能路由） |
| `service_tier` | 响应头字段，用于验证是否命中高速容量 | `"ptu_fast"`（吞吐预留高速模式）、`"ptu_default"`（标准模式） |
| `provisioned_tokens` | 响应中返回的实际消耗预留容量（已折算，含长输入阶梯与缓存折扣） | `"provisioned_tokens": 127000`（单位：token） |
| `cached_tokens` | 输入中命中前缀缓存的 token 数，用于计算实际成本节省 | `"usage.prompt_tokens_details.cached_tokens": 32000` |

- 吞吐预留容量单位为 **kTPM**（1 kTPM = 1,000 Tokens/分钟），输入起步 200 kTPM、步长 10 kTPM；输出起步 20 kTPM、步长 1 kTPM。  
- 长输入与前缀缓存会显著影响实际容量消耗：例如 `qwen3.7-flash` 对 50K 输入无缓存时消耗 86 kTPM，有 30K 缓存命中时仅消耗 62 kTPM [详见原文标题](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。  
- 所有高速模式（Prime、吞吐预留高速、DTU Fast）均默认提升 TPS 1.5~2 倍，但具体性能表现受输入长度、缓存命中率、并发请求量共同影响。

## 使用方式

1. **Prime 模式**：直接将 `model` 参数设为 Prime 模型 code（如 `"glm-5.2-fast-preview"`），使用标准兼容域名（如 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`），无需额外 header 或参数。  
2. **吞吐预留**：  
   - 创建预留后获取专属 `model code`；  
   - 将 API 请求中的 `model` 替换为该 code；  
   - 使用 OpenAI Chat 兼容、Anthropic 兼容或 DashScope Responses 协议（注意：Responses 协议当前不消耗预留容量）；  
   - 通过响应中的 `service_tier` 和 `provisioned_tokens` 字段确认容量使用情况。  
3. **DTU / 独占部署**：通过控制台或 API 创建部署，获取 `deployed_model` ID 作为 `model` 参数值，调用方式与标准模型一致。  
4. **智能路由**：创建后获得 `auto-model-xxxxxx` code，直接用于标准 OpenAI/Anthropic 调用，响应体中 `model` 字段返回实际执行的底层模型名。  

所有方案均兼容流式（`stream: true`）与非流式调用。流式响应中，`reasoning_content` 与 `content` 字段独立推送（如 `glm-5.2-fast-preview` 示例所示）。

## 限制和注意事项

- **地域限制**：吞吐预留、DTU、机密推理当前仅支持华北2（北京）和新加坡；智能路由支持北京与新加坡，但必须使用 `maas.aliyuncs.com` 域名，**不支持 `dashscope.aliyuncs.com`**。  
- **协议限制**：吞吐预留的 Responses 协议不消耗预留容量；智能路由不支持 DashScope 原生协议；机密推理需使用专用 SDK，不兼容标准 OpenAI SDK。  
- **模型兼容性**：Prime 模式与吞吐预留高速模式虽均宣称提速 1.5~2 倍，但适用模型集合不同（如 `GLM-5.3` 在 Prime 中支持，在吞吐预留高速模式中不支持），不可混用 code。  
- **计费叠加**：吞吐预留容量内调用不收 Token 费；超出部分按溢出策略处理（默认自动转按量计费）；同时启用 Prime 或 DTU 不产生额外费用，但需分别购买。  
- **缓存与长输入**：吞吐预留的容量消耗是折算值，受长输入阶梯系数与缓存折算系数双重影响。务必使用 [TPM 容量计算器](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) 估算并监控 `provisioned_tokens`，而非原始 token 数。  
- **模型生命周期**：`wan3.0-video-prime` 的视频计费按秒数而非 token；`cmaas-glm-5.2`（机密推理）标注为“即将下线”，需及时迁移。

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)


