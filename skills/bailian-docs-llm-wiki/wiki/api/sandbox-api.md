# sandbox api

Harness Sandbox API 是阿里云百炼平台提供的沙箱环境管理接口，兼容 E2B 协议，支持沙箱实例的生命周期管理、模版配置及文件上传。该 API 允许开发者通过 REST 接口或官方 SDK 创建隔离的计算环境，用于运行代码解释器、浏览器自动化或托管 Agent 任务。管控面请求经由阿里云百炼 AI 网关转发，需配合工作空间 ID 和地域信息进行调用。

## 核心功能与架构

Sandbox API 主要包含三大模块：**实例管理**、**模版管理**和**托管 Agent**。

*   **实例管理**：支持创建、列举、获取、连接、暂停、恢复和释放沙箱实例。实例状态包括 `running`、`paused` 等，支持自定义超时时间和网络策略。
*   **模版管理**：允许用户基于官方镜像（如 `code-interpreter-v1`, `browser`）或自定义镜像创建模版。模版分为 `BASE`（基础）和 `MANAGED`（全托管）两种类型，后者支持集成 DeepSeek Harness 或 OpenClaw 等 Agent 运行时。
*   **托管 Agent**：提供一键启动 Agent 的能力，支持会话（Session）和对话轮次（Turn）的管理，可通过 SSE 订阅实时事件流。

详细的功能概览和 Endpoint 拼装规则请参考 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)。

## 认证与接入

所有 API 请求必须携带阿里云百炼的 API Key 进行鉴权。

### 鉴权方式
在 HTTP Header 中设置 `Authorization: Bearer <your-api-key>`。若使用 E2B 官方 SDK，SDK 必填的 `X-API-Key` 字段仅用于满足协议格式，建议填写 `e2b_${ALIYUN_UID}`，实际业务鉴权仍由百炼侧处理。具体配置步骤见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

### Endpoint 结构
API 基地址根据工作空间和地域动态生成：
```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```
*   `workspace_id`：从百炼控制台右上角获取。
*   `region`：当前仅支持 `cn-beijing`。

> **注意**：
> 首次使用 Sandbox 服务前，必须在控制台完成 SLR（Service Linked Role）授权，否则无法创建资源。

## 关键参数与使用方式

### 1. 创建沙箱实例
通过 `POST /sandboxes` 接口基于已构建完成的模版创建实例。

**关键请求参数：**
*   `templateID` (string, 必填)：已就绪的模版 ID。
*   `timeout` (integer, 可选)：实例生命周期，单位秒，范围 `[300, 604800]`。
*   `allow_internet_access` (boolean, 可选)：是否允许访问公网。
*   `envVars` (object, 可选)：实例级环境变量。
*   `network` (object, 可选)：网络配置，支持出口白名单 (`allowOut`) 和黑名单 (`denyOut`)。

响应将返回 `sandboxID`、数据面访问域名 (`domain`) 以及访问 Token (`envdAccessToken`)，用于后续的数据面操作。

### 2. 模版管理与构建
模版创建后需等待构建状态变为 `ready` 才能用于创建实例。

**创建模版 (`POST /v3/templates`)：**
*   `name`：模版名称。
*   `cpuCount` & `memoryMB`：必须同时指定，且需匹配平台支持的规格组合。
*   `imageType`：`BASE` 或 `MANAGED`。
*   `harnessType`：仅 `MANAGED` 模版需要，取值如 `dsh`, `openclaw`, `codex`, `hermes`。

**查询构建状态 (`GET /templates/{templateCode}/builds/{buildID}/status`)：**
轮询此接口直到 `status` 为 `ready`。若为 `error`，需检查 `reason` 字段排查镜像或配置问题。

### 3. 文件上传与管理
模板挂载文件需先上传至百炼文件服务，再在模版配置中引用。

**上传流程：**
1.  **申请票据**：`POST /files`，指定 `source=sandbox_template`，获取 `upload_url` 和 `fileId`。
2.  **直传内容**：`PUT {upload_url}`，发送文件二进制内容。
3.  **确认上传**：`POST /files/{fileId}/complete`，触发校验。
4.  **查询状态**：`GET /files/{fileId}`，确保 `status` 为 `available` 后方可写入模版的 `mntConfig`。

**文件限制：**
*   单文件大小上限：50 MB。
*   工作空间总容量：100 GB。
*   保存时效：30 天。
*   不支持的文件类型：`.csv`, `.yml`, `.sh`, `.whl`, `.tar.gz` 等。

更多文件接口细节参见 [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md)。

## 限制与注意事项

1.  **地域限制**：目前仅支持 `cn-beijing` 地域。
2.  **协议兼容性**：虽然兼容 E2B 协议，但部分扩展字段（如 `bailianSandboxId`）为阿里云百炼特有，开发者通常无需关注。错误响应结构贴近 E2B 原生定义，而非百炼统一的 `Result<T>` 结构。
3.  **资源回收**：
    *   删除模版时，若存在运行中或暂停中的实例，接口将返回 `409` 错误。必须先释放所有关联实例。
    *   MANAGED 模版的全托管沙箱最长运行 7 天，到期自动释放。
4.  **安全警告**：API Key 具有账号级权限，严禁硬编码在前端代码或公开仓库中。
5.  **构建状态含义**：模版构建状态 `ready` 仅表示镜像构建完成，不代表模型 API Key 有效或 MCP 工具连通性已验证。这些校验发生在实例初始化阶段。

常见错误码及处理方式可参考 [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。

## 来源文档

- [Harness Sandbox API](../../raw/application-api-reference/sandbox-api.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api)
- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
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
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-files)
- [申请预签名上传票据](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-ticket.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-ticket)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [确认上传完成](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-confirm.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-confirm)
- [使用签名 URL 直传内容](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-content.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-content)
- [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-status)
- [下载模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-download)
- [托管 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent)
- [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-delete)
- [启动与实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-start)
- [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-launch)
- [查询创建或释放操作](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-operation)
- [列举 Agent 实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-list)
- [查询或重新取得 Agent Handle](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-get)
- [会话与 Turn](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-turn)
- [新建独立会话](../../raw/_short/sandbox-api-agent-session-create-7c6cc37785074951.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-create)
- [列举已有会话](../../raw/_short/sandbox-api-agent-session-list-f98c750145a2eb91.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-list)
- [提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-create)
- [列举会话的 Turn](../../raw/_short/sandbox-api-agent-turn-list-fae1afce9a510a6f.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-list)
- [表单上传模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-form.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-form)
- [取消 Turn](../../raw/_short/sandbox-api-agent-turn-cancel-762c863dd34ad1da.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-cancel)
- [订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-events)
- [附件与释放](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-attachment-release.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-attachment-release)
- [查询 Turn 详情与结果](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-get)
- [释放 Agent](../../raw/_short/sandbox-api-agent-release-0bcd71ed5a59b3c8.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-release)
- [上传 Agent 附件](../../raw/_short/sandbox-api-agent-file-upload-f3520eff1ec0b740.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-file-upload)
- [查询可用镜像与规格](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-template-config.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-template-config)


