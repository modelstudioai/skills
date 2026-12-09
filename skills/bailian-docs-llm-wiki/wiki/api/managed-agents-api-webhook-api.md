# managed agents api webhook api

Webhook API 用于管理 Managed Agents 的事件回调端点，提供创建、查询、更新、删除、启用/停用、测试、重置密钥与事件查询共 10 个管控接口。平台在订阅事件发生时向配置的回调地址发起 POST 投递，接收端按签名契约验签后，根据事件中的资源标识回查最新状态。本页汇总接口清单、关键参数、回调契约与限制，细节以各原始文档为准。

## 前提与认证

所有接口需先完成 Endpoint 与鉴权配置（参见 Managed Agents API 总览与认证）。请求统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`，基址为 `$AGENTSTUDIO_URL`。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /webhook_endpoints` | 返回 `signing_secret`，仅此一次 |
| 详情 | `GET /webhook_endpoints/{id}` | 不返回 Signing Secret |
| 列表 | `GET /webhook_endpoints` | 当前 Workspace 全部未删除项，不分页 |
| 更新 | `PUT /webhook_endpoints/{id}` | 字段缺省表示保持不变 |
| 删除 | `DELETE /webhook_endpoints/{id}` | 取消未投递事件，历史事件仍可查 7 天 |
| 启用 | `POST /webhook_endpoints/{id}/enable` | 空请求体，不补发禁用期间事件 |
| 停用 | `POST /webhook_endpoints/{id}/disable` | 空请求体，`disabled_reason=MANUAL` |
| 测试 | `POST /webhook_endpoints/{id}/test` | 同步投递一次 `webhook.test` |
| 重置密钥 | `POST /webhook_endpoints/{id}/reset_secret` | 空请求体，返回新 Secret |
| 查询事件 | `GET /webhook_endpoints/{id}/events` | 游标分页，保留 7 天 |

完整入口见 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md)。

## 关键参数

### Webhook 对象

- `id`：格式 `wep_<ULID>`，注意与事件 ID `whe_<ULID>` 区分。
- `url`：回调地址，允许 HTTP/HTTPS，端口不限，可用域名或公网 IP；私网、回环、链路本地和保留地址会被拒绝。
- `events`：具名事件类型数组，**不支持 `*` 或其他通配订阅**。
- `description`：最长 256 字符；更新时传 `null` 或空字符串表示清空。
- `status`：`ACTIVE` 或 `DISABLED`；`disabled_reason` 记录禁用原因（手动禁用为 `MANUAL`）。
- `consecutive_fail`、`last_success_at`、`last_failure_at`：投递健康度指标，更新/启用/停用响应中返回操作完成时的当前值。
- `signing_secret`：格式 `whsec_` + 标准 Base64 文本，仅在创建与重置成功响应中返回。

### 支持的事件（32 个）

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

> **注意**：`webhook.test` 是测试接口触发的特殊事件类型，不在上述可订阅列表中，不能写入 `events`。

### 事件查询参数

`limit` 默认 20，范围 1～100；`page` 为不透明游标，首页不传，后续传上一页的 `next_page`。结果按 `event_id` 倒序，每条附带当前 Webhook 的 `delivery`（`status`、`attempt_count`、`delivery_at`、`finish_at`、`failure_reason`）。详见 [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md)。

## 使用方式

### 创建端点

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

响应中的 `signing_secret` 必须立即持久化保存，后续 GET/List 均不再返回。丢失时只能调用 `reset_secret` 生成新密钥，此后所有投递改用新密钥签名。参数与错误码见 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md)。

### 接收回调

平台发起 POST，不跟随重定向。固定请求头：`Content-Type: application/json`、`User-Agent: Bailian-ManagedAgent-Webhook/1.0`，以及 `webhook-id`（外层 `event.id`）、`webhook-timestamp`（每次投递重新生成的 Unix 秒级时间戳）、`webhook-signature`（`v1,` + Base64 HMAC-SHA256）。

事件信封仅携带资源标识，不含资源完整内容：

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

