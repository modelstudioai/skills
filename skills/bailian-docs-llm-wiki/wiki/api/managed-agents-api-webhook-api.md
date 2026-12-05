# managed agents api webhook api

Webhook API 用于管理 Managed Agents 的事件回调端点，支持创建、查询、更新、删除以及启用/停用、连通性测试、密钥轮换和投递事件查询。平台在订阅事件发生时向配置的回调 URL 发起 POST 请求，接收端按签名契约验签后，根据事件中的资源标识回查最新状态。本文汇总接口清单、关键参数、回调契约与使用限制，便于快速接入。

## 功能概览

Webhook 端点（Webhook Endpoint）创建后即处于启用状态（`status` 为 `ACTIVE`），事件发生时向回调 URL 投递通知。每次投递失败会累计连续失败次数（`consecutive_fail`），达到阈值后自动禁用。完整操作清单见 [Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api.md)。

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /webhook_endpoints` | 配置回调 URL 与订阅事件，返回 Signing Secret |
| 获取详情 | `GET /webhook_endpoints/{id}` | 单个 Webhook 详情，不含密钥 |
| 列出 | `GET /webhook_endpoints` | 当前工作区全部未删除的 Webhook，不分页 |
| 更新 | `PUT /webhook_endpoints/{id}` | 更新描述、URL、订阅事件；缺省字段保持不变 |
| 删除 | `DELETE /webhook_endpoints/{id}` | 不可恢复；取消未投递事件 |
| 启用 | `POST /webhook_endpoints/{id}/enable` | 恢复投递，不补发禁用期间的事件 |
| 停用 | `POST /webhook_endpoints/{id}/disable` | 停止投递，`disabled_reason` 为 `MANUAL` |
| 测试 | `POST /webhook_endpoints/{id}/test` | 发送一次 `webhook.test` 事件验证连通性 |
| 重置密钥 | `POST /webhook_endpoints/{id}/reset_secret` | 旧密钥立即失效，新密钥仅本次返回 |
| 查询事件 | `GET /webhook_endpoints/{id}/events` | 分页查询最近 7 天的投递记录 |

所有接口通过 `Authorization: Bearer $DASHSCOPE_API_KEY` 鉴权，Webhook ID 格式为 `wep_<ULID>`。

## 支持的事件类型

`events` 仅支持具名事件订阅，**不支持 `*` 或其他通配符**。共 32 个事件，详见 [Webhook 回调契约](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-callback.md)：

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

## 关键参数

### 创建请求体

参见 [创建 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-create.md)：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `url` | string | 是 | 回调地址，允许 HTTP/HTTPS，端口不限，可用域名或公网 IP；私网、回环、链路本地和保留地址会被拒绝 |
| `events` | array\<string\> | 是 | 具名事件类型数组 |
| `description` | string | 否 | 最长 256 字符 |

更新时（[更新 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-update.md)）三个字段均可选：`description` 传 `null` 或空字符串表示清空；`events` 传入时**整体替换**订阅列表；字段缺省表示保持不变。

### 响应核心字段

- `status`：`ACTIVE` 或 `DISABLED`；`disabled_reason` 未禁用时为 `null`，手动禁用为 `MANUAL`
- `consecutive_fail`：当前连续失败数，新建时为 0
- `last_success_at` / `last_failure_at`：最近成功/失败投递时间
- `signing_secret`：验签密钥，格式 `whsec_` + 标准 Base64 文本，**仅在创建和重置成功的响应中返回**，后续查询不再返回，务必妥善保存

### 事件查询参数

[查询指定 Webhook 的事件](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-list-events.md) 按 `event_id` 倒序返回，支持游标分页：

- `limit`：每页数量，默认 20，范围 1～100
- `page`：不透明分页游标，首页不传，后续传上一页返回的 `next_page`

每条记录含 `delivery` 对象：`status`（如 `SUCCEEDED`）、`attempt_count`、`delivery_at`、`finish_at`、`failure_reason`。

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

从响应中取出 `signing_secret` 存入安全配置（如环境变量）。丢失后只能通过 [重置 Signing Secret](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-reset-secret.md) 轮换，旧密钥立即失效。

### 2. 接收回调并验签

平台以 POST 投递，不跟随重定向，携带以下请求头：

| 请求头 | 说明 |
| --- | --- |
| `webhook-id` | 外层 `event.id`（`whe_<ULID>`），用于幂等去重，也是验签原文组成部分 |
| `webhook-timestamp` | 本次投递生成的 Unix 秒级时间戳，每次投递重新生成 |
| `webhook-signature` | `v1,` + Base64 编码的 HMAC-SHA256 结果 |

验签算法：

```text
signed_content = webhook-id + "." + webhook-timestamp + "." + raw_body
secret_bytes   = Base64Decode(RemovePrefix(signing_secret, "whsec_"))
signature      = Base64(HMAC-SHA256(secret_bytes, UTF8(signed_content)))
```

要点：

- **必须对未经解析的原始请求体（raw body）验签**，再做 JSON 反序列化；任何提前的重编码都会导致签名不匹配
- 去掉 `whsec_` 前缀后按标准 Base64 解码得到密钥字节，不能把完整 `whsec_...` 字符串直接当 HMAC 密钥
- 校验时间戳与当前时间相差不超过 5 分钟，使用恒定时间比较（如 `hmac.compare_digest`）
- `webhook-id` 是事件 ID，不是 Webhook 配置 ID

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

### 3. 解析事件信封并回查资源

事件正文**只携带资源标识，不含资源完整内容**：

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

- Thread 事件额外携带 `data.session_thread_id`，此时 `data.id` 为 Session 标识
- Vault Credential 事件携带 `data.vault_id`
- 收到事件后按 `data.id` 调用对应资源的 GET 接口获取最新状态

### 4. 测试与运维

- 用 [测试 Webhook](../../raw/application-api-reference/managed-agents-api/webhook-api/webhook-test.md) 验证连通性：同步发送一次 `webhook.test`，回调返回 2xx 才算成功；不重试、不保存投递记录、不影响连续失败计数，但 3xx 或安全校验失败仍会禁用 Webhook
- Webhook 被自动禁用后，修复接收端再调用 enable 恢复；**不会补发禁用期间产生的事件**
- 通过事件查询接口排查投递失败原因（`delivery.failure_reason`）

## 投递语义与重试策略

接收端应在 **5 秒内**返回状态码，无需响应体。平台行为：

| 接收端响应或错误 | 平台行为 |
| --- | --- |
| 200～299 | 成功，不再重试 |
| 300～399 | 不跟随重定向，不重试，**立即禁用** Webhook |
| 408、425、429 | 失败，进入重试 |
| 其他 400～499 | 最终失败，不重试 |
| 500～599 | 失败，进入重试 |
| DNS/连接/读写超时 | 失败，进入重试 |
| HTTPS 证书或主机名校验失败 | 不重试，**立即禁用** |
| 域名解析到私网/保留地址 | 禁止连接，**立即禁用** |

- 首次失败后最多重试 3 次，间隔依次为 10 秒、30 秒、1 分钟，共最多 4 次真实请求
- 默认连续 **20 个业务事件**最终失败后自动禁用 Webhook
- **可能重复**：同一事件多次投递使用相同 `event.id`，按此幂等去重
- **不保证顺序**：需要排序时用 `created_at`，最终状态以资源查询结果为准
- 重试时事件正文、外层 `id`、`created_at` 不变，但 `webhook-timestamp` 和签名每次重新生成

## 限制和注意事项

- 每个 Workspace 最多创建 **20 个** Webhook
- 投递事件保留 **7 天**，超期无法查询；Webhook 删除后已有事件在保留期内仍可查询
- 删除操作不可恢复，且会取消已产生但尚未投递的事件
- 列表接口不分页；事件查询接口使用游标分页
- 常见错误码：`11800016`（无效请求，400）、`11800001`（webhook not found，404）、`InvalidApiKey`（401）；测试接口另有 409（Webhook 未启用）和 502 / `11800015`（回调返回非 2xx）

> **注意**：重置密钥接口的 404 错误码为 `11800005`（failed to reset webhook signing secret），与其他接口的 404 错误码 `11800001`（webhook not found）不一致，做统一错误处理时需分别覆盖。

> **注意**：Signing Secret 只在创建和重置成功的响应中返回一次，查询详情与列表接口均不返回。若密钥遗失，只能重置轮换，且旧密钥立即失效——请在接收端同步更新后再触发重置，避免验签中断。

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


