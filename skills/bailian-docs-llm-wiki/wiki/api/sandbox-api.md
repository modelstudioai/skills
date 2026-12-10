# sandbox api

Harness Sandbox API 是阿里云百炼提供的沙箱运行环境管控接口，兼容 [E2B](https://docs.e2b.dev/api-reference) 协议，覆盖模板管理、实例生命周期、模板文件上传与托管 Agent 会话能力。开发者可通过 REST 调用或 E2B / DashScope SDK 创建隔离沙箱，在其中执行代码、运行浏览器或启动 DeepSeek Harness、OpenClaw 等托管 Agent。本文汇总接入前提、Endpoint 拼装、核心接口与关键限制。

## 接入前提与 Endpoint

调用前需完成三件事（详见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)）：

1. 开通百炼并创建 API Key；
2. 首次使用 Sandbox 完成 SLR 服务授权；
3. 在控制台右上角获取工作空间 ID。

API 基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```

- `region` 当前**仅支持 `cn-beijing`**。
- 托管 Agent 相关接口使用另一段路径：`.../api/v1/agentstudio/agent-runtime`。
- 模板文件接口的 `BASE_URL` 为 `.../api/v1/agentstudio`（不含 `/sandbox`）。

> **注意**：不同文档给出的 `BASE_URL` 后缀不一致——实例/模板类接口带 `/sandbox`，[删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) 示例中为 `/api/v1/agentstudio`，而 [查询可用镜像与规格](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-template-config.md) 使用 `/agent-runtime`。拼接请求时请按接口所属模块选择对应前缀，不要统一套用同一 BASE_URL。

### 认证

管控面统一使用 HTTP Header 携带百炼 API Key（见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)）：

```text
Authorization: Bearer <your-api-key>
```

使用 E2B SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足协议格式，百炼侧不用它做业务鉴权，推荐填 `e2b_${ALIYUN_UID}`。响应体贴近 E2B 原生结构，**不封装为百炼统一的 `Result<T>`**；托管 Agent 接口则使用 `request_id` + `data` 包装。

## 支持的镜像与模板类型

模板分两类，由 `imageType` 区分（与 `templateType` 的 `CUSTOM`/`OFFICIAL` 不是同一概念）：

| imageType | 说明 | 关键约束 |
| --- | --- | --- |
| `BASE` | 基础模板，自定义镜像 | 不允许传 `harnessType`、`modelConfig`、`agentInfraConfig` |
| `MANAGED` | 全托管模板 | 必须传 `harnessType`；传入 `modelConfig` 或 `agentInfraConfig`（即使 `{}`）时必须显式声明 `imageType: "MANAGED"` |

官方镜像目录（通过 `GET /sandbox/images/{imageName}` 解析，见 [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md)）：

| 枚举 | 目录名称 | 是否支持 Agent 启动 |
| --- | --- | --- |
| `CODE_INTERPRETER` | `code-interpreter-v1` | 否 |
| `BROWSER` | `browser` | 否 |
| `ALL_IN_ONE` | `all-in-one` | 否 |
| `DEEPSEEK_HARNESS` | `deepseek-harness` | 是 |
| `OPENCLAW` | `openclaw` | 是 |

`harnessType` 取值为 `dsh`、`openclaw`、`codex`、`hermes`；托管 Agent 启动接口的 `harness_type` 取值为 `deepseek-harness`、`openclaw`。

> **注意**：[创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) 中 `harnessType` 列出四种取值（含 `codex`、`hermes`），但 [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md) 与实例查询接口只承认 `deepseek-harness` 和 `openclaw`。两套字段命名与可选范围不同，跨接口传值时需做映射，实际可用范围以 `GET /template-config` 返回为准。

## 核心接口

### 模板管理

| 操作 | 方法与路径 |
| --- | --- |
| 创建模板 | `POST /v3/templates`（兼容 `POST /templates`） |
| 列举模板 | `GET /v2/templates`（`limit` 默认/最大 100，`pageNo` 从 1 起） |
| 获取模板 | `GET /templates/{templateCode}` |
| 更新模板 | `PUT /templates/{templateCode}`（百炼扩展协议） |
| 构建状态 | `GET /templates/{templateCode}/builds/{buildID}/status` |
| 删除模板 | `DELETE /templates/{templateCode}` |

创建时 `cpuCount` 与 `memoryMB` **必须同时传递且匹配平台规格组合**。创建/更新成功返回 `templateID` 与 `buildID`，需轮询构建状态到 `ready` 才能创建实例，否则返回 409。

> **注意**：[获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) 明确说明 `ready` 只代表镜像构建完成，**不代表模型调用、API Key 鉴权或 MCP `tools/call` 已验证**——这些在实例创建后的初始化阶段才校验。同理，模板详情中的 `modelConfig.apiKeyConfigured` 只表示"已配置"，不校验 Key 有效性；`maxTokens`、`reasoningEffort` 被存储或回显也不等于参与实际推理。

更新模板时 `templateID` 不变、`version` 递增；BASE 与 MANAGED **不能相互切换**，MANAGED 也不能通过 `fromImage` 换成其他 Harness 的镜像，否则返回 400。删除模板时若仍有 running/paused 实例会返回 409，需先释放实例。

### 实例生命周期

| 操作 | 方法与路径 | SDK |
| --- | --- | --- |
| 创建 | `POST /sandboxes` | — |
| 列举 | `GET /v2/sandboxes` | `list()` |
| 获取 | `GET /sandboxes/{sandboxID}` | `get_info()` |
| 连接 | `POST /sandboxes/{sandboxID}/connect` | `connect()` |
| 暂停 | `POST /sandboxes/{sandboxID}/pause` | `pause()` |
| 恢复 | `POST /sandboxes/{sandboxID}/resume` | `resume()` |
| 释放 | `DELETE /sandboxes/{sandboxID}` | `kill()` / `release()` |

创建实例的关键参数（见 [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)）：

- `templateID`（必填）：已构建完成的模板 ID。
- `timeout`：生命周期秒数，范围 **[300, 604800]**（5 分钟 ~ 7 天）。
- `autoPause` / `lifecycle.on_timeout: "pause"`：到期暂停而非销毁。
- `autoResume` / `lifecycle.auto_resume`：连接时自动恢复，兼容对象形式 `{"enabled": true}`。
- `envVars`、`metadata`：键值均为字符串。
- `network`：`allowPublicTraffic`、`allowOut`（出口白名单）、`denyOut`、`maskRequestHost`、`rules`。

网络字段同时兼容 snake_case（`allow_public_traffic` 等），**不要同时传两套冲突值**。暂停保留文件系统与内存状态，返回 204；释放不可恢复，同样返回 204。

### 模板文件

上传流程有两条路径：

- **表单直传**：`POST /files`，`multipart/form-data`，字段 `file` + `source=sandbox_template`。
- **预签名三步**：`POST /files`（JSON，拿 `upload_url`）→ `PUT {upload_url}`（裸字节，不带平台 Authorization）→ `POST /files/{fileId}/complete`。

其余接口：`GET /files/{fileId}` 查状态、`GET /files/{fileId}/content` 下载、`DELETE /files/{fileId}` 删除。

文件状态机：`checking` → `available` / `rejected` / `type_rejected`。**只有 `source=sandbox_template` 且 `status=available` 的文件可写入 `mntConfig`**；`available` 不等于可下载，下载前须检查 `downloadable`。

挂载配置 `mntConfig[]` 包含 `originFileId`、`originFileName`、`mountPath`，其中 `mountPath` **必须以 `/home/user/workspace/uploads/` 开头**，否则接口接受配置但实例中不会出现文件。

### 托管 Agent

托管 Agent 走异步 Operation 模型：

1. `GET /template-config` 查询可用镜像与 CPU/内存组合；
2. `POST /instances` 一键启动，返回 `operation_id` + `instance_id`，初始状态 `PENDING`；
3. `GET /operations/{operationId}` 轮询至 `SUCCEEDED`，失败时 `error.phase` 指示 `create_template` / `allocate_sandbox` / `start_harness`；
4. `POST /instances/{instanceId}/sessions` 新建独立会话（不增加 Sandbox）；
5. `POST /sessions/{sessionId}/turns` 提交对话轮次；
6. `GET /turns/{turnId}` 查结果，或 `GET /turns/{turnId}/events` 走 SSE 增量订阅；
7. `DELETE /instances/{instanceId}` 异步释放，个人模板保留。

Turn 关键参数：`input` 为文本块数组（严格 `{"type":"text","text":"…"}`，1–128 项，总长 1–1048576 UTF-8 字节），`attachment_ids` 最多 16 个，`deadline_seconds` 范围 1–3600、默认 120。

SSE 事件序号从 1 连续递增，`event_id` 格式 `<turn_id>:<sequence>`；断线续读用 `after_seq` 或 `Last-Event-ID`，两者同时提供时必须一致。

Agent 附件通过 `POST /instances/{instanceId}/files?name=<urlencoded>` 上传，**发送原始字节而非 multipart**，默认上限 16 MiB（16777216 字节），超限 413。返回的 `file_id` 与模板文件 ID 不是一回事。

## 限制与注意事项

**资源与配额**

| 维度 | 限制 |
| --- | --- |
| 实例 timeout | 300 – 604800 秒 |
| 全托管沙箱最长运行 | 7 天，到期自动释放 |
| 模板文件单文件 | 50 MB |
| 工作空间文件总容量 | 100 GB |
| 模板文件保存时效 | 30 天 |
| Agent 附件单次上传 | 默认 16 MiB，以实例 `max_upload_bytes` 为准 |
| Turn deadline | 1 – 3600 秒，默认 120 |
| 分页 limit | 实例列举默认 20/最大 50；模板列举默认与最大 100；Agent 列表默认 50/最大 100 |

**文件类型**：按扩展名校验，`.yaml` 可上传；`.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持；`.ts` 会被误判为视频格式并报错。完整范围以接口返回为准。

