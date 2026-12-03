# model high speed inference

百炼平台提供多种加速模型推理的机制，核心包括 Prime 模式（轻量级提速）、吞吐预留高速模式（专属容量保障）以及独占算力部署（物理隔离）。三者均以提升 TPS 为目标，但适用场景、资源隔离级别与计费模型不同：Prime 模式无需预购、按 token 计费且 TPS 提升 1.5~2 倍；吞吐预留高速模式需预购 kTPM 容量，提供逻辑隔离与确定性延迟；独占算力（DTU）则提供物理隔离与最高性能保障。开发者应根据业务对延迟敏感度、流量稳定性及安全合规要求选择合适方案。

## 支持的模型/功能

- **Prime 模式**：面向标准 API 的轻量提速，支持文本与视频生成模型。文本模型包括 `glm-5.3-prime`、`glm-5.2-fast-preview`、`kimi-k3.1-pro-prime`；视频模型为 `wan3.0-video-prime`。所有模型能力与原版一致，仅输出速度提升 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。
- **吞吐预留高速模式**：支持 `Qwen3.8-Max`、`Qwen3.7-Flash-2026-07-15`、`GLM-5.2`、`DeepSeek-v4-Flash-0731` 等数十个主流模型，覆盖华北2（北京）与新加坡地域。高速模式与标准模式互斥，创建时需显式选择 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。
- **独占算力（DTU）**：新发布模型优先采用 DTU 方案，如 `qwen3.8-27b`（Fast 规格）、`qwen3.7-plus-2026-05-26`（Fast 规格）、`glm-5.3`（Fast 规格），提供输入/输出 TPM 基准与扩容能力 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)。
- **其他加速能力**：批量推理（异步、成本降 50%）、智能路由（自动选模）、机密推理（TEE 加密）亦可叠加高速特性，但非本主题核心加速路径。

> **注意**：文档 3 中表格显示 `GLM-5.3` 在华北2（北京）“高速模式”列为 ×，但文档 1 明确列出 `glm-5.3-prime` 为支持模型，且文档 9 的 DTU 表格中 `glm-5.3` 明确标注 `Fast` 规格。该矛盾源于文档 3 表格未及时更新——实际 `GLM-5.3` 已支持高速模式，应以 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) 和 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) 文档为准。

## 关键参数

| 参数 | 说明 | 取值示例 | 来源 |
|------|------|----------|------|
| `model` | 启用高速推理的唯一标识符 | `"glm-5.2-fast-preview"`（Prime）、`"your-dedicated-model-code"`（吞吐预留）、`"cmaas-qwen3.8-flash"`（机密推理） | [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) |
| `service_tier` | 响应头字段，标识是否命中高速容量 | `"ptu_fast"`（吞吐预留高速模式）、`"ptu_default"`（标准模式） | [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) |
| `provisioned_tokens` | 响应中字段，表示本次调用消耗的**折算后**预留容量（kTPM） | `{"prompt_tokens_details": {"cached_tokens": 12000}}` | [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) |
| `enable_thinking` | 控制是否启用思考模式（影响 token 消耗与成本） | `true` / `false`（部分模型默认开启） | [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) |

## 使用方式

1. **Prime 模式**：无需额外配置，直接将 `model` 参数设为 Prime 模型 ID（如 `glm-5.2-fast-preview`），使用标准兼容域名调用即可。接入域名格式为 `https://{workspace_id}.{region}.maas.aliyuncs.com/compatible-mode/v1` [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。
2. **吞吐预留高速模式**：
   - 在控制台创建吞吐预留时，**推理模式选择“高速模式”**；
   - 创建成功后获取专属 `model code`；
   - 调用时将 `model` 参数替换为该 code，其余参数（`messages`, `stream` 等）与标准调用完全一致；
   - 验证是否生效：检查响应中的 `service_tier` 字段是否为 `"ptu_fast"` [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)。
3. **独占算力（DTU）**：通过专属部署控制台或 API 创建 DTU 类型服务，部署后获得独立 `deployed_model` ID，调用时作为 `model` 参数传入。DTU 服务天然具备高速与隔离特性，无需额外开关 [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)。

## 限制和注意事项

- **Prime 模式无容量保障**：虽提速 1.5~2 倍，但仍运行于公共资源池，高峰期可能受公共限流影响；如需确定性性能，请选用吞吐预留或 DTU。
- **吞吐预留高速模式不支持 8 小时时段**：付费周期仅支持“预付费/按天”与“后付费/按小时”，**不支持“预付费/按 8 小时时段”**（该选项仅对标准模式开放）[吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。
- **长输入与缓存影响实际容量消耗**：购买的 kTPM 容量按折算后用量扣减。例如 `qwen3.7-flash` 输入 50K token 且无缓存命中时，实际消耗 86 kTPM（非 50 kTPM），因超出 32K 部分按 3x 阶梯系数放大 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。
- **专属部署与机密推理互斥**：机密推理是独立部署形态，**不能叠加在已有的专属部署（DTU/MU）之上**，必须单独创建 [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)。
- **模型兼容性**：并非所有模型均支持全部高速方案。例如 `Qwen4-Max` 支持吞吐预留标准模式与高速模式，但不支持 Prime 模式；`wan3.0-video-prime` 仅支持 Prime 模式，不支持吞吐预留。务必查阅各文档的支持列表确认。

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)


