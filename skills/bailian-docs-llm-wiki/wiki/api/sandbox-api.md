# sandbox api

Sandbox API 是阿里云百炼提供的沙箱管控接口，兼容 [E2B](https://e2b.dev/docs) 协议，覆盖沙箱实例的生命周期管理、模版管理与文件上传能力。管控面请求经百炼 AI 网关转发，响应结构贴近 E2B 原生定义，不封装为百炼统一的 `Result<T>` 结构。本文汇总接入前提、Endpoint 拼装、鉴权方式、各接口的关键参数与限制，便于开发者直接对接。

## 前提条件与 Endpoint

调用前需完成三件事（详见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)）：

1. 开通阿里云百炼并创建 API Key；
2. 首次使用 Sandbox 需完成 SLR 服务授权；
3. 获取工作空间 ID（控制台右上角下拉菜单查看）。

API 基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

下文示例中的 `$BASE_URL` 均指该基地址，`$BAILIAN_API_KEY` 为百炼 API Key。

## 认证

采用 **API Key** 鉴权，通过 HTTP Header 携带：

```text
Authorization: Bearer <your-api-key>
```

使用 E2B SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足 E2B 协议格式，百炼侧不用它做业务鉴权，推荐填写 `e2b_${ALIYUN_UID}`。配置细节见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

> **注意**：API Key 具有账号级权限，请勿在公开渠道分享或提交到代码仓库。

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

### 模版管理

| 能力 | 方法 | 路径 | 成功状态码 |
| --- | --- | --- | --- |
| 创建模版 | `POST` | `/v3/templates`（兼容 `/templates`） | 202 |
| 列举模版 | `GET` | `/v2/templates`（兼容 `/templates`） | 200 |
| 获取模版 | `GET` | `/templates/{templateCode}` | 200 |
| 更新模版 | `PUT` | `/templates/{templateCode}` | 200 |
| 获取构建状态 | `GET` | `/templates/{templateCode}/builds/{buildID}/status` | 200 |
| 删除模版 | `DELETE` | `/templates/{templateCode}` | 204 |

> **注意**：除**更新模版**为百炼自定义扩展协议（不声明完全兼容 E2B Update Template v2）外，其余接口的方法、路径与语义可对照 E2B 官方 API 文档理解。

## 典型使用流程

标准链路为：**创建模版 → 轮询构建状态至 `ready` → 创建实例 → 连接/暂停/恢复 → 释放**。

### 1. 创建模版

