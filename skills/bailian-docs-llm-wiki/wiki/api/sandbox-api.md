# sandbox api

Harness Sandbox API 是阿里云百炼提供的沙箱服务接口，兼容 [E2B](https://docs.e2b.dev/api-reference) 协议，覆盖沙箱实例生命周期管理、模版构建与文件挂载，并在此基础上扩展了托管 Agent（DeepSeek Harness / OpenClaw）的一键启动与会话对话能力。管控面请求经百炼 AI 网关转发，可直接用 REST 调用，也可通过 E2B 官方 SDK 或 DashScope SDK 接入。

## 前提条件与 Endpoint

1. 已开通百炼并创建 API Key；
2. 首次使用需完成 SLR 服务授权；
3. 在控制台右上角获取工作空间 ID。

基地址按工作空间与地域拼装，当前**仅支持 `cn-beijing`**：

```text
# 沙箱管控面（实例/模版）
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox

# 模板文件
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio

# 托管 Agent
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime
```

详见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)。

> **注意**：[概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) 将文件上传路径写为 `POST /api/v1/agentstudio/files`，而各文件接口示例中的 `BASE_URL` 为 `.../api/v1/agentstudio`（不含 `/sandbox`）。拼接文件接口时不要沿用沙箱管控面的 BASE_URL。

## 认证

统一使用 HTTP Header 携带百炼 API Key：

```text
Authorization: Bearer <your-api-key>
```

使用 E2B SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足协议格式，百炼侧不用它做业务鉴权，推荐填 `e2b_${ALIYUN_UID}`。API Key 具有账号级权限，勿提交到代码仓库。参见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

> **注意**：兼容 E2B 的接口返回体贴近 E2B 原生结构，**不封装**为百炼统一的 `Result<T>`；而托管 Agent 接口使用 `request_id` + `data` 包装。两类接口的响应解析方式不同。

## 支持的镜像与 Harness

| 目录名称 | 枚举 | 是否支持 Agent 启动 |
| --- | --- | --- |
| `code-interpreter-v1` | `CODE_INTERPRETER` | 否 |
| `browser` | `BROWSER` | 否 |
| `all-in-one` | `ALL_IN_ONE` | 否 |
| `deepseek-harness` | `DEEPSEEK_HARNESS` | 是 |
| `openclaw` | `OPENCLAW` | 是 |

通过 `GET /sandbox/images/{imageName}` 解析唯一镜像 URL；同名多 URL 时用 `imageUrl` 查询参数指定。SDK 传 `image(OfficialImage)` 会自动解析并写入 `fromImage`，显式 `fromImage(exactImageUrl)` 则跳过解析。见 [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md)。

模版分两类：

- **BASE**：基础模版，不允许传 `harnessType`、`modelConfig`、`agentInfraConfig`；可自定义 `fromImage`，不传则用平台默认镜像。
- **MANAGED**：全托管模版，必须传 `harnessType`（`dsh`、`openclaw`、`codex`、`hermes`），由服务端选镜像；可选配置模型与 MCP/Vault。

> **注意**：`imageType`（`BASE`/`MANAGED`）与 `templateType`（`CUSTOM`/`OFFICIAL`）不是同一概念。另外 [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) 中 MANAGED 的 `harnessType` 取值为 `dsh`/`openclaw`/`codex`/`hermes`，而托管 Agent 的 `harness_type` 只接受 `deepseek-harness`/`openclaw`，两套命名不可混用。

## 模版管理

| 操作 | 方法与路径 |
| --- | --- |
| 创建模版 | `POST /v3/templates`（兼容 `POST /templates`） |
| 列举模版 | `GET /v2/templates`（兼容 `GET /templates`） |
| 获取模版 | `GET /templates/{templateCode}` |
| 更新模版 | `PUT /templates/{templateCode}` |
| 构建状态 | `GET /templates/{templateCode}/builds/{buildID}/status` |
| 删除模版 | `DELETE /templates/{templateCode}` |

关键参数（创建）：

- `name`、`cpuCount`、`memoryMB` 必填；**CPU 与内存必须同时传且匹配平台规格组合**，可用组合通过 `GET /template-config` 查询。
- `mntConfig[]`：`originFileId` 必须是 `source=sandbox_template` 且 `status=available` 的文件；`mountPath` 必须以 `/home/user/workspace/uploads/` 开头。
- `resourceMode` 默认 `PRIVATE`，与兼容字段 `public` 冲突时以 `resourceMode` 为准。
- `networkConfig.allowOut` / `denyOut` 支持 IPv4、IPv6、CIDR 和域名。

创建/更新成功返回 `templateID` 与 `buildID`，需轮询构建状态至 `ready` 才能创建实例；未就绪时创建实例返回 409。更新后 `templateID` 不变、`version` 递增，BASE 与 MANAGED 不能互相切换，MANAGED 的 `harnessType` 不可修改。

