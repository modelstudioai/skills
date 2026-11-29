# model management

模型管理是百炼平台的核心能力之一，提供对可用模型的发现、权限控制、限流配置与使用监控等全生命周期操作。开发者可通过统一 API 接口查询模型元信息、设置调用配额、授权业务空间访问权限，并基于返回的 `model` ID 直接发起推理请求。所有管理接口均需通过 API Key 认证，并支持多地域部署。

## 支持的模型与功能

百炼平台聚合了来自阿里巴巴（千问、万相、HappyHorse 等）、智谱AI、MiniMax、月之暗面、DeepSeek、Kling、Vidu、PixVerse、Tripo、小米等多家厂商的模型，覆盖文本生成（TG）、深度思考（Reasoning）、视觉理解（VU）、图片/视频生成（IG/VG）、语音识别（ASR）与合成（TTS）、3D 生成、实时全模态（Realtime-Omni）等多种能力。模型按作者（`providers`）、推理供应商（`inference_providers`）、能力（`capabilities`）、特性（`features`，如 `function-calling`、`structured-outputs`、`cache`）及部署模式（`service_site`）等维度可筛选。详细模型列表与能力说明请参见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

> **注意**：文档 1 中 `inference_providers` 列表包含 `moonshot`（对应 Kimi），但文档 4 和 5 的授权接口仅支持 `INFERENCE` 动作，且未提及 Kimi 模型的独立授权路径；实际调用前请以 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 返回的 `permissions` 字段为准，避免因授权缺失导致 `403 Forbidden`。

模型支持的输入/输出模态（`request_modality` / `response_modality`）明确标注为 `Text`、`Image`、`Audio` 或 `Video`，上下文长度（`context_window`）、最大输入/输出 Token 数（`max_input_tokens` / `max_output_tokens`）等关键规格均在模型详情中结构化返回。

## 关键参数

| 参数 | 说明 | 示例值 | 来源 |
|------|------|--------|------|
| `model` | 模型唯一 ID，用于所有推理与管理接口 | `"qwen3.8-max"` | [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) |
| `providers` / `inference_providers` | 按作者或推理服务商筛选模型 | `["qwen", "zhipu-ai"]` / `["aliyun-bailian", "siliconflow"]` | [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) |
| `capabilities` | 按能力筛选（如 `Reasoning`, `VU`, `VG`） | `["TG", "Reasoning"]` | [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) |
| `features` | 按高级特性筛选（如 `function-calling`, `cache`） | `["function-calling", "cache"]` | [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) |
| `request_limit` / `usage_limit` | 限流配额：QPM（次/分钟）与 TPM（Token/分钟） | `60`, `100000` | [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) |
| `authorization_scope` | 授权范围：`AUTHORIZABLE`（可授）或 `AUTHORIZED`（已授） | `"AUTHORIZED"` | [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) |

## 使用方式

1. **发现模型**：调用 `GET /api/v1/models` 查询可用模型，支持分页（`page_no`/`page_size`）、模糊搜索（`name`）和精确查询（`model`）。推荐先用 `model=qwen3.8-max` 获取单模型详情，再用于后续调用。
2. **检查权限**：调用 `GET /api/v1/models/permissions?authorization_scope=AUTHORIZED` 确认当前业务空间是否已获目标模型的 `inference` 权限。若无权限，需先执行授权。
3. **授权模型**：调用 `POST /api/v1/models/permissions` 授予 `inference`（必选）、`finetune` 或 `deploy` 权限。支持逐模型授权（`models` 数组）或一键授权全部推理模型（`access_all_entities=OPEN`）。
4. **配置限流**：调用 `GET /api/v1/models/limits` 查看当前配额，再用 `POST /api/v1/models/limits` 设置 `request_limit`（QPM）和 `usage_limit`（TPM）。注意：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 要求 QPM 必须先于 TPM 设置，否则返回 `InvalidParameter` 错误。
5. **监控用量**：限流响应中的 `async_user_queue_limit` 和 `async_user_concurrency_limit` 适用于异步任务场景，同步推理仅受 `request_limit` 和 `usage_limit` 约束。

## 限制和注意事项

- **地域一致性**：所有管理接口（模型列表、限额、权限）必须与业务空间所在地域匹配，Endpoint 中的 `{WorkspaceId}` 和域名后缀（如 `cn-beijing`）需严格一致；跨地域调用将失败。
- **限流继承关系**：`model_limit` 是账号级硬上限，`workspace_limit` 是业务空间级软上限，后者不可超过前者。修改 `workspace_limit` 不影响其他空间配额。
- **TPM 豁免**：若仅需限制 QPM 而不限制 TPM，必须分两步操作——先 `DELETE` 全部限流，再 `OVERLAY` 仅设 `request_limit`；中间存在短暂无限制窗口，需评估风险。
- **授权生效延迟**：模型授权变更通常秒级生效，但部分第三方模型（如 `zhipu-ai`、`moonshot-ai`）可能有额外校验逻辑，建议授权后立即调用 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 确认 `permissions.inference === true`。
- **模型下线提示**：模型详情中若存在 `inference_offline_info.offline_time` 字段，表示该模型即将下线，应尽快迁移至替代模型。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)


