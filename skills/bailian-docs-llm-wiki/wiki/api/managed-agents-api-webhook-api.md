# managed agents api webhook api

Webhook API 用于管理 Managed Agents 的事件回调端点（Webhook Endpoint），提供创建、查询、更新、删除，以及启用、停用、测试、重置 Signing Secret 和投递事件查询等操作。平台在订阅事件发生时向回调地址发起 POST 请求，事件正文仅携带资源标识，接收端需验签后按 `data.id` 回查资源最新状态。本文汇总接口清单、事件类型、关键参数、验签与投递语义及限制。

## 接口一览

所有接口以 `$AGENTSTUDIO_URL` 为基址，鉴权使用 `Authorization: Bearer $DASHSCOPE_API_KEY`。Webhook ID 格式为 `wep_<ULID>`，事件 ID 格式为 `whe_<ULID>`。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /webhook_endpoints` | 返回 `signing_secret`，仅此一次 |
| 查询详情 | `GET /webhook_endpoints/{id}` | 不返回 Signing Secret |
| 查询列表 | `GET /webhook_endpoints` | 当前 Workspace 全部未删除项，不分页 |
| 更新 | `PUT /webhook_endpoints/{id}` | 字段缺省表示保持不变 |
| 删除 | `DELETE /webhook_endpoints/{id}` | 仅返回 `request_id` |
| 启用 | `POST /webhook_endpoints/{id}/enable` | 请求体为空 |
| 停用 | `POST /webhook_endpoints/{id}/disable` | 请求体为空，`disabled_reason=MANUAL` |
| 测试 | `POST /webhook_endpoints/{id}/test` | 同步投递一次 `webhook.test` |
| 重置密钥 | `POST /webhook_endpoints/{id}/reset_secret` | 返回新 `signing_secret` |
| 查询事件 | `GET /webhook_endpoints/{id}/events` | 按 `event_id` 倒序，游标分页 |

接口索引见 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md)。

## 支持的事件类型

`events` 只接受具名事件，**不支持 `*` 或任何通配订阅**，共 32 个（详见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)）：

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

> **注意**：`webhook.test` 不在可订阅事件列表中，但[测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) 会向回调地址投递该类型事件，接收端需能识别并返回 2xx，否则测试失败。

## 关键参数

### 创建 / 更新请求体

| 字段 | 类型 | 创建 | 更新 | 说明 |
| --- | --- | --- | --- | --- |
| `url` | string | 必填 | 可选 | 回调地址，允许 HTTP/HTTPS，端口不限，可用域名或公网 IP；私网、回环、链路本地、保留地址被拒绝。更新时传入会重新校验 |
| `events` | array\<string\> | 必填 | 可选 | 具名事件数组；更新时**整体替换**订阅列表 |
| `description` | string | 可选 | 可选 | 最长 256 字符；更新时 `null` 或空串表示清空，缺省表示不变 |

### Webhook 对象响应字段

`id`、`description`、`url`、`events`、`status`（`ACTIVE` / `DISABLED`）、`disabled_reason`（手动禁用为 `MANUAL`，未禁用为 `null`）、`consecutive_fail`（当前连续失败次数）、`last_success_at`、`last_failure_at`、`created_at`、`updated_at`、`request_id`。`signing_secret` 仅在创建与重置成功响应中出现。

### 事件查询参数

见 [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md)：

- `limit`：每页数量，默认 20，范围 1～100。
- `page`：不透明游标，首页不传，后续传上一页的 `next_page`；末页 `next_page` 为 `null`。
- 每条记录含事件信封与 `delivery` 对象：`webhook_id`、`status`（如 `SUCCEEDED`）、`attempt_count`、`delivery_at`、`finish_at`、`failure_reason`。

> **注意**：该文档响应示例的文字说明写为「`data`（Webhook 对象数组）」，与实际字段定义和示例 JSON 不符，`data` 实为**事件对象数组**（含 `delivery`），以字段表为准。

## 使用方式

### 1. 创建端点并保存密钥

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

响应中的 `signing_secret`（`whsec_` + 标准 Base64）**只返回一次**，[查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md)与列表接口均不返回，请立即存入密钥管理系统。丢失时只能调用 `reset_secret` 重置。

### 2. 联通性测试

`POST /webhook_endpoints/{id}/test` 同步投递一次，回调返回 2xx 才算成功；不重试、不保存投递记录、不影响连续失败计数。Webhook 未启用时返回 409，回调超时等失败返回 502（`11800015`）。

### 3. 接收端验签

平台请求头固定包含 `Content-Type: application/json`、`User-Agent: Bailian-ManagedAgent-Webhook/1.0`，以及 `webhook-id`、`webhook-timestamp`、`webhook-signature`（`v1,<Base64>`）。

```text
signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body
secret_bytes   = Base64Decode(RemovePrefix(signing_secret, "whsec_"))
signature      = Base64(HMAC-SHA256(secret_bytes, UTF8(signed_content)))
```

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
        signed = f"{webhook_id}.{timestamp}.".encode() + raw_body
        expected = base64.b64encode(hmac.new(secret_bytes, signed, hashlib.sha256).digest()).decode()
        return hmac.compare_digest(signature, expected)
    except (TypeError, ValueError):
        return False
```

