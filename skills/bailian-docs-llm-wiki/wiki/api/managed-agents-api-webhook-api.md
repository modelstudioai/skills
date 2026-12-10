# managed agents api webhook api

Webhook API 用于在 Managed Agents 中管理事件回调端点：创建、查询、更新、删除 Webhook，以及启用、禁用、测试、重置 Signing Secret 和查询投递事件。平台在订阅的事件发生时向配置的回调地址发起 POST 请求，事件正文只携带资源标识，接收端需按 `data.id` 回查资源最新状态。本文汇总接口清单、可订阅事件、验签算法、投递语义与配额限制。

## 接口一览

所有接口以 `$AGENTSTUDIO_URL` 为 Endpoint 前缀，使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 鉴权。接口目录见 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md)。

| 操作 | 方法与路径 | 请求体 | 说明 |
| --- | --- | --- | --- |
| 创建 | `POST /webhook_endpoints` | `url`、`events`、`description` | 返回 `signing_secret`（仅此一次） |
| 列表 | `GET /webhook_endpoints` | — | 当前 Workspace 全部未删除项，**不分页** |
| 详情 | `GET /webhook_endpoints/{id}` | — | 不返回 `signing_secret` |
| 更新 | `PUT /webhook_endpoints/{id}` | `description`、`url`、`events` | 字段缺省表示保持不变 |
| 删除 | `DELETE /webhook_endpoints/{id}` | — | 仅返回 `request_id` |
| 启用 | `POST /webhook_endpoints/{id}/enable` | 空 | 不补发禁用期间的事件 |
| 禁用 | `POST /webhook_endpoints/{id}/disable` | 空 | `disabled_reason` 为 `MANUAL` |
| 测试 | `POST /webhook_endpoints/{id}/test` | 空 | 同步投递一次 `webhook.test` |
| 重置密钥 | `POST /webhook_endpoints/{id}/reset_secret` | 空 | 返回新 `signing_secret` |
| 查询事件 | `GET /webhook_endpoints/{id}/events` | — | 游标分页，保留 7 天 |

`{id}` 为 Webhook ID，格式 `wep_<ULID>`；事件 ID 格式为 `whe_<ULID>`，两者不可混用。

> **注意**：目录页 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) 中的条目名（“获取 Webhook”“列出 Webhook”“停用 Webhook”）与子页实际标题（“查询 Webhook 详情”“查询 Webhook 列表”“禁用 Webhook”）不一致，接口路径与语义相同，以子页为准。

## 支持的事件

`events` 只接受具名事件类型，**不支持 `*` 或任何通配订阅**。可订阅事件共 32 个（见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)）：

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

`webhook.test` 由测试接口触发，不属于可订阅事件列表。

## 关键参数与数据结构

### 创建 / 更新请求体

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `url` | string | 创建必填 | HTTP 或 HTTPS，端口不限，可用域名或公网 IP；私网、回环、链路本地、保留地址被拒绝。更新时传入会重新校验 |
| `events` | array\<string\> | 创建必填 | 具名事件数组；更新时**整体替换**订阅列表 |
| `description` | string \| null | 可选 | 最长 256 字符；更新时 `null` 或空串表示清空，缺省表示不变 |

### Webhook 对象主要字段

`id`、`description`、`url`、`events`、`status`（`ACTIVE` / `DISABLED`）、`disabled_reason`（未禁用为 `null`，手动禁用为 `MANUAL`）、`consecutive_fail`（当前连续失败数）、`last_success_at`、`last_failure_at`、`created_at`、`updated_at`、`request_id`。`signing_secret` 仅在创建与重置响应中出现，详见 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) 与 [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md)。

### 事件信封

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

- `data.id`：资源标识；**Thread 事件中为 Session 标识**，具体 Thread 由 `data.session_thread_id` 给出。
- Vault Credential 事件额外携带 `data.vault_id`。
- 事件查询接口在每个事件上附加 `delivery`：`webhook_id`、`status`（如 `SUCCEEDED`）、`attempt_count`、`delivery_at`、`finish_at`、`failure_reason`。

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

响应中的 `signing_secret`（`whsec_` + 标准 Base64）需立即持久化，后续查询不再返回；丢失只能通过 `reset_secret` 重置。

### 2. 实现接收端并验签

平台发出的请求头固定包含 `Content-Type: application/json`、`User-Agent: Bailian-ManagedAgent-Webhook/1.0`，以及 `webhook-id`（等于外层 `event.id`）、`webhook-timestamp`（每次投递重新生成的 Unix 秒）、`webhook-signature`（`v1,` + Base64 HMAC-SHA256）。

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
        signed_payload = f"{webhook_id}.{timestamp}.".encode() + raw_body
        expected = base64.b64encode(
            hmac.new(secret_bytes, signed_payload, hashlib.sha256).digest()
        ).decode()
        return hmac.compare_digest(signature, expected)
    except (TypeError, ValueError):
        return False
