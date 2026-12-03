# model management

模型管理是百炼平台中用于统一查看、配置和控制模型访问权限与调用配额的核心能力，适用于多租户场景下的精细化资源治理。开发者可通过 API 对已接入平台的模型进行限流策略调整、权限分配及状态查询。所有操作均需具备对应模型的 `model_admin` 或 `workspace_admin` 权限。

## 支持的模型与功能

当前支持对百炼平台已纳管的全部大模型（包括 `qwen-max`、`qwen-plus`、`qwen-turbo` 及第三方接入模型）执行以下管理操作：  
- 查询模型列表（含模型 ID、名称、状态、创建时间等元信息）  
- 查询/更新单个模型的调用限流（QPS、TPM、并发数）  
- 查询/更新模型在指定工作空间或用户组下的访问授权策略  

完整接口清单详见 [模型管理](../../raw/model-api-reference/model-management.md)。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model_id` | string | 是 | 模型唯一标识，如 `qwen-max`；须与 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 返回的 `id` 字段严格一致 |
| `workspace_id` | string | 否（默认为当前 workspace） | 授权或限流作用域，仅对工作空间级策略生效 |
| `rate_limit.qps` | integer | 否 | 每秒请求数上限，范围 1–1000；设为 `0` 表示禁用该维度限流 |
| `permissions.granted` | boolean | 是 | 授权开关，`true` 表示允许调用，`false` 表示拒绝 |

> **注意**：`rate_limit.tpm`（每分钟 Token 数）在 [查询模型限流](../../raw/model-api-reference/model-management/list-quotas.md) 中定义为必填字段，但 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 的实际请求体允许省略，此时将沿用原值——请以更新接口文档为准。

## 使用方式

1. **获取模型列表**：调用 `GET /v1/models` 获取可用模型 ID 列表  
2. **设置限流**：向 `PATCH /v1/models/{model_id}/rate-limits` 提交 JSON body（参考 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)）  
3. **配置授权**：向 `PATCH /v1/models/{model_id}/permissions` 提交授权策略（参考 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)）  
4. 所有请求需携带 `Authorization: Bearer <access_token>` 及 `x-workspace-id` header

## 限制和注意事项

- 单次调用最多更新 1 个模型的限流或授权策略（不支持批量）  
- 限流策略变更通常在 30 秒内全网生效，但边缘节点可能存在短暂延迟  
- 非管理员用户调用失败时返回 `403 Forbidden`，错误码为 `PERMISSION_DENIED`  
- 模型删除后其历史限流/授权配置自动清除，不可恢复；相关操作请谨慎确认  

> **注意**：[查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 文档中示例响应包含 `user_id` 字段，但当前 API 实际返回的是 `group_id` 或 `workspace_id`，`user_id` 已废弃——请以最新 OpenAPI Schema 为准。

## 来源文档

- [模型管理](../../raw/model-api-reference/model-management.md)


