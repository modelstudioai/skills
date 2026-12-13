# openai compatible agents api openai compatible agents api environment

Environments 是百炼 OpenAI 兼容 Agents API 中用于管理**托管运行环境**的资源族，负责创建/查询运行环境、复用环境模板，以及上传源文件并把文件写入环境。所有接口位于 `/agents/environments`、`/agents/environments/templates` 和 `/agents/file` 路径下，需携带 `OpenAI-Beta: agents=v1` 头。本页汇总各接口的参数、调用顺序与当前实现限制，便于开发者快速集成。

## 接口总览

| 资源 | 方法与路径 | 说明 |
| --- | --- | --- |
| Environment | `POST /agents/environments` | 创建环境，返回 `201`，异步准备 |
| Environment | `GET /agents/environments/{environment_id}` | 查询状态与已安装资产元数据 |
| Environment | `GET /agents/environments` | 分页列出环境 |
| Template | `POST /agents/environments/templates` | 创建模板（请求体可为空） |
| Template | `GET /agents/environments/templates/{template_id}` | 获取完整模板 |
| Template | `GET /agents/environments/templates` | 分页列出模板 |
| Template | `POST /agents/environments/templates/{template_id}` | 更新模板（**POST，非 PATCH**） |
| Template | `DELETE /agents/environments/templates/{template_id}` | 删除模板 |
| Source file | `POST /agents/file` | multipart 上传源文件，返回 `file_id` |
| Source file | `GET /agents/file`、`GET /agents/file/{file_id}`、`DELETE /agents/file/{file_id}` | 列出/获取/删除源文件 |
| Environment file | `POST /agents/environments/{environment_id}/files` | 把源文件写入环境路径 |
| Environment file | `GET /agents/environments/{environment_id}/files` | 列出环境内实时文件 |

入口索引见 [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md)、[Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) 与 [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md)。

## 通用约定

```bash
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
-H "OpenAI-Beta: agents=v1"
-H "Content-Type: application/json"   # 上传接口为 multipart/form-data
```

- 所有资源按**工作空间**隔离：模板、源文件、环境必须属于当前工作空间，否则返回 `404`。
- 错误正文统一为 `{"error":{"type","code","message","param"}}`；网关错误可能使用不同结构。排查时保留 HTTP 状态码、响应头 `x-request-id` 和脱敏后的请求正文。
- Python 侧使用 `client.beta.agents.environments.*` / `client.beta.agents.environments.templates.*` / `client.beta.agents.environments.files.*`。

## Environment

### 创建

详见 [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md)。请求体顶层只有一个必填字段 `environment`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `type` | string，必填 | 固定 `openai_hosted` |
| `environment_template_id` | string | 复用模板，模板须属于当前工作空间 |
| `env` | object | 变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不得为 `PATH` 或以保留前缀开头；值不含 NUL |
| `packages` | object | 按 `npm` / `python` / `system` 分组 |
| `network.access` | string | `enabled` / `disabled` / `restricted` |
| `network.allowed_domains` | array\<string\> | `restricted` 时必须非空；仅主机名，不含协议、端口、通配符 |
| `files[]` | array | `type=file_id`、`path`（`/workspace/` 内绝对路径）、`file_id` |
| `setup_commands[]` | array | 顺序执行；`command` 必填，`cwd` 默认 `/workspace` |
| `skills[]` | array | `type=skill_reference`、`skill_id`、可选 `version`；最多 32 项 |
| `capability_directories` | array | 必须在 `/workspace/` 内 |
| `vault_ids` | array\<string\> / null | 最多 10 个 |
| `desktop.enabled` | boolean | 当前只接受 `false` |

```bash
curl -sS -X POST "$BASE_URL/agents/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"environment": {"type": "openai_hosted", "packages": {"python": ["pandas"]}}}'
```

要点：

- 支持可选 `Idempotency-Key` Header：同键同正文返回已有资源，同键不同正文返回 `409`。
- `skills[].version` 省略时解析 `latest` 并**冻结**为具体版本；`skill_id` 需先通过 Skill API 获取。
- 挂载 `unrestricted` Credential 时，`network.access` 必须为 `restricted` 且 `allowed_domains` 非空合法。
- 响应对象为 `agent.environment`，含 `id`、`status`、`files`、`skills`、`plugins`；`files`/`skills` 只返回安全元数据，不返回内容。

### 状态机

`status` 取值：`pending`、`ready`、`connected`、`disconnected`、`suspended`、`expired`、`failed`。

> **注意**：创建返回 `201` 仅表示环境已登记并开始异步准备，**不代表 `ready`**。在准备完成前创建引用该环境的 Session 可能失败。使用前务必按 [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) 轮询到 `ready`。`connected` 只表示实例已连接，不保证后续每条命令都成功。

### 列出

`GET /agents/environments`，查询参数 `limit`（默认 20，范围 1–100）、`order`（`asc`/`desc`，默认 `desc`）、`after`（上一页 `last_id`，不含游标项）。响应为 `object=list` 信封，含 `data`、`first_id`、`last_id`、`has_more`。

> **注意**：`before` 参数当前直接返回 `400`；`type` 参数虽接受 `openai_hosted` / `bailian_hosted`，但**只校验取值、不做过滤**，不要依赖它区分托管环境。详见 [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md)。

## 环境模板

模板用于保存可复用的容器、依赖、网络、初始文件与 Skill 配置，字段与创建 Environment 的 `environment` 基本一致（无 `type`、`environment_template_id`、`vault_ids`）。