```

要点：先对**未经解析的 raw body** 验签再反序列化（Node.js 需用 `express.raw()`，不能先经 `express.json()`）；去掉 `whsec_` 前缀后做 Base64 解码作为密钥，不能直接把完整字符串当密钥；时间戳偏差不超过 5 分钟；使用恒定时间比较。完整契约见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)。

### 3. 联调与排查

- `POST /webhook_endpoints/{id}/test`：同步投递一次 `webhook.test`，回调返回 2xx 才算成功；不重试、不保存投递记录、不影响连续失败计数。Webhook 未启用时返回 409。
- `GET /webhook_endpoints/{id}/events?limit=20&page=<next_page>`：按 `event_id` 倒序返回最近 7 天投递记录，`limit` 范围 1～100（默认 20），首页不传 `page`，后续传上一页的 `next_page`，末页 `next_page` 为 `null`。参见 [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md)。
- 自动禁用后修复回调服务，再调用 `enable` 恢复；轮换密钥用 `reset_secret`，重置后所有投递（含重试）使用新密钥签名。

> **注意**：[查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) 的响应示例说明写作“`data`（Webhook 对象数组）”，与其字段表和示例 JSON 矛盾——该接口 `data` 实际为**事件对象数组**（含 `delivery`），以字段表为准。

## 投递语义：幂等、重试与自动禁用

接收端应在 **5 秒内**返回状态码，无需响应体。平台行为：

| 接收端响应或错误 | 平台行为 |
| --- | --- |
| 200～299 | 成功，不重试 |
| 300～399 | 不跟随重定向、不重试，**立即禁用** Webhook |
| 408、425、429 | 失败，进入重试 |
| 其他 400～499 | 最终失败，不重试 |
| 500～599 | 失败，进入重试 |
| DNS / 连接 / 读写超时 | 失败，进入重试 |
| HTTPS 证书或主机名校验失败 | 不重试，立即禁用 |
| 域名解析到私网或保留地址 | 禁止连接，立即禁用 |

- 重试：首次失败后最多再重试 3 次，间隔依次为 10 秒、30 秒、1 分钟，共最多 4 次真实网络请求；第 4 次仍失败记为最终失败。
- 自动禁用：默认连续 **20 个业务事件**最终失败后禁用 Webhook。
- 幂等：同一事件可能重复投递，外层 `event.id` 始终不变，按此去重（不要用 `wep_` 配置 ID）。
- 顺序：不保证有序，需要排序时用 `created_at`，最终状态以资源 GET 查询为准。
- 重试时事件正文、`id`、`created_at` 不变，但 `webhook-timestamp` 与签名每次重新生成。

## 限制与注意事项

- 每个 Workspace 最多 **20 个** Webhook。
- 回调地址禁止私网、回环、链路本地与保留地址；不跟随重定向；直接填写公网 IP 可投递。
- 事件正文不含资源完整内容，必须按 `data.id` 回查；投递记录保留 **7 天**，超期不可查询。
- 禁用与删除都会取消尚未投递的事件；启用不补发禁用期间事件；删除后已有投递记录在 7 天内仍可查询。
- 列表接口不分页，事件查询接口使用不透明游标分页，两者不要混淆。
- `webhook.test` 虽不重试、不计入连续失败，但 3xx 或安全校验失败仍会按安全规则禁用当前 Webhook（见 [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md)）。

> **注意**：[Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) 规定 408 会进入重试，而 [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) 对 408 直接返回 502（`11800015`）且不重试——重试策略仅适用于业务事件投递，测试请求为单次同步调用。

## 常见错误码

| 状态码 | 错误码 | 说明 | 出现接口 |
| --- | --- | --- | --- |
| 400 | `11800016` | invalid webhook request / event query | 创建、更新、事件查询 |
| 401 | `InvalidApiKey` | API Key 无效 | 全部 |
| 404 | `11800001` | webhook not found | 详情、更新、删除、启用、禁用、测试 |
| 409 | — | Webhook 未启用 | 测试 |
| 502 | `11800015` | 回调端点返回非 2xx（如 408 超时） | 测试 |
| 404 | `11800005` | failed to reset webhook signing secret | 重置密钥 |

> **注意**：[重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) 将 `11800005`（重置失败）标为 404，与其他接口 404 对应 `11800001`（webhook not found）的约定不一致；排查时以错误文案而非状态码区分“资源不存在”与“重置失败”。

## 来源文档

- [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-api)
- [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-callback)
- [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-create)
- [查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-get)
- [查询 Webhook 列表](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list)
- [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-update)
- [启用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-enable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-enable)
- [删除 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-delete)
- [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-test)
- [禁用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-disable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-disable)
- [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list-events)
- [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-reset-secret)


