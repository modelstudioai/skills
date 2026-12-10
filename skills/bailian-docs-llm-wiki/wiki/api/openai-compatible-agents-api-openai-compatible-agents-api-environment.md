# openai compatible agents api openai compatible agents api environment

Environments 是百炼 OpenAI 兼容 Agents API 中的托管运行环境资源，用于为 Session 提供预装依赖、初始文件、Skill 和网络策略的沙箱容器。本文汇总 Environment 本体、环境文件（Environment file / Source file）与环境模板（Environment template）三组接口的路径、关键参数、调用流程与当前限制。所有接口均为 Beta 能力，需携带 `OpenAI-Beta: agents=v1` 请求头。

## 资源与接口一览

入口索引见 [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md)、[Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) 与 [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md)。

| 资源 | 方法与路径 | 成功码 | 说明 |
| --- | --- | --- | --- |
| Environment | `POST /agents/environments` | 201 | 登记环境并异步准备 |
| Environment | `GET /agents/environments/{environment_id}` | 200 | 查询状态与已安装资产元数据 |
| Environment | `GET /agents/environments` | 200 | 分页列出（`list` 信封） |
| Source file | `POST /agents/file` | 200 | multipart 上传，返回 `file_id` |
| Source file | `GET /agents/file` | 200 | 分页列出源文件 |
| Source file | `GET /agents/file/{file_id}` | 200 | 源文件元数据（无内容下载） |
| Source file | `DELETE /agents/file/{file_id}` | 200 | 返回 `file.deleted` |
| Environment file | `POST /agents/environments/{environment_id}/files` | 201 | 将源文件写入 `/workspace/` |
| Environment file | `GET /agents/environments/{environment_id}/files` | 200 | 目录分页（`page` 信封） |
| Template | `POST /agents/environments/templates` | 201 | 创建模板，请求体可为空 |
| Template | `GET /agents/environments/templates/{template_id}` | 200 | 完整模板配置 |
| Template | `GET /agents/environments/templates` | 200 | 分页列出模板 |
| Template | `POST /agents/environments/templates/{template_id}` | 200 | 更新（省略字段保持原值） |
| Template | `DELETE /agents/environments/templates/{template_id}` | 200 | 返回 `agent.environment.template.deleted` |

## 通用调用约定

- 鉴权：`Authorization: Bearer $DASHSCOPE_API_KEY`，Key 必须属于目标工作空间；跨工作空间的 ID 一律 `404`。
- Beta 头：`OpenAI-Beta: agents=v1`。
- Base URL：`$BASE_URL`；Python 侧使用 `OpenAI(api_key=..., base_url=...)` 后调用 `client.beta.agents.environments.*`。
- 幂等：创建 Environment 支持可选 `Idempotency-Key`。同键同正文返回已有资源；同键不同正文返回 `409`。
- 错误正文统一形如 `{"error":{"type","code","message","param"}}`，网关错误结构可能不同。排查时保留 HTTP 状态、`x-request-id` 与资源 ID。

## Environment

### 创建参数

详见 [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md)。请求体顶层只有一个必填对象 `environment`。

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `type` | string | 必填，固定 `openai_hosted` |
| `environment_template_id` | string | 可选，模板须属于当前工作空间 |
| `env` | object | 变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不得为 `PATH` 或保留前缀；值不含 NUL |
| `packages` | object | 按 `npm` / `python` / `system` 分组 |
| `network.access` | string | `enabled` / `disabled` / `restricted` |
| `network.allowed_domains` | array | `restricted` 时必须非空；仅主机名，不含协议、端口、通配符 |
| `files[]` | array | `type=file_id`、`path`（`/workspace/` 内绝对路径）、`file_id` |
| `skills[]` | array | `type=skill_reference`、`skill_id`、可选 `version`；最多 32 项 |
| `setup_commands[]` | array | 顺序执行，`command` + 可选 `cwd`（默认 `/workspace`） |
| `capability_directories` | array | 必须在 `/workspace/` 内 |
| `vault_ids` | array/null | 最多 10 个 |
| `desktop.enabled` | boolean | 当前只接受 `false` |
| `plugins` | array | 当前必须为空 |

