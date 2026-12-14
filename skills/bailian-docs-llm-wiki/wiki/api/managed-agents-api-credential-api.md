# managed agents api credential api

Credential API 用于在 Managed Agents 的 Vault（保险箱）中管理敏感密钥，支持静态环境变量和 OAuth 令牌两种认证类型。通过该接口，开发者可以安全地存储、更新及归档第三方服务的访问凭证，并在 Agent 会话运行时按需注入，同时确保敏感信息在响应中脱敏。

## 核心功能与认证类型

Credential 主要支持两种 `auth.type`，均通过环境变量形式注入到 Agent 会话中：

1.  **environment_variable**：静态密钥模式。适用于 API Key、Secret 等长期有效的固定凭证。
2.  **env_oauth**：OAuth 托管模式。适用于需要定期刷新的 Access Token，支持自动刷新机制或浏览器授权流程。

> **注意**：无论哪种类型，`secret_value`、`access_token`、`refresh_token` 和 `client_secret` 等敏感字段仅在创建或更新时写入，所有读取接口（获取、列出）的响应中均不返回这些明文值。

## 关键参数说明

### 通用必填参数

*   **vault_id** (Path): 所属保险箱 ID，格式为 `vlt_xxx`。
*   **auth.secret_name**: 注入到会话中的环境变量名称。需满足正则 `^[a-zA-Z][a-zA-Z0-9_]*$`（字母开头，仅含字母、数字、下划线）。**创建后不可修改**。
*   **auth.networking.allowed_hosts**: 允许替换真实密钥的目标域名列表。只有发往这些域名的请求才会被注入密钥，防止泄露。支持通配符（如 `*.example.com`），最多 10 个。
*   **auth.injection_location.header**: 固定传 `true`，表示密钥将替换 HTTP 请求头中的占位符。目前不支持替换请求体或查询参数。

### OAuth 特有参数 (`type=env_oauth`)

根据初始化方式不同，分为两种模式：

#### 1. INIT_BY_ACCESS_TOKEN (默认)
直接托管已有的 Access Token。
*   **access_token**: 必填，初始令牌。
*   **expires_at**: 必填，RFC 3339 格式的到期时间。
*   **refresh**: 可选配置对象，包含 `client_id`、`token_endpoint`、`token_endpoint_auth` 等，用于启用自动刷新。若省略整个 `refresh` 对象，则不启用自动刷新。

#### 2. INIT_BY_CLIENT_ID_SECRET_ID
通过浏览器授权流程获取 Token（首次创建时触发）。
*   **authorization**: 必填，包含 `authorization_endpoint`、`scope` 等。
*   **refresh**: 必填，包含客户端认证信息。
*   **provider**: 指定 OAuth 协议适配类型，如 `standard` 或 `dingtalk`。钉钉场景下部分参数有特定限制（见下文注意事项）。

详细参数定义请参考 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)。

## 使用方式

所有操作均需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 头部。

### 1. 创建 Credential
**Endpoint**: `POST /vaults/{vault_id}/credentials`

示例（静态密钥）：
```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "第三方 API 密钥",
    "auth": {
      "type": "environment_variable",
      "secret_name": "API_KEY",
      "secret_value": "sk-xxxx",
      "networking": { "allowed_hosts": ["api.example.com"] },
      "injection_location": { "header": true }
    }
  }'
```

### 2. 获取与列出
*   **获取详情**: `GET /vaults/{vault_id}/credentials/{credential_id}`
*   **分页列出**: `GET /vaults/{vault_id}/credentials?limit=20&page=cursor`
    *   支持 `include_archived=true` 查询已归档凭证。
    *   响应中包含 `status` 字段，用于判断凭证是否可用（如 `active`, `waiting_auth`, `REAUTH_REQUIRED`）。

### 3. 更新 Credential
**Endpoint**: `POST /vaults/{vault_id}/credentials/{credential_id}`

*   **不可变字段**: `auth.type` 和 `auth.secret_name` 无法修改。
*   **增量更新逻辑**: 
    *   省略 `auth.access_token` 保留原值；显式传空字符串会被拒绝。
    *   提交 `refresh` 对象时，必须提供完整的 `client_id`、`token_endpoint` 和 `token_endpoint_auth`，系统不会递归合并子字段。
    *   若要移除刷新配置，需显式传入 `"refresh": null`。

具体更新规则详见 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)。

### 4. 归档与删除
*   **归档**: `POST /vaults/{vault_id}/credentials/{credential_id}/archive`
    *   归档后凭证不再注入会话，但数据保留，状态变为 `archived`。
*   **删除**: `DELETE /vaults/{vault_id}/credentials/{credential_id}`
    *   逻辑删除，不可恢复。

## 限制与注意事项

1.  **唯一性约束**: 同一 Vault 内 `secret_name` 不能重复，否则创建或更新时返回 `409 Conflict`。
2.  **钉钉 DWS 特殊限制**:
    *   当 `provider=dingtalk` 且使用 `INIT_BY_CLIENT_ID_SECRET_ID` 模式时：
        *   `token_endpoint_auth.type` 必须为 `client_secret_post`。
        *   `pkce_enabled` 必须为 `false`（或不传），传 `true` 会被拒绝。
        *   不支持传入 `refresh.scope`、`refresh.resource` 和 `authorization.resource`。
        *   `authorization.scope` 省略时默认为 `openid corpid`。
3.  **状态流转**:
    *   OAuth 首次浏览器授权创建后，状态通常为 `waiting_auth`，需用户完成扫码后变为 `active`。
    *   若 Token 过期且刷新失败，状态可能变为 `REAUTH_REQUIRED`，此时需重新发起授权流程。
4.  **网络策略安全性**: `allowed_hosts` 是防止密钥泄露的关键防线。建议严格限制为实际调用的 API 域名，避免使用 `*` 全量匹配。
5.  **错误处理**: 
    *   `400`: 参数校验失败（如 OAuth 格式错误、非法域名）。
    *   `401`: API Key 无效。
    *   `404`: Credential 不存在。
    *   `409`: 命名冲突或并发更新冲突。

更多接口概览可参考 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。

## 来源文档

- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)


