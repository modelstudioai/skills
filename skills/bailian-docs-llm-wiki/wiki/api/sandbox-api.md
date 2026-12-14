# sandbox api

Harness Sandbox API 是阿里云百炼平台提供的沙箱环境管理接口，兼容 E2B 协议，支持沙箱实例的生命周期管理、模版配置及文件上传。该 API 允许开发者通过 REST 接口或官方 SDK 创建隔离的计算环境，用于运行代码解释器、浏览器自动化或托管 Agent 任务。管控面请求经由阿里云百炼 AI 网关转发，需配合工作空间 ID 和地域信息进行调用。

## 核心功能与架构

Sandbox API 主要包含三大模块：**实例管理**、**模版管理**和**托管 Agent**。

*   **实例管理**：支持创建、列举、获取、连接、暂停、恢复和释放沙箱实例。实例状态包括 `running`、`paused` 等，支持自定义 CPU/内存规格及网络策略。
*   **模版管理**：提供基础镜像（BASE）和全托管镜像（MANAGED）的创建与维护。用户可指定镜像来源、资源规格及挂载文件，构建完成后生成唯一 `templateID`。
*   **托管 Agent**：针对 DeepSeek Harness 或 OpenClaw 等特定运行时，提供一键启动、会话管理及 Turn（对话轮次）交互能力，简化了复杂 Agent 环境的部署流程。

详细的功能概览与 Endpoint 拼装规则请参考 [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)。

## 关键参数与配置

### 1. Endpoint 与鉴权
API 基地址格式为：
```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```
*   `workspace_id`：阿里云百炼控制台右上角查看的工作空间 ID。
*   `region`：当前仅支持 `cn-beijing`。
*   **鉴权方式**：所有请求需在 Header 中携带 `Authorization: Bearer <your-api-key>`。使用 E2B SDK时，`X-API-Key` 字段建议填写 `e2b_${ALIYUN_UID}` 以符合协议格式，但实际业务鉴权依赖百炼 API Key。具体认证细节见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)。

### 2. 实例创建参数 (`POST /sandboxes`)
创建实例时需指定已构建完成的 `templateID`，可选参数包括：
*   `timeout`：实例生命周期（秒），范围 `[300, 604800]`。
*   `allow_internet_access`：是否允许公网访问。
*   `envVars`：实例级环境变量。
*   `network`：网络配置，支持出口白名单 (`allowOut`)、黑名单 (`denyOut`) 及 Host 覆盖。
*   `lifecycle`：定义超时行为（如 `pause`）及自动恢复策略。

> **注意**：部分文档中提及 `autoPause` 和 `autoResume` 作为顶层参数，但在最新规范中，这些行为通常整合在 `lifecycle` 对象或通过 `timeout` 到期后的默认策略处理。建议优先使用 `lifecycle` 对象进行精细化控制，避免同时传递冲突的顶层布尔值。

### 3. 模版构建参数 (`POST /v3/templates`)
创建模版时必须同时指定 `cpuCount` 和 `memoryMB`，且需匹配平台支持的规格组合。
*   `imageType`：`BASE`（基础镜像）或 `MANAGED`（全托管）。
*   `harnessType`：仅 MANAGED 模版需要，取值如 `dsh`, `openclaw`, `codex`, `hermes`。
*   `mntConfig`：文件挂载配置，要求文件已通过 `source=sandbox_template` 上传并处于 `available` 状态。

## 使用方式

### REST API 调用示例
以下示例展示如何创建一个沙箱实例：

```bash
curl -X POST "$BASE_URL/sandboxes" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "templateID": "your-template-id",
    "timeout": 3600,
    "metadata": {"user": "dev-01"}
  }'
```

### SDK 集成
除了直接调用 HTTP 接口，开发者可使用 Java 或 Python SDK 简化操作。SDK 封装了底层协议细节，提供了更友好的对象模型。例如，在 Python 中列举运行中的实例：

