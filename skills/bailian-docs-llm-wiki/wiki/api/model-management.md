# model management

百炼平台提供了一套完整的模型管理 API，允许开发者通过程序化方式查询可用模型列表、获取模型的详细元数据（如定价、上下文长度、能力标签），以及管理和配置业务空间级别的限流配额与模型授权权限。这些接口支持多地域部署，并提供了灵活的筛选条件以适配不同的开发场景。

## 核心功能概览

模型管理主要包含以下三个维度的操作：
1.  **模型发现**：查询平台上可用的模型及其属性。
2.  **流量控制**：查看和更新账号或业务空间对特定模型的请求频率及用量限制。
3.  **权限管理**：查询和设置业务空间内各模型的推理、微调及部署权限。

详细的接口列表可参考 [模型管理](../../raw/model-api-reference/model-management.md)。

## 1. 查询模型列表

该接口用于获取百炼平台上可用的模型信息，支持按作者、模态、能力、特性等多维度筛选。

### 关键参数
*   **筛选条件**：
    *   `providers`：按模型作者筛选（如 `qwen`, `deepseek`）。注意 DashScope Python SDK 2.x 中此参数仅在客户端筛选当前页。
    *   `capabilities`：按能力筛选（如 `TG` 文本生成, `Reasoning` 深度思考, `VU` 视觉理解）。需通过 HTTP API 使用。
    *   `features`：按特性筛选（如 `function-calling`, `structured-outputs`, `web-search`）。
    *   `service_site`：按部署模式筛选（如 `global`, `international`, `cn-hongkong`）。
*   **分页**：默认每页 20 条，最大支持较大数量，通过 `page_no` 和 `page_size` 控制。

### 返回信息
响应中包含模型的 ID、名称、描述、定价区间（`prices`）、输入输出模态（`inference_metadata`）以及上下文窗口限制（`model_info`）。例如，`context_window` 表示总上下文长度，`max_input_tokens` 表示最大输入 Token 数。

更多细节请参见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

## 2. 限流管理 (Rate Limits)

限流分为**账号级**（`model_limit`）和**业务空间级**（`workspace_limit`）。所有业务空间的总限流不能超过账号级上限。

### 查询限流
通过 GET `/api/v1/models/limits` 查询。返回字段包括：
*   `request_limit` / `request_limit_period`：请求频率限制（QPS/RPM）。
*   `usage_limit` / `usage_limit_field` / `usage_limit_period`：Token 用量限制（TPM）。
*   `async_user_queue_limit` / `async_user_concurrency_limit`：异步任务的排队数和并发数限制。

> **注意**：若 `model_limit` 为 `null`，表示本接口未返回该模型的账号级限流配置，具体额度需参见控制台文档中的“限流”章节。

### 更新限流
通过 POST `/api/v1/models/limits` 更新。支持两种操作类型：
*   `OVERLAY`（默认）：合并覆盖。只更新传入的字段，未传字段保持原值。
*   `DELETE`：删除限流。此时限流值字段必须为空。

**特殊场景：TPM 豁免**
若需“只限制 RPM、豁免 TPM”，由于接口不支持直接单独删除 TPM 而保留 RPM，推荐采用两步法：
1.  调用 `DELETE` 操作清空该模型的所有限流。
2.  调用 `OVERLAY` 操作仅设置 `request_limit` 和 `request_limit_period`。
*风险提示：这两步操作非原子执行，中间存在短暂的无限制窗口期。*

相关文档：[查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 和 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)。

## 3. 授权管理 (Permissions)

授权决定了业务空间内的 API Key 是否有权调用、微调或部署特定模型。

### 查询授权
通过 GET `/api/v1/models/permissions` 查询。
*   `authorization_scope`：可选 `AUTHORIZABLE`（可授权但未授权）或 `AUTHORIZED`（已授权）。
*   返回结果包含每个模型的 `inference`、`fine_tune`、`deploy` 布尔值状态。

### 更新授权
通过 POST `/api/v1/models/permissions` 更新。支持两种模式：
1.  **逐模型授权**：在 `models` 数组中指定模型 ID 及对应的权限开关（`true`/`false`/不传）。
2.  **一键授权**：设置 `access_all_entities` 为 `OPEN`（授权当前及后续新增的所有推理模型）或 `CLOSE`（取消一键授权并清空历史推理授权）。

> **注意**：当 `access_all_entities` 设为 `OPEN` 或 `CLOSE` 时，`models` 参数可为空；若设为 `KEEP` 或不传，则 `models` 必填且数量需在 1~20 之间。

相关文档：[查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 和 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)。

## 通用注意事项

1.  **认证方式**：所有接口均需在 Header 中携带 `Authorization: Bearer <API_KEY>`。API Key 需在百炼控制台对应地域的业务空间中获取。
2.  **Endpoint 差异**：不同地域（北京、新加坡、美国等）的 Endpoint 域名不同，部分地域（如美国弗吉尼亚）可能不使用 WorkspaceId 作为子域名前缀，而是直接使用 `dashscope-us.aliyuncs.com`。请根据实际部署地域选择正确的 URL。
3.  **SDK 行为差异**：在使用 DashScope Python SDK 2.x 时，部分服务端筛选参数（如 `providers`）可能在客户端生效，导致分页总数 (`total_count`) 与实际返回条目数不一致，建议在生产环境中优先使用 HTTP API 进行精确筛选。

## 来源文档

- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)