- 创建：请求体可为空，得到默认配置模板；`packages` 三组默认空数组，`network` 默认 `enabled`，`capability_directories` 默认 `[]`。
- 更新：`POST /agents/environments/templates/{template_id}`，**省略字段保持原值**；显式 `null` 会重置——`name` 清空、`network` 恢复默认、`desktop` 恢复 `enabled=false`、数组字段清空。
- 删除：返回 `{"id","object":"agent.environment.template.deleted","deleted":true}`，再次获取或删除返回 `404`。

> **注意**：模板的创建/获取/更新响应**均不返回 `env` 和 `setup_commands`**，无法通过读取模板核对这两项配置，需在业务侧自行记录。参见 [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) 与 [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md)。

## 文件：两步写入模型

源文件（source file）与环境文件（environment file）是**两类不同资源**，写入环境需要两步。

### 1. 上传源文件

`POST /agents/file`，`multipart/form-data`，表单字段 `file`，**不需要 `purpose`**。返回 `object=file`，含 `id`、`bytes`、`created_at`（Unix 秒）、`filename`、`status`。

`status` 语义：`uploaded`（已上传，内容审核中）、`processed`（可用）、`error`（处理失败或未通过审核）。

> **注意**：OpenAI SDK 的 `client.files.create()` 默认请求 `/files`，仅替换 Base URL **不可用**，必须按 [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) 的示例显式请求 `/agents/file`，否则可能遇到 `No such File` 或 batch 用途限制类错误。上传成功也不代表文件可立即写入环境。

### 2. 写入环境

`POST /agents/environments/{environment_id}/files`，请求体仅接受三个字段，不接受额外字段：

```json
{"type": "file_id", "file_id": "file_xxx", "path": "/workspace/input/input.txt"}
```

`path` 必须是 `/workspace/` 内的规范绝对文件路径，禁止目录穿越。返回 `201` 与 `agent.environment.file`（`environment_id`、`path`、`size_bytes`），**不返回新的源文件 ID，也不是 Artifact 发布回执**。写入成功只表示落盘，不表示模型已读取。

### 3. 核对与清理

- `GET /agents/environments/{environment_id}/files`：查询环境内实时文件，可用 `path` 限定 `/workspace/` 内已存在的绝对目录，不返回文件正文。
- `GET /agents/file` / `GET /agents/file/{file_id}`：只返回当前工作空间通过 Agent API 上传的源文件元数据，**不提供内容下载接口**。
- `DELETE /agents/file/{file_id}`：删除源文件**不会**删除已写入环境的副本，也不会删除已发布的 Artifact；但若模板引用了该源文件，之后从该模板创建环境会失败并返回 `404 File not found`。

> **注意**：分页协议不统一。Environment、Source file、Template 列表使用 `after` + `last_id`，`object=list`；而环境文件列表使用请求参数 `page` + 响应游标 `next`，`object=page`（见 [列出 Environment file](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment/openai-compatible-agents-api-environment/openai-compatible-agents-api-environment-file-list.md)）。不要混用游标字段。

> **注意**：环境 ID 格式在文档间不一致——创建/获取/写入示例均为 `ccarenv_xxx`，而列出 Environment file 的路径参数描述为 `env_<ULID>`。请以创建接口实际返回的 `id` 为准，不要按前缀自行拼接或校验。

> **注意**：[获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) 声称其字段"与源文件列表、上传响应不同"，但三处文档给出的字段（`id`、`object`、`bytes`、`created_at`、`filename`、`status`）实际完全一致，该表述应视为过时描述。

## 当前限制

| 项 | 限制 |
| --- | --- |
| `desktop.enabled=true` | 创建环境、创建/更新模板均返回 `400` |
| `plugins` 非空 | 创建环境拒绝；模板创建/更新返回 `400`；托管环境响应恒为 `[]` |
| `network.blocked_domains` | 模板接口不接受，返回 `400` |
| `skills` 数量 | 单环境最多 32 项 |
| `vault_ids` | 最多 10 个 |
| 文件路径 | 必须在 `/workspace/` 内，禁止目录穿越 |
| 上传大小 | 受网关与内容审核限制，超限返回 `413` |
| 列表 `limit` | 默认 20，建议 1–100 |
| 历史 `plugins` 字段 | 历史记录中出现不代表现在可以创建 |

## 常见错误码

| 状态码 | 典型 code | 处理建议 |
| --- | --- | --- |
| `400` | `missing_required_parameter`（`param=environment`） | 补齐 `environment` 及各必填子字段 |
| `400` | `invalid_request_error` | 修正 `type`、`path`、`limit`/`order`，移除 `before` |
| `401` | `invalid_api_key` / `workspace_required` / `user_required` | 使用当前工作空间的有效 API Key |
| `404` | `not_found_error` | 环境/模板/源文件/游标须存在且属于当前工作空间 |
| `409` | `conflict_error` | 同一 `Idempotency-Key` 必须搭配相同请求正文 |
| `409` | `file_not_available`（`param=file_id`） | 换用审核通过（`processed`）的源文件 |
| `413` | `invalid_request_error`（`param=file`） | 减小文件体积 |
| `503` | `environment_unavailable` / `template_storage_unavailable` | 稍后重试 |
| `504` | `environment_file_timeout` | 写入超时，稍后重试 |
| `500` | `server_error` | 重试；持续失败提交工单并附 `x-request-id` |

## 推荐调用顺序

1. （可选）创建/选择环境模板 → 记录 `envtmpl_xxx`。
2. `POST /agents/file` 上传源文件 → 轮询 `status` 至 `processed`。
3. `POST /agents/environments` 创建环境（可带 `environment_template_id`、`files`、`skills`）→ 记录 `id`。
4. `GET /agents/environments/{id}` 轮询至 `ready`。
5. 如需追加文件：`POST /agents/environments/{id}/files`，再用 `GET .../files` 核对落盘。
6. 创建引用该环境的 Session。

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)


