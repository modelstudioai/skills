# managed agents api webhook api

Managed Agents API 的 Webhook 功能允许开发者订阅平台事件（如 Session、Agent、Deployment 状态变更），并通过 HTTP POST 请求将事件通知投递至指定的回调地址。该机制支持 HMAC-SHA256 签名验证以确保安全性，并提供完整的生命周期管理接口，包括创建、更新、启用/禁用及密钥重置等操作。

## 核心功能与操作

Webhook API 提供了一组 RESTful 接口用于管理 Webhook 端点及其关联的事件投递行为。主要操作包括：

*   **资源管理**：创建、查询、更新、删除 Webhook 端点。
*   **状态控制**：手动启用或停用 Webhook。
*   **安全维护**：重置 Signing Secret（验签密钥）。
*   **调试与监控**：发送测试事件、查询历史投递记录。

详细的操作指南可参考 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) 总览文档。

### 支持的订阅事件

Webhook 仅支持具名事件订阅，不支持通配符（如 `*`）。目前支持以下 32 个事件类型，涵盖会话管控、运行状态、线程管理及基础设施组件：

| 分类 | 事件名称 |
| :--- | :--- |
| **Session 管控面** | `session.created`, `session.updated`, `session.archived`, `session.deleted` |
| **Session 运行状态** | `session.status_run_started`, `session.status_idled`, `session.status_terminated` |
| **Session Thread** | `session.thread_created`, `session.thread_run_started`, `session.thread_idled`, `session.thread_terminated` |
| **Agent** | `agent.created`, `agent.updated`, `agent.archived` |
| **Deployment** | `deployment.created`, `deployment.updated`, `deployment.archived`, `deployment.paused`, `deployment.unpaused` |
| **Deployment Run** | `deployment_run.started`, `deployment_run.failed`, `deployment_run.succeeded` |
| **Environment** | `environment.created`, `environment.updated`, `environment.archived`, `environment.deleted` |
| **Vault & Credential** | `vault.created`, `vault.archived`, `vault.deleted`, `vault_credential.created`, `vault_credential.archived`, `vault_credential.deleted` |

> **注意**：Thread 相关事件（如 `session.thread_idled`）在载荷中会额外携带 `session_thread_id` 字段，而 `data.id` 仍指向所属的 Session ID。具体结构请参见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)。

## 关键参数与配置

### 创建 Webhook

通过 `POST /webhook_endpoints` 创建 Webhook。每个 Workspace 最多允许创建 20 个 Webhook。

**必填参数：**
*   `url` (string): 回调地址。必须为公网可达的 HTTP 或 HTTPS 地址。**禁止**使用私网 IP、回环地址（127.0.0.1）、链路本地地址或保留地址。
*   `events` (array<string>): 订阅的事件列表。

**可选参数：**
*   `description` (string): 描述信息，最长 256 字符。

**响应关键字段：**
*   `id`: Webhook ID (`wep_<ULID>`)。
*   `signing_secret`: 验签密钥 (`whsec_<Base64>`)。**仅在创建和重置时返回一次**，后续查询不再显示，请务必妥善保存。

更多细节请参考 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md)。

### 更新与删除

*   **更新** (`PUT /webhook_endpoints/{id}`): 支持修改 `url`、`events` 和 `description`。若传入新 URL，系统将重新进行安全校验。
*   **删除** (`DELETE /webhook_endpoints/{id}`): 删除后不再投递新事件，已产生但未投递的事件将被取消。但在 7 天保留期内，历史投递记录仍可通过查询接口获取。

## 回调处理与安全验证

接收方需按照严格的契约处理入站请求，重点在于签名验证和幂等性处理。

### 1. 签名验证算法

平台使用 HMAC-SHA256 对请求体进行签名。接收方必须在解析 JSON 之前，使用原始字节流（Raw Body）进行验签。

