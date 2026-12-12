# managed agents api webhook api

Webhook API 用于在 Managed Agents 中管理事件回调端点：创建、查询、更新、删除 Webhook，以及启用、停用、测试、重置 Signing Secret 和查询投递事件。平台在订阅的事件发生时向回调地址发起 POST 请求，事件正文只携带资源标识，接收端验签后需按 `data.id` 回查资源最新状态。本文汇总接口清单、关键参数、接收端实现要点与投递限制，接口细节参见 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) 及其子页。

## 接口一览

所有接口基于 `$AGENTSTUDIO_URL`，鉴权头为 `Authorization: Bearer $DASHSCOPE_API_KEY`（Endpoint 与鉴权配置见 API 总览与认证）。

| 操作 | 方法与路径 | 请求体 | 说明 |
| --- | --- | --- | --- |
| 创建 | `POST /webhook_endpoints` | `url`、`events`、`description` | 返回 `signing_secret`，仅此一次 |
| 查询详情 | `GET /webhook_endpoints/{id}` | — | 不返回 Signing Secret |
| 查询列表 | `GET /webhook_endpoints` | — | 当前 Workspace 全部未删除项，**不分页** |
| 更新 | `PUT /webhook_endpoints/{id}` | `description`、`url`、`events` | 字段缺省表示保持不变 |
| 删除 | `DELETE /webhook_endpoints/{id}` | — | 仅返回 `request_id` |
| 启用 | `POST /webhook_endpoints/{id}/enable` | 空 | 状态变为 `ACTIVE` |
| 停用 | `POST /webhook_endpoints/{id}/disable` | 空 | 状态 `DISABLED`，`disabled_reason=MANUAL` |
| 测试 | `POST /webhook_endpoints/{id}/test` | 空 | 同步投递一次 `webhook.test` |
| 重置密钥 | `POST /webhook_endpoints/{id}/reset_secret` | 空 | 返回新的 `signing_secret` |
| 查询事件 | `GET /webhook_endpoints/{id}/events` | — | 游标分页，保留 7 天 |

`{id}` 为 Webhook ID，格式 `wep_<ULID>`；事件 ID 格式为 `whe_<ULID>`，两者不可混用。

## 支持的事件

`events` 只接受具名事件类型，**不支持 `*` 或通配订阅**，共 32 个（见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)）：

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

> **注意**：`webhook.test` 不在可订阅事件列表中，它由 [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) 接口主动触发，不能写入 `events`。

## 关键参数

### 创建 / 更新请求体

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `url` | string | 创建必填 | 回调地址，允许 HTTP/HTTPS，端口不限，可用域名或公网 IP；私网、回环、链路本地、保留地址被拒绝。更新时传入会重新校验 |
| `events` | array\<string\> | 创建必填 | 具名事件数组；更新时**整体替换**订阅列表，缺省则保持不变 |
| `description` | string \| null | 可选 | 最长 256 字符；更新时 `null` 或空字符串表示清空，缺省表示不变 |

### Webhook 对象主要响应字段

`id`、`url`、`events`、`description`、`status`（`ACTIVE` / `DISABLED`）、`disabled_reason`（手动禁用为 `MANUAL`，未禁用为 `null`）、`consecutive_fail`（当前连续失败数）、`last_success_at`、`last_failure_at`、`created_at`、`updated_at`、`request_id`。`signing_secret` 仅在创建与重置成功响应中出现，格式为 `whsec_` + 标准 Base64 文本。

### 事件查询参数

`limit`（integer，默认 20，范围 1～100）、`page`（不透明游标，首页不传，后续传上一页的 `next_page`）。结果按 `event_id` 倒序，每条包含 `delivery` 对象：`webhook_id`、`status`（如 `SUCCEEDED`）、`attempt_count`、`delivery_at`、`finish_at`、`failure_reason`。详见 [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md)。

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

响应中的 `signing_secret` 必须立即持久化（如密钥管理服务或环境变量），后续查询接口不再返回；丢失只能通过 `reset_secret` 重置，重置后所有投递改用新密钥签名。参见 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md)。

### 2. 接收回调并验签

平台发起 `POST`，`Content-Type: application/json`，`User-Agent: Bailian-ManagedAgent-Webhook/1.0`，不跟随重定向。关键请求头：

- `webhook-id`：外层 `event.id`（`whe_<ULID>`），用于幂等去重，也是验签原文的一部分；
- `webhook-timestamp`：本次投递生成的 Unix 秒级时间戳，每次投递（含重试）重新生成；
- `webhook-signature`：`v1,` + Base64(HMAC-SHA256)。

