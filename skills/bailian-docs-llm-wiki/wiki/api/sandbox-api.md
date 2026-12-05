# sandbox api

Sandbox API 是百炼提供的沙箱管控面接口，兼容 [E2B](https://e2b.dev/docs) 协议，覆盖沙箱实例的生命周期管理、模版管理与挂载文件上传。请求经阿里云百炼 AI 网关转发，响应结构贴近 E2B 原生定义，不封装为百炼统一的 `Result<T>` 结构。除「更新模版」为百炼自定义协议外，其余接口的通用字段与语义可对照 E2B 官方 API 文档理解。

## 前提条件与 Endpoint

调用前需完成三件事（详见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)）：

1. 开通百炼并创建 API Key；
2. 首次使用 Sandbox 需完成 SLR 服务授权；
3. 在控制台右上角下拉菜单获取工作空间 ID。

基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

下文示例中的 `BASE_URL` 均指该基地址，`BAILIAN_API_KEY` 为百炼 API Key。

## 认证

管控面统一使用 HTTP Header 携带百炼 API Key：

```text
Authorization: Bearer <your-api-key>
```

使用 E2B SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足 E2B 协议格式，百炼侧不用它做业务鉴权，推荐填 `e2b_${ALIYUN_UID}`。API Key 具有账号级权限，不要提交到代码仓库或公开分享。配置细节见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

## 可用接口一览

### 实例管理

| 能力 | 方法 | 路径 | 成功状态码 |
| --- | --- | --- | --- |
| 创建实例 | `POST` | `/sandboxes` | 201 |
| 列举实例 | `GET` | `/v2/sandboxes`（兼容 `/sandboxes`） | 200 |
| 获取实例 | `GET` | `/sandboxes/{sandboxID}` | 200 |
| 连接实例 | `POST` | `/sandboxes/{sandboxID}/connect` | 200 |
| 暂停实例 | `POST` | `/sandboxes/{sandboxID}/pause` | 204 |
| 恢复实例 | `POST` | `/sandboxes/{sandboxID}/resume` | 200 |
| 释放实例 | `DELETE` | `/sandboxes/{sandboxID}` | 204 |

对应 E2B SDK 方法：获取实例 `get_info()`、连接 `connect()`、暂停 `pause()`、释放 `kill()`。

### 模版管理

| 能力 | 方法 | 路径 | 成功状态码 |
| --- | --- | --- | --- |
| 创建模版 | `POST` | `/v3/templates`（兼容 `/templates`） | 202 |
| 列举模版 | `GET` | `/v2/templates`（兼容 `/templates`） | 200 |
| 获取模版 | `GET` | `/templates/{templateCode}` | 200 |
| 更新模版 | `PUT` | `/templates/{templateCode}` | 200 |
| 获取构建状态 | `GET` | `/templates/{templateCode}/builds/{buildID}/status` | 200 |
| 删除模版 | `DELETE` | `/templates/{templateCode}` | 204 |

`templateCode` 即创建接口返回的 `templateID`。获取构建状态另有兼容路由 `GET /templates/{templateCode}/builds/{buildID}`。

## 典型使用流程

```text
上传挂载文件（可选） → 创建模版(202, building) → 轮询构建状态至 ready
    → 创建实例(201, running) → connect / pause / resume → DELETE 释放
```

### 1. 创建模版

