# sandbox api

Sandbox API 是阿里云百炼提供的沙箱管控面 HTTP 接口，兼容 [E2B](https://e2b.dev/docs) 协议，覆盖模版管理、实例生命周期管理与文件上传能力。开发者可通过该 API 创建自定义运行环境（模版），基于模版启动隔离的沙箱实例，并对实例执行连接、暂停、恢复与释放操作。除更新模版为百炼扩展协议外，其余接口的通用字段与语义可对照 E2B 官方定义理解。

## 前提条件与认证

调用前需完成三项准备（详见[概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)）：

1. 开通阿里云百炼并创建 API Key；
2. 首次使用 Sandbox 需完成 SLR 服务授权；
3. 获取工作空间 ID（控制台右上角下拉菜单查看）。

**Endpoint** 按工作空间与地域拼装，当前仅支持 `cn-beijing`：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```

管控面请求通过 HTTP Header 携带百炼 API Key 鉴权：

```text
Authorization: Bearer <your-api-key>
```

使用 E2B SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足协议格式，百炼侧不用它做业务鉴权，推荐填写 `e2b_${ALIYUN_UID}`。具体配置见[认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

> **注意**：兼容 E2B 协议的接口返回体贴近 E2B 原生结构，**不封装**为百炼统一的 `Result<T>` 结构；错误结构同样贴近 E2B 原生定义。API Key 具有账号级权限，勿提交到代码仓库或公开分享。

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

| 能力 | 方法 | 路径 |
| --- | --- | --- |
| 创建模版 | `POST` | `/v3/templates`（兼容 `/templates`） |
| 列举模版 | `GET` | `/v2/templates`（兼容 `/templates`） |
| 获取模版 | `GET` | `/templates/{templateCode}` |
| 更新模版 | `PUT` | `/templates/{templateCode}` |
| 获取构建状态 | `GET` | `/templates/{templateCode}/builds/{buildID}/status` |
| 删除模版 | `DELETE` | `/templates/{templateCode}` |

其中 `templateCode` 即创建接口返回的 `templateID`。

## 典型使用流程

标准链路为：**创建模版 → 轮询构建状态至 `ready` → 创建实例 → 连接/暂停/恢复 → 释放**。

### 1. 创建模版

`POST /v3/templates` 提交后返回 202，表示已提交构建。关键参数（完整说明见[创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string，必填 | 模版名称 |
| `cpuCount` / `memoryMB` | integer，必填 | 必须同时传递，且匹配平台支持的规格组合 |
| `fromImage` | string，可选 | 基础镜像完整地址；缺省使用代码解释器镜像 |
| `mntConfig` | array\<object\>，可选 | 文件挂载配置，见下文文件上传 |
| `networkConfig` | object，可选 | `allowOut`（白名单，支持 IPv4/IPv6/CIDR/域名）、`denyOut`（黑名单，仅 IP/CIDR，不支持域名） |
| `envConfig` | object，可选 | 环境变量键值对，值为字符串 |
| `autoPauseTime` | integer，可选 | 到期自动暂停时间，秒，范围 [300, 604800] |
| `maxRunningTimeout` | integer，可选 | 最大运行时间，秒，到期自动释放 |

官方镜像位于 `fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/` 下，可选 `code-interpreter-v1`、`browser`、`all-in-one`。

超时行为规则：仅传 `autoPauseTime` 时到期暂停；两者都传时 `maxRunningTimeout` 优先生效（到期释放）；都不传时默认最大运行时间 604800 秒。

### 2. 等待构建完成

用响应中的 `buildID` 轮询 `GET /templates/{templateCode}/builds/{buildID}/status`，`status` 取值为 `building` / `ready` / `error`，失败时返回 `reason` 对象（含 `code`、`message`）。**只有 `ready` 后才能创建实例**，否则创建实例返回 409。

### 3. 创建实例

`POST /sandboxes` 基于已构建完成的模版创建实例，返回 `sandboxID` 及数据面访问信息（`domain`、`envdAccessToken`、`trafficAccessToken`、`envdUrl`）。关键参数（详见[创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `templateID` | string，必填 | 已构建完成的模版 ID |
| `timeout` | integer，可选 | 实例生命周期，秒，范围 [300, 604800] |
| `allow_internet_access` | boolean，可选 | 是否允许访问公网 |
| `metadata` / `envVars` | object，可选 | 元数据 / 实例级环境变量，键值均为字符串 |
| `autoPause` | boolean，可选 | `timeout` 到期后是否暂停 |
| `autoResume` | boolean，可选 | 连接时是否自动恢复，兼容 `{"enabled": true}` |
| `lifecycle` | object，可选 | `on_timeout`（如 `pause`）、`auto_resume` |
| `network` | object，可选 | `allowOut` / `denyOut` / `maskRequestHost` / `rules`，兼容 snake_case 别名 |

```bash
curl -X POST "$BASE_URL/sandboxes" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "templateID": "your-template-id",
    "timeout": 3600,
    "autoPause": true,
    "lifecycle": {"on_timeout": "pause", "auto_resume": true}
  }'
