# sandbox api

Harness Sandbox API 是百炼提供的沙箱管控接口，兼容 [E2B](https://docs.e2b.dev/api-reference) 协议，覆盖沙箱模版（镜像 + 规格 + 挂载文件）的构建、沙箱实例的生命周期管理，以及模板文件的上传与挂载。在此基础上，百炼扩展了一套「托管 Agent」接口（`agent-runtime`），可一键在沙箱中拉起 DeepSeek Harness / OpenClaw，并以会话（Session）+ 轮次（Turn）的方式提交对话、订阅 SSE 事件。两套接口均使用百炼 API Key 鉴权，管控面请求经百炼 AI 网关转发。

## 接入准备

### 前提条件

1. 已开通百炼并创建 API Key。
2. 首次使用 Sandbox 需完成 SLR 服务授权。
3. 获取工作空间 ID（控制台右上角下拉菜单）。

详见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)。

### Endpoint

按接口族拼装不同的基地址（`region` 当前仅支持 `cn-beijing`）：

| 接口族 | BASE_URL |
| --- | --- |
| 沙箱实例 / 模版 | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| 模板文件 | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio` |
| 托管 Agent | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime` |

> **注意**：概览文档把文件上传写作 `POST /api/v1/agentstudio/files`，而 [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) 明确 `BASE_URL` 为 `.../api/v1/agentstudio`（不含 `/sandbox`）。调用文件接口时不要复用沙箱实例的 BASE_URL，否则会 404。

### 鉴权

```text
Authorization: Bearer <your-api-key>
```

使用 E2B 官方 SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足协议格式，百炼侧不用它做业务鉴权，推荐填 `e2b_${ALIYUN_UID}`；真正的鉴权走 `Authorization` 头。响应体贴近 E2B 原生结构，**不**封装为百炼统一的 `Result<T>`。参见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

## 模版管理

模版分两类，由 `imageType` 区分（与 `templateType` 的 `CUSTOM`/`OFFICIAL` 不是同一概念）：

- **BASE（基础模版）**：自定义镜像 + 规格，不允许传 `harnessType`、`modelConfig`、`agentInfraConfig`。
- **MANAGED（全托管模版）**：必须传 `harnessType`，服务端按类型选镜像；`modelConfig`、`agentInfraConfig` 可选，但只要传入其中任一对象（即使是 `{}`）就必须显式设置 `imageType: "MANAGED"`。

### 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 解析官方镜像 | `GET /sandbox/images/{imageName}` | 目录名 → 唯一镜像 URL |
| 创建模版 | `POST /v3/templates`（兼容 `POST /templates`） | 返回 `templateID` + `buildID` |
| 列举模版 | `GET /v2/templates` | `limit` 默认/最大 100，`pageNo` 从 1 起 |
| 获取模版 | `GET /templates/{templateCode}` | 含 `builds` 当前版本构建信息 |
| 更新模版 | `PUT /templates/{templateCode}` | 百炼扩展协议，非 E2B 兼容 |
| 构建状态 | `GET /templates/{templateCode}/builds/{buildID}/status` | `building` / `ready` / `error` |
| 删除模版 | `DELETE /templates/{templateCode}` | 有活跃实例时 409 |

### 创建模版关键参数

| 参数 | 必填 | 约束 |
| --- | --- | --- |
| `name` | 是 | 模版名称 |
| `cpuCount` / `memoryMB` | 是 | 必须**同时**传，且匹配平台规格组合（可先查 `GET /template-config`） |
| `imageType` | 否 | `BASE` / `MANAGED` |
| `harnessType` | MANAGED 必填 | `dsh`、`openclaw`、`codex`、`hermes`；更新时必须传原类型，不可修改 |
| `fromImage` | 否 | BASE 可填完整镜像地址；MANAGED 推荐不传，与 `harnessType` 冲突返回 400 |
| `resourceMode` / `public` | 否 | 默认 `PRIVATE` / `false`；同时传入以 `resourceMode` 为准 |
| `mntConfig[]` | 否 | `originFileId` 必须为 `available` 的模板文件；`mountPath` 必须以 `/home/user/workspace/uploads/` 开头 |
| `networkConfig` | 否 | `allowOut` / `denyOut`，支持 IPv4、IPv6、CIDR、域名 |
| `tags` / `alias` | 否 | E2B 标签与别名 |

