# sandbox api

Sandbox API 是阿里云百炼提供的沙箱环境生命周期管理接口，兼容 E2B 协议，支持模版构建、实例创建与管控、文件挂载及网络策略配置。所有请求需通过阿里云百炼 API Key 鉴权，并经由工作空间专属 Endpoint 转发。开发者可直接调用 REST 接口，或复用 E2B 官方 SDK（注意其 `api_key` 字段仅作协议占位，实际鉴权以 `Authorization: Bearer <your-api-key>` 为准）[概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)。

## 支持的模型/功能

- **模版管理**：支持创建、列举、获取、更新和删除沙箱模版；模版基于基础镜像（如 `code-interpreter-v1`、`browser`）构建，可挂载预上传文件、配置环境变量、网络规则与资源规格（CPU/内存需匹配平台组合）。
- **实例管理**：支持全生命周期操作——创建（需模版 `buildStatus=ready`）、列举、获取详情、连接（返回数据面访问凭证）、暂停/恢复（保留内存与文件系统状态）、释放（不可逆）。
- **文件挂载**：通过统一文件上传接口上传至 `source=sandbox_template` 命名空间，待 `status=available` 后在 `mntConfig` 中引用；支持表单上传（≤50 MB）与预签名地址直传（大文件）[文件上传](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md#h-sandbox-api-file-upload)。
- **扩展能力**：支持自定义网络出口白/黑名单、公网访问开关、超时自动暂停/释放、元数据与环境变量注入等。

> **注意**：文档中多次提及 `POST /templates` 为创建模版的兼容路由，但[创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)明确指出主路径为 `POST /v3/templates`，且 `POST /templates` 仅为兼容旧路由；建议新接入统一使用 `/v3/templates`。

## 关键参数

| 类别 | 参数 | 说明 |
|--------|------|------|
| **通用** | `workspace_id`, `region` | Endpoint 必填项；当前仅支持 `cn-beijing` [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md#h-sandbox-api-endpoint) |
| **实例创建** | `templateID`, `timeout`, `allow_internet_access`, `envVars`, `lifecycle.on_timeout`, `network.allowOut` | `templateID` 必填且对应已就绪模版；`timeout` 范围 `[300,604800]` 秒；`lifecycle` 和 `network` 支持对象或扁平化字段（如 `autoPause` 等价于 `lifecycle.on_timeout="pause"`） |
| **模版创建/更新** | `cpuCount` & `memoryMB`, `fromImage`, `mntConfig.originFileId`, `networkConfig.allowOut` | CPU 与内存必须同时指定且匹配平台规格；`mntConfig.originFileId` 必须来自 `source=sandbox_template` 且 `status=available` 的文件；`networkConfig.denyOut` 不支持域名 |
| **文件上传** | `source=sandbox_template`, `filename`, `mimeType`, `sizeBytes` | `source` 值严格校验，仅允许 `sandbox_template`；文件类型按扩展名限制（`.yaml` 允许，`.csv`/`.yml`/`.sh`/`.whl`/`.tar.gz` 禁止） |

## 使用方式

1. **前置准备**  
   - 开通百炼服务，[创建 API Key](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md#h-sandbox-api-auth-get)；  
   - 在控制台完成 SLR 服务授权（首次使用必做）；  
   - 获取 `workspace_id`（控制台右上角下拉菜单）。

2. **Endpoint 拼装**  
   ```text
   https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox
   ```

3. **核心流程**  
   - **上传文件** → 调用 `POST /api/v1/agentstudio/files`，`source=sandbox_template`，轮询至 `status=available`；  
   - **创建模版** → `POST /v3/templates`，在 `mntConfig` 中引用已上传文件 ID，获取 `buildID`；  
   - **等待就绪** → `GET /templates/{templateID}/builds/{buildID}/status`，直至 `status=ready`；  
   - **创建实例** → `POST /sandboxes`，传入 `templateID` 及运行时参数；  
   - **连接使用** → `POST /sandboxes/{sandboxID}/connect` 获取 `domain` 与 `envdAccessToken` 访问数据面。

4. **SDK 接入**  
   可直接使用 E2B 官方 SDK（如 Python `e2b` 包），但需将 `api_key` 设为占位符（如 `e2b_${ALIYUN_UID}`），真实鉴权仍依赖 HTTP Header 的 `Authorization` [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md#h-sandbox-api-sdk)。

## 限制和注意事项

- **地域与 Endpoint**：当前仅支持 `cn-beijing` 地域，Endpoint 中 `region` 固定为此值，不可替换。
- **文件限制**：单文件 ≤50 MB，工作空间总容量 ≤100 GB，保存时效 30 天；不支持 `.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz` 等扩展名，`.ts` 会被误判为视频格式报错 [文件上传](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md#h-sandbox-api-file-upload-limits)。
- **模版与实例强绑定**：模版删除前必须确保无任何运行中或暂停中的实例（`DELETE /templates/{id}` 返回 409），否则操作被拒绝。
- **构建状态依赖**：创建实例前，模版构建状态必须为 `ready`；若调用 `POST /sandboxes` 时模版仍在 `building`，将返回 HTTP 409。
- **错误处理**：接口错误结构贴近 E2B 原生定义（非阿里云统一 `Result<T>` 封装），需按 HTTP 状态码 + `code` 字段联合判断；常见错误如 `11900008`（文件超限）、`11900014`（类型不支持）、`100005`（`source` 非 `sandbox_template`）[Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。
- **鉴权特殊性**：E2B SDK 的 `X-API-Key` 头不参与业务鉴权，仅满足协议格式；实际鉴权唯一有效方式是 `Authorization: Bearer <your-api-key>`。

## 来源文档

- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)
- [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md)