**验签步骤：**
1.  从环境变量或配置中获取 `signing_secret`，去除 `whsec_` 前缀后进行 Base64 解码得到密钥字节。
2.  构造签名原文：`signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body`。
    *   `webhook-id`: 来自请求头 `webhook-id`。
    *   `webhook-timestamp`: 来自请求头 `webhook-timestamp`。
    *   `raw_body`: 未经任何修改的 HTTP 请求体字节。
3.  计算期望签名：`expected_signature = Base64(HMAC-SHA256(secret_bytes, UTF8(signed_content)))`。
4.  比较期望签名与请求头 `webhook-signature` 中的值（格式为 `v1,<signature>`）。
5.  **时间戳校验**：确保 `webhook-timestamp` 与当前服务器时间差不超过 5 分钟，以防重放攻击。

Python 验签示例逻辑如下：

```python
import base64
import hmac
import hashlib

def verify_webhook(raw_body: bytes, webhook_id: str, timestamp: str, signature_header: str, secret: str) -> bool:
    # 1. 处理密钥
    secret_bytes = base64.b64decode(secret[len("whsec_"):])
    
    # 2. 构造签名原文
    signed_payload = f"{webhook_id}.{timestamp}.".encode() + raw_body
    
    # 3. 计算签名
    expected = base64.b64encode(
        hmac.new(secret_bytes, signed_payload, hashlib.sha256).digest()
    ).decode()
    
    # 4. 提取并比较签名
    version, signature = signature_header.split(",", 1)
    return hmac.compare_digest(signature, expected)
```

### 2. 事件信封结构

回调请求体为 JSON 格式，包含外层元数据和内层数据载荷：

```json
{
  "type": "event",
  "id": "whe_01JXX8JY9BBM4BK4C2P7K3M3ZR",
  "created_at": "2026-08-06T10:30:21.123Z",
  "data": {
    "id": "sesn_xxx",
    "type": "session.status_idled",
    "workspace_id": "ws_xxx"
  }
}
```

*   **重要原则**：事件正文仅携带资源标识（`data.id`），不携带资源的完整最新状态。接收方应根据 `data.id` 调用对应的 GET 接口查询资源的最新状态。

### 3. 重试与幂等性

*   **重试策略**：业务事件首次失败后，最多重试 3 次（间隔分别为 10s, 30s, 1min）。若连续 20 个业务事件最终失败，Webhook 将被自动禁用。
*   **幂等去重**：同一事件的所有投递尝试使用相同的 `event.id`（即请求头中的 `webhook-id`）。接收方应基于此 ID 实现幂等处理，避免重复消费。
*   **顺序保证**：不保证事件到达的顺序。如需排序，请使用 `created_at` 字段，并以资源查询结果为准。

## 限制与注意事项

1.  **Signing Secret 保密**：Secret 仅在创建和重置时明文返回。一旦丢失，只能通过调用 [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) 生成新密钥，这会导致旧密钥立即失效，需同步更新所有接收端的配置。
2.  **网络连通性**：回调地址必须是公网可达的。如果域名解析到私网 IP 或 HTTPS 证书校验失败，平台将立即禁用该 Webhook 且不进行重试。
3.  **响应要求**：接收端应在 5 秒内返回 HTTP 状态码。
    *   `200-299`: 成功。
    *   `300-399`: 视为错误，不跟随重定向，直接禁用 Webhook。
    *   `400-499` (除特定重试码外): 视为客户端错误，不重试。
    *   `500-599` 或超时: 触发重试机制。
4.  **测试行为**：调用 `POST /webhook_endpoints/{id}/test` 发送的是 `webhook.test` 事件。该测试请求**不重试**，且不影响连续失败计数，但同样遵循安全校验规则（如 3xx 或证书错误会导致禁用）。
5.  **数据保留**：投递事件记录仅保留 7 天，超期后无法通过 [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) 接口获取。

## 来源文档

- [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-api)
- [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-callback)
- [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-create)
- [查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-get)
- [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-update)
- [查询 Webhook 列表](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list)
- [禁用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-disable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-disable)
- [删除 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-delete)
- [启用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-enable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-enable)
- [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list-events)
- [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-test)
- [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-reset-secret)


