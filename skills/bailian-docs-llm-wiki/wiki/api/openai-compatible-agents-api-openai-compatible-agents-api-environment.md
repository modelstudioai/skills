# openai compatible agents api openai compatible agents api environment

百炼平台的 OpenAI Compatible Agents API 提供了一套完整的托管运行环境（Environment）管理接口，支持创建、查询和配置隔离的容器化执行环境。开发者可以通过该 API 预装依赖包、配置网络策略、挂载 Skill 以及初始化文件，为 Agent 提供安全且可复用的运行时上下文。

## 核心功能与资源对象

托管环境是 Agent 执行代码或工具调用的基础载体，主要包含以下三类资源对象：

1.  **Environment (环境实例)**：具体的运行容器，具有生命周期状态（如 `pending`, `ready`）。
2.  **Environment Template (环境模板)**：可复用的配置快照，用于快速创建标准化的环境实例。
3.  **Files (文件资源)**：包括上传至工作空间的源文件（Source File）以及写入到特定环境内的实时文件（Environment File）。

所有请求均需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 头部，并建议添加 `OpenAI-Beta: agents=v1` 以启用 Beta 特性。

## Environment 管理

### 创建环境

通过 `POST /agents/environments` 创建一个新的托管环境。成功返回 HTTP `201`，表示环境已登记并开始异步准备。

**关键参数说明：**
*   `type`: 固定为 `openai_hosted`。
*   `environment_template_id`: 可选，引用当前工作空间内的模板 ID。
*   `packages`: 预装依赖，支持 `npm`、`python`、`system` 分组。
*   `network`: 网络访问控制，支持 `enabled`、`disabled` 或 `restricted`。若设为 `restricted`，必须提供合法的 `allowed_domains`。
*   `skills`: 关联的技能列表，最多 32 项，需指定 `skill_id`。
*   `files`: 初始文件列表，通过 `file_id` 引用已上传的源文件，路径必须在 `/workspace/` 内。

> **注意**：创建返回 `201` 并不表示环境立即可用。在创建 Session 之前，必须轮询获取环境状态，直到其变为 `ready`。此外，当前版本不支持启用桌面模式（`desktop.enabled=true` 会返回 400 错误），也不支持非空的 `plugins` 配置。

详细参数定义及示例请参考 [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md)。

### 查询与列出环境

*   **获取单个环境**：`GET /agents/environments/{environment_id}`。返回环境的当前状态（`status`）及已安装资产的安全元数据（不返回文件内容或 Skill 包源码）。
*   **列出环境**：`GET /agents/environments`。支持分页参数 `limit`（默认 20，最大 100）、`order`（`asc`/`desc`）和游标 `after`。

关于状态流转及响应字段的完整定义，请参见 [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) 和 [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md)。

## Environment Template 管理

环境模板允许开发者保存常用的容器配置（如依赖包、环境变量、网络策略），以便在不同环境中复用。

*   **创建模板**：`POST /agents/environments/templates`。请求体可为空以使用默认配置。
*   **更新模板**：`POST /agents/environments/templates/{template_id}`。采用部分更新语义，省略的字段保持原值；显式传入 `null` 将重置对应字段为默认值。
*   **删除模板**：`DELETE /agents/environments/templates/{template_id}`。删除后，引用该模板创建新环境的操作将失败。

模板响应中不包含 `env` 和 `setup_commands` 的具体值，仅保留结构信息。更多细节请参阅 [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md)。

## Files 管理

文件操作分为“源文件管理”和“环境内文件写入”两个阶段。

### 1. 源文件上传与管理
首先需将文件上传至工作空间作为源文件。
*   **上传**：`POST /agents/file`。使用 `multipart/form-data` 格式。**注意**：不要使用 OpenAI SDK 默认的 `/files` 端点，必须请求 `/agents/file`。
*   **状态检查**：上传成功后文件状态可能为 `uploaded`（审核中）或 `processed`（可用）。只有状态为 `processed` 的文件才能被可靠地写入环境。
*   **其他操作**：支持列出 (`GET /agents/file`)、获取元数据 (`GET /agents/file/{file_id}`) 和删除 (`DELETE /agents/file/{file_id}`)。

具体上传限制及状态码处理请参考 [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md)。

### 2. 写入环境文件
将已上传的源文件映射到特定环境的文件系统路径中。
*   **接口**：`POST /agents/environments/{environment_id}/files`。
*   **参数**：需提供 `file_id` 和目标 `path`（必须在 `/workspace/` 下）。
*   **行为**：此操作将文件副本写入环境。删除源文件不会影响已写入环境的副本，但会导致后续基于该源文件的写入操作失败。

如需查看环境内实际落盘的文件列表，可使用 `GET /agents/environments/{environment_id}/files`，详见 [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md)。

## 限制与注意事项

1.  **异步准备机制**：环境创建和文件写入均为异步操作。务必在业务逻辑中加入状态轮询或回调机制，确认环境 `ready` 且文件 `processed` 后再进行后续操作。
2.  **网络与安全约束**：
    *   环境变量名不能是 `PATH`，也不能以保留前缀开头。
    *   挂载 `unrestricted` Credential 时，网络访问模式必须为 `restricted` 且域名白名单非空。
    *   文件路径严禁包含目录穿越字符（如 `../`）。
3.  **功能暂不支持项**：
    *   `desktop.enabled = true` 当前不可用。
    *   `plugins` 数组当前只接受空数组。
    *   列出环境时的 `before` 参数当前返回 400 错误，请使用 `after` 进行向前翻页。
4.  **幂等性**：创建环境支持 `Idempotency-Key` Header。相同键和请求体返回已有资源；相同键不同请求体返回 409 冲突。

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)