`skill_id` 与版本来自 Skill API（创建 Skill / 列出 Skill）；省略 `version` 时服务端解析 `latest` 并**冻结**为具体版本。

```bash
curl -sS -X POST "$BASE_URL/agents/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"environment": {"type": "openai_hosted", "packages": {"python": ["pandas"]}}}'
```

### 状态与响应

响应对象固定 `object=agent.environment`、`type=openai_hosted`，包含 `id`、`status`、`files[]`、`skills[]`、`plugins[]`。`files` / `skills` 只返回安全元数据（路径、`size_bytes`、`file_id`、`skill_id`、冻结 `version` 等），不返回内容。

状态取值：`pending`、`ready`、`connected`、`disconnected`、`suspended`、`expired`、`failed`。

- `201` 只代表登记成功，环境仍在异步准备，此时创建引用它的 Session 可能失败。
- `ready` 才可创建 Session；`connected` 表示实例已连接，但不保证后续每条命令成功。

```python
env = client.beta.agents.environments.create(
    environment={"type": "openai_hosted", "packages": {"python": ["pandas"]}}
)
while client.beta.agents.environments.retrieve(env.id).status != "ready":
    time.sleep(2)
```

### 列出

[列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) 支持 `limit`（默认 20，1–100）、`order`（`asc`/`desc`，默认 `desc`）、`after`（上一页 `last_id`，不含游标项）。返回 `object=list` + `data` / `first_id` / `last_id` / `has_more`。

> **注意**：`type` 查询参数虽接受 `openai_hosted` 与 `bailian_hosted`，但当前**只校验取值、不做过滤**，不要依赖它区分托管环境；`before` 当前直接返回 `400`。

## 文件：源文件与环境文件

上传与写入是两步操作，参见 [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) 与 [写入 Environment file](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment/openai-compatible-agents-api-file/openai-compatible-agents-api-file-create.md)。

1. `POST /agents/file`（`multipart/form-data`，仅 `file` 字段，**不需要 `purpose`**）→ 得到 `file_id`，`object=file`，字段为 `bytes`、`created_at`（Unix 秒）、`filename`、`status`。
2. 等待 `status=processed`。`uploaded` 表示内容审核中，`error` 表示处理失败或未过审；此时写入环境会失败或等待（`409 file_not_available`）。
3. `POST /agents/environments/{environment_id}/files`，请求体仅接受 `type=file_id`、`file_id`、`path` 三个字段，`path` 必须是 `/workspace/` 内的规范绝对文件路径且不含目录穿越。响应 `object=agent.environment.file`，含 `environment_id`、`path`、`size_bytes`，**不返回新的源文件 ID，也不是 Artifact 发布回执**。
4. 用 `GET /agents/environments/{environment_id}/files` 核对落盘结果，可选 `path`（`/workspace/` 内已存在的绝对目录）、`limit`、`page`。

> **注意**：OpenAI SDK 的 `client.files.create()` 默认请求 `/files`，仅替换 Base URL 无法用于本接口，必须按文档显式请求 `/agents/file`，否则可能出现 `No such File` 或 batch 用途限制错误。

> **注意**：分页协议不统一。Environment / Source file / Template 列表使用 `object=list` + `after`/`last_id`；环境文件列表使用 `object=page`，请求参数是 `page`、响应游标是 `next`，不要混用。

源文件管理补充（[列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md)、[删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md)）：

- 列表只返回当前工作空间通过 Agent API 上传的源文件，不含产物或环境内实时文件；游标无效/已删除返回 `404`。
- 不提供源文件内容下载接口。
- 删除源文件**不会**删除已写入环境的副本，也不会删除已发布 Artifact；但若模板引用了该源文件，之后从该模板创建环境会失败并返回 `404 File not found`。