官方镜像目录（`OfficialImage` 枚举）：`code-interpreter-v1`、`browser`、`all-in-one` 均**不支持** Agent 启动；`deepseek-harness`、`openclaw` 支持 Agent 启动。SDK 用 `.image(OfficialImage)` 时会自动调用解析接口并写入 `fromImage`；用 `.fromImage(exactUrl)` 则跳过解析。详见 [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md) 与 [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)。

> **注意**：Harness 类型在不同接口中命名不一致——模版接口用 `dsh` / `openclaw` / `codex` / `hermes`，而托管 Agent 的 `harness_type` 与 `template-config` 只接受 `deepseek-harness` / `openclaw`。跨接口传值时不要直接复用字符串。

> **注意**：`mntConfig.mountPath` 不在 `/home/user/workspace/uploads/` 下时接口仍会接受配置，但实例中不会出现该文件——属于静默失败，务必自行校验路径前缀。

### 构建与更新语义

- 创建/更新成功仅代表**新一轮构建已提交**，必须轮询构建状态到 `ready` 才能创建实例，否则创建实例返回 409。
- 更新时 `templateID` 不变、`version` 递增；`imageType` 不可在 BASE 与 MANAGED 之间切换（400 `imageType cannot be changed when updating a template`）。
- 构建 `ready` **只**表示镜像构建完成，不代表模型调用、模型 API Key 鉴权或 MCP `tools/call` 已验证；这些在实例创建后的初始化阶段才校验。见 [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md)。
- 查询模版返回的 `modelConfig` 是公开视图：不回显 Key 明文，仅用 `apiKeyConfigured` 表示是否配置过（不校验有效性）；`maxTokens`、`reasoningEffort` 有值不等于实际参与推理。

## 实例管理

| 操作 | 方法与路径 | SDK | 成功响应 |
| --- | --- | --- | --- |
| 创建 | `POST /sandboxes` | — | 200，含 `sandboxID`、`domain`、token |
| 列举 | `GET /v2/sandboxes`（兼容 `/sandboxes`） | `list()` | 数组 |
| 获取 | `GET /sandboxes/{sandboxID}` | `get_info()` | 详情 |
| 连接 | `POST /sandboxes/{sandboxID}/connect` | `connect()` | 数据面 token + domain |
| 暂停 | `POST /sandboxes/{sandboxID}/pause` | `pause()` | 204 |
| 恢复 | `POST /sandboxes/{sandboxID}/resume` | `resume()` | 200 + 连接信息 |
| 释放 | `DELETE /sandboxes/{sandboxID}` | `kill()` | 204，不可恢复 |

### 创建实例关键参数

- `templateID`（必填）：已构建完成的模版 ID。
- `timeout`：生命周期秒数，范围 `[300, 604800]`（5 分钟 ~ 7 天）。`connect` / `resume` 的 `timeout` 同范围。
- `autoPause` / `lifecycle.on_timeout=pause`：到期暂停而非销毁。
- `autoResume` / `lifecycle.auto_resume`：连接时自动恢复，兼容对象形式 `{"enabled": true}`。
- `envVars`、`metadata`：键值均为字符串。
- `allow_internet_access`、`network.{allowPublicTraffic, allowOut, denyOut, maskRequestHost, rules}`：同时兼容 snake_case 写法，**不要同时传两套冲突值**。

列举实例支持 `templateID`（兼容 `templateId`/`template`）、`sandboxID`、`state`（`running`/`paused`）、`limit`（默认 20，最大 50）过滤。响应中的 `bailianSandboxId` 为内部扩展标识，开发者通常无需使用。完整字段见 [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) 与 [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md)。

