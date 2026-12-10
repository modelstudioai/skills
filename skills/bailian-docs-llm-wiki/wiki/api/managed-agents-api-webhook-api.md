# managed agents api webhook api

Webhook API 用于管理 Managed Agents 的事件回调端点，支持创建、查询、更新、删除 Webhook，以及启用、停用、测试、重置 Signing Secret 和查询投递事件。平台在订阅事件发生时向配置的回调地址发起 POST 请求，接收端需按契约验签、幂等去重，并根据事件中的资源 ID 查询最新状态。

## 功能范围与接口列表

Webhook API 面向 Workspace 级别的 Webhook Endpoint 管理，不提供通配订阅；`events` 必须填写具名事件类型。完整入口见 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md)。

| 功能 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Webhook | `POST /webhook_endpoints` | 创建回调端点并返回一次性 `signing_secret` |
| 查询详情 | `GET /webhook_endpoints/{id}` | 不返回 Signing Secret |
| 查询列表 | `GET /webhook_endpoints` | 返回当前 Workspace 下全部未删除 Webhook，不分页 |
| 更新 Webhook | `PUT /webhook_endpoints/{id}` | 可更新描述、URL、订阅事件 |
| 删除 Webhook | `DELETE /webhook_endpoints/{id}` | 删除后不再投递新事件 |
| 启用 Webhook | `POST /webhook_endpoints/{id}/enable` | 重新启用被禁用的 Webhook |
| 禁用 Webhook | `POST /webhook_endpoints/{id}/disable` | 手动禁用，`disabled_reason` 为 `MANUAL` |
| 测试 Webhook | `POST /webhook_endpoints/{id}/test` | 发送一次 `webhook.test` 事件 |
| 重置密钥 | `POST /webhook_endpoints/{id}/reset_secret` | 返回新的 Signing Secret |
| 查询事件 | `GET /webhook_endpoints/{id}/events` | 查询最近 7 天投递事件 |

调用前需完成 Managed Agents API 的 Endpoint 与鉴权配置。示例中使用：

```bash
Authorization: Bearer $DASHSCOPE_API_KEY
```

基础地址使用环境变量 `$AGENTSTUDIO_URL`。

## 支持的事件

根据 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)，当前支持以下 32 个具名事件，不支持 `*` 或其他通配订阅。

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

> **注意**：`webhook.test` 是测试接口触发的特殊事件，不属于上述业务事件订阅列表。测试事件不会重试、不保存投递记录，也不影响连续失败计数。

## 关键参数与资源字段

### 创建 Webhook

创建接口详见 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md)。

请求体：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `url` | string | 是 | 回调地址，允许 HTTP 或 HTTPS，端口不限，可用域名或公网 IP |
| `events` | array<string> | 是 | 订阅的具名事件类型数组，不支持通配 |
| `description` | string | 否 | 描述，最长 256 个字符 |

示例：

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "生产环境会话事件",
    "url": "https://example.com/managedagent/webhooks",
    "events": [
      "session.updated",
      "session.status_idled",
      "session.thread_terminated"
    ]
  }'
