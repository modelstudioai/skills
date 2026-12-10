# sandbox api

Harness Sandbox API 是百炼提供的沙箱资源管控接口，兼容 [E2B](https://docs.e2b.dev/api-reference) 协议，覆盖模板（镜像）管理、沙箱实例生命周期管理与模板文件上传。在此之上，托管 Agent API 提供"一键启动 Harness → 会话 → 对话 Turn → SSE 事件流"的高层封装，可直接在沙箱中运行 DeepSeek Harness 或 OpenClaw。两套接口均使用百炼 API Key 鉴权，管控面请求经百炼 AI 网关转发。

## 能力概览

| 接口族 | 基地址后缀 | 主要能力 |
| --- | --- | --- |
| Harness Sandbox（兼容 E2B） | `/api/v1/agentstudio/sandbox` | 模板 CRUD 与构建状态、实例创建/列举/连接/暂停/恢复/释放、官方镜像解析 |
| 模板文件 | `/api/v1/agentstudio/files` | 表单上传、预签名直传、确认、状态查询、下载、删除 |
| 托管 Agent | `/api/v1/agentstudio/agent-runtime` | 一键启动 Agent、Operation 查询、实例/会话/Turn 管理、SSE 事件、附件上传、释放 |

整体接口目录见 [Harness Sandbox API](../../raw/application-api-reference/sandbox-api.md)，协议兼容性与前提条件见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)。除"更新模版"为百炼自定义协议外，其余接口的方法、路径与响应结构贴近 E2B 官方定义，响应体**不**封装为百炼统一 `Result<T>` 结构。

## 前提条件与 Endpoint

1. 已开通百炼并创建 API Key。
2. 首次使用 Sandbox 需完成 SLR 服务授权。
3. 在控制台右上角获取工作空间 ID。

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```

`region` 当前仅支持 `cn-beijing`。托管 Agent 接口把路径末段换为 `agent-runtime`。

> **注意**：[概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) 与 [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) 中的文件接口 `BASE_URL` 为 `.../api/v1/agentstudio`（不含 `/sandbox`），而实例/模板类文档的 `BASE_URL` 为 `.../api/v1/agentstudio/sandbox`。拼接文件接口路径时请以 `/api/v1/agentstudio/files` 为准，不要重复叠加 `/sandbox`。

## 认证

所有请求通过 HTTP Header 携带百炼 API Key：

```text
Authorization: Bearer <your-api-key>
```

使用 E2B 官方 SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足 E2B 协议格式，百炼侧不用它做业务鉴权，推荐填 `e2b_${ALIYUN_UID}`。API Key 为账号级权限，勿提交到代码仓库。详见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

## 模板管理

模板分两类，由 `imageType` 标识（与 `templateType` 的 `CUSTOM`/`OFFICIAL` 不是同一概念）：

- **BASE**：基础镜像模板，不允许传 `harnessType`、`modelConfig`、`agentInfraConfig`。
- **MANAGED**：全托管模板，必须传 `harnessType`；只要传入 `modelConfig` 或 `agentInfraConfig`（即使是 `{}`），就必须显式设置 `imageType: "MANAGED"`。

| 操作 | 方法与路径 |
| --- | --- |
| 解析官方镜像 | `GET /sandbox/images/{imageName}` |
| 创建模版 | `POST /v3/templates`（兼容 `POST /templates`） |
| 列举模版 | `GET /v2/templates`（兼容 `GET /templates`） |
| 获取模版 | `GET /templates/{templateCode}` |
| 更新模版 | `PUT /templates/{templateCode}`（百炼扩展协议） |
| 获取构建状态 | `GET /templates/{templateCode}/builds/{buildID}/status` |
| 删除模版 | `DELETE /templates/{templateCode}` |

### 创建模板的关键参数

- `name`（必填）、`cpuCount` + `memoryMB`（必填，**必须同时传**且匹配平台规格组合）。
- `harnessType`：MANAGED 必填，取值 `dsh`、`openclaw`、`codex`、`hermes`；服务端按类型选镜像，更新时必须回传原类型，不允许修改。
- `fromImage`：BASE 可填完整镜像地址（官方镜像位于 `fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/`）；MANAGED 推荐不传，与服务端选中镜像不一致时返回 400。
- `resourceMode`（默认 `PRIVATE`）优先于兼容字段 `public`。
- `mntConfig[]`：`originFileId`（须为 `source=sandbox_template` 且 `available` 的文件）、`mountPath`（必须以 `/home/user/workspace/uploads/` 开头）、`originFileName`。
- `networkConfig.allowOut` / `denyOut`：支持 IPv4、IPv6、CIDR 与域名。

创建/更新成功返回 `templateID` 与 `buildID`，需轮询构建状态到 `ready` 才能创建实例。完整字段见 [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) 与 [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md)。

```bash
curl -X GET "$BASE_URL/templates/your-template-id/builds/your-build-id/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

