# managed agents api credential api

Credential API 用于管理保险箱（Vault）内的具体密钥，支持静态环境变量和 OAuth 令牌两种认证类型。通过该接口，开发者可以创建、查询、更新、归档或删除凭证，实现敏感信息的安全托管与自动注入。所有操作均基于 RESTful 风格，需配合 Endpoint 与鉴权配置使用。

## 核心功能与类型

Credential 主要支持以下两种 `auth.type`：
1.  **environment_variable**：静态环境变量密钥。适用于长期有效的 API Key 或 Secret，以环境变量形式注入会话。
2.  **env_oauth**：OAuth Access Token 托管。支持浏览器授权获取 Token 或直接托管已有 Token，并具备自动刷新能力。

详细的功能列表及子接口定义请参考 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。

## 关键参数说明

### 通用必填参数
*   **vault_id** (Path): Vault ID，格式为 `vlt_xxx`。
*   **secret_name**: 环境变量名称。必须满足正则 `^[a-zA-Z][a-zA-Z0-9_]*$`（字母开头，仅含字母、数字、下划线）。**注意**：同一 Vault 内 `secret_name` 不可重复，且创建后不可修改。
*   **networking.allowed_hosts**: 允许替换真实密钥的域名列表。支持通配符（如 `*.example.com`），最多 10 个。填 `*` 表示对所有域名生效。
*   **injection_location.header**: 固定传 `true`，表示密钥仅注入到请求头中。请求体与查询参数中的占位符不会被替换。

### OAuth 特有参数
当 `type=env_oauth` 时，需根据模式提供额外字段：
*   **mode**:
    *   `INIT_BY_ACCESS_TOKEN`（默认）：直接托管已有的 Access Token。需提供 `access_token` 和 `expires_at`。
    *   `INIT_BY_CLIENT_ID_SECRET_ID`：通过浏览器授权流程获取 Token。需提供 `refresh` 和 `authorization` 对象。
*   **provider**: OAuth 协议适配类型。钉钉 DWS 显式填写 `dingtalk`，通用 OAuth 填写 `standard`。
*   **refresh**: 包含 `client_id`、`token_endpoint`、`token_endpoint_auth` 等刷新材料。若省略整个 `refresh` 对象，则不启用自动刷新。
*   **authorization**: 仅在首次浏览器授权时使用，包含 `authorization_endpoint`、`scope` 等。

> **注意**：
> 1. 敏感值（如 `secret_value`, `access_token`, `refresh_token`, `client_secret`）仅在写入时传入，响应中**不会返回**。
> 2. `expires_at` 字段必须严格遵循 RFC 3339 格式，否则校验失败。
> 3. 对于钉钉 DWS (`provider=dingtalk`) 且使用浏览器授权模式时，`token_endpoint_auth.type` 必须为 `client_secret_post`，且不支持传入 `refresh.scope`、`resource` 等字段。

## 使用方式

### 1. 创建 Credential
调用 `POST /vaults/{vault_id}/credentials`。
*   **环境变量示例**：传入 `type: "environment_variable"` 和 `secret_value`。
*   **OAuth 托管示例**：传入 `type: "env_oauth"`, `mode: "INIT_BY_ACCESS_TOKEN"` 以及对应的 Token 和过期时间。
*   **OAuth 授权示例**：传入 `mode: "INIT_BY_CLIENT_ID_SECRET_ID"` 及 `authorization` 配置，响应中将返回 `authorization_url` 供用户跳转授权。

具体请求结构参见 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)。

### 2. 查询与列出
*   **获取详情**：`GET /vaults/{vault_id}/credentials/{credential_id}`。返回脱敏后的 Credential 对象，包含当前状态（如 `active`, `waiting_auth`, `REAUTH_REQUIRED` 等）。
*   **分页列表**：`GET /vaults/{vault_id}/credentials`。支持 `limit`（最大 100）、`page`（游标）和 `include_archived` 参数。

详见 [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) 和 [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md)。

### 3. 更新 Credential
调用 `POST /vaults/{vault_id}/credentials/{credential_id}`。
*   **不可变字段**：`auth.type` 和 `auth.secret_name` 无法修改。
*   **增量更新逻辑**：
    *   省略 `auth.access_token` 保留原值；显式传空字符串会被拒绝。
    *   提交新的 `refresh` 对象时，需确保 `client_id` 和 `token_endpoint` 与原值一致（除非是首次添加）。
    *   **重要**：`refresh` 对象不是任意子字段的独立 PATCH。如果希望保留原有的 `expires_at`、`scope` 等字段，必须在更新请求中重新传入这些值，否则它们可能被重置或移除。

更新规则详解见 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)。

### 4. 归档与删除
*   **归档**：`POST .../archive`。状态变为 `archived`，不再注入会话，但数据仍可查询。
*   **删除**：`DELETE .../{credential_id}`。逻辑删除，不可恢复。

## 限制与注意事项

1.  **状态流转**：OAuth 凭证在授权过程中会经历 `waiting_auth` -> `authorizing` -> `active` 或 `auth_failed` 等状态。若 Token 过期且刷新失败，状态可能变为 `REAUTH_REQUIRED`，此时需引导用户重新授权。
2.  **并发冲突**：创建时若 `secret_name` 已存在，返回 409 错误。更新时若发生并发修改冲突，也可能返回 409。
3.  **网络策略安全**：务必精确配置 `allowed_hosts`。虽然支持 `*`，但建议仅开放必要的域名，以防止密钥被发送到非预期的第三方服务。
4.  **历史兼容性**：部分早期创建的 Credential 可能没有 `status` 字段，处理时需做好空值判断。

## 来源文档

- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)


