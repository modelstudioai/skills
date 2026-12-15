# managed agents api webhook api

Managed Agents API 的 Webhook 功能允许开发者订阅平台事件（如 Session、Agent、Deployment 状态变更），并通过 HTTP POST 请求将通知实时投递至指定的回调地址。该机制支持完整的生命周期管理，包括创建、更新、启用/禁用、测试及密钥重置，确保事件接收的安全性与可靠性。

## 核心功能与接口概览

Webhook API 提供了一组 RESTful 接口用于管理回调端点。每个 Workspace 最多可创建 20 个 Webhook。主要操作包括：

*   **CRUD 操作**：创建 (`POST /webhook_endpoints`)、查询详情 (`GET /webhook_endpoints/{id}`)、列出所有 (`GET /webhook_endpoints`)、更新 (`PUT /webhook_endpoints/{id}`) 和删除 (`DELETE /webhook_endpoints/{id}`)。
*   **状态控制**：启用 (`POST .../enable`) 和禁用 (`POST .../disable`) Webhook。
*   **调试与维护**：发送测试事件 (`POST .../test`)、重置签名密钥 (`POST .../reset_secret`) 以及查询历史投递记录 (`GET .../events`)。

详细接口定义请参考 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md)。

## 关键参数与配置

### 创建与更新参数

在创建或更新 Webhook 时，需指定以下核心字段：

| 参数 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `url` | string | 是 | 回调地址。仅支持 HTTP/HTTPS，端口不限。**禁止**使用私网 IP、回环地址、链路本地地址及保留地址。 |
| `events` | array<string> | 是 | 订阅的事件列表。不支持通配符 `*`，必须显式指定具名事件。 |
| `description` | string | 否 | 描述信息，最长 256 字符。 |

具体创建流程及响应结构详见 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md)。

### 支持的事件类型

平台目前支持 32 种具名事件，涵盖 Session、Agent、Deployment、Environment 和 Vault 等资源的管控面与运行状态变化。例如：
*   **Session**: `session.created`, `session.updated`, `session.status_idled`, `session.thread_terminated` 等。
*   **Agent**: `agent.created`, `agent.updated`, `agent.archived`。
*   **Deployment**: `deployment.paused`, `deployment_run.succeeded` 等。

完整的事件列表及信封结构定义见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)。

## 回调处理与安全验证

当订阅的事件发生时，平台向配置的 `url` 发起 POST 请求。接收端必须正确处理验签、幂等性及重试逻辑。

### 1. 签名验证 (HMAC-SHA256)

为确保请求来源可信，平台在请求头中携带签名信息。接收端需执行以下步骤：

1.  **获取原始 Body**：**必须**在 JSON 解析前读取未经修改的原始请求体（Raw Body）。任何预处理（如格式化、重新序列化）都会导致验签失败。
2.  **构建签名原文**：
    ```text
    signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body
    ```
3.  **计算 HMAC**：
    *   从环境变量或存储中获取 `signing_secret`（格式为 `whsec_<Base64>`）。
    *   去掉 `whsec_` 前缀，对剩余部分进行 Base64 解码得到密钥字节。
    *   使用 SHA-256 算法计算 HMAC，并将结果 Base64 编码。
4.  **比对签名**：将计算结果与请求头 `webhook-signature` 中的值（去掉 `v1,` 前缀后）进行恒定时间比较。
5.  **校验时间戳**：检查 `webhook-timestamp` 与当前服务器时间的差值是否在 5 分钟以内，以防重放攻击。

> **注意**：Signing Secret 仅在创建 Webhook 或调用重置密钥接口时返回一次，后续查询接口不再返回该字段。请务必妥善保存。

### 2. 事件信封结构

回调请求体包含标准的事件信封：

```json
{
  "type": "event",
  "id": "whe_...", // 事件唯一 ID，用于幂等去重
  "created_at": "ISO8601",
  "data": {
    "id": "sesn_...", // 资源标识
    "type": "session.status_idled", // 事件类型
    "workspace_id": "ws_..."
  }
}
```

对于 Thread 相关事件，`data` 中会额外包含 `session_thread_id`。

### 3. 幂等性与重试策略

*   **幂等处理**：同一事件可能因网络波动被多次投递，但外层 `event.id` 保持不变。接收端应基于此 ID 实现幂等去重。
*   **顺序保证**：不保证事件到达顺序。如需排序，请使用 `created_at` 字段，并以最终查询到的资源状态为准。
*   **重试机制**：
    *   若接收端返回 **2xx**，视为成功，停止重试。
    *   若返回 **408, 425, 429** 或 **5xx**，或发生连接超时，平台将进行重试。首次失败后最多重试 3 次（间隔 10s, 30s, 1min）。
    *   若返回 **3xx** 或 HTTPS 证书/主机名校验失败，平台将**立即禁用**该 Webhook。
    *   默认连续 20 个业务事件最终失败后，Webhook 会被自动禁用。

详细的投递保证与错误码映射关系请查阅 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)。

## 限制与注意事项

1.  **URL 安全限制**：严禁配置内网地址。如果域名解析到私网 IP，连接将被拒绝并可能导致 Webhook 被禁用。
2.  **事件保留期**：投递事件记录仅保留 **7 天**。超过期限后无法通过 `GET /webhook_endpoints/{id}/events` 查询。即使 Webhook 被删除，已产生的投递记录在 7 天内仍可查询。
3.  **测试行为**：调用 `POST .../test` 接口会发送一个 `webhook.test` 事件。该测试请求**不重试**，且不影响连续失败计数，但同样遵循安全校验规则（如 3xx 会导致禁用）。
4.  **密钥轮换**：若怀疑密钥泄露，可通过 `POST .../reset_secret` 生成新密钥。新密钥生效后，旧密钥立即失效，需同步更新接收端的验签配置。
5.  **分页查询**：查询事件列表 (`GET .../events`) 支持分页，默认每页 20 条，最大 100 条。使用 `next_page` 游标进行翻页。

关于如何查询具体的投递记录和状态，请参考 [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md)。

## 来源文档

- [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-api)
- [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-callback)
- [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-create)
- [查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-get)
- [查询 Webhook 列表](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list)
- [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-update)
- [删除 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-delete)
- [启用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-enable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-enable)
- [禁用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-disable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-disable)
- [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-test)
- [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-reset-secret)
- [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list-events)


