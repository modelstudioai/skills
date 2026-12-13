# sandbox api

Harness Sandbox API 是百炼提供的沙箱管控接口，兼容 [E2B](https://docs.e2b.dev/api-reference) 协议，覆盖沙箱实例生命周期、模版构建与文件挂载，并在此基础上扩展了「托管 Agent」能力（一键启动 DeepSeek Harness / OpenClaw，并以会话 + Turn 的方式对话）。管控面请求经百炼 AI 网关转发，使用百炼 API Key 鉴权；数据面访问凭据由创建/连接实例接口返回。除「更新模版」为百炼自定义协议外，其余接口的字段语义可对照 E2B 官方文档理解。

## 接入准备

前提条件（详见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)）：

1. 开通百炼并创建 API Key。
2. 首次使用 Sandbox 需完成 SLR 服务授权。
3. 在控制台右上角获取工作空间 ID。

### Endpoint

基地址按工作空间与地域拼装，`region` 当前**仅支持 `cn-beijing`**：

| 用途 | Base URL |
| --- | --- |
| 实例、模版、官方镜像 | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| 模板文件 | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio` |
| 托管 Agent | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime` |

### 认证

```text
Authorization: Bearer <your-bailian-api-key>
```

使用 E2B SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足协议格式，不参与百炼业务鉴权，推荐填 `e2b_${ALIYUN_UID}`。响应体贴近 E2B 原生结构，**不封装为百炼统一 `Result<T>`**；托管 Agent 接口则使用 `request_id` + `data` 包装（文件与镜像解析接口为裸 JSON）。详见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

## 模版管理

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 解析官方镜像 | `GET /sandbox/images/{imageName}` | 目录名解析为唯一镜像 URL；候选不唯一时用 `imageUrl` 筛选 |
| 创建模版 | `POST /v3/templates`（兼容 `POST /templates`） | 返回 `templateID` + `buildID` |
| 列举模版 | `GET /v2/templates`（兼容 `GET /templates`） | `limit` 默认/最大 100，`pageNo` 从 1 开始 |
| 获取模版 | `GET /templates/{templateCode}` | 含规格、`builds`、`modelConfig` 公开视图 |
| 更新模版 | `PUT /templates/{templateCode}` | 百炼扩展协议，`version` 递增并触发新构建 |
| 查询构建状态 | `GET /templates/{templateCode}/builds/{buildID}/status` | `building` / `ready` / `error` |
| 删除模版 | `DELETE /templates/{templateCode}` | 存在运行中或暂停中实例时返回 409 |

关键请求字段（见 [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)）：

- `name`、`cpuCount`、`memoryMB` 必填；CPU 与内存**必须同时传递**且匹配平台规格组合（可通过 `GET /template-config` 查询可选组合）。
- `imageType`：`BASE`（基础模版）或 `MANAGED`（全托管）。BASE 不允许传 `harnessType`、`modelConfig`、`agentInfraConfig`；只要传入 `modelConfig` 或 `agentInfraConfig`（即使是 `{}`），必须显式声明 `imageType: "MANAGED"`。
- `harnessType`：MANAGED 必填，取值 `dsh`、`openclaw`、`codex`、`hermes`；镜像由服务端选择，更新时必须回传原类型，不可切换。
- `fromImage`：BASE 可填完整镜像地址（官方镜像位于 `fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/`）；MANAGED 推荐不传，与 `harnessType` 冲突时返回 400。
- `resourceMode`（默认 `PRIVATE`）优先于兼容字段 `public`。
- `mntConfig[]`：`originFileId` 必须是 `source=sandbox_template` 且 `available` 的文件；`mountPath` 必须以 `/home/user/workspace/uploads/` 开头。
- `networkConfig.allowOut` / `denyOut`：支持 IPv4、IPv6、CIDR 与域名。

官方镜像目录（[解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md)）：`code-interpreter-v1`、`browser`、`all-in-one` 不支持 Agent 启动；`deepseek-harness`、`openclaw` 支持 Agent 启动。

> **注意**：`imageType`（`BASE`/`MANAGED`）与 `templateType`（`CUSTOM`/`OFFICIAL`）是不同概念；BASE 与 MANAGED 不能相互切换，也不能通过换镜像改变类型。