```python
sandboxes = client.sandboxes.list(state="running", limit=20)
for sbx in sandboxes:
    print(sbx.sandboxID, sbx.state)
```

更多 SDK 初始化及高级用法，请参照各子模块文档中的“SDK”章节。

## 限制与注意事项

### 文件上传限制
模板挂载文件通过 `POST /api/v1/agentstudio/files` 上传，存在以下硬性约束：
*   **单文件大小**：最大 50 MB。
*   **总容量**：工作空间内文件总容量上限 100 GB。
*   **保存时效**：文件保留 30 天。
*   **类型校验**：`.yaml` 支持；`.csv`, `.yml`, `.sh`, `.whl`, `.tar.gz` 不支持；`.ts` 可能触发视频格式错误。只有 `status=available` 的文件才能写入模版的 `mntConfig`。

### 错误处理
API 返回标准 HTTP 状态码及 JSON 错误体。常见错误包括：
*   `400`：参数缺失或格式错误（如 CPU/内存不匹配）。
*   `401`：API Key 无效。
*   `409`：资源状态冲突（如模版未构建完成即创建实例，或删除仍有活跃实例的模版）。
*   `415`：文件类型不支持。
完整错误码映射表见 [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。

### 兼容性说明
虽然 API 兼容 E2B 协议，但阿里云百炼侧扩展了部分字段（如 `bailianSandboxId`, `resourceMode`）。更新模版接口 (`PUT /templates/{code}`) 为百炼自定义协议，不完全等同于 E2B Update Template v2。在使用第三方 E2B SDK 时，需注意某些扩展字段可能被忽略或导致解析异常。

## 来源文档

- [Harness Sandbox API](../../raw/application-api-reference/sandbox-api.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api)
- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-overview)
- [Harness Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-errors)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-instances)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-list)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-create)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-get)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-connect)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-pause)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-resume)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-delete)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-templates)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-create)
- [解析官方镜像](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-image-resolve.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-image-resolve)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-list)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-get)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-update)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status)
- [模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-files)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete)
- [表单上传模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-form.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-form)
- [申请预签名上传票据](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-ticket.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-ticket)
- [使用签名 URL 直传内容](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-upload-content.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-content)
- [确认上传完成](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-confirm.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-confirm)
- [查询模板文件状态](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-status.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-status)
- [下载模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-download)
- [删除模板文件](../../raw/application-api-reference/sandbox-api/sandbox-api-files/sandbox-api-file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-file-delete)
- [启动与实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-start)
- [查询可用镜像与规格](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-template-config.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-template-config)
- [一键启动 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-launch.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-launch)
- [托管 Agent](../../raw/application-api-reference/sandbox-api/sandbox-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent)
- [列举 Agent 实例](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-list.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-list)
- [查询或重新取得 Agent Handle](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-instance-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-get)
- [会话与 Turn](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-turn)
- [查询创建或释放操作](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-operation)
- [列举已有会话](../../raw/_short/sandbox-api-agent-session-list-f98c750145a2eb91.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-list)
- [提交一次对话 Turn](../../raw/_short/sandbox-api-agent-turn-create-ca3300664ebe3c96.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-create)
- [列举会话的 Turn](../../raw/_short/sandbox-api-agent-turn-list-fae1afce9a510a6f.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-list)
- [查询 Turn 详情与结果](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-get)
- [取消 Turn](../../raw/_short/sandbox-api-agent-turn-cancel-762c863dd34ad1da.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-cancel)
- [订阅或续读 Turn 事件](../../raw/_short/sandbox-api-agent-turn-events-b499beda871236a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-events)
- [附件与释放](../../raw/application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-attachment-release.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-attachment-release)
- [上传 Agent 附件](../../raw/_short/sandbox-api-agent-file-upload-f3520eff1ec0b740.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-file-upload)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-authentication)
- [释放 Agent](../../raw/_short/sandbox-api-agent-release-0bcd71ed5a59b3c8.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-release)
- [新建独立会话](../../raw/_short/sandbox-api-agent-session-create-7c6cc37785074951.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-create)