> **注意**：构建 `ready` 仅代表镜像构建完成，**不代表**模型调用、模型 API Key 鉴权或 MCP `tools/call` 已验证——这些在实例初始化阶段才校验。参见 [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md)。

删除模版时若仍有 running/paused 实例会返回 409，需先释放实例；MANAGED 模版同样遵守该校验。

## 实例管理

| 操作 | 方法与路径 | SDK |
| --- | --- | --- |
| 创建 | `POST /sandboxes` | — |
| 列举 | `GET /v2/sandboxes`（兼容 `GET /sandboxes`） | `list()` |
| 获取 | `GET /sandboxes/{sandboxID}` | `get_info()` |
| 连接 | `POST /sandboxes/{sandboxID}/connect` | `connect()` |
| 暂停 | `POST /sandboxes/{sandboxID}/pause` | `pause()` |
| 恢复 | `POST /sandboxes/{sandboxID}/resume` | — |
| 释放 | `DELETE /sandboxes/{sandboxID}` | `kill()` / `release()` |

关键参数：

- `templateID` 必填；`timeout` 单位秒，取值 **[300, 604800]**（最长 7 天），connect/resume 可重设。
- `autoPause` / `lifecycle.on_timeout=pause`：到期暂停而非销毁；`autoResume` / `lifecycle.auto_resume`：连接时自动恢复，兼容对象形式 `{"enabled": true}`。
- `envVars`、`metadata`：键值均为字符串。
- `network.allowPublicTraffic`、`allowOut`、`denyOut`、`maskRequestHost`、`rules`；同时兼容 snake_case 写法，**不要同时传两套冲突值**。
- 列举支持 `templateID`、`sandboxID`、`state` 过滤，`limit` 默认 20、最大 50。

响应中的 `domain`、`envdUrl`、`envdAccessToken`、`trafficAccessToken` 用于数据面访问；`bailianSandboxId` 为内部扩展标识，通常无需使用。暂停保留文件系统与内存状态（204 无响应体），释放不可恢复（204）。完整字段见 [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) 与 [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md)。

## 模板文件

两种上传方式：

**表单直传**：`POST /files`，`multipart/form-data`，字段 `file` + `source=sandbox_template`。

**预签名三步上传**：
1. `POST /files`（`application/json`，传 `filename`、可选 `mime_type`/`size_bytes`、`source`）→ 返回 `id`、`upload_url`、`upload_expires_at`，状态 `uploading`；
2. `PUT {upload_url}` 发送原始字节（不带平台 Authorization，不加 multipart）；
3. `POST /files/{fileId}/complete` 触发校验。

其余接口：`GET /files/{fileId}` 查状态、`GET /files/{fileId}/content` 下载、`DELETE /files/{fileId}` 删除。

状态机：`checking` → `available` / `rejected` / `type_rejected`。**仅 `available` 可挂载**；`available` 不等于可下载，下载前必须检查 `downloadable`。SDK 提供 `awaitAvailable(fileId, wait)` / `wait_available(file_id, timeout=600)` 轮询。

限制：

| 维度 | 限制 |
| --- | --- |
| 单文件 | 50 MB |
| 工作空间总容量 | 100 GB |
| 保存时效 | 30 天 |