## 环境模板

模板用于复用容器、依赖、网络、初始文件与 Skill 配置，字段语义与创建 Environment 基本一致（`packages`、`env`、`setup_commands`、`network`、`desktop`、`capability_directories`、`skills`、`plugins`、`files`）。

- 创建：请求体可为空，得到默认配置模板；`files` 固定 `file_id`，`skills` 固定 `skill_reference`。
- 更新：`POST /agents/environments/templates/{template_id}`，**省略字段保持原值**；显式 `null` 会重置——`name` 清空、`network` 恢复默认策略、`desktop` 恢复 `enabled=false`、数组字段清空。
- 读取：`GET` 单个或列表，返回 `object=agent.environment.template` 及 `created_at` / `updated_at`（Unix 秒）。

> **注意**：模板的创建/更新/获取/列表响应**均不返回 `env` 和 `setup_commands`**，无法通过读取接口回读这两项配置，需在业务侧自行留存。参见 [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md)。

> **注意**：网络默认值文档不一致。[创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) 正文写 `network` 默认 `enabled`，但同文及获取/列表示例响应均为 `{"access":"disabled","allowed_domains":[]}`。请始终显式指定 `network.access`，不要依赖默认值。

> **注意**：环境 ID 前缀在不同文档中不一致：Environment 与环境文件写入示例使用 `ccarenv_xxx`，而 [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) 声明格式为 `env_<ULID>`。请以创建回执返回的 ID 为准，不要在客户端硬编码前缀校验；该 ID 也不是 Session ID、模板 ID 或 sandbox ID。

## 限制与注意事项

- **当前被拒绝的配置**：`desktop.enabled=true` → `400`；非空 `plugins` → `400`（响应中的 `plugins` 恒为 `[]`，历史记录里出现该字段不代表可创建）；`network.blocked_domains` 不被接受。
- **Credential 约束**：挂载 `unrestricted` Credential 时，`network.access` 必须为 `restricted` 且 `allowed_domains` 非空合法。
- **路径约束**：初始文件、写入文件、`capability_directories`、文件列表 `path` 全部限定在 `/workspace/` 内。
- **配额**：`skills` ≤ 32 项，`vault_ids` ≤ 10 个，列表 `limit` 建议 1–100。
- **语义边界**：文件写入成功仅代表落盘，不代表模型已读取；环境 `ready` 仅代表准备完成；上传成功仅代表已接收，不代表过审。
- **字段命名差异**：源文件用 `bytes` + `created_at`（Unix 秒）+ `object=file`；环境文件用 `size_bytes` + `object=agent.environment.file`，无时间戳。

## 常见错误码

| 状态码 | 错误码 | 典型场景与处理 |
| --- | --- | --- |
| 400 | `missing_required_parameter`（`param=environment`） | 补齐 `environment` 对象 |
| 400 | `invalid_request_error` | 修正 `type`/`path`/`limit`/`order`，移除 `before`、`blocked_domains`，关闭 desktop、清空 plugins |
| 401 | `invalid_api_key` / `workspace_required` / `user_required` | 使用当前工作空间的有效 API Key |
| 404 | `not_found_error` | 环境/模板/源文件/游标不存在或跨工作空间 |
| 409 | `conflict_error` | 幂等键相同但正文不同，改用相同正文 |
| 409 | `file_not_available`（`param=file_id`） | 源文件未过审或不可用，换用 `processed` 文件 |
| 413 | `invalid_request_error`（`param=file`） | 上传文件过大，减小后重试 |
| 503 | `environment_unavailable` / `template_storage_unavailable` | 稍后重试，持续失败提工单并附 `x-request-id` |
| 504 | `environment_file_timeout` | 写入超时，稍后重试 |
| 500 | `server_error` | 稍后重试，持续失败提工单并附 `x-request-id` |

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)


