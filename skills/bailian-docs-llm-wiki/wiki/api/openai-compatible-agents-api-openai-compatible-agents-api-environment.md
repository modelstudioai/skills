# openai compatible agents api openai compatible agents api environment

Environment 是百炼 Agents API（OpenAI 兼容）中的托管运行环境资源，用于为 Session 提供预装依赖、初始文件、Skill 和网络策略的容器。本文汇总环境的创建/查询接口、源文件与环境文件的两步写入流程、可复用的环境模板，以及各接口的关键参数与限制。所有接口均需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1` 请求头，资源按工作空间隔离。

## 资源模型与能力范围

| 资源 | 对象类型 | 支持的操作 |
| --- | --- | --- |
| Environment | `agent.environment` | 创建、获取、列出（**无更新/删除**） |
| Source file（源文件） | `file` | 上传、获取、列出、删除（无内容下载） |
| Environment file（环境内文件） | `agent.environment.file` | 写入、列出（只返回元数据，不返回正文） |
| Environment template（环境模板） | `agent.environment.template` | 创建、获取、列出、更新、删除 |

- 环境类型固定为 `openai_hosted`；环境状态机：`pending` → `ready` → `connected` / `disconnected` / `suspended` / `expired` / `failed`。
- 环境本身不可变，需要调整配置时通过[Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md)保存可复用配置，再创建新环境。
- 文件相关能力见 [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md)：源文件属于工作空间，环境文件是源文件在某个环境 `/workspace/` 下的落盘副本。

## 接口一览

| 方法与路径 | 说明 | 成功码 |
| --- | --- | --- |
| `POST /agents/environments` | 创建环境（异步准备） | 201 |
| `GET /agents/environments/{environment_id}` | 获取环境状态与资产元数据 | 200 |
| `GET /agents/environments` | 分页列出环境 | 200 |
| `POST /agents/file` | multipart 上传源文件 | 200 |
| `GET /agents/file` / `GET /agents/file/{file_id}` | 列出 / 获取源文件元数据 | 200 |
| `DELETE /agents/file/{file_id}` | 删除源文件 | 200 |
| `POST /agents/environments/{environment_id}/files` | 将源文件写入环境 | 201 |
| `GET /agents/environments/{environment_id}/files` | 列出环境内已落盘文件 | 200 |
| `POST /agents/environments/templates` | 创建模板（请求体可为空） | 201 |
| `GET /agents/environments/templates[/{template_id}]` | 列出 / 获取模板 | 200 |
| `POST /agents/environments/templates/{template_id}` | 更新模板（注意是 POST，不是 PATCH） | 200 |
| `DELETE /agents/environments/templates/{template_id}` | 删除模板 | 200 |

## 创建 Environment

详见[创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md)。请求体核心是 `environment` 对象：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `environment.type` | 是 | 固定 `openai_hosted` |
| `environment_template_id` | 否 | 引用当前工作空间的模板，引用时冻结所选版本 |
| `env` | 否 | 环境变量；名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不能是 `PATH` 或保留前缀，值不含 NUL |
| `packages` | 否 | 预装包，按 `npm` / `python` / `system` 分组 |
| `network.access` | 否 | `enabled` / `disabled` / `restricted` |
| `network.allowed_domains` | 条件 | `restricted` 时必须非空；仅主机名，不含协议、端口、通配符 |
| `files[]` | 否 | `{type: "file_id", path, file_id}`；`path` 必须在 `/workspace/` 内 |
| `setup_commands[]` | 否 | 顺序执行；`command` 必填，`cwd` 默认 `/workspace` |
| `skills[]` | 否 | `{type: "skill_reference", skill_id, version}`，最多 32 项；省略 `version` 时解析 `latest` 并冻结 |
| `capability_directories` | 否 | 必须在 `/workspace/` 内 |
| `vault_ids` | 否 | 最多 10 个；挂载 `unrestricted` Credential 时要求 `network.access=restricted` 且域名白名单合法 |
| `desktop.enabled` | 否 | 当前只接受 `false`，`true` 返回 400 |

其他要点：

- 支持可选 `Idempotency-Key` Header：同键同正文返回已有资源，同键不同正文返回 `409`。
- `plugins` 非空会被拒绝；响应中 `plugins` 恒为 `[]`。
- `skill_id` 需先通过 Skill API（创建/列出 Skill）获取。

```bash
curl -sS -X POST "$BASE_URL/agents/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"environment": {"type": "openai_hosted", "packages": {"python": ["pandas"]}}}'
```

> **注意**：`201` 只表示环境已登记并开始异步准备，此时 `status` 通常为 `pending`。创建引用该环境的 Session 前，必须先轮询获取接口确认 `status=ready`，否则可能失败。`connected` 也不保证后续每条命令都成功。

## 获取与列出 Environment

[获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) 使用创建回执中的环境 ID（不是 Session ID、模板 ID 或 sandbox ID），返回状态及 `files` / `skills` 的安全元数据（不含文件内容和 Skill 包内容）。

[列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) 的分页参数：

- `limit`：默认 20，范围 1–100；`order`：`asc` / `desc`，默认 `desc`。
- `after`：传上一页 `last_id`，结果不含游标项；`before` 当前直接返回 `400`。
- 响应为 `list` 信封：`data`、`first_id`、`last_id`、`has_more`。

> **注意**：列表接口的 `type` 参数虽接受 `openai_hosted` / `bailian_hosted`，但当前只校验取值、**不按类型过滤**，不要依赖它区分托管环境。另外，环境列表不支持 `before`，而源文件和模板列表支持 `before` 反向翻页（不能与 `after` 同传），三处分页行为不一致。

## 文件管理：源文件与环境文件

### 两步写入流程

1. **上传源文件**：`POST /agents/file`，`multipart/form-data`，仅需 `file` 部分，不需要 `purpose`；MIME 由服务端检测。见[上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md)。
2. **写入环境**：`POST /agents/environments/{environment_id}/files`，请求体固定三字段 `type=file_id`、`file_id`、`path`（`/workspace/` 内规范绝对路径，禁止目录穿越），不接受额外字段。见[写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md)。

也可以在创建环境时通过 `environment.files` 一次性声明初始文件。写入成功（201）只表示文件落盘，不表示模型已读取；响应不含新的源文件 ID，也不是 Artifact 发布回执。

> **注意**：上传成功不代表文件可用。上传响应的 `status` 为 `checking` / `available` / `rejected` / `type_rejected`，而[获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md)和列表接口使用另一套枚举 `uploaded` / `processed` / `error`（`processed` 才表示可用）。两套文档的状态命名不一致，判断可用性时建议以获取/列表接口的 `processed` 为准，并对写入时的 `409 file_not_available` 做重试或换文件处理。

> **注意**：同一源文件的响应结构在不同接口间不一致——上传接口返回 `type`、`size_bytes`、RFC3339 字符串 `created_at`、`mime_type`、`downloadable`、`request_id`；获取/列表接口返回 `object`、`bytes`、Unix 秒 `created_at`，且不含 `request_id`（需从响应头 `x-request-id` 取）。编写解析代码时不要复用同一模型。

### 列出环境文件

[列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) 查询实时落盘情况：

- `path`：可选，限定 `/workspace/` 内**已存在**的绝对目录，否则 400。
- 分页参数名是 `page`（首次不传），响应游标字段是 `next`；响应信封 `object=page`，与其他接口的 `list` + `after`/`last_id` 模式不同。
- 每项含 `environment_id`、`object=agent.environment.file`、`path`、`size_bytes`。

> **注意**：该文档声称 `environment_id` 格式为 `env_<ULID>`，但环境创建/获取/列出的示例 ID 均为 `ccarenv_xxx` 前缀，两处描述矛盾。请以创建接口实际返回的 ID 为准，不要按前缀做客户端校验。

### 删除源文件

`DELETE /agents/file/{file_id}` 返回 `{id, object: "file.deleted", deleted: true}`。删除的边界效应：

- 不会删除已写入环境的副本，也不会删除已发布的 Artifact。
- 若环境模板引用了该源文件，之后从该模板创建环境会失败（`404 File not found`）。
- 重复删除返回 404；用已删除源文件写入环境会失败。

## 环境模板

模板保存可复用的 `packages`、`env`、`setup_commands`、`network`、`desktop`、`capability_directories`、`skills`、`files` 配置：

- **创建**：[创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md)，请求体可为空（全部默认值）；`network` 默认 `enabled`，不接受 `blocked_domains`；`plugins` 只允许空数组。
- **更新**：[更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) 使用 `POST /agents/environments/templates/{template_id}`。省略字段保持原值；显式 `null` 会重置字段（`name` 清空、`network` 恢复默认、`desktop` 恢复 `enabled=false`、数组清空）。
- **删除**：返回 `object=agent.environment.template.deleted`；删除后再获取/删除返回 404。
- 创建环境时通过 `environment_template_id` 引用，引用时冻结所选版本；模板必须属于当前工作空间。

> **注意**：模板的创建/更新请求可以携带 `env` 和 `setup_commands`，但所有模板响应（创建、获取、列出、更新）均**不回显**这两个字段。无法通过 API 核对已保存的环境变量和初始化命令，建议在客户端自行留存配置记录。

## 使用方式（Python SDK）

可直接使用 OpenAI SDK 的 beta agents 命名空间，将 `base_url` 指向百炼端点：

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)

# 1. 创建环境并等待 ready
env = client.beta.agents.environments.create(
    environment={"type": "openai_hosted", "packages": {"python": ["pandas"]}},
)
env = client.beta.agents.environments.retrieve(env.id)  # 轮询直到 status == "ready"

# 2. 写入文件（file_id 来自 POST /agents/file 上传）
client.beta.agents.environments.files.create(
    env.id, type="file_id", file_id="file_xxx", path="/workspace/input/input.txt",
)

# 3. 分页列出环境
page = client.beta.agents.environments.list(limit=20, order="desc")
while page.has_more:
    page = page.get_next_page()
```

