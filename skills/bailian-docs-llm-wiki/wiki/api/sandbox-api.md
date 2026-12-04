# sandbox api

Sandbox API 是阿里云百炼提供的沙箱管控面接口，兼容 [E2B](https://docs.e2b.dev/api-reference) 协议，覆盖沙箱实例的生命周期管理、模版管理与文件上传能力。请求经百炼 AI 网关转发，响应结构贴近 E2B 原生定义，不封装为百炼统一的 `Result<T>` 结构。除 REST 调用外，也可直接使用 E2B 官方 SDK 接入。

## 前提条件与 Endpoint

调用前需完成三件事（详见 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)）：

1. 开通百炼并创建 API Key；
2. 首次使用 Sandbox 需完成 SLR 服务授权；
3. 在控制台右上角下拉菜单获取工作空间 ID。

API 基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

下文示例中的 `$BASE_URL` 均指该基地址，`$BAILIAN_API_KEY` 为百炼 API Key。

## 鉴权

采用 API Key 鉴权，通过 HTTP Header 携带：

```text
Authorization: Bearer <your-api-key>
```

使用 E2B SDK 时，SDK 必填的 `X-API-Key` / `api_key` 仅用于满足 E2B 协议格式，百炼侧不用它做业务鉴权，推荐填写 `e2b_${ALIYUN_UID}`。具体配置见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

> **注意**：API Key 具有账号级权限，不要提交到代码仓库或在公开渠道分享。

## 可用接口一览

### 实例管理

| 能力 | 方法 | 路径 | 成功状态码 |
| --- | --- | --- | --- |
| 创建实例 | POST | `/sandboxes` | 201 |
| 列举实例 | GET | `/v2/sandboxes`（兼容 `/sandboxes`） | 200 |
| 获取实例 | GET | `/sandboxes/{sandboxID}` | 200 |
| 连接实例 | POST | `/sandboxes/{sandboxID}/connect` | 200 |
| 暂停实例 | POST | `/sandboxes/{sandboxID}/pause` | 204（无体） |
| 恢复实例 | POST | `/sandboxes/{sandboxID}/resume` | 200 |
| 释放实例 | DELETE | `/sandboxes/{sandboxID}` | 204（无体） |

### 模版管理

| 能力 | 方法 | 路径 | 成功状态码 |
| --- | --- | --- | --- |
| 创建模版 | POST | `/v3/templates`（兼容 `/templates`） | 202 |
| 列举模版 | GET | `/v2/templates`（兼容 `/templates`） | 200 |
| 获取模版 | GET | `/templates/{templateCode}` | 200 |
| 更新模版 | PUT | `/templates/{templateCode}` | 200 |
| 获取构建状态 | GET | `/templates/{templateCode}/builds/{buildID}/status` | 200 |
| 删除模版 | DELETE | `/templates/{templateCode}` | 204（无体） |

`templateCode` 即创建模版返回的 `templateID`。

> **注意**：更新模版（`PUT /templates/{templateCode}`）是百炼自定义扩展协议，**不声明完全兼容 E2B Update Template v2**；其余接口的通用字段语义可对照 E2B 官方文档理解，但鉴权、Endpoint 与扩展字段以百炼文档为准。

## 典型使用流程

```text
上传挂载文件（可选） → 创建模版 → 轮询构建状态至 ready → 创建实例
   → connect 获取数据面 token/domain → pause / resume → delete 释放
```

### 1. 创建模版