要点：

- `webhook-id` 是事件外层 `event.id`（`whe_...`），**不是** Webhook 配置的 `wep_...`。
- 必须对未经解析的 raw body 验签，再反序列化 JSON（Express 用 `express.raw()`，不要先过 `express.json()`）。
- 去掉 `whsec_` 前缀后做 Base64 解码得到密钥字节，不能把完整字符串直接当 HMAC key。
- 时间戳偏差不超过 5 分钟，签名使用恒定时间比较。

### 4. 事件信封与回查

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

- `data.id` 为资源标识；Thread 事件中为 **Session ID**，具体 Thread 由 `data.session_thread_id` 给出；Vault Credential 事件额外带 `data.vault_id`。
- 正文不含资源完整内容，需按 `data.id` 调用对应资源的 GET 接口获取最新状态。

### 5. 运维操作

- 更新地址或订阅：`PUT /webhook_endpoints/{id}`，`events` 为整体替换语义，注意不要误删已有订阅（见 [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md)）。
- 临时停投：`disable`；恢复：`enable`。**启用不会补发禁用期间产生的事件**。
- 密钥轮换：`reset_secret` 后，后续投递立即使用新 Secret 签名，需同步更新接收端配置。
- 排障：用 `GET /webhook_endpoints/{id}/events` 查看 `delivery.status`、`attempt_count`、`failure_reason`。

## 投递语义：幂等、重试与自动禁用

接收端无需返回响应体，应在 **5 秒内**返回状态码。

| 接收端响应或错误 | 平台行为 |
| --- | --- |
| 200～299 | 成功，不重试 |
| 300～399 | 不跟随重定向，不重试，**立即禁用** Webhook |
| 408、425、429 | 失败，进入重试 |
| 其他 400～499 | 最终失败，不重试 |
| 500～599 | 失败，进入重试 |
| DNS/连接/读写超时 | 失败，进入重试 |
| HTTPS 证书或主机名校验失败 | 不重试，**立即禁用** |
| 域名解析到私网/保留地址 | 禁止连接，**立即禁用** |

- 业务事件首次失败后最多再重试 3 次，间隔依次为 10 秒、30 秒、1 分钟，共最多 4 次真实请求。
- 默认连续 20 个业务事件最终失败后自动禁用 Webhook。
- 重试时事件正文、外层 `id`、`created_at` 不变，但 `webhook-timestamp` 与签名每次重新生成。
- **可能重复**：按 `event.id` 幂等去重；**不保证顺序**：需要排序用 `created_at`，最终状态以资源查询为准。

## 限制与注意事项

- 每个 Workspace 最多创建 **20 个** Webhook。
- 投递事件保留 **7 天**，超期不可查询；Webhook 删除后，已有投递事件在保留期内仍可查。
- 删除或停用后不再投递新事件，**已产生但尚未投递的事件会被取消**。
- 回调地址不跟随重定向；私网、回环、链路本地和保留地址一律拒绝，公网 IP 可直接投递。
- 列表接口不分页，事件查询接口游标分页，两者不要混用分页假设。
- Signing Secret 仅在创建与重置响应返回，务必落盘保存；重置后旧签名立即失效。

> **注意**：[重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) 的错误码表将 `11800005`（failed to reset webhook signing secret）标注为 HTTP 404，与其他接口中 404 对应 `11800001`（webhook not found）的约定不一致。客户端建议同时按 HTTP 状态码与业务错误码分支处理，不要仅依赖 404 判定「资源不存在」。

## 常见错误码

| 状态码 | 错误码 | 说明 | 涉及接口 |
| --- | --- | --- | --- |
| 400 | `11800016` | invalid webhook request | 创建、更新 |
| 400 | `11800016` | invalid webhook event query | 事件查询 |
| 401 | `InvalidApiKey` | Invalid API-key provided. | 全部 |
| 404 | `11800001` | webhook not found | 详情、更新、删除、启用、停用、测试 |
| 404 | `11800005` | failed to reset webhook signing secret | 重置密钥 |
| 409 | — | Webhook 未启用 | 测试 |
| 502 | `11800015` | 回调端点返回非 2xx（如 HTTP 408 request timeout） | 测试 |

## 来源文档

- [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-api)
- [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-callback)
- [查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-get)
- [查询 Webhook 列表](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list)
- [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-update)
- [删除 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-delete)
- [启用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-enable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-enable)
- [禁用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-disable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-disable)
- [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-test)
- [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-reset-secret)
- [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list-events)
- [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-create)


