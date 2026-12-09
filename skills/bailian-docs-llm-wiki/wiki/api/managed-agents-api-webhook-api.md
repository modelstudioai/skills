# managed agents api webhook api

Webhook API 用于管理 Managed Agents 的事件回调端点，支持创建、查询、更新、删除以及启用/停用、测试、密钥重置和投递事件查询。平台在订阅事件发生时向配置的回调 URL 发起 POST 请求，接收端通过 HMAC-SHA256 验签后按资源 ID 查询最新状态即可。每个 Workspace 最多创建 20 个 Webhook，支持 32 种具名事件，不支持通配订阅。

## 接口总览

| 操作 | 方法与端点 | 说明 |
|------|-----------|------|
| 创建 | `POST /webhook_endpoints` | 配置回调 URL 与订阅事件，返回 Signing Secret |
| 查询详情 | `GET /webhook_endpoints/{id}` | 获取单个 Webhook 详情（不含 Secret） |
| 列表 | `GET /webhook_endpoints` | 列出当前工作区全部未删除的 Webhook，不分页 |
| 更新 | `PUT /webhook_endpoints/{id}` | 更新回调 URL、订阅事件、描述；缺省字段保持不变 |
| 删除 | `DELETE /webhook_endpoints/{id}` | 不可恢复；已有投递事件保留 7 天可查 |
| 启用 | `POST /webhook_endpoints/{id}/enable` | 重新启用，不补发禁用期间事件 |
| 停用 | `POST /webhook_endpoints/{id}/disable` | 停止投递，取消尚未投递的事件 |
| 测试 | `POST /webhook_endpoints/{id}/test` | 发送 `webhook.test` 事件验证连通性，不重试 |
| 重置密钥 | `POST /webhook_endpoints/{id}/reset_secret` | 旧密钥立即失效，新密钥仅本次响应返回 |
| 查询事件 | `GET /webhook_endpoints/{id}/events` | 分页查询最近 7 天的投递记录 |

所有接口使用 Bearer Token 鉴权（`Authorization: Bearer $DASHSCOPE_API_KEY`），基础地址为 `$AGENTSTUDIO_URL`。详见 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md)。

## 支持的事件类型

共 32 个具名事件，按资源分类如下：

| 分类 | 事件 |
|------|------|
| Session 管控面 | `session.created`、`session.updated`、`session.archived`、`session.deleted` |
| Session 运行状态 | `session.status_run_started`、`session.status_idled`、`session.status_terminated` |
| Session Thread | `session.thread_created`、`session.thread_run_started`、`session.thread_idled`、`session.thread_terminated` |
| Agent | `agent.created`、`agent.updated`、`agent.archived` |
| Deployment | `deployment.created`、`deployment.updated`、`deployment.archived`、`deployment.paused`、`deployment.unpaused` |
| Deployment Run | `deployment_run.started`、`deployment_run.failed`、`deployment_run.succeeded` |
| Environment | `environment.created`、`environment.updated`、`environment.archived`、`environment.deleted` |
| Vault | `vault.created`、`vault.archived`、`vault.deleted` |
| Vault Credential | `vault_credential.created`、`vault_credential.archived`、`vault_credential.deleted` |

完整事件定义参见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)。

## 关键参数

### 创建请求体

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `url` | string | 是 | 回调地址，允许 HTTP/HTTPS，端口不限；私网、回环、链路本地和保留地址被拒绝 |
| `events` | array\<string\> | 是 | 订阅的具名事件类型数组 |
| `description` | string | 否 | 描述，最长 256 字符 |

### 核心响应字段

| 字段 | 说明 |
|------|------|
| `id` | Webhook ID，格式 `wep_<ULID>` |
| `status` | `ACTIVE` 或 `DISABLED` |
| `disabled_reason` | 禁用原因（手动禁用为 `MANUAL`），未禁用时 `null` |
| `consecutive_fail` | 当前连续失败次数 |
| `signing_secret` | 验签密钥，格式 `whsec_` + Base64 文本；**仅在创建和重置响应中返回** |

详细字段定义见 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) 和 [查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md)。

## 回调契约与验签

### 请求格式

平台向回调地址发起 **POST** 请求，关键请求头：

```http
Content-Type: application/json
User-Agent: Bailian-ManagedAgent-Webhook/1.0
webhook-id: whe_<ULID>          # 事件 ID，用于幂等去重
webhook-timestamp: 1785810621   # Unix 秒级时间戳，每次投递重新生成
webhook-signature: v1,<Base64_HMAC_SHA256>
```