```

创建成功后返回 Webhook 对象，其中：

- `id`：Webhook ID，格式 `wep_<ULID>`
- `status`：新建后为 `ACTIVE`
- `consecutive_fail`：新建时为 `0`
- `signing_secret`：验签密钥，格式 `whsec_` 加标准 Base64 文本，仅创建成功响应返回

### 更新 Webhook

更新接口使用 `PUT /webhook_endpoints/{id}`，字段缺省表示保持不变：

| 参数 | 行为 |
| --- | --- |
| `description` | `null` 或空字符串表示清空；缺省表示不变 |
| `url` | 传入时重新校验地址合法性 |
| `events` | 传入时替换整个订阅列表；缺省表示不变 |

### Webhook 对象常用字段

| 字段 | 说明 |
| --- | --- |
| `id` | Webhook ID，格式 `wep_<ULID>` |
| `description` | 描述，可为 `null` |
| `url` | 回调 URL |
| `events` | 订阅事件列表 |
| `status` | `ACTIVE` 或 `DISABLED` |
| `disabled_reason` | 禁用原因，未禁用时为 `null` |
| `consecutive_fail` | 当前连续失败次数 |
| `last_success_at` | 最近成功投递时间 |
| `last_failure_at` | 最近失败投递时间 |
| `created_at` / `updated_at` | ISO 8601 时间 |
| `request_id` | 请求唯一标识，排查问题时使用 |

> **注意**：Signing Secret 只在创建和重置成功响应中返回。查询详情、查询列表、更新、启用、禁用等接口均不应依赖返回密钥。

## 回调接收与验签

平台向通过安全校验的 HTTP 或 HTTPS 地址发起 `POST` 请求，不跟随重定向。回调请求头包括：

| 请求头 | 说明 |
| --- | --- |
| `Content-Type` | 固定为 `application/json` |
| `User-Agent` | 固定为 `Bailian-ManagedAgent-Webhook/1.0` |
| `webhook-id` | 外层事件 ID，格式 `whe_<ULID>`，用于幂等去重 |
| `webhook-timestamp` | 本次投递生成的 Unix 秒级时间戳 |
| `webhook-signature` | 签名，格式 `v1,<Base64_HMAC_SHA256>` |

签名算法：

```text
signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body
secret_bytes = Base64Decode(RemovePrefix(signing_secret, "whsec_"))
signature = Base64(HMAC-SHA256(secret_bytes, UTF8(signed_content)))
```

实现要点：

1. `webhook-id` 是事件信封的外层 `id`，不是 Webhook 配置 ID。
2. `signing_secret` 去掉 `whsec_` 前缀后，再按标准 Base64 解码作为 HMAC 密钥。
3. 必须先读取未经修改的原始请求体完成验签，再进行 JSON 反序列化。
4. 校验 `webhook-timestamp` 与当前时间差不超过 5 分钟。
5. 使用恒定时间比较验证签名。

Python 验签示例：

```python
import base64
import hashlib
import hmac
import os
import time

secret = os.environ["AGENT_WEBHOOK_SECRET"]
secret_bytes = base64.b64decode(secret[len("whsec_"):])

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

## 事件信封与资源查询

普通事件正文只携带资源标识和必要上下文，不携带资源完整内容：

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

Thread 事件额外携带 `session_thread_id`：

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

字段语义：

| 字段 | 说明 |
| --- | --- |
| `type` | 固定为 `event` |
| `id` | 事件 ID，同一事件所有投递尝试保持一致 |
| `created_at` | 事件创建时间 |
| `data.id` | 资源标识；Thread 事件中为 Session 标识 |
| `data.type` | 事件类型 |
| `data.workspace_id` | 工作空间 ID |
| `data.session_thread_id` | Thread 事件中的具体 Thread 标识 |
| `data.vault_id` | Vault Credential 事件中携带 |

接收端应根据 `data.id` 调用对应资源的 GET 接口查询最新状态。事件可能重复或乱序到达，最终状态以资源查询结果为准。

## 投递、重试与自动禁用

接收端不需要返回响应体，应在 5 秒内返回状态码。平台按响应或错误决定后续行为：

| 接收端响应或错误 | 平台行为 |
| --- | --- |
| `200～299` | 投递成功，不再重试 |
| `300～399` | 不跟随重定向，不重试，立即禁用当前 Webhook |
| `408`、`425`、`429` | 当前请求失败，进入重试 |
| 其他 `400～499` | 当前投递最终失败，不重试 |
| `500～599` | 当前请求失败，进入重试 |
| 域名解析、连接、写入或读取超时 | 当前请求失败，进入重试 |
| HTTPS 证书校验或主机名校验失败 | 不重试，立即禁用当前 Webhook |
| 域名解析到私网或保留地址 | 禁止建立连接，立即禁用当前 Webhook |

业务事件首次请求失败后最多再重试 3 次，等待时间依次为：

