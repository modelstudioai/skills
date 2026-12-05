# openai compatible agents api openai compatible agents api environment

百炼平台的 OpenAI 兼容 Agents API 提供托管运行环境（Environment）管理能力，用于为 Agent Session 配置容器、依赖包、网络策略、初始文件和 Skill。环境资源支持创建、获取和列出操作，不提供更新或删除接口；如需复用配置，可使用环境模板（Environment Template）。本文汇总环境管理、文件管理和环境模板的核心用法与限制。

## 核心概念

- **Environment**：托管运行环境实例，类型固定为 `openai_hosted`，创建后异步准备，状态流转包括 `pending` → `ready` → `connected` 等。只有 `ready` 状态的环境才能被 Session 引用。
- **Environment Template**：可复用的环境配置快照，支持完整的 CRUD 操作。创建环境时通过 `environment_template_id` 引用模板，引用时会冻结所选版本。
- **Source File**：通过 `POST /agents/file` 上传的源文件，需经内容审核后方可写入环境。
- **Environment File**：已落盘到环境 `/workspace/` 路径下的文件副本。

详见 [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) 和 [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md)。

## 环境管理接口

### 创建 Environment

```
POST /agents/environments
```

请求体核心字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `environment.type` | string（必填） | 固定 `openai_hosted` |
| `environment.environment_template_id` | string | 引用当前工作空间的模板 |
| `environment.packages` | object | 按 `npm`、`python`、`system` 分组的预装包 |
| `environment.network.access` | string | `enabled`、`disabled` 或 `restricted` |
| `environment.network.allowed_domains` | array | `restricted` 时必须非空，只接受主机名 |
| `environment.files` | array | 初始文件，每项含 `type=file_id`、`path`（`/workspace/` 内）、`file_id` |
| `environment.skills` | array | 最多 32 项，`type=skill_reference`，含 `skill_id` 和可选 `version` |
| `environment.env` | object | 环境变量，变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不能是 `PATH` |
| `environment.setup_commands` | array | 初始化命令，按顺序执行，`cwd` 默认 `/workspace` |
| `environment.vault_ids` | array | 挂载 Vault，最多 10 个 |

成功返回 `201`，但环境处于 `pending` 状态，需轮询确认 `ready` 后再创建 Session。支持 `Idempotency-Key` Header 实现幂等创建。

> **注意**：`desktop.enabled=true` 和非空 `plugins` 当前均会被拒绝（返回 400）。挂载 `unrestricted` Credential 时，必须将 `network.access` 设为 `restricted` 并配置合法的 `allowed_domains`。

详细参数见 [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md)。

### 获取 Environment

```
GET /agents/environments/{environment_id}
```

返回环境当前状态和已安装资产的安全元数据（不返回文件内容或 Skill 包内容）。`ready` 表示可创建 Session；`connected` 表示实例已连接但不保证后续命令都成功。

### 列出 Environment

```
GET /agents/environments?limit=20&order=desc&after={last_id}
```

分页列出当前工作空间的环境。`before` 参数当前返回 400，不可使用。`type` 查询参数当前只校验取值，不按类型过滤。

## 文件管理

文件操作分为两层：**源文件管理**和**环境文件写入**。

### 源文件生命周期

1. **上传**：`POST /agents/file`（multipart/form-data），返回 `file_id`，初始状态为 `checking`。
2. **查询状态**：`GET /agents/file/{file_id}`，等待状态变为 `processed`（可用）。
3. **列出**：`GET /agents/file`，支持 `after`/`before` 分页（不可同时传）。
4. **删除**：`DELETE /agents/file/{file_id}`，删除不影响已写入环境的副本，但会导致引用该文件的模板创建环境失败。

> **注意**：上传响应使用 `size_bytes` + RFC3339 时间 + `status: checking/available/rejected`；而获取/列出源文件响应使用 `bytes` + Unix 秒时间戳 + `status: uploaded/processed/error`。两套字段命名和状态值不同，开发时需注意区分。详见 [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) 与 [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md)。

### 环境文件操作

- **写入**：`POST /agents/environments/{environment_id}/files`，将审核通过的源文件写入 `/workspace/` 内的绝对路径。写入成功只表示落盘，不表示模型已读取。
- **列出**：`GET /agents/environments/{environment_id}/files?path=/workspace/input/&limit=20`，分页游标使用 `page` 参数（非 `after`），响应中游标字段为 `next`。

## 环境模板

模板支持完整 CRUD，路径为 `/agents/environments/templates`。

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建 | POST | `/agents/environments/templates` |
| 获取 | GET | `/agents/environments/templates/{template_id}` |
| 列出 | GET | `/agents/environments/templates` |
| 更新 | POST | `/agents/environments/templates/{template_id}` |
| 删除 | DELETE | `/agents/environments/templates/{template_id}` |

关键行为：
- 创建时请求体可为空，使用默认配置。
- 更新时省略的字段保持原值；显式传 `null` 会重置对应字段。
- 模板响应**不返回** `env` 和 `setup_commands` 字段（即使创建时设置了）。
- 网络策略默认 `enabled`；不接受 `blocked_domains`。

## 通用请求规范

所有接口需要以下 Header：

```
Authorization: Bearer $DASHSCOPE_API_KEY
OpenAI-Beta: agents=v1
```

Python SDK 使用 `client.beta.agents.environments.*` 系列方法调用。

## 限制与注意事项

1. **环境不可变**：创建后不支持更新或删除，需通过模板管理可复用配置。
2. **异步准备**：创建返回 201 不代表 ready，必须轮询状态。
3. **文件审核**：上传后需等待内容审核通过才能写入环境，否则返回 409 `file_not_available`。
4. **路径约束**：所有环境内文件路径和能力发现目录必须在 `/workspace/` 内，不允许目录穿越。
5. **Skill 版本冻结**：省略 `version` 时解析 `latest` 并冻结具体版本，后续不会自动升级。
6. **分页差异**：环境列表和源文件列表使用 `after`/`before` + `first_id`/`last_id`；环境文件列表使用 `page` + `next`，注意区分。

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)