构建状态取值 `building` / `ready` / `error`，失败时 `reason.code`、`reason.message` 给出原因，`logs`、`logEntries` 提供日志。

> **注意**：`ready` 仅代表镜像构建完成，**不代表**模型调用、模型 API Key 鉴权或 MCP `tools/call` 已验证；这些在创建实例后的初始化阶段才校验。同理，模板响应中的 `modelConfig.apiKeyConfigured` 只表示"是否配置过 Key"，不校验有效性；`maxTokens`、`reasoningEffort` 被存储或回显也不等于实际参与推理。参见 [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md)。

### 官方镜像目录

`GET /sandbox/images/{imageName}` 按目录名解析唯一镜像 URL，名称非法或候选不唯一返回 400，可用 `imageUrl` 查询参数精确筛选。

| 枚举 | 目录名称 | 支持 Agent 启动 |
| --- | --- | --- |
| `CODE_INTERPRETER` | `code-interpreter-v1` | 否 |
| `BROWSER` | `browser` | 否 |
| `ALL_IN_ONE` | `all-in-one` | 否 |
| `DEEPSEEK_HARNESS` | `deepseek-harness` | 是 |
| `OPENCLAW` | `openclaw` | 是 |

> **注意**：`harnessType` 在模板接口中的取值为 `dsh`/`openclaw`/`codex`/`hermes`，而托管 Agent 的 `harness_type` 取值为 `deepseek-harness`/`openclaw`，两套命名不可混用；`codex`、`hermes` 目前未出现在一键启动 Agent 的支持列表中。

## 实例管理

| 操作 | 方法与路径 | 成功响应 |
| --- | --- | --- |
| 创建实例 | `POST /sandboxes` | 200，含 `sandboxID` 与数据面信息 |
| 列举实例 | `GET /v2/sandboxes`（兼容 `GET /sandboxes`） | 数组 |
| 获取实例 | `GET /sandboxes/{sandboxID}` | 详情 |
| 连接实例 | `POST /sandboxes/{sandboxID}/connect` | 连接信息 |
| 暂停实例 | `POST /sandboxes/{sandboxID}/pause` | 204，无 body |
| 恢复实例 | `POST /sandboxes/{sandboxID}/resume` | 200，连接信息 |
| 释放实例 | `DELETE /sandboxes/{sandboxID}` | 204，无 body |

创建实例核心参数（详见 [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)）：

- `templateID`（必填）：模板必须已构建完成，否则返回 **409**。
- `timeout`：生命周期秒数，范围 `[300, 604800]`；`connect`、`resume` 也可传同范围的 `timeout`。
- `autoPause` / `autoResume`，或等价的 `lifecycle.on_timeout`（`pause`）、`lifecycle.auto_resume`；`autoResume` 兼容对象形式 `{"enabled": true}`。
- `allow_internet_access`、`envVars`、`metadata`（键值均为字符串）。
- `network`：`allowPublicTraffic`、`allowOut`、`denyOut`、`maskRequestHost`、`rules`；同时兼容 snake_case 写法，**不要同时传两套冲突值**。