> **注意**：构建状态 `ready` 仅代表镜像构建完成，模型调用、模型 API Key 鉴权与 MCP `tools/call` 在创建实例后的初始化阶段才校验（见 [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md)）。同理，`modelConfig.apiKeyConfigured` 只表示已配置 Key，不校验有效性；`maxTokens`、`reasoningEffort` 被回显不等于实际参与推理。

## 实例管理

| 操作 | 方法与路径 | 成功响应 |
| --- | --- | --- |
| 创建实例 | `POST /sandboxes` | 返回 `sandboxID`、`domain`、`envdAccessToken`、`trafficAccessToken`、`envdUrl`、`state` |
| 列举实例 | `GET /v2/sandboxes`（兼容 `GET /sandboxes`） | 支持 `templateID`、`sandboxID`、`state` 过滤；`limit` 默认 20、最大 50 |
| 获取实例 | `GET /sandboxes/{sandboxID}` | 含规格、网络与生命周期配置；不存在返回 404 |
| 连接实例 | `POST /sandboxes/{sandboxID}/connect` | 返回数据面 token 与 domain，可带 `timeout` |
| 暂停实例 | `POST /sandboxes/{sandboxID}/pause` | 204，保留文件系统与内存状态 |
| 恢复实例 | `POST /sandboxes/{sandboxID}/resume` | 200 + 完整连接信息，可带 `timeout` |
| 释放实例 | `DELETE /sandboxes/{sandboxID}` | 204，**不可恢复** |

创建实例关键参数（[创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)）：

- `templateID` 必填，模版未构建完成时返回 409。
- `timeout`：秒，取值 `[300, 604800]`（connect / resume 同范围）。
- `autoPause`、`autoResume`（兼容 `{"enabled": true}`）；等价的 `lifecycle.on_timeout`（`pause`）、`lifecycle.auto_resume`。
- `envVars`、`metadata`：键值均为字符串。
- `network`：`allowPublicTraffic`、`allowOut`、`denyOut`、`maskRequestHost`、`rules`；同时兼容 snake_case 写法（`allow_public_traffic` 等），**不要同时传两套冲突值**。

典型流程：创建模版 → 轮询构建状态至 `ready` → 创建实例 → 用返回的 `envdUrl` / token 访问数据面 → 暂停或释放。

> **注意**：[释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) 正文称对应 SDK 的 `kill()`，而示例代码使用 `client.sandboxes().release(...)` / `client.sandboxes.release(...)`。以你所用 SDK 版本的实际方法名为准。

## 模板文件

用于向模版挂载配置/数据文件，两条上传路径（见 [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md)）：

**A. 表单直传**

```bash
curl -X POST "$BASE_URL/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -F "file=@config.json" \
  -F "source=sandbox_template"
```

**B. 预签名三步上传**

1. `POST /files`（`application/json`，带 `filename`、可选 `mime_type`/`size_bytes`、`source=sandbox_template`）→ 返回 `id`、`upload_url`、`upload_expires_at`，状态 `uploading`。
2. `PUT {upload_url}` 发送原始字节（非 multipart，不带平台 Authorization 头）。
3. `POST /files/{fileId}/complete` 触发校验。

其余接口：`GET /files/{fileId}` 查询状态、`GET /files/{fileId}/content` 下载二进制、`DELETE /files/{fileId}` 删除（返回 `type=file_deleted`，不可恢复）。

状态机：`checking` → `available` / `rejected` / `type_rejected`；**仅 `available` 可写入 `mntConfig`**。`uploading`、`failed`、`deleted` 不作为查询接口的可见状态。

文件限制：

| 维度 | 限制 |
| --- | --- |
| 单文件 / multipart 请求体 | 50 MB |
| 工作空间总容量 | 100 GB |
| 保存时效 | 30 天 |

> **注意**：`available` **不等于**可下载，下载前必须检查 `downloadable` 字段。