源文件的列出/获取/删除在原始文档中使用 `requests` 直连 REST 接口，上传使用 curl multipart；模板操作对应 `client.beta.agents.environments.templates.*`。

## 限制与注意事项汇总

- **环境不可变**：只支持创建、获取、列出；配置变更走模板 + 新建环境。
- **异步就绪**：创建返回 201 ≠ ready；写文件成功 ≠ 模型已读取；`downloadable` 元数据不能替代环境下发的审核判断。
- **当前被拒绝的配置**：`desktop.enabled=true`、非空 `plugins`、`network.blocked_domains`、环境列表的 `before` 参数，均返回 400。
- **路径约束**：初始文件、写入文件、能力发现目录、`setup_commands.cwd` 相关工作目录均限定在 `/workspace/` 内。
- **数量上限**：`skills` ≤ 32，`vault_ids` ≤ 10；上传文件大小受网关和内容审核限制（超限 413）。
- **工作空间隔离**：模板、源文件、环境都必须属于当前工作空间，跨空间引用返回 404；列表接口可能返回 `401 workspace_required` / `user_required`。
- **错误排查**：错误正文一般为 `{"error":{"type","code","message","param"}}`，网关错误结构可能不同。保留 HTTP 状态码、`x-request-id` 和脱敏请求正文；`503 environment_unavailable` / `template_storage_unavailable`、`504 environment_file_timeout`、`500 server_error` 可重试，持续失败提交工单。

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