验签算法：

```text
signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body
secret_bytes   = Base64Decode(RemovePrefix(signing_secret, "whsec_"))
signature      = Base64(HMAC-SHA256(secret_bytes, UTF8(signed_content)))
```

Python 示例：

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

实现要点：

- 必须对**未经解析的原始请求体**验签，再做 JSON 反序列化（Node.js 用 `express.raw()`，不要先经过 `express.json()`）；
- 去掉 `whsec_` 前缀后按标准 Base64 解码得到密钥字节，不能把完整 `whsec_...` 字符串当作 HMAC 密钥；
- 时间戳偏差控制在 5 分钟内，签名使用恒定时间比较。

### 3. 解析事件信封并回查资源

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

- `data.id` 为资源标识；Thread 类事件中 `data.id` 是 Session 标识，具体 Thread 在 `data.session_thread_id`；Vault Credential 事件额外携带 `data.vault_id`。
- 事件不含资源完整内容，需调用对应资源的 GET 接口获取最新状态。
- 接收端无需返回响应体，应在 **5 秒内**返回状态码；建议先落库/入队再异步处理。

### 4. 运维操作

- 联调：调用 `test` 接口，回调返回 2xx 才算成功；测试不重试、不保存投递记录、不影响连续失败计数。
- 排障：用 `GET /webhook_endpoints/{id}` 查看 `consecutive_fail`、`disabled_reason`，用 `events` 接口查看 `delivery.failure_reason` 与 `attempt_count`。
- 变更地址或订阅：`PUT` 更新，`events` 为整体替换语义（见 [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md)）。
- 自动禁用后修复接收端，再调用 `enable` 恢复；密钥泄露或丢失调用 `reset_secret`。

## 投递语义与重试

| 接收端响应或错误 | 平台行为 |
| --- | --- |
| 200～299 | 成功，不再重试 |
| 300～399 | 不跟随重定向，不重试，**立即禁用** Webhook |
| 408、425、429 | 失败并重试 |
| 其他 400～499 | 最终失败，不重试 |
| 500～599 | 失败并重试 |
| DNS/连接/写入/读取超时 | 失败并重试 |
| HTTPS 证书或主机名校验失败 | 不重试，立即禁用 |
| 域名解析到私网或保留地址 | 禁止连接，立即禁用 |

- 业务事件首次失败后最多再重试 3 次，间隔依次为 10 秒、30 秒、1 分钟，合计最多 4 次真实网络请求；第 4 次仍失败记为最终失败。
- 默认连续 20 个业务事件最终失败后自动禁用 Webhook。
- **可能重复**：同一事件多次投递始终使用相同 `event.id`，按此幂等去重。
- **不保证顺序**：需要排序时用 `created_at`，最终状态以资源查询结果为准。
- 重试时事件正文、外层 `id`、`created_at` 不变，但 `webhook-timestamp` 与签名重新生成。

## 限制与注意事项

- 每个 Workspace 最多创建 20 个 Webhook。
- 回调地址禁止私网、回环、链路本地与保留地址；公网 IP 可直接投递；不跟随重定向，接收端不要返回 3xx。
- 投递事件保留 7 天，超期无法查询；Webhook 删除后，已产生的投递事件在 7 天内仍可通过 `events` 查询。
- 停用与删除都会取消"已产生但尚未投递"的事件；重新启用**不会补发**禁用期间的事件，需要自行做状态对账。
- Webhook 列表接口不分页，事件查询接口使用游标分页，两者不要混淆。
- 常见错误码：`11800016`（400，非法请求/事件查询参数）、`11800001`（404，webhook not found）、`InvalidApiKey`（401）、`11800015`（502，回调端点返回非 2xx，如 HTTP 408 超时）；测试接口在 Webhook 未启用时返回 409。

> **注意**：[重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) 的错误码表将 `11800005`（failed to reset webhook signing secret）标注为 404，与其他接口 404 统一使用 `11800001`（webhook not found）的约定不一致。集成时建议按 HTTP 状态码 + `request_id` 处理，不要硬编码该错误码语义。

> **注意**：[Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) 目录页使用的"获取 Webhook / 列出 Webhook / 停用 Webhook"等名称，与子页实际标题"查询 Webhook 详情 / 查询 Webhook 列表 / 禁用 Webhook"存在措辞差异，指向的是同一组接口。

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


