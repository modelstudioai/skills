# model management

百炼平台提供了一套完整的模型管理 API，允许开发者通过程序化方式查询可用模型列表、获取模型的详细元数据（如定价、上下文长度、能力标签），以及管理业务空间内的模型限流配额和访问授权。这些接口支持多地域部署，并提供了灵活的筛选参数以适配不同的开发场景。

## 核心功能与接口概览

模型管理主要包含以下三类操作：
1. **信息查询**：获取模型列表、限流配置及授权状态。
2. **配置更新**：修改模型的 QPM/TPM 限流值。
3. **权限控制**：调整模型在特定业务空间下的推理、微调或部署权限。

所有接口均使用 `Authorization: Bearer <API Key>` 进行身份验证，且需根据所选地域替换 Endpoint 中的 `{WorkspaceId}`。

## 查询模型列表

通过 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口，开发者可以检索平台上可用的模型及其详细信息。该接口支持丰富的筛选条件，包括按模型作者 (`providers`)、模态类型 (`capabilities`)、特性 (`features`) 以及部署模式 (`service_site`) 进行过滤。

### 关键返回字段
*   **model_info**：包含 `context_window`（上下文窗口总长）、`max_input_tokens` 和 `max_output_tokens` 等关键限制信息。
*   **prices**：分段计费详情，包含输入/输出 Token 单价及计费区间名称。
*   **inference_metadata**：定义支持的输入输出模态（如 Text, Image, Audio）。

> **注意**：在使用 DashScope Python SDK 2.x 时，`provider` 参数仅在客户端对当前页数据进行筛选，返回对象中的 `total_count` 仍为服务端筛选前的总数，需注意分页逻辑的一致性。

## 模型限流管理

限流管理涉及查询当前配额和更新配额两个部分。

### 查询限流配额
调用 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 接口可获取账号级和业务空间级的限流配置。返回数据包含请求频率限制（QPM/RPS）和用量限制（TPM），以及异步任务的排队数和并发数上限。若 `model_limit` 为 `null`，表示未设置账号级限制，具体额度需参考控制台文档。

### 更新限流配置
通过 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 接口，可以使用 `POST /api/v1/models/limits` 批量更新最多 200 个模型的限流值。

*   **操作类型**：
    *   `OVERLAY`（默认）：合并覆盖，仅更新传入的字段，未传字段保持原值。
    *   `DELETE`：删除指定模型的所有限流配置。
*   **TPM 豁免场景**：若需“只限制 RPM、豁免 TPM”，建议采用两步法：先调用 `DELETE` 清除所有历史限流，再调用 `OVERLAY` 仅设置 `request_limit`。此过程非原子操作，中间存在短暂无限制窗口。

## 模型授权管理

授权管理用于控制业务空间内哪些模型可以被调用、微调或部署。

### 查询授权状态
[查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 接口允许查询当前空间下可授权或已授权的模型列表。可通过 `authorization_scope` 参数筛选 `AUTHORIZABLE`（可授权）或 `AUTHORIZED`（已授权）状态的模型，并查看具体的 `inference`、`fine_tune` 和 `deploy` 布尔值权限。

### 更新授权配置
使用 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 接口 (`POST /api/v1/models/permissions`) 可逐模型设置权限，或使用 `access_all_entities` 参数实现一键授权。

*   **逐模型授权**：在 `models` 数组中指定模型 ID 及对应的权限布尔值（`true` 授权，`false` 取消，不传则保持不变）。单次请求最多处理 20 个模型。
*   **一键授权**：
    *   `OPEN`：自动授权当前空间全部推理模型（含后续新增）。
    *   `CLOSE`：取消一键授权并清空历史推理授权。
    *   `KEEP`：保持原有的逐模型授权行为（默认）。

## 使用示例

以下是使用 cURL 查询特定模型限流配置的示例：

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits?model=qwen-plus" \
    --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
    --header "Content-Type: application/json"
```

以下是更新模型限流的请求体结构示例：

```json
{
    "models": [
        {
            "model": "qwen-plus",
            "operation_type": "OVERLAY",
            "request_limit": 60,
            "usage_limit": 100000
        }
    ]
}
```

## 注意事项与限制

1.  **地域差异**：不同地域（北京、新加坡、美国等）的 Endpoint 域名不同，请确保 API Key 与 Endpoint 地域匹配。
2.  **SDK 兼容性**：部分高级筛选参数（如 `capabilities`, `features`）在 HTTP API 中完全支持，但在某些旧版 SDK 中可能存在客户端筛选与服务端统计不一致的问题，建议优先使用 HTTP API 或最新 SDK。
3.  **原子性**：批量更新限流或授权时，虽然接口支持数组输入，但内部处理可能并非全局事务。对于关键生产环境变更，建议分步执行并验证结果。

## 来源文档

- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)