```

### 4. 生命周期操作

- **连接**（`connect`）：返回数据面 token 与 domain，对应 SDK `connect()`；可传 `timeout` 重设超时。
- **暂停**（`pause`）：保留文件系统与内存状态，返回 204，对应 SDK `pause()`。
- **恢复**（`resume`）：从暂停时的状态继续运行，返回 200 与完整连接信息。
- **释放**（`DELETE`）：回收资源，返回 204，**释放后不可恢复**，对应 SDK `kill()`。
- **列举**（`GET /v2/sandboxes`）：支持 `templateID`、`sandboxID`、`state` 过滤，`limit` 默认 20、最大 50；响应直接返回数组，非分页对象。
- **获取**（`GET /sandboxes/{sandboxID}`）：返回资源规格（`cpuCount`、`memoryMB`）、网络与生命周期配置，对应 SDK `get_info()`。

### 5. 更新与删除模版

更新模版（`PUT /templates/{templateCode}`）为**百炼扩展协议**，不声明完全兼容 E2B Update Template v2。`templateID` 不变，每次成功更新 `version` 递增并提交新一轮构建；`cpuCount` 与 `memoryMB` 必须同时传，`envConfig` 为整体替换而非合并。详见[更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md)。

删除模版时若存在运行中或暂停中的实例，返回 409，需先释放关联实例。

## 文件上传与挂载

模版的 `mntConfig` 引用的文件必须先通过文件上传接口上传：

```text
POST https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/files
```

两种方式：

- **表单上传**：`multipart/form-data`，携带 `file` 与 `source=sandbox_template`。
- **预签名地址上传**（适合大文件）：JSON 申请上传地址 → PUT 文件内容到 `upload_url`（**不要额外设置 `Content-Type`**，否则可能返回 `403 SignatureDoesNotMatch`）→ 调用 `POST /files/{file_id}/complete` → 轮询 `GET /files/{file_id}` 直到 `status=available`。

`mntConfig` 子字段约束：

- `originFileId`：必填，文件须以 `source=sandbox_template` 上传且处于 `available` 状态；
- `mountPath`：必填，必须以 `/home/user/workspace/uploads/` 开头，推荐写完整文件路径；
- `originFileName`：选填，`mountPath` 为目录时不生效。

文件限制：

| 维度 | 限制 |
| --- | --- |
| 单文件大小 | 50 MB |
| 工作空间文件总容量 | 100 GB |
| 保存时效 | 30 天 |

文件类型按扩展名校验：`.yaml` 可上传；`.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持；`.ts` 会返回视频格式错误。完整范围以接口实际返回为准。

## 错误处理

错误响应结构：

```json
{
  "code": 100004,
  "message": "参数缺失",
  "requestID": "request-id"
}
```

常见 HTTP 状态码：400（参数问题）、401（API Key 无效）、404（模版/实例不存在）、409（资源状态不允许该操作）、415（文件类型不支持或非 multipart 请求）、500（内部异常）、501（当前版本暂不支持）。文件相关错误码（如 `11900008` 文件超限、`11900023` 文件校验中、`RequestEntityTooLarge` 请求体超 50 MB）详见 [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。

## 限制与注意事项

- **地域**：当前仅支持 `cn-beijing`。
- **超时范围**：实例 `timeout`、模版 `autoPauseTime` / `maxRunningTimeout` 均为 [300, 604800] 秒。
- **构建依赖**：模版未 `ready` 时创建实例返回 409；更新模版后同样需等新构建 `ready`。
- **挂载路径静默失效**：`mountPath` 不在 `/home/user/workspace/uploads/` 下时，接口会接受配置但实例中不会出现文件——务必检查路径前缀。
- **网络黑白名单不对称**：`allowOut` 支持域名，`denyOut` 不支持域名，仅 IP/CIDR。
- **列举分页差异**：实例列举 `limit` 最大 50（默认 20），模版列举 `limit` 最大 100（默认 100，支持 `cursor` 游标），两者响应均直接返回数组。

> **注意**：[暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md)描述"再次连接实例时自动恢复"，而创建实例接口中自动恢复由 `autoResume` / `lifecycle.auto_resume` 控制。建议显式配置自动恢复参数，不要依赖默认行为。

> **注意**：创建模版响应中的 `tags` 与 `aliases` 字段在能被列举/获取接口稳定返回前，**不作为持久化字段**，请勿依赖其回读值。

## 来源文档

- [Sandbox API](../../raw/application-api-reference/sandbox-api.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api)
- [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-create)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-get)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-connect)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-list)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-pause)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)