> **注意**：文件类型按扩展名校验，`.yaml` 可上传，而 `.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持，`.ts` 会被判为视频格式错误；完整范围以接口返回为准。

> **注意**：`mountPath` 不在 `/home/user/workspace/uploads/` 下时接口仍接受配置，但实例中不会出现该文件——这是静默失败，需自行校验路径。

## 托管 Agent

在 Sandbox 之上一层封装，Base URL 为 `.../api/v1/agentstudio/agent-runtime`，响应统一为 `request_id` + `data`。

| 操作 | 方法与路径 |
| --- | --- |
| 查询可用镜像与规格 | `GET /template-config` |
| 一键启动 | `POST /instances` |
| 查询创建/释放操作 | `GET /operations/{operationId}` |
| 列举 / 查询实例 | `GET /instances`、`GET /instances/{instanceId}` |
| 新建 / 列举会话 | `POST`、`GET /instances/{instanceId}/sessions` |
| 提交 / 列举 Turn | `POST`、`GET /sessions/{sessionId}/turns` |
| Turn 详情 / 取消 / 事件 | `GET /turns/{turnId}`、`POST /turns/{turnId}/cancel`、`GET /turns/{turnId}/events` |
| 上传附件 | `POST /instances/{instanceId}/files?name=<urlencoded>` |
| 释放 | `DELETE /instances/{instanceId}` |

启动参数要点（[一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md)）：

- `harness_type` 必填，取值 `deepseek-harness` 或 `openclaw`。
- `template_id` 与 `image_name`、`image_url`、`template_name`、`compute` **互斥**（复用模板时不可填规格）。
- `runtime_budget_seconds`：`[300, 604800]`，默认 1800，是远端运行预算而非 SDK 等待时长。
- `model_config`：`base_url`（提供 model_id 或 api_key 时必填）、`model_id`（≤128 字符）、`api_key`（模型 Key，独立于平台 API Key，不在响应中返回）。
- 返回 `operation_id` + `instance_id`，初始 `status=PENDING`；需轮询 Operation 至 `SUCCEEDED` 并确认实例 `READY`。失败时 `error.phase` 可为 `create_template`、`allocate_sandbox`、`start_harness`。

实例状态：`PROVISIONING`、`INITIALIZING`、`READY`、`PAUSED`、`STOPPING`、`STOPPED`、`FAILED`、`EXPIRED`。会话/Turn 相关写操作要求实例为 `READY`。

Turn 参数（[提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md)）：

- `input`：严格为 `{"type":"text","text":"…"}` 的数组，1–128 项，总文本 1–1048576 UTF-8 字节；不接受图片/文件内容块。
- `attachment_ids`：最多 16 个、非空且不重复，须同身份同实例；`[]` 表示无附件，显式 `null` 无效。
- `deadline_seconds`：1–3600，默认 120（远端执行期限，与 SDK `awaitResult(wait)` 的本地等待预算无关）。
- Turn 状态：`ACCEPTED`、`RUNNING`、`CANCEL_REQUESTED`、`SUCCEEDED`、`CANCELLED`、`FAILED`、`UNKNOWN`；`stop_reason` 可为 `end_turn`、`cancelled`、`max_tokens`、`max_turn_requests`、`refusal`、`native_error`、`not_dispatched`。
- 取消是异步的，`CANCEL_REQUESTED` ≠ 已取消，最终状态以 `GET /turns/{turnId}` 为准。
- 事件流为 SSE：`after_seq`（默认 0）或 `Last-Event-ID: <turn_id>:<sequence>` 续读，两者同时提供须一致；事件 `sequence` 从 1 连续递增，data 不套 `request_id`/`data` 外壳。

附件上传发送**原始字节**（`application/octet-stream`，非 multipart、非 base64），`name` 需 URL 编码、≤255 UTF-8 字节且禁止路径分隔符与控制字符；默认上限 16777216 字节（16 MB），实际以实例 `max_upload_bytes` 为准，超限 413。返回的 `file_id` 用于 `attachment_ids`，**不是模板文件 ID**。

释放 Agent 为异步操作，返回 Operation，个人模板保留；重复释放会复用同一 Operation。

> **注意**：模版接口的 `harnessType` 取值为 `dsh`、`openclaw`、`codex`、`hermes`，而托管 Agent 与 `template-config` 的 `harness_type` 仅列出 `deepseek-harness`、`openclaw`。两套命名/开放范围不一致，跨接口传值时不要直接复用字符串。

> **注意**：Agent 实例 ID（`ai_...`）与 Sandbox ID（`sbx_...`）不可混用；Turn 结果中的 `sandbox_id` 仅为结果元数据，不能作为 Harness Sandbox API 的 `sandboxID` 使用。

## 错误码

错误响应形如：

```json
{ "code": 100004, "message": "参数缺失", "requestID": "request-id" }
```

| HTTP | 含义 |
| --- | --- |
| 400 | 参数缺失、格式错误、超出取值范围 |
| 401 | API Key 无效 |
| 404 | 模版或实例不存在 |
| 409 | 当前资源状态不允许该操作（模版未 ready 就建实例、有活跃实例就删模版） |
| 413 | 请求体/文件超过大小上限 |
| 415 | 文件类型不支持，或请求体不是 `multipart/form-data` |
| 422 | 不支持的能力（如会话创建传入额外键，`UNSUPPORTED_CAPABILITY`） |
| 500 / 501 | 服务内部异常 / 当前版本暂不支持 |

文件相关错误码：`100005`(400 source 非 `sandbox_template`)、`11900001`(500 上传失败)、`11900006`/`11900023`(404 不存在或校验中)、`11900007`(403 不可下载)、`11900008`(413 超限)、`11900014`(415 类型不允许)、`11900019`(415 视频格式不支持)、`11900024`(400 非沙箱模版来源)、`RequestEntityTooLarge`(413 multipart 超 50 MB)。完整列表见 [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。

## 限制与注意事项

- **地域**：仅 `cn-beijing`；Endpoint 必须带正确的工作空间 ID，否则鉴权/资源归属不匹配。
- **生命周期**：`timeout` / `runtime_budget_seconds` 上限 604800 秒（7 天）。全托管沙箱最长运行 7 天，到期未手动暂停或恢复则自动释放。
- **删除模版 ≠ 释放实例**：MANAGED 模版同样做关联实例校验，不会自动清理实例，需先调用释放接口（见 [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md)）。
- **分页差异**：实例列举 `limit` 最大 50（页码式无，按状态过滤）；模版列举 `limit` 最大 100 且用 `pageNo`；托管 Agent 的实例/会话/Turn 列举为游标分页，`limit` 1–100 默认 50，`cursor` ≤256 字符且须来自同身份、同资源集合、同父资源。
- **不可逆操作**：释放实例、删除模版文件、删除模版均不可恢复。
- **凭据安全**：百炼 API Key 为账号级权限；模型 API Key 与平台 Key 相互独立，响应只返回 `apiKeyConfigured` / `credential_source`，不回显明文。
- **协议兼容边界**：`PUT /templates/{templateCode}` 不声明完全兼容 E2B Update Template v2；E2B 官方 SDK 可用，但百炼扩展字段（`imageType`、`harnessType`、`mntConfig`、托管 Agent 全套接口）需按本文与对应原文使用。

## 来源文档

- [Harness Sandbox API](../../raw/application-api-reference/sandbox-api.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api)
- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-create)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-list)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-get)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-connect)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-pause)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-image-resolve)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-files)
- [表单上传模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-form.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-form)
- [申请预签名上传票据](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-ticket.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-ticket)
- [使用签名 URL 直传内容](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-content.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-content)
- [确认上传完成](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-confirm.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-confirm)
- [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-status)
- [下载模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-download)
- [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-delete)
- [启动与实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-start)
- [托管 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent)
- [查询可用镜像与规格](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-template-config.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-template-config)
- [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-launch)
- [列举 Agent 实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-list)
- [查询创建或释放操作](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-operation)
- [会话与 Turn](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-turn)
- [新建独立会话](../../raw/_short/sandbox-api-agent-session-create-7c6cc37785074951.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-create)
- [查询或重新取得 Agent Handle](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-get)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-create)
- [列举已有会话](../../raw/_short/sandbox-api-agent-session-list-f98c750145a2eb91.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-list)
- [查询 Turn 详情与结果](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-get)
- [列举会话的 Turn](../../raw/_short/sandbox-api-agent-turn-list-fae1afce9a510a6f.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-list)
- [取消 Turn](../../raw/_short/sandbox-api-agent-turn-cancel-762c863dd34ad1da.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-cancel)
- [订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-events)
- [附件与释放](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-attachment-release.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-attachment-release)
- [上传 Agent 附件](../../raw/_short/sandbox-api-agent-file-upload-f3520eff1ec0b740.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-file-upload)
- [释放 Agent](../../raw/_short/sandbox-api-agent-release-0bcd71ed5a59b3c8.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-release)