> **注意**：[暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) 描述为「再次连接实例时自动恢复」，但创建实例文档中自动恢复由 `autoResume` / `lifecycle.auto_resume` 控制。若未开启自动恢复，需显式调用 `resume`。

> **注意**：释放实例文档正文写 SDK 对应 `kill()`，示例代码却使用 `client.sandboxes().release(...)` / `client.sandboxes.release(...)`。以实际 SDK 版本的方法签名为准。

## 模板文件

模板挂载文件必须带 `source=sandbox_template` 上传，且 `status=available` 才能写入 `mntConfig`。两条上传路径：

**A. 表单直传（一步）**

```bash
curl -X POST "$FILE_BASE_URL/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -F "file=@config.json" \
  -F "source=sandbox_template"
```

**B. 预签名三步上传**

1. `POST /files`（JSON：`filename`、可选 `mime_type`/`size_bytes`、`source`）→ 返回 `id`、`upload_url`、`upload_expires_at`，`status=uploading`。
2. `PUT {upload_url}`：原始字节，保留完整签名 Query，不带平台 `Authorization`；SDK `uploadContent(ticket, path)` 不会自动确认。
3. `POST /files/{fileId}/complete` → 触发校验，返回文件元数据。

其余接口：`GET /files/{fileId}`（查询状态，SDK `awaitAvailable` / `wait_available` 可轮询）、`GET /files/{fileId}/content`（二进制下载）、`DELETE /files/{fileId}`（不可恢复）。

状态机：`checking` → `available` / `rejected` / `type_rejected`；`uploading`、`failed`、`deleted` 不作为查询接口的可见状态。**`available` 不等于可下载**，下载前必须检查 `downloadable`。文件 ID 以 `file_` 开头，最长 64 字符。详见 [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md)。

### 文件限制