**易混淆点**

- `deadline_seconds`（远端执行期限）与 SDK `awaitResult(wait)` / `awaitAvailable(wait)`（本地轮询预算）是两个独立概念，后者不会作为 HTTP 参数发送。
- Turn 结果中的 `data.sandbox_id` 仅为结果元数据，**不能当作普通 Sandbox API 的 `sandboxID` 使用**；释放 Agent 时也不能填普通 Sandbox ID。
- `CANCEL_REQUESTED` 只表示取消处理中，最终状态须再查 Turn。
- 模板列举不逐项查询构建状态，不保证每项含实时构建信息；响应不返回 `harnessType`、API Key 明文或内部凭据引用。

**错误处理**（见 [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)）

错误体形如 `{"code":100004,"message":"参数缺失","requestID":"..."}`。常见状态码：400 参数问题、401 Key 无效、404 资源不存在、409 状态冲突（模板未 ready / 存在活跃实例）、415 文件类型或 Content-Type 不支持、501 版本暂不支持。文件相关码包括 `11900008`（超大小）、`11900014`（类型不允许）、`11900023`（不存在或校验中）、`11900024`（非沙箱模板来源）。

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
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-image-resolve)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-files)
- [表单上传模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-form.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-form)
- [申请预签名上传票据](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-ticket.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-ticket)
- [确认上传完成](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-confirm.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-confirm)
- [使用签名 URL 直传内容](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-content.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-content)
- [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-status)
- [下载模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-download)
- [托管 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent)
- [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-delete)
- [查询可用镜像与规格](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-template-config.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-template-config)
- [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-launch)
- [启动与实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-start)
- [查询创建或释放操作](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-operation)
- [列举 Agent 实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-list)
- [新建独立会话](../../raw/_short/sandbox-api-agent-session-create-7c6cc37785074951.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-create)
- [列举已有会话](../../raw/_short/sandbox-api-agent-session-list-f98c750145a2eb91.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-list)
- [提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-create)
- [列举会话的 Turn](../../raw/_short/sandbox-api-agent-turn-list-fae1afce9a510a6f.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-list)
- [查询 Turn 详情与结果](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-get)
- [取消 Turn](../../raw/_short/sandbox-api-agent-turn-cancel-762c863dd34ad1da.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-cancel)
- [会话与 Turn](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-turn)
- [附件与释放](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-attachment-release.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-attachment-release)
- [上传 Agent 附件](../../raw/_short/sandbox-api-agent-file-upload-f3520eff1ec0b740.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-file-upload)
- [释放 Agent](../../raw/_short/sandbox-api-agent-release-0bcd71ed5a59b3c8.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-release)
- [订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-events)
- [查询或重新取得 Agent Handle](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-get)