响应中的 `domain`、`envdUrl`、`envdAccessToken`、`trafficAccessToken` 用于数据面访问；`bailianSandboxId` 为内部扩展标识，通常无需使用。列举实例支持 `templateID`（兼容 `templateId`/`template`）、`sandboxID`、`state`（`running`/`paused`）、`limit`（默认 20，最大 50）过滤。

```bash
curl -X POST "$BASE_URL/sandboxes/sbx-xxx/connect" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"timeout": 3600}'
```

> **注意**：[暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) 描述为"再次连接实例时自动恢复"，但是否自动恢复实际取决于 `autoResume` / `lifecycle.auto_resume` 配置；未开启时需显式调用 `resume`。另外，释放实例文档称对应 SDK 的 `kill()`，而示例代码使用 `client.sandboxes().release(...)` / `client.sandboxes.release(...)`，以 SDK 实际方法名为准。

## 模板文件

只有 `source=sandbox_template` 且 `status=available` 的文件才能写入模板的 `mntConfig`。两条上传路径：

**A. 表单直传**：`POST /files`，`multipart/form-data`，字段 `file` + `source=sandbox_template`，返回裸文件元数据（`id` 以 `file_` 开头）。

**B. 预签名直传**（需环境开启）：
1. `POST /files`（`application/json`，`filename` 必填，可选 `mime_type`、`size_bytes`、`source`）→ 返回 `id`、`upload_url`、`upload_expires_at`，`status=uploading`。
2. `PUT {upload_url}` 发送原始字节（非 multipart、非 JSON，不带平台 Authorization 头）。
3. `POST /files/{fileId}/complete` 触发校验。
4. `GET /files/{fileId}` 查询状态，或 SDK `awaitAvailable` / `wait_available` 轮询。

其余接口：`GET /files/{fileId}/content` 下载（二进制，需 `downloadable=true`）、`DELETE /files/{fileId}` 删除（200，`type=file_deleted`，不可恢复）。

状态机：`checking` → `available` / `rejected` / `type_rejected`；`uploading`、`failed`、`deleted` 不作为查询接口的可见状态。