文件类型按扩展名校验：`.yaml` 支持；`.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持；`.ts` 会被判为视频格式错误。详见 [表单上传模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-form.md)、[申请预签名上传票据](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-ticket.md)。

## 托管 Agent

一键启动流程：`GET /template-config` 查规格 → `POST /instances` 启动 → `GET /operations/{operationId}` 轮询至 `SUCCEEDED`。

- 启动参数：`harness_type` 必填；`template_id` 与 `image_name`/`image_url`/`template_name`/`compute` **互斥**；`runtime_budget_seconds` 范围 [300, 604800]，默认 1800；`model_config` 含 `base_url`、`model_id`（默认 `qwen3.7-plus`）、`api_key`（独立于平台 Key，不在响应中回显）。
- 实例状态：`PROVISIONING`、`INITIALIZING`、`READY`、`PAUSED`、`STOPPING`、`STOPPED`、`FAILED`、`EXPIRED`。
- Operation 状态：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`UNKNOWN`；失败时 `error.phase` 可为 `create_template`、`allocate_sandbox`、`start_harness`。

会话与对话：

| 操作 | 方法与路径 |
| --- | --- |
| 新建会话 | `POST /instances/{instanceId}/sessions`（Body 为 `{}`，多余键返回 422） |
| 列举会话 | `GET /instances/{instanceId}/sessions` |
| 提交 Turn | `POST /sessions/{sessionId}/turns` |
| 列举 Turn | `GET /sessions/{sessionId}/turns` |
| Turn 详情 | `GET /turns/{turnId}` |
| 取消 Turn | `POST /turns/{turnId}/cancel` |
| 事件订阅 | `GET /turns/{turnId}/events`（SSE） |
| 上传附件 | `POST /instances/{instanceId}/files?name=...` |
| 释放 Agent | `DELETE /instances/{instanceId}` |

Turn 关键约束：`input` 为 1–128 个 `{"type":"text","text":"…"}` 块，总文本 1–1048576 UTF-8 字节；`attachment_ids` 最多 16 个且不重复；`deadline_seconds` 范围 1–3600，默认 120。附件上传发送**原始字节**（非 multipart、非 base64），默认上限 16 MiB。

Turn 状态：`ACCEPTED`、`RUNNING`、`CANCEL_REQUESTED`、`SUCCEEDED`、`CANCELLED`、`FAILED`、`UNKNOWN`；`stop_reason` 可能为 `end_turn`、`cancelled`、`max_tokens`、`max_turn_requests`、`refusal`、`native_error`、`not_dispatched`。SSE 事件带连续 `sequence`，断线用 `after_seq` 或 `Last-Event-ID: <turn_id>:<sequence>` 续读。

详见 [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md)、[提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md)、[订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md)。

> **注意**：`CANCEL_REQUESTED` 只表示取消处理中，最终状态须以 `GET /turns/{turnId}` 为准。SDK 的 `wait` / `deadline` 语义要区分：`awaitResult(wait)`、`awaitAvailable(wait)` 是**本地轮询预算**，`deadline_seconds`、`runtime_budget_seconds` 才是远端执行期限。

> **注意**：Turn 结果中的 `data.sandbox_id` 仅为结果元数据，**不能**当作普通 Sandbox API 的 `sandboxID` 使用；实例详情中的 `data.sandbox_id` 才是公开 Sandbox ID。释放 Agent 时也必须传 `instanceId`，不能传 Sandbox ID。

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
| 409 | 当前资源状态不允许该操作（模版未 ready、模版有活跃实例） |
| 415 | 文件类型不支持或非 multipart/form-data |
| 500 / 501 | 服务异常 / 当前版本暂不支持 |

文件相关：`100005`(400 source 非法)、`11900006`(404 不存在)、`11900007`(403 不可下载)、`11900008`(413 超限)、`11900014`/`11900019`(415 类型/视频不支持)、`11900023`(404 校验中)、`11900024`(400 非沙箱模版来源)。完整列表见 [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。

## 其他注意事项

- 全托管沙箱最长运行 7 天，到期未手动暂停/恢复则自动释放；删除模版不会替代释放实例，不再使用时应显式调用释放接口回收资源。
- `modelConfig.maxTokens`、`reasoningEffort` 被存储或回显，**不代表**实际参与推理；`apiKeyConfigured=true` 只表示已配置 Key，不校验其有效性。
- 列举模版接口不逐项查询构建状态，也不返回 `harnessType`、Key 明文或 `maxRunningTimeout` 等内部字段。
- 分页语义不统一：沙箱/模版列举用 `limit` + `pageNo`（模版默认 100），Agent 侧用 `limit` + `cursor`（默认 50，最大 100）。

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
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-image-resolve)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-files)
- [表单上传模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-form.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-form)
- [申请预签名上传票据](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-ticket.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-ticket)
- [使用签名 URL 直传内容](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-content.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-content)
- [确认上传完成](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-confirm.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-confirm)
- [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-status)
- [下载模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-download)
- [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-delete)
- [托管 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [启动与实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-start)
- [查询可用镜像与规格](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-template-config.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-template-config)
- [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-launch)
- [查询创建或释放操作](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-operation)
- [列举 Agent 实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-list)
- [会话与 Turn](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-turn)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [列举已有会话](../../raw/_short/sandbox-api-agent-session-list-f98c750145a2eb91.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-list)
- [提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-create)
- [列举会话的 Turn](../../raw/_short/sandbox-api-agent-turn-list-fae1afce9a510a6f.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-list)
- [查询 Turn 详情与结果](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-get)
- [取消 Turn](../../raw/_short/sandbox-api-agent-turn-cancel-762c863dd34ad1da.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-cancel)
- [订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-events)
- [新建独立会话](../../raw/_short/sandbox-api-agent-session-create-7c6cc37785074951.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-create)
- [上传 Agent 附件](../../raw/_short/sandbox-api-agent-file-upload-f3520eff1ec0b740.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-file-upload)
- [释放 Agent](../../raw/_short/sandbox-api-agent-release-0bcd71ed5a59b3c8.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-release)
- [查询或重新取得 Agent Handle](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-get)
- [附件与释放](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-attachment-release.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-attachment-release)