`cpuCount` 与 `memoryMB` **必须同时传递且大于 0**，并匹配平台支持的规格组合；非法 JSON 会返回明确的格式错误。关键参数（完整列表见 [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | 必填，模版名称 |
| `cpuCount` / `memoryMB` | integer | 必填，vCPU 数与内存（MB），需成对匹配规格 |
| `fromImage` | string | 基础镜像完整地址；缺省使用平台默认代码解释器镜像 |
| `mntConfig` | array\<object\> | 文件挂载，子字段 `originFileId`、`mountPath`、`originFileName` |
| `networkConfig` | object | `allowOut`（白名单）、`denyOut`（黑名单） |
| `envConfig` | object | 写入运行环境的环境变量，值为字符串 |
| `autoPauseTime` | integer | 到期自动暂停时间，秒，[300, 604800] |
| `maxRunningTimeout` | integer | 最大运行时间，秒，[300, 604800]，到期自动释放 |
| `tags` / `alias` / `description` | - | E2B 标签、别名与描述 |

官方镜像位于 `fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/` 下，可选 `code-interpreter-v1`、`browser`、`all-in-one`。

超时行为优先级：只传 `autoPauseTime` → 到期暂停；两者都传 → `maxRunningTimeout` 优先（到期释放）；都不传 → 默认最大运行时间 604800 秒。

```bash
curl -X POST "$BASE_URL/v3/templates" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-template",
    "cpuCount": 1,
    "memoryMB": 2048,
    "envConfig": {"STAGE": "dev"},
    "networkConfig": {"allowOut": ["example.com"], "denyOut": ["10.0.0.0/8"]},
    "autoPauseTime": 1800,
    "maxRunningTimeout": 3600
  }'
```

响应返回 `templateID`、`buildID`、`buildStatus`（通常为 `building`）、`version` 等字段。

> **注意**：`tags` 与 `aliases` 在能够被后续列举/获取模版稳定返回前不作为持久化字段，不要依赖它们做业务逻辑。

### 2. 等待构建完成

用 `GET /templates/{templateCode}/builds/{buildID}/status` 轮询，`status` 取值 `building` / `ready` / `error`；失败时返回 `reason`（含 `code`、`message`），并可通过 `logs`、`logEntries` 排查。**只有 `ready` 后才能创建实例**，否则创建实例返回 409。

### 3. 创建实例

基于已构建完成的模版创建，返回 `sandboxID` 及数据面访问信息（`domain`、`envdUrl`、`envdAccessToken`、`trafficAccessToken`）。主要参数见 [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `templateID` | string | 必填，构建完成的模版 ID |
| `timeout` | integer | 生命周期时长，秒，[300, 604800] |
| `allow_internet_access` | boolean | 是否允许访问公网 |
| `metadata` / `envVars` | object | 自定义元数据 / 实例级环境变量，键值均为字符串 |
| `autoPause` | boolean | `timeout` 到期后是否暂停 |
| `autoResume` | boolean | 连接时是否自动恢复，兼容 `{"enabled": true}` |
| `lifecycle` | object | `on_timeout`（如 `pause`）、`auto_resume` |
| `network` | object | `allowOut`、`denyOut`、`maskRequestHost`、`rules`；兼容 snake_case 写法 |

```bash
curl -X POST "$BASE_URL/sandboxes" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "templateID": "your-template-id",
    "timeout": 3600,
    "allow_internet_access": true,
    "envVars": {"STAGE": "dev"},
    "lifecycle": {"on_timeout": "pause", "auto_resume": true}
  }'
```

### 4. 生命周期操作

- **连接**：`POST /sandboxes/{id}/connect`，请求体可选，可带 `timeout` 重设超时；返回 token 与 domain。
- **暂停**：`POST /sandboxes/{id}/pause`，保留文件系统与内存状态，返回 204 无响应体。
- **恢复**：`POST /sandboxes/{id}/resume`，从暂停时的状态继续运行，可带 `timeout`，返回 200 与完整连接信息。
- **释放**：`DELETE /sandboxes/{id}`，回收计算与网络资源，返回 204，**释放后不可恢复**。

> **注意**：[暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) 描述为「再次连接实例时自动恢复」，而创建实例的 `autoResume` / `lifecycle.auto_resume` 是可配置开关。是否需要显式调用 `resume` 取决于实例的生命周期配置，建议以 `auto_resume` 的实际取值为准，不要假定所有暂停实例都会在 connect 时自动恢复。

### 5. 查询与过滤

- 列举实例 `GET /v2/sandboxes`：支持 `templateID`（兼容 `templateId`、`template`）、`sandboxID`、`state`（如 `running`、`paused`）、`limit`（默认 20，最大 50）。响应直接返回数组，不封装分页对象。
- 列举模版 `GET /v2/templates`：`limit` 默认 100、最大 100，配合 `cursor` 游标分页；元素含 `spawnCount`（实例数）、`buildCount`（版本数）。
- 获取实例 `GET /sandboxes/{id}`：额外返回 `cpuCount`、`memoryMB`、`allowInternetAccess`、`network`、`lifecycle`；无网络或生命周期配置时字段省略或为空对象。
- 获取模版 `GET /templates/{templateCode}`：返回 `builds` 数组，含 `buildID`、`status`、`diskSizeMB`、`finishedAt`（无法提供准确值时省略）等。

> **注意**：请求与响应的命名风格不一致——创建实例请求用 `lifecycle.on_timeout` / `auto_resume`，获取实例响应返回 `lifecycle.onTimeout` / `autoResume`；模版侧请求用 `networkConfig`，实例响应用 `network.allowPublicTraffic`。序列化/反序列化时需分别处理，不要复用同一套字段名。

## 模版更新与删除

**更新**（`PUT /templates/{templateCode}`）为百炼扩展协议，不声明完全兼容 E2B Update Template v2。未传字段保留原值；`cpuCount` 与 `memoryMB` 必须同时传；`envConfig` 为**整体替换**而非合并；`mntConfig` 传入时重新校验文件 ID。`templateID` 保持不变，`version` 每次成功更新递增，`createdAt` 为首次创建时间、`updatedAt` 为本次更新时间。更新成功仅代表新一轮构建已提交（`buildStatus` 可能为 `building`），能否创建实例仍以构建状态为准。

**删除**（`DELETE /templates/{templateCode}`）：若模版仍有运行中或暂停中的实例，返回 409 并在 `message` 中给出 `sandboxId`、`sandboxInstanceId`，需先释放这些实例。成功返回 204 无响应体。

## 文件上传（挂载文件）

`mntConfig` 引用的文件必须先通过文件接口上传，且 `source=sandbox_template`、`status=available`：

```text
POST https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/files
```

**表单上传**：

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./config.json" \
  -F "source=sandbox_template"
```

**预签名上传**（适合大文件/直传 OSS）：JSON 方式申请（`filename`、`mimeType`、`sizeBytes`、`source`）→ 将内容 PUT 到 `upload_url` → `POST /files/{file_id}/complete` → 轮询 `GET /files/{file_id}` 直到 `status=available`。

> **注意**：PUT 到 `upload_url` 时不要额外设置 `Content-Type`，否则可能返回 `403 SignatureDoesNotMatch`。

挂载路径约束：`mountPath` 必须以 `/home/user/workspace/uploads/` 开头，推荐写完整文件路径。**路径不在该目录下时接口仍会接受配置，但实例中不会出现文件**——这类静默失败需自行校验。`mountPath` 为目录时 `originFileName` 不生效。

文件限制：

| 维度 | 限制 |
| --- | --- |
| 单文件大小 | 50 MB（multipart 请求体同样受限） |
| 工作空间文件总容量 | 100 GB |
| 保存时效 | 30 天 |

文件类型按扩展名校验：`.yaml` 可上传；`.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持；`.ts` 会被判为视频格式错误。完整范围以接口返回为准。

## 错误处理

错误响应结构：

```json
{ "code": 100004, "message": "参数缺失", "requestID": "request-id" }
```

常见 HTTP 状态码：400 参数问题、401 API Key 无效、404 模版或实例不存在、409 资源状态不允许该操作、415 文件类型不支持或非 multipart、500 内部异常、501 当前版本暂不支持。

文件相关错误码（完整表见 [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)）：

| code | HTTP | 说明 |
| --- | --- | --- |
| `100005` | 400 | `source` 只支持 `sandbox_template` |
| `11900006` / `11900023` | 404 | 文件不存在 / 正在内容校验暂不可用 |
| `11900008` / `RequestEntityTooLarge` | 413 | 超过大小上限 / multipart 超 50 MB |
| `11900014` / `11900019` | 415 | 文件类型不被允许 / 视频格式不支持 |
| `11900024` | 400 | 文件不是沙箱模版来源 |

## 限制与注意事项汇总

- 地域仅 `cn-beijing`；Endpoint 必须带正确的 `workspace_id`，否则鉴权/路由失败。
- 所有 `timeout`、`autoPauseTime`、`maxRunningTimeout` 取值范围为 [300, 604800] 秒。
- 模版构建未完成时创建实例返回 409；模版有活跃实例时删除返回 409。
- 网络规则不对称：`allowOut` 支持 IPv4、IPv6、CIDR 和域名；`denyOut` **仅支持 IPv4、IPv6、CIDR，不支持域名**。
- 列举接口的分页语义不同：实例列举只有 `limit`（≤50）且直接返回数组；模版列举支持 `cursor`（`limit` ≤100）。
- 响应中的 `bailianSandboxId` 为百炼扩展标识，开发者通常无需使用；后续调用统一使用 `sandboxID`。

## 来源文档

- [Sandbox API](../../raw/application-api-reference/sandbox-api.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api)
- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-list)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-create)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-pause)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-get)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-connect)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)