| 维度 | 限制 |
| --- | --- |
| 单文件大小 | 50 MB（multipart 请求体超限返回 413 `RequestEntityTooLarge`） |
| 工作空间总容量 | 100 GB |
| 保存时效 | 30 天 |
| 扩展名 | `.yaml` 支持；`.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持；`.ts` 报视频格式错误 |

> **注意**：`.yaml` 允许而 `.yml` 被拒、`.ts` 被识别为视频，属于按扩展名校验的既有行为，不是笔误；完整范围以接口返回为准。

## 托管 Agent（agent-runtime）

在 Sandbox 之上封装的托管运行时，响应统一为 `request_id` + `data` 包装（与 E2B 兼容接口不同）。

### 启动与实例

| 操作 | 方法与路径 |
| --- | --- |
| 查询可用镜像与规格 | `GET /template-config` |
| 一键启动 | `POST /instances` |
| 查询创建/释放操作 | `GET /operations/{operationId}` |
| 列举实例 | `GET /instances`（`limit` 默认 50，范围 1–100；`cursor` 分页） |
| 查询实例 / 重取 Handle | `GET /instances/{instanceId}` |
| 释放 | `DELETE /instances/{instanceId}`（异步，保留个人模板） |

`POST /instances` 关键参数：

- `harness_type`（必填）：`deepseek-harness` / `openclaw`。
- `template_id`：复用已就绪模板，与 `image_name`、`image_url`、`template_name`、`compute` **互斥**。
- `compute`：`{cpu, memory_mib}`，省略用目录默认规格。
- `runtime_budget_seconds`：`[300, 604800]`，默认 1800，是远端运行预算而非 SDK 本地等待。
- `model_config`：`base_url`（提供模型 ID 或 Key 时必填）、`model_id`（≤128 字符，默认 `qwen3.7-plus`）、`api_key`（模型 Key，独立于平台 API Key，不在响应中返回）。

启动返回 `operation_id` + `instance_id`，初始 `status=PENDING`；需轮询 Operation 到 `SUCCEEDED`。Operation 状态：`PENDING`/`RUNNING`/`SUCCEEDED`/`FAILED`/`UNKNOWN`；失败时 `error.phase` 可为 `create_template`、`allocate_sandbox`、`start_harness`。实例状态：`PROVISIONING`/`INITIALIZING`/`READY`/`PAUSED`/`STOPPING`/`STOPPED`/`FAILED`/`EXPIRED`。只有 `READY` 才能 `connect` 取得 Handle（不会创建新实例）。详见 [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md)。

### 会话与 Turn

| 操作 | 方法与路径 |
| --- | --- |
| 新建会话 | `POST /instances/{instanceId}/sessions`（Body 只能是 `{}`，多余键返回 422 `UNSUPPORTED_CAPABILITY`） |
| 列举会话 | `GET /instances/{instanceId}/sessions` |
| 提交 Turn | `POST /sessions/{sessionId}/turns` |
| 列举 Turn | `GET /sessions/{sessionId}/turns`（仅元数据） |
| Turn 详情 | `GET /turns/{turnId}` |
| 取消 Turn | `POST /turns/{turnId}/cancel` |
| 事件订阅 | `GET /turns/{turnId}/events`（SSE） |

提交 Turn 的约束：

- `input`：1–128 项，每项严格为 `{"type":"text","text":"…"}`，不接受图片/文件内容块；总文本 1–1048576 UTF-8 字节。
- `attachment_ids`：最多 16 个，非空、去重、同身份同实例；`[]` 表示无附件，显式 `null` 无效。
- `deadline_seconds`：1–3600，默认 120，是**远端执行期限**，与 SDK `awaitResult(wait)` 的本地等待预算无关。

Turn 状态：`ACCEPTED`/`RUNNING`/`CANCEL_REQUESTED`/`SUCCEEDED`/`CANCELLED`/`FAILED`/`UNKNOWN`。`output_status` 非终态为 `partial`，终态可为 `complete`/`truncated`/`refused`/`partial`/`unknown`；`stop_reason` 可为 `end_turn`、`cancelled`、`max_tokens`、`max_turn_requests`、`refusal`、`native_error`、`not_dispatched`。取消是异步的，`CANCEL_REQUESTED` 不等于已取消，最终以查询结果为准。

SSE 事件不带 `request_id`/`data` 外层包装，含 `sequence`（从 1 连续递增）、`event_id`（`<turn_id>:<sequence>`）、`type`、`payload`。断线续读用 `after_seq`（只重放序号大于游标的事件）或 `Last-Event-ID`，两者同时提供时必须一致。见 [订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md)。

### 附件

`POST /instances/{instanceId}/files?name=<urlencoded>`，Body 为**原始字节**（`application/octet-stream`，非 multipart、非 JSON base64），实例须 `READY`。文件名解码后非空白、≤255 UTF-8 字节，禁止 `/`、`\`、`.`、`..` 与控制字符。默认上限 16777216 字节（16 MB），实际以实例 `max_upload_bytes` 为准，超限 413。返回 `file_id` 用于 `attachment_ids`，沙箱内路径形如 `/workspace/uploads/<file_id>/<name>`。

> **注意**：Agent 附件 ID 与模板文件 ID 是两套体系，不可互换；附件上限 16 MB 也与模板文件的 50 MB 不同。Turn 结果中的 `sandbox_id` 仅为结果元数据，**不能**当作 Harness Sandbox API 的 `sandboxID` 使用。

## 限制与配额速查

| 项 | 取值 |
| --- | --- |
| 地域 | 仅 `cn-beijing` |
| 实例 `timeout` / Agent `runtime_budget_seconds` | 300–604800 秒（最长 7 天） |
| 全托管沙箱 | 最长运行 7 天，到期自动释放；删除模版不会替代释放实例 |
| Turn `deadline_seconds` | 1–3600，默认 120 |
| Turn 输入 | ≤128 个文本块，≤1 MiB 文本，≤16 个附件 |
| 分页 | 实例列举 `limit` 默认 20/最大 50；模版列举默认 100/最大 100（`pageNo`）；Agent 侧 `limit` 默认 50/最大 100（`cursor`，≤256 字符） |
| 模板文件 | 单文件 50 MB，工作空间 100 GB，保存 30 天 |
| Agent 附件 | 默认 16 MB |

> **注意**：三类列表接口的分页机制不同（沙箱/模版用页码或 limit，Agent 用游标），不要混用分页参数。

## 错误处理

错误响应形如：

```json
{ "code": 100004, "message": "参数缺失", "requestID": "request-id" }
```

| HTTP | 含义 |
| --- | --- |
| 400 | 参数缺失、格式错误、超出取值范围 |
| 401 | API Key 无效 |
| 404 | 模版或实例不存在 |
| 409 | 资源状态不允许该操作（模版未构建完成即创建实例、模版仍有活跃实例即删除） |
| 415 | 文件类型不支持，或请求体不是 `multipart/form-data` |
| 500 / 501 | 服务内部异常 / 当前版本暂不支持 |

文件相关错误码：`100005`(400 source 非 `sandbox_template`)、`11900001`(500 上传失败)、`11900006`/`11900023`(404 文件不存在或校验中)、`11900007`(403 不可下载)、`11900008`(413 超大小)、`11900014`/`11900019`(415 类型/视频格式不支持)、`11900024`(400 非沙箱模版来源)、`RequestEntityTooLarge`(413)。完整列表见 [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。

## 典型调用顺序

1. 上传模板文件 → 轮询至 `available`。
2. `POST /v3/templates` 创建模版（带 `mntConfig`）→ 轮询构建状态至 `ready`。
3. `POST /sandboxes` 创建实例 → 取 `sandboxID`、`domain`、`envdAccessToken` 访问数据面。
4. 需要长驻时配置 `autoPause` + `autoResume`；不再使用时 `DELETE /sandboxes/{sandboxID}`，再删除模版。

托管 Agent 路径可跳过 1–3：`POST /instances` → 轮询 Operation → `connect` → `newSession`/`defaultSession` → `submit` → SSE 订阅或 `awaitResult` → `DELETE /instances/{instanceId}`。

## 来源文档

- [Harness Sandbox API](../../raw/application-api-reference/sandbox-api.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api)
- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-list)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-get)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-connect)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-pause)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-image-resolve)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-create)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-files)
- [申请预签名上传票据](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-ticket.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-ticket)
- [使用签名 URL 直传内容](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-content.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-content)
- [确认上传完成](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-confirm.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-confirm)
- [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-status)
- [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-delete)
- [启动与实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-start)
- [查询可用镜像与规格](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-template-config.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-template-config)
- [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-launch)
- [查询创建或释放操作](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-operation)
- [列举 Agent 实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-list)
- [查询或重新取得 Agent Handle](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-get)
- [会话与 Turn](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-turn)
- [新建独立会话](../../raw/_short/sandbox-api-agent-session-create-7c6cc37785074951.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-create)
- [列举已有会话](../../raw/_short/sandbox-api-agent-session-list-f98c750145a2eb91.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-list)
- [提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-create)
- [列举会话的 Turn](../../raw/_short/sandbox-api-agent-turn-list-fae1afce9a510a6f.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-list)
- [查询 Turn 详情与结果](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-get)
- [取消 Turn](../../raw/_short/sandbox-api-agent-turn-cancel-762c863dd34ad1da.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-cancel)
- [订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-events)
- [附件与释放](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-attachment-release.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-attachment-release)
- [上传 Agent 附件](../../raw/_short/sandbox-api-agent-file-upload-f3520eff1ec0b740.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-file-upload)
- [释放 Agent](../../raw/_short/sandbox-api-agent-release-0bcd71ed5a59b3c8.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-release)
- [托管 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent)
- [表单上传模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-form.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-form)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [下载模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-download)