1. 10 秒
2. 30 秒
3. 1 分钟

共最多 4 次真实网络请求。第 4 次仍失败时记录最终失败。默认连续 20 个业务事件最终失败后自动禁用 Webhook。

其他投递语义：

- 同一事件可能多次投递，始终使用相同 `event.id`，接收端需按该 ID 幂等去重。
- 不保证事件顺序；需要排序时使用 `created_at`。
- 投递事件保留 7 天，超过后无法查询。
- 每次投递都会重新生成 `webhook-timestamp`，并使用当前 Signing Secret 计算签名。
- 重试时事件正文、外层 `id` 和 `created_at` 保持不变。

## 测试、启停与密钥重置

### 测试 Webhook

测试接口详见 [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints/wep_01JXX7YQGPRPV1BZXA35QE7WDP/test" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

测试行为：

- 向当前 Webhook 发送一次 `webhook.test` POST 请求。
- 回调地址返回 `2xx` 后接口才返回成功。
- 不重试。
- 不保存投递记录。
- 不影响连续失败计数。
- `3xx` 或安全校验失败仍会按安全规则禁用当前 Webhook。
- Webhook 未启用时返回 `409`。

### 禁用与启用

禁用：

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints/{id}/disable" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

启用：

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints/{id}/enable" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

注意事项：

- 禁用后不再投递新事件。
- 已产生但尚未投递的事件会被取消。
- 重新启用不会补发禁用期间产生的事件。
- 手动禁用时 `disabled_reason` 为 `MANUAL`。

### 重置 Signing Secret

重置接口详见 [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints/{id}/reset_secret" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

重置后：

- 新的 `signing_secret` 只在本次响应返回。
- 后续投递使用重置后的 Secret 重新计算签名。
- 接收端需要同步更新本地验签密钥，否则后续回调验签会失败。

## 查询投递事件

查询指定 Webhook 的事件使用：

```http
GET /webhook_endpoints/{id}/events
```

接口按 `event_id` 倒序返回最近 7 天的投递事件。详细字段见 [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md)。

查询参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `limit` | integer | 否 | 每页数量，默认 20，范围 1～100 |
| `page` | string | 否 | 不透明分页游标；首页不传，后续传上一页返回的 `next_page` |

示例：

```bash
curl "$AGENTSTUDIO_URL/webhook_endpoints/wep_01JXX7YQGPRPV1BZXA35QE7WDP/events?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

响应中的每个事件包含当前 Webhook 的 `delivery` 信息：

| 字段 | 说明 |
| --- | --- |
| `delivery.webhook_id` | Webhook ID |
| `delivery.status` | 投递状态，如 `SUCCEEDED` |
| `delivery.attempt_count` | 投递尝试次数 |
| `delivery.delivery_at` | 投递开始时间 |
| `delivery.finish_at` | 投递完成时间 |
| `delivery.failure_reason` | 失败原因，成功时为 `null` |

没有匹配记录时返回空数组。Webhook 删除后，已有投递事件在 7 天保留期内仍可查询。

## 限制和注意事项

- 每个 Workspace 最多创建 20 个 Webhook。
- Webhook 列表接口不分页，返回当前 Workspace 下全部未删除 Webhook。
- 事件查询接口分页，`limit` 范围为 1～100。
- 回调 URL 允许 HTTP 或 HTTPS，端口不限，可使用域名或公网 IP。
- 私网、回环、链路本地和保留地址会被拒绝。
- 平台不跟随重定向；回调返回 `3xx` 会立即禁用当前 Webhook。
- HTTPS 证书校验或主机名校验失败会立即禁用当前 Webhook。
- 域名解析到私网或保留地址会禁止连接并立即禁用当前 Webhook。
- Signing Secret 仅在创建和重置成功响应中返回，后续查询不再返回。
- 删除 Webhook 后不再投递新事件，已产生但尚未投递的事件会被取消。
- 删除后已有投递事件仍可在 7 天保留期内查询。
- 常见错误码包括：
  - `400 /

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


