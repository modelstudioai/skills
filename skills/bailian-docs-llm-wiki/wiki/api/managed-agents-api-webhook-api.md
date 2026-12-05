# managed agents api webhook api

Webhook API 用于管理 Managed Agents 的事件回调端点，提供创建、查询、更新、删除以及启用/停用、测试、重置签名密钥和投递事件查询等能力。平台在订阅事件发生时向配置的回调 URL 发起 POST 请求，接收端按契约验签后根据 `data.id` 查询资源最新状态。所有接口使用 Bearer Token（DashScope API Key）鉴权，基础路径为 `$AGENTSTUDIO_URL/webhook_endpoints`。

## 支持的事件类型

共 32 个具名事件，**不支持 `*` 或通配订阅**，必须显式列出。完整清单见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)。

| 分类 | 事件 |
| --- | --- |
| Session 管控面 | `session.created`、`session.updated`、`session.archived`、`session.deleted` |
| Session 运行状态 | `session.status_run_started`、`session.status_idled`、`session.status_terminated` |
| Session Thread | `session.thread_created`、`session.thread_run_started`、`session.thread_idled`、`session.thread_terminated` |
| Agent | `agent.created`、`agent.updated`、`agent.archived` |
| Deployment | `deployment.created`、`deployment.updated`、`deployment.archived`、`deployment.paused`、`deployment.unpaused` |
| Deployment Run | `deployment_run.started`、`deployment_run.failed`、`deployment_run.succeeded` |
| Environment | `environment.created`、`environment.updated`、`environment.archived`、`environment.deleted` |
| Vault | `vault.created`、`vault.archived`、`vault.deleted` |
| Vault Credential | `vault_credential.created`、`vault_credential.archived`、`vault_credential.deleted` |

另有 `webhook.test` 由测试接口触发，不属于可订阅事件。

## 接口一览

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /webhook_endpoints` | 配置回调 URL 与订阅事件，返回 Signing Secret |
| 获取详情 | `GET /webhook_endpoints/{id}` | 不返回 Signing Secret |
| 列表 | `GET /webhook_endpoints` | 当前 Workspace 全部未删除项，不分页 |
| 更新 | `PUT /webhook_endpoints/{id}` | 字段缺省表示保持不变 |
| 删除 | `DELETE /webhook_endpoints/{id}` | 不可恢复 |
| 启用 | `POST /webhook_endpoints/{id}/enable` | 请求体为空 |
| 停用 | `POST /webhook_endpoints/{id}/disable` | 请求体为空，`disabled_reason` 为 `MANUAL` |
| 测试 | `POST /webhook_endpoints/{id}/test` | 同步投递一次 `webhook.test` |
| 重置密钥 | `POST /webhook_endpoints/{id}/reset_secret` | 旧密钥立即失效 |
| 查询事件 | `GET /webhook_endpoints/{id}/events` | 游标分页，保留 7 天 |

各操作的完整参数与错误码参见 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) 及其子页面。

## 关键参数

### 创建请求体

来自 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md)：

- `url`（string，必填）：回调地址，允许 HTTP/HTTPS，端口不限，可用域名或公网 IP；私网、回环、链路本地和保留地址会被拒绝。
- `events`（array\<string\>，必填）：具名事件类型数组。
- `description`（string，可选）：最长 256 字符。

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "生产环境会话事件",
    "url": "https://example.com/managedagent/webhooks",
    "events": ["session.updated", "session.status_idled", "session.thread_terminated"]
  }'
```

### 核心响应字段

- `id`：`wep_<ULID>`
- `status`：`ACTIVE` 或 `DISABLED`；新建即为 `ACTIVE`
- `disabled_reason`：禁用原因，未禁用时为 `null`
- `consecutive_fail`：连续失败计数，新建为 0
- `last_success_at` / `last_failure_at`：最近成功/失败投递时间
- `signing_secret`：`whsec_` + 标准 Base64，**仅在创建和重置响应中返回**

### 更新语义

[更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md) 中 `events` 是整体替换而非增量合并；`description` 传 `null` 或空字符串表示清空，字段缺省才是保持不变；传入 `url` 会重新做地址安全校验。

### 事件查询分页

[查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) 支持 `limit`（默认 20，范围 1～100）与 `page`（不透明游标，首页不传，后续传上一页的 `next_page`）。结果按 `event_id` 倒序，每条记录附带 `delivery` 对象（`status`、`attempt_count`、`delivery_at`、`finish_at`、`failure_reason`）。

## 接收端实现

### 请求头

| 请求头 | 说明 |
| --- | --- |
| `Content-Type` | `application/json` |
| `User-Agent` | `Bailian-ManagedAgent-Webhook/1.0` |
| `webhook-id` | 外层 `event.id`（`whe_<ULID>`），用于幂等去重 |
| `webhook-timestamp` | 本次投递生成的 Unix 秒级时间戳，每次重试重新生成 |
| `webhook-signature` | `v1,` + Base64(HMAC-SHA256) |

### 验签算法