Thread 事件中 `data.id` 是 Session 标识，`data.session_thread_id` 才是 Thread 标识；Vault Credential 事件额外携带 `data.vault_id`。收到事件后按 `data.id` 调用对应资源的 GET 接口获取最新状态。

### 验签

```text
signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body
secret_bytes   = Base64Decode(RemovePrefix(signing_secret, "whsec_"))
signature      = Base64(HMAC-SHA256(secret_bytes, UTF8(signed_content)))
```

要点：

1. 必须对**未经解析的原始请求体**验签，再做 JSON 反序列化（Express 需用 `express.raw()`，不能先过 `express.json()`）。
2. 去掉 `whsec_` 前缀后再 Base64 解码，不能把完整 `whsec_...` 字符串直接当 HMAC 密钥。
3. `webhook-id` 取外层 `event.id`，不是配置对象的 `wep_` ID。
4. 时间戳偏差校验不超过 5 分钟，签名比较使用恒定时间比较（如 `hmac.compare_digest`）。

Python / Node.js 完整示例见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)。

### 联通性测试

`POST /webhook_endpoints/{id}/test` 同步发送一次 `webhook.test`，回调返回 2xx 才算成功。测试不重试、不保存投递记录、不影响连续失败计数；但 3xx 或安全校验失败仍会按安全规则禁用该 Webhook。Webhook 处于未启用状态时返回 409。

## 投递语义与重试

接收端应在 **5 秒内**返回状态码，无需响应体。

| 接收端响应或错误 | 平台行为 |
| --- | --- |
| 2xx | 成功，不再重试 |
| 3xx | 不跟随重定向，不重试，立即禁用 |
| 408 / 425 / 429 | 进入重试 |
| 其他 4xx | 最终失败，不重试 |
| 5xx | 进入重试 |
| DNS、连接、读写超时 | 进入重试 |
| HTTPS 证书或主机名校验失败 | 不重试，立即禁用 |
| 解析到私网/保留地址 | 禁止连接，立即禁用 |

业务事件首次失败后最多再重试 3 次，间隔依次为 10 秒、30 秒、1 分钟，合计最多 4 次真实请求。重试时事件正文、外层 `id`、`created_at` 不变，但时间戳与签名重新生成。

- **可能重复**：同一事件多次投递共用相同 `event.id`，按此幂等去重。
- **不保证顺序**：需要排序时用 `created_at`，最终状态以资源查询结果为准。
- **自动禁用**：默认连续 20 个业务事件最终失败后自动禁用；重新启用不补发禁用期间的事件。

## 限制与注意事项

- 每个 Workspace 最多创建 20 个 Webhook。
- 投递事件保留 7 天，超期无法查询；Webhook 删除后已有事件在保留期内仍可查询。
- 删除与停用都会取消已产生但尚未投递的事件。
- 列表接口不分页，事件查询接口使用游标分页，两者不要混淆。
- 更新 `events` 是整体替换订阅列表，不是增量追加。

> **注意**：[重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) 的错误码表中，404 对应 `11800005`（failed to reset webhook signing secret），而其他接口的 404 均为 `11800001`（webhook not found）。按状态码分支处理时不要假设错误码全局一致。

> **注意**：[测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) 声明"不保存投递记录"，因此测试事件不会出现在事件查询结果中；排查联通性请以测试接口的同步响应为准，而非事件列表。

### 常见错误码

| 状态码 | 错误码 | 含义 |
| --- | --- | --- |
| 400 | `11800016` | invalid webhook request / invalid webhook event query |
| 401 | `InvalidApiKey` | API Key 无效 |
| 404 | `11800001` | webhook not found |
| 409 | — | Webhook 未启用（测试接口） |
| 502 | `11800015` | 回调端点返回非 2xx，如 HTTP 408 request timeout |

## 来源文档

- [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-api)
- [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-callback)
- [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-create)
- [查询 Webhook 详情](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-get.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-get)
- [查询 Webhook 列表](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list)
- [更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-update)
- [删除 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-delete)
- [启用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-enable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-enable)
- [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-test)
- [禁用 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-disable.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-disable)
- [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-reset-secret)
- [查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) · [官网](https://help.aliyun.com/zh/model-studio/webhook-list-events)