### 事件信封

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

事件正文**不携带资源完整内容**，仅含资源标识。接收方需根据 `data.id` 调用对应 GET 接口查询最新状态。Thread 事件额外携带 `data.session_thread_id`。

### 签名验证算法

```text
signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body
secret_bytes   = Base64Decode(signing_secret去掉"whsec_"前缀)
signature      = Base64(HMAC-SHA256(secret_bytes, UTF8(signed_content)))
```

Python 示例：

```python
import base64, hashlib, hmac, time

secret_bytes = base64.b64decode(secret[len("whsec_"):])

def verify(raw_body: bytes, webhook_id: str, timestamp: str, sig_header: str) -> bool:
    if abs(time.time() - int(timestamp)) > 300:
        return False
    version, signature = sig_header.split(",", 1)
    if version != "v1":
        return False
    payload = f"{webhook_id}.{timestamp}.".encode() + raw_body
    expected = base64.b64encode(
        hmac.new(secret_bytes, payload, hashlib.sha256).digest()
    ).decode()
    return hmac.compare_digest(signature, expected)
```

> **注意**：必须对未经解析的原始请求体（raw body）验签，再做 JSON 反序列化。任何在验签前对正文的重编码都会导致签名不匹配。Node.js 中应使用 `express.raw()` 而非 `express.json()`。

完整验签示例（含 Node.js）参见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)。

## 重试与投递保证

| 接收端响应 | 平台行为 |
|-----------|---------|
| 2xx | 成功，不重试 |
| 3xx | 不跟随重定向，**立即禁用** Webhook |
| 408 / 425 / 429 | 进入重试 |
| 其他 4xx | 最终失败，不重试 |
| 5xx | 进入重试 |
| 连接/读写超时 | 进入重试 |
| HTTPS 证书校验失败 | **立即禁用** Webhook |
| DNS 解析到私网/保留地址 | **立即禁用** Webhook |

- **重试策略**：首次失败后最多再重试 3 次（间隔 10s → 30s → 60s），共 4 次网络请求。
- **自动禁用**：连续 20 个业务事件最终失败后自动禁用。
- **幂等**：同一事件可能多次投递，始终使用相同 `event.id`（即 `webhook-id` 头），按此去重。
- **无序**：事件可能乱序到达，排序用 `created_at`，最终状态以资源查询为准。
- **响应时限**：接收端应在 **5 秒内**返回状态码。

## 使用方式

### 典型流程

1. **创建 Webhook**：指定回调 URL 和订阅事件，保存返回的 `signing_secret`。
2. **实现接收端**：按回调契约验签、解析事件信封、按 `data.id` 查询资源状态。
3. **测试连通性**：调用 [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) 接口验证。
4. **运维管理**：通过启用/停用控制投递，通过 [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) 轮换密钥。

### 创建示例

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/managedagent/webhooks",
    "events": ["session.status_idled", "session.thread_terminated"],
    "description": "生产环境会话事件"
  }'
```

### 查询投递事件

```bash
curl "$AGENTSTUDIO_URL/webhook_endpoints/wep_xxx/events?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

支持游标分页（`page` 参数传上一页返回的 `next_page`），每页 1～100 条，默认 20。详见 [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md)。

## 限制与注意事项

- **数量限制**：每个 Workspace 最多 20 个 Webhook。
- **Secret 一次性返回**：`signing_secret` 仅在创建和重置响应中返回，后续查询不再返回，务必妥善保存。
- **事件保留期**：投递事件保留 7 天，超期不可查询；Webhook 删除后已有事件仍可在保留期内查询。
- **不支持通配订阅**：`events` 必须逐一列出具名事件，不支持 `*`。
- **回调地址限制**：禁止私网、回环、链路本地和保留地址；不跟随重定向。
- **启用不补发**：重新启用 Webhook 不会补发禁用期间产生的事件。
- **测试不影响计数**：`webhook.test` 不重试、不保存投递记录、不影响连续失败计数；但 3xx 或安全校验失败仍会触发禁用。
- **更新语义**：`PUT` 更新时 `events` 字段为整体替换，非增量追加；字段缺省表示保持不变。

## 来源文档

- [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-api)
- [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-callback)
- [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-create)
- [查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-get)
- [查询 Webhook 列表](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list)
- [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-update)
- [启用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-enable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-enable)
- [禁用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-disable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-disable)
- [删除 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-delete)
- [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-test)
- [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list-events)
- [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-reset-secret)