```text
signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body
secret_bytes   = Base64Decode(RemovePrefix(signing_secret, "whsec_"))
signature      = Base64(HMAC-SHA256(secret_bytes, UTF8(signed_content)))
```

要点：

1. `webhook-id` 取外层 `event.id`，不是 Webhook 配置的 `wep_...` ID。
2. 去掉 `whsec_` 前缀后再 Base64 解码得到密钥字节，不能把完整字符串直接当 HMAC key。
3. **必须对未经解析的原始请求体验签**，再做 JSON 反序列化（如 Express 需用 `express.raw()`）。
4. 时间戳偏差控制在 5 分钟内，签名比较使用恒定时间比较函数。

Python 参考实现：

```python
import base64, hashlib, hmac, os, time

secret_bytes = base64.b64decode(os.environ["AGENT_WEBHOOK_SECRET"][len("whsec_"):])

def verify_webhook(raw_body: bytes, webhook_id: str, timestamp: str, signature_header: str) -> bool:
    try:
        if abs(time.time() - int(timestamp)) > 300:
            return False
        version, signature = signature_header.split(",", 1)
        if version != "v1":
            return False
        signed_payload = f"{webhook_id}.{timestamp}.".encode() + raw_body
        expected = base64.b64encode(
            hmac.new(secret_bytes, signed_payload, hashlib.sha256).digest()
        ).decode()
        return hmac.compare_digest(signature, expected)
    except (TypeError, ValueError):
        return False
```

### 事件信封

事件正文只携带资源标识，不含完整内容，需按 `data.id` 调用对应资源的 GET 接口获取最新状态。

```json
{
  "type": "event",
  "id": "whe_01JXX8JY9BBM4BK4C2P7K3M3ZR",
  "created_at": "2026-08-06T10:30:21.123Z",
  "data": {
    "id": "sesn_xxx",
    "type": "session.thread_idled",
    "workspace_id": "ws_xxx",
    "session_thread_id": "sthread_xxx"
  }
}
```

Thread 类事件中 `data.id` 是 Session 标识，`data.session_thread_id` 才是 Thread 标识；Vault Credential 事件额外携带 `data.vault_id`。

### 响应与重试策略

接收端应在 **5 秒内**返回状态码，无需响应体。

| 接收端响应或错误 | 平台行为 |
| --- | --- |
| 2xx | 成功，不再重试 |
| 3xx | 不跟随重定向，不重试，立即禁用 Webhook |
| 408 / 425 / 429 | 失败并重试 |
| 其他 4xx | 最终失败，不重试 |
| 5xx | 失败并重试 |
| DNS/连接/读写超时 | 失败并重试 |
| HTTPS 证书或主机名校验失败 | 不重试，立即禁用 |
| 解析到私网或保留地址 | 禁止连接，立即禁用 |

首次失败后最多再重试 3 次，间隔依次为 10 秒、30 秒、1 分钟，合计最多 4 次网络请求。重试时事件正文、外层 `id`、`created_at` 不变，仅时间戳与签名重新生成。

## 限制与注意事项

- **配额**：每个 Workspace 最多 20 个 Webhook。
- **密钥保管**：Signing Secret 只在创建和重置响应中出现一次，查询接口一律不返回，务必落库保存。重置后旧密钥立即失效，后续投递用新密钥签名。
- **自动禁用**：默认连续 20 个业务事件最终失败后自动禁用；3xx 响应与安全校验失败会立即禁用。
- **不补发**：停用/删除后不再投递新事件，已产生未投递的事件被取消；重新启用不会补发禁用期间的事件。
- **至少一次投递**：同一事件可能重复到达，按 `event.id` 幂等去重；不保证顺序，排序用 `created_at`，最终状态以资源查询为准。
- **数据保留**：投递事件保留 7 天，Webhook 删除后历史记录在保留期内仍可查询。
- **测试接口特性**：`webhook.test` 只同步请求一次，不重试、不保存投递记录、不影响连续失败计数；但 3xx 或安全校验失败仍会禁用 Webhook。Webhook 未启用时测试返回 409。

> **注意**：[Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) 概述称"每次投递失败会累计连续失败次数"，而 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) 明确自动禁用条件是"连续 20 个**业务事件最终失败**"（即耗尽 4 次尝试后仍失败）。单次请求失败与事件最终失败不是同一计数口径，实现监控时应以 `delivery.status` 与 `consecutive_fail` 的实际语义为准。

> **注意**：[重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) 将 `404 / 11800005`（failed to reset webhook signing secret）列为唯一错误码，而其他子接口中"资源不存在"统一为 `404 / 11800001`（webhook not found）。集成时不要假设所有 404 都代表 Webhook 不存在。

> **注意**：回调契约文档中的 Node.js 验签示例在原文中被截断（`split(",",` 之后缺失），无法直接复制使用，请参考上文 Python 实现自行补全。

## 来源文档

- [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-api)
- [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-create)
- [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-callback)
- [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-update)
- [查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-get)
- [查询 Webhook 列表](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list)
- [删除 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-delete)
- [启用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-enable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-enable)
- [禁用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-disable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-disable)
- [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-test)
- [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list-events)
- [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-reset-secret)