| 维度 | 限制 |
| --- | --- |
| 单文件 / multipart 请求体 | 50 MB |
| 工作空间文件总容量 | 100 GB |
| 保存时效 | 30 天 |
| 扩展名 | `.yaml` 支持；`.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持；`.ts` 报视频格式错误 |

> **注意**：`available` **不等于**可下载，下载前必须检查 `downloadable` 字段。文件类型按扩展名校验，完整范围以接口返回为准。详见 [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md)。

## 托管 Agent

### 启动与实例

- `GET /template-config`：查询可用 Harness 镜像、CPU/内存组合与默认规格。
- `POST /instances`：一键启动，创建或复用个人模板 + 独立 Sandbox + 默认会话，返回 `data.instance_id` 与 `data.operation_id`，初始 `status=PENDING`。
- `GET /operations/{operationId}`：查询异步创建/释放进度，状态 `PENDING`/`RUNNING`/`SUCCEEDED`/`FAILED`/`UNKNOWN`；失败时 `data.error.phase` 可为 `create_template`、`allocate_sandbox`、`start_harness`。
- `GET /instances`、`GET /instances/{instanceId}`：游标分页列举与详情；SDK `connect()` 仅对 `READY` 实例返回 Handle，不会新建实例。

启动请求关键参数（见 [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md)）：

- `harness_type`（必填）：`deepseek-harness` 或 `openclaw`。
- `template_id`：复用已就绪模板，与 `image_name`、`image_url`、`template_name`、`compute` **互斥**。
- `compute`：`cpu` + `memory_mib`，省略时用目录默认规格。
- `runtime_budget_seconds`：远端 Sandbox 总运行预算，`[300, 604800]`，默认 **1800**（不是 SDK 本地等待时长）。
- `model_config`：`base_url`（提供模型 ID 或 Key 时必填）、`model_id`（≤128 字符）、`api_key`（模型 Key，独立于平台 API Key，不在响应中返回）。

实例生命周期状态：`PROVISIONING`、`INITIALIZING`、`READY`、`PAUSED`、`STOPPING`、`STOPPED`、`FAILED`、`EXPIRED`。`data.sandbox_id` 才是普通 Harness Sandbox API 使用的公开 Sandbox ID。

### 会话与 Turn

| 操作 | 方法与路径 |
| --- | --- |
| 新建独立会话 | `POST /instances/{instanceId}/sessions`（body 为 `{}`，多余键返回 422 `UNSUPPORTED_CAPABILITY`） |
| 列举会话 | `GET /instances/{instanceId}/sessions` |
| 提交 Turn | `POST /sessions/{sessionId}/turns` |
| 列举 Turn | `GET /sessions/{sessionId}/turns` |
| Turn 详情 | `GET /turns/{turnId}` |
| 取消 Turn | `POST /turns/{turnId}/cancel` |
| 事件订阅 | `GET /turns/{turnId}/events`（SSE） |

提交 Turn 的约束（见 [提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md)）：

- `input`：文本块数组，每项严格为 `{"type":"text","text":"…"}`，1–128 项，总文本 1–1048576 UTF-8 字节；不接受图片/文件内容块。
- `attachment_ids`：最多 16 个、非空且不重复，须同身份同实例；`[]` 表示无附件，显式 `null` 无效。
- `deadline_seconds`：远端执行期限，1–3600，默认 **120**；显式 `null` 无效。
- 所属实例须为 `READY`。

Turn 状态：`ACCEPTED`、`RUNNING`、`CANCEL_REQUESTED`、`SUCCEEDED`、`CANCELLED`、`FAILED`、`UNKNOWN`。详情返回 `output`（文本块）、`output_status`（非终态 `partial`；终态 `complete`/`truncated`/`refused`/`partial`/`unknown`）、`stop_reason`（`end_turn`、`cancelled`、`max_tokens`、`max_turn_requests`、`refusal`、`native_error`、`not_dispatched`）、`events_end_seq`。

SSE 事件流：`Accept: text/event-stream`，`after_seq`（默认 0）只重放序号大于游标的事件；也可用 `Last-Event-ID: <turn_id>:<sequence>`，两者同时提供时须一致。事件 `sequence` 从 1 连续递增，`event_id` 即 SSE `id:`，data 不套 `request_id`/`data` envelope。

> **注意**：`CANCEL_REQUESTED` 只表示取消处理中，**不等于已取消**，最终状态须以 `GET /turns/{turnId}` 为准。同时请区分三类"时长"：`deadline_seconds`（远端轮次期限）、`runtime_budget_seconds`（远端 Sandbox 预算）与 SDK 的 `wait` / `timeout`（纯本地轮询预算，不作为 HTTP 参数发送）。

### 附件与释放

- `POST /instances/{instanceId}/files?name=<urlencoded>`：发送**原始字节**（`application/octet-stream`，非 multipart、非 base64），实例须 `READY`。文件名解码后非空白、≤255 UTF-8 字节，禁止 `/`、`\`、`.`、`..` 与控制字符。默认上限 **16777216 字节（16 MiB）**，超限 413，实际以实例 `max_upload_bytes` 为准。返回 `data.file_id`（Agent 附件 ID，**不是**模板文件 ID）与 `data.path`（形如 `/workspace/uploads/<file_id>/<name>`）。
- `DELETE /instances/{instanceId}`：异步释放底层 Sandbox，返回释放 Operation，**个人模板保留**；重复释放可返回同一 Operation 的当前状态。路径必须填 Agent 实例 ID，不能填普通 Sandbox ID。

## 分页约定

不同接口族的分页方式不一致，接入时需注意：

| 接口 | 分页方式 | limit |
| --- | --- | --- |
| `GET /v2/sandboxes` | 单页条数 | 默认 20，最大 50 |
| `GET /v2/templates` | `pageNo` 页码（从 1 开始，超范围返回空数组） | 默认 100，最大 100 |
| Agent 实例 / 会话 / Turn 列表 | `cursor` 游标（≤256 字符，用上一页 `next_cursor`） | 默认 50，范围 1–100 |

游标须来自同一身份、同一资源集合与同一父资源；最后一页省略 `next_cursor`。

## 错误码

错误响应结构：

```json
{ "code": 100004, "message": "参数缺失", "requestID": "request-id" }
```

| HTTP | 含义 |
| --- | --- |
| 400 | 参数缺失、格式错误、超出取值范围 |
| 401 | API Key 无效 |
| 404 | 模版或实例不存在 |
| 409 | 当前资源状态不允许该操作（模板未 ready 就建实例、模板仍有活跃实例就删除） |
| 415 | 文件类型不支持，或请求体不是 `multipart/form-data` |
| 500 / 501 | 服务内部异常 / 当前版本暂不支持 |

文件相关错误码：`100005`(400, `source` 只支持 `sandbox_template`)、`11900001`(500)、`11900006`/`11900023`(404)、`11900007`(403)、`11900008`/`RequestEntityTooLarge`(413)、`11900014`/`11900019`(415)、`11900024`(400)。完整列表见 [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。

## 限制与注意事项

- **地域**：当前仅 `cn-beijing`。
- **实例时长**：`timeout` / `runtime_budget_seconds` 上限 604800 秒（7 天）。全托管沙箱最长运行 7 天，到期自动释放；删除模板**不能**替代释放实例。
- **模板删除前置**：模板存在 running 或 paused 实例时返回 409，错误 message 会带 `sandboxId`、`sandboxInstanceId`，需先释放实例。MANAGED 模板同样遵守该校验。
- **类型不可切换**：BASE 与 MANAGED 不能互转，`harnessType` 创建后不可修改，通过 `fromImage` 换镜像改类型也会返回 400。
- **挂载路径**：`mountPath` 不在 `/home/user/workspace/uploads/` 下时接口仍接受配置，但实例中不会出现文件——这是静默失败，务必自查。
- **敏感信息**：模板与实例响应不返回模型 API Key 明文或内部凭据引用，仅以 `apiKeyConfigured`、`credential_source`（`EXPLICIT`/`NONE`）表示配置状态。
- **列举模板**不逐项查询构建状态，不承诺每项包含实时构建信息；需要构建详情请用获取模板或构建状态接口。
- **ID 不要混用**：Agent `instance_id` ≠ Sandbox `sandboxID`；Turn 结果中的 `sandbox_id` 仅为结果元数据；Agent 附件 `file_id` ≠ 模板文件 `file_` ID。

## 来源文档

- [Harness Sandbox API](../../raw/application-api-reference/sandbox-api.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api)
- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-create)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-list)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-connect)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-get)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-pause)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-image-resolve)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-files)
- [表单上传模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-form.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-form)
- [申请预签名上传票据](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-ticket.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-ticket)
- [使用签名 URL 直传内容](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-content.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-content)
- [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-status)
- [确认上传完成](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-confirm.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-confirm)
- [下载模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-download)
- [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-delete)
- [托管 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent)
- [启动与实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-start)
- [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-launch)
- [查询创建或释放操作](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-operation)
- [查询或重新取得 Agent Handle](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-get)
- [会话与 Turn](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-turn)
- [提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-create)
- [列举会话的 Turn](../../raw/_short/sandbox-api-agent-turn-list-fae1afce9a510a6f.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-list)
- [查询 Turn 详情与结果](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-get)
- [取消 Turn](../../raw/_short/sandbox-api-agent-turn-cancel-762c863dd34ad1da.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-cancel)
- [订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-events)
- [附件与释放](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-attachment-release.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-attachment-release)
- [上传 Agent 附件](../../raw/_short/sandbox-api-agent-file-upload-f3520eff1ec0b740.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-file-upload)
- [释放 Agent](../../raw/_short/sandbox-api-agent-release-0bcd71ed5a59b3c8.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-release)
- [列举已有会话](../../raw/_short/sandbox-api-agent-session-list-f98c750145a2eb91.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-list)
- [查询可用镜像与规格](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-template-config.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-template-config)
- [列举 Agent 实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-list)
- [新建独立会话](../../raw/_short/sandbox-api-agent-session-create-7c6cc37785074951.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-create)