关键请求体字段（完整说明见 [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 是 | 模版名称 |
| `cpuCount` | integer | 是 | vCPU 数，>0，须与内存匹配平台规格组合 |
| `memoryMB` | integer | 是 | 内存 MB，>0，须与 CPU 同时传递 |
| `fromImage` | string | 否 | 完整镜像地址；缺省用平台默认代码解释器镜像 |
| `mntConfig` | array\<object\> | 否 | 文件挂载，见下文 |
| `networkConfig` | object | 否 | `allowOut` / `denyOut` 出口白/黑名单 |
| `envConfig` | object | 否 | 环境变量键值对，值为字符串 |
| `autoPauseTime` | integer | 否 | 到期自动暂停秒数，[300, 604800] |
| `maxRunningTimeout` | integer | 否 | 最大运行秒数，[300, 604800]，到期自动释放 |
| `alias` / `tags` / `description` | - | 否 | 别名、标签、描述 |

官方基础镜像位于 `fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/`，可选 `code-interpreter-v1`、`browser`、`all-in-one`。

超时优先级：只传 `autoPauseTime` → 到期暂停；两者都传 → `maxRunningTimeout` 优先；都不传 → 默认最大运行 604800 秒。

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

返回 202，携带 `templateID`、`buildID`、`buildStatus=building`。

### 2. 等待构建就绪

轮询 [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md)，`status` 取值 `building` / `ready` / `error`；失败时返回 `reason.code`、`reason.message`，并可通过 `logs`、`logEntries` 排查。

```bash
curl -X GET "$BASE_URL/templates/$TPL/builds/$BUILD/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

**只有 `ready` 后才能创建实例**，否则创建实例返回 409。

### 3. 创建实例

关键请求体字段（见 [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `templateID` | string | 是 | 已构建完成的模版 ID |
| `timeout` | integer | 否 | 生命周期秒数，[300, 604800] |
| `allow_internet_access` | boolean | 否 | 是否允许访问公网 |
| `metadata` | object | 否 | 自定义元数据，键值均为字符串 |
| `envVars` | object | 否 | 实例级环境变量，键值均为字符串 |
| `autoPause` | boolean | 否 | `timeout` 到期后是否暂停 |
| `autoResume` | boolean | 否 | 连接时是否自动恢复，兼容 `{"enabled": true}` |
| `lifecycle` | object | 否 | `on_timeout`（如 `pause`）、`auto_resume` |
| `network` | object | 否 | `allowOut`、`denyOut`、`maskRequestHost`、`rules` |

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

返回 201，核心字段：`sandboxID`（后续所有调用的标识）、`domain`、`envdUrl`、`envdAccessToken`、`trafficAccessToken`、`state`。`bailianSandboxId` 为百炼扩展标识，通常无需使用。

### 4. 查询、连接与生命周期操作

- **列举**：`GET /v2/sandboxes?state=running&limit=20`，支持 `templateID`（兼容 `templateId`、`template`）、`sandboxID`、`state` 过滤；`limit` 默认 20、最大 50。**响应直接是数组，不是分页对象**。
- **获取**：`GET /sandboxes/{sandboxID}`，对应 SDK `get_info()`，额外返回 `cpuCount`、`memoryMB`、`allowInternetAccess`、`network`、`lifecycle`；无网络/生命周期配置时字段省略或为空对象。
- **连接**：`POST /sandboxes/{sandboxID}/connect`，对应 SDK `connect()`，请求体可选 `timeout`，返回数据面 token 与 domain。
- **暂停**：`POST .../pause`，对应 SDK `pause()`，保留文件系统与内存状态，返回 204。
- **恢复**：`POST .../resume`，请求体可选 `timeout`，返回 200 与完整连接信息。
- **释放**：`DELETE /sandboxes/{sandboxID}`，对应 SDK `kill()`，返回 204，**释放后不可恢复**。

> **注意**：[暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) 描述为"再次连接实例时自动恢复"，而创建/获取实例接口中自动恢复由 `autoResume` / `lifecycle.auto_resume` 控制。若需要确定性行为，建议显式调用 `resume`，不要依赖隐式恢复。

### 5. 更新与删除模版

更新模版时未传的字段保留原值，但有两个例外：

- `cpuCount` 与 `memoryMB` 必须成对传递；
- `envConfig` 是**整体替换**为本次传入的键值对，而非合并。

每次成功更新 `version` 递增并提交新一轮构建，`templateID` 不变，`createdAt` 保持首次创建时间。是否可创建实例仍以最新构建状态为准。

删除模版时若仍有 running / paused 实例，返回 409，错误 `message` 中会带 `sandboxId` 与 `sandboxInstanceId`，需先释放这些实例。

## 文件上传与挂载

挂载文件必须先通过独立的文件接口上传（不属于 sandbox 基地址）：

```text
POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/files
```

两种方式：

**表单上传**

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./config.json" \
  -F "source=sandbox_template"
```

**预签名直传**（适合大文件）：JSON 方式申请 `upload_url` → PUT 文件内容 → `POST /files/{file_id}/complete` → 轮询 `GET /files/{file_id}` 直到 `status=available`。

> **注意**：PUT 到 `upload_url` 时不要额外设置 `Content-Type`，否则可能返回 `403 SignatureDoesNotMatch`。

`mntConfig` 子字段：

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| `originFileId` | 是 | 必须是 `source=sandbox_template` 且 `status=available` 的文件 |
| `mountPath` | 是 | 必须以 `/home/user/workspace/uploads/` 开头，推荐写完整文件路径 |
| `originFileName` | 否 | `mountPath` 为目录时不生效 |

> **注意**：`mountPath` 不在 `/home/user/workspace/uploads/` 下时，接口仍会接受配置，但实例中不会出现该文件——这是静默失败，务必自行校验路径前缀。

文件限制：

| 维度 | 限制 |
| --- | --- |
| 单文件大小 | 50 MB |
| 工作空间文件总容量 | 100 GB |
| 保存时效 | 30 天 |

文件类型按扩展名校验：`.yaml` 可上传；`.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 不支持。

> **注意**：`.yml` 不被支持而 `.yaml` 可以，`.ts` 会被识别为视频格式并报错（`11900019`）。上传脚本或 TypeScript 文件前请先改扩展名或打包为受支持格式，完整支持范围以接口返回为准。

## 错误处理

错误响应结构：

```json
{ "code": 100004, "message": "参数缺失", "requestID": "request-id" }
```

常见 HTTP 状态码：

| 状态码 | 含义 |
| --- | --- |
| 400 | 参数缺失、格式错误、超出取值范围 |
| 401 | API Key 无效 |
| 403 | 文件不可下载 / 签名不匹配 |
| 404 | 模版或实例不存在 |
| 409 | 资源状态不允许该操作（模版未 ready、模版有活跃实例） |
| 413 | 文件或 multipart 请求体超过 50 MB |
| 415 | 文件类型不支持，或请求体不是 `multipart/form-data` |
| 500 | 服务内部异常 |
| 501 | 当前版本暂不支持 |

文件相关错误码（完整列表见 [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)）：`100005`（source 非 `sandbox_template`）、`11900006` / `11900023`（文件不存在或校验中）、`11900008`（超限）、`11900014` / `11900019`（类型不允许）、`11900024`（非沙箱模版来源）。

## 其他限制与注意事项

- 地域目前仅 `cn-beijing`，Endpoint 中的 `workspace_id` 必须与 API Key 所属工作空间一致。
- 所有 `timeout` / `autoPauseTime` / `maxRunningTimeout` 取值范围统一为 **[300, 604800] 秒**（5 分钟 ~ 7 天）。
- `cpuCount` 与 `memoryMB` 必须匹配平台提供的规格组合，任意组合会被拒绝。
- 网络规则不对称：`allowOut` 支持 IPv4 / IPv6 / CIDR / 域名，`denyOut` **仅支持 IP 与 CIDR，不支持域名**。
- 列举实例与列举模版均直接返回数组；模版列举用 `cursor` 游标分页（`limit` 默认与上限均为 100），实例列举只有 `limit`（默认 20，上限 50）。
- 创建模版响应中的 `tags`、`aliases` 在能被列举/获取接口稳定返回前，不作为持久化字段，不要依赖其回读。

## 来源文档

- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-create)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-list)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-get)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-connect)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-pause)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)