`POST /v3/templates` 返回 `templateID` 与 `buildID`，此时 `buildStatus` 通常为 `building`。关键请求体字段（完整定义见 [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | 必填，模版名称 |
| `cpuCount` | integer | 必填，vCPU 数，须 > 0 且与内存匹配平台规格组合 |
| `memoryMB` | integer | 必填，内存 MB，须 > 0 且与 CPU 匹配平台规格组合 |
| `fromImage` | string | 基础镜像完整地址，缺省用默认代码解释器镜像 |
| `mntConfig` | array\<object\> | 文件挂载配置，见下文「文件上传」 |
| `networkConfig` | object | `allowOut`（白名单，支持 IPv4/IPv6/CIDR/域名）、`denyOut`（黑名单，仅 IPv4/IPv6/CIDR，不支持域名） |
| `envConfig` | object | 环境变量键值对，值为字符串 |
| `autoPauseTime` | integer | 到期自动暂停时间，秒，范围 `[300, 604800]` |
| `maxRunningTimeout` | integer | 最大运行时间，秒，范围 `[300, 604800]`，到期自动释放 |

官方镜像位于 `fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/` 下，可选 `code-interpreter-v1`、`browser`、`all-in-one`。

超时策略优先级：
- 仅传 `autoPauseTime` → 到期自动暂停；
- 两者都传 → `maxRunningTimeout` 优先生效（到期释放）；
- 两者都不传 → 默认最大运行时间 604800 秒。

> **注意**：`cpuCount` 与 `memoryMB` 必须同时传递且匹配平台支持的规格组合，否则报错。`tags`、`aliases` 在能被后续列举/获取稳定返回前不作为持久化字段。

### 2. 查询构建状态

`GET /templates/{templateCode}/builds/{buildID}/status`，`status` 取值为 `building` / `ready` / `error`。**只有 `ready` 后才能基于该模版创建实例**；失败时返回 `reason`（含 `code`、`message`）。详见 [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md)。

### 3. 创建实例

`POST /sandboxes`，成功返回 201 及数据面访问信息（`domain`、`envdAccessToken`、`trafficAccessToken`、`envdUrl`）。关键请求体字段（见 [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `templateID` | string | 必填，已构建完成的模版 ID |
| `timeout` | integer | 生命周期时间，秒，范围 `[300, 604800]` |
| `allow_internet_access` | boolean | 是否允许访问公网 |
| `metadata` | object | 自定义元数据，键值均为字符串 |
| `envVars` | object | 实例级环境变量，键值均为字符串 |
| `autoPause` | boolean | `timeout` 到期后是否暂停 |
| `autoResume` | boolean | 连接时是否自动恢复，兼容 `{"enabled": true}` |
| `lifecycle` | object | `on_timeout`（如 `pause`）、`auto_resume` |
| `network` | object | `allowOut`、`denyOut`、`maskRequestHost`、`rules`，兼容下划线命名 |

```bash
curl -X POST "$BASE_URL/sandboxes" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "templateID": "your-template-id",
    "timeout": 3600,
    "allow_internet_access": true,
    "autoPause": true,
    "lifecycle": {"on_timeout": "pause", "auto_resume": true}
  }'
```

> **注意**：模版尚未构建完成时创建实例返回 **409**。

### 4. 连接、暂停、恢复、释放

- **连接** `POST /sandboxes/{sandboxID}/connect`：返回 token 与 domain，对应 SDK `connect()`；请求体可选 `timeout`（秒，`[300, 604800]`）。
- **暂停** `POST /sandboxes/{sandboxID}/pause`：保留文件系统与内存状态，返回 204，对应 SDK `pause()`。再次连接时自动恢复。
- **恢复** `POST /sandboxes/{sandboxID}/resume`：从暂停时的状态继续运行，返回 200 与完整连接信息；请求体可选 `timeout`。
- **释放** `DELETE /sandboxes/{sandboxID}`：回收计算与网络资源，返回 204，对应 SDK `kill()`。**释放后不可恢复**。

### 5. 列举与获取

- **列举实例** `GET /v2/sandboxes`：支持 `templateID`（兼容 `templateId`、`template`）、`sandboxID`、`state`（如 `running`、`paused`）、`limit`（默认 20，最大 50）过滤，直接返回数组，非分页对象。
- **获取实例** `GET /sandboxes/{sandboxID}`：返回资源规格、数据面信息、`network`、`lifecycle` 等；无网络/生命周期配置时对应字段省略或返回空对象。
- **列举模版** `GET /v2/templates`：支持游标分页，`limit` 默认 100、最大 100，`cursor` 为分页位置标识，直接返回数组。
- **获取模版** `GET /templates/{templateCode}`：返回配置及 `builds` 数组（含 `buildID`、`status`、`diskSizeMB` 等）。

### 6. 更新与删除模版

- **更新** `PUT /templates/{templateCode}`：`templateID` 更新前后不变，每次成功更新 `version` 递增并提交新一轮构建，`buildStatus` 可能为 `building`。`cpuCount` 与 `memoryMB` 须同时传；`envConfig` 为整体替换。是否可创建实例仍以构建状态为准。
- **删除** `DELETE /templates/{templateCode}`：成功返回 204。

> **注意**：模版仍存在运行中或暂停中的实例时，删除返回 **409**，错误 `message` 会保留 `sandboxId` 与 `sandboxInstanceId`，需先释放这些实例再删除。

## 文件上传与挂载

`mntConfig` 中引用的文件必须先通过文件上传接口上传，且带 `source=sandbox_template`，待 `status` 变为 `available` 后方可写入配置。上传 Endpoint：

```text
POST https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/files
```

两种上传方式（详见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) 的文件上传章节）：

- **表单上传**：`multipart/form-data`，字段 `file` 与 `source=sandbox_template`。
- **预签名地址上传**（适合大文件/直传 OSS）：申请上传地址 → 将内容 PUT 到响应的 `upload_url` → 调用 `POST /files/{file_id}/complete` → 轮询 `GET /files/{file_id}` 至 `available`。

> **注意**：PUT 到 `upload_url` 时不要额外设置 `Content-Type`，否则可能返回 `403 SignatureDoesNotMatch`。

`mntConfig` 子字段：`originFileId`（必填，须为 `available` 状态的沙箱模版来源文件）、`mountPath`（必填，**必须以 `/home/user/workspace/uploads/` 开头**，推荐写完整文件路径）、`originFileName`（选填，`mountPath` 为目录时不生效）。

> **注意**：`mountPath` 不在 `/home/user/workspace/uploads/` 目录下时，接口仍接受配置，但实例中不会出现该文件。

### 文件限制

| 维度 | 限制 |
| --- | --- |
| 单文件大小 | 50 MB |
| 工作空间文件总容量 | 100 GB |
| 保存时效 | 30 天 |

文件类型按扩展名校验：`.yaml` 可上传；`.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持；`.ts` 会被识别为视频格式并报错。完整范围以接口返回为准。

## 错误码

出错时返回结构如下：

```json
{ "code": 100004, "message": "参数缺失", "requestID": "request-id" }
```

常见 HTTP 状态码（完整列表见 [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)）：

| 状态码 | 说明 |
| --- | --- |
| 400 | 参数缺失、格式错误、超出取值范围 |
| 401 | API Key 无效 |
| 404 | 模版或实例不存在 |
| 409 | 当前资源状态不允许执行该操作 |
| 415 | 文件类型不支持，或请求体非 multipart/form-data |
| 500 | 服务内部异常 |
| 501 | 当前版本暂不支持 |

文件相关错误码节选：`100005`（400，`source` 只支持 `sandbox_template`）、`11900008`（413，超大小上限）、`11900014`（415，类型不允许）、`11900023`（404，文件不存在或校验中暂不可用）、`11900024`（400，非沙箱模版来源）、`RequestEntityTooLarge`（413，multipart 请求体超 50 MB）。

## 限制与注意事项汇总

- **地域**：当前仅支持 `cn-beijing`。
- **超时取值**：实例与模版的各类 `timeout` / `autoPauseTime` / `maxRunningTimeout` 统一为 `[300, 604800]` 秒。
- **规格约束**：CPU 与内存必须成对传递并匹配平台规格组合。
- **构建依赖**：模版构建 `ready` 前无法创建实例（409）；有活跃实例时无法删除模版（409）。
- **不可逆操作**：实例释放后不可恢复；暂停可通过连接或 resume 恢复。
- **协议差异**：更新模版为百炼扩展协议，其余接口贴近 E2B 原生定义，返回体不封装为 `Result<T>`。

## 来源文档

- [Sandbox API](../../raw/application-api-reference/sandbox-api.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api)
- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-list)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-get)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-connect)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-pause)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-create)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)


